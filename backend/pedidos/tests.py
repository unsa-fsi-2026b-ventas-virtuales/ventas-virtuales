from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from threading import Barrier
from unittest import skipUnless

from django.contrib.auth import get_user_model
from django.db import connection, connections
from django.test import TransactionTestCase, override_settings
from django.utils import timezone

from rest_framework.exceptions import ValidationError
from rest_framework.test import APITestCase

from .models import Articulo, Cliente, Pedido, ReferenciaExterna
from .serializers import PedidoSerializer


class AltaPedidoTests(APITestCase):
    def setUp(self):
        self.operador = get_user_model().objects.create_user(username='operador', is_staff=True)
        self.client.force_login(self.operador)
        Cliente.objects.create(
            CliCod='C1', CliDocNum='12345678', DocIdeTip='1', CliNom='Demo',
        )
        self.articulo = Articulo.objects.create(
            ArtCod='A1', ArtNom='Producto demo', ArtPreUni=50, ArtStkDis=2,
        )
        self.datos = {
            'CliCod': 'C1', 'PedSolCod': 'demo-1', 'MonCod': 'PEN',
            'MedCod': 'TRANSFERENCIA', 'DocTipCod': '03', 'PedDirEnt': 'Demo',
            'PedTotImp': '0.01', 'PedEstAct': 'ENTREGADO',
            'detalles': [{'ArtCod': 'A1', 'DetCan': '2.00', 'DetPreUni': '0.01'}],
        }

    def enviar(self):
        return self.client.post('/api/pedidos/', self.datos, format='json')

    def test_totales_historicos_e_idempotencia(self):
        alta = self.enviar()
        self.assertEqual(alta.status_code, 201, alta.data)
        self.assertEqual(alta.data['PedSubTot'], '100.00')
        self.assertEqual(alta.data['PedIgvImp'], '18.00')
        self.assertEqual(alta.data['PedTotImp'], '118.00')
        self.assertEqual(alta.data['PedEstAct'], 'REGISTRADO')
        reintento = self.enviar()
        self.assertEqual(reintento.status_code, 201, reintento.data)
        self.assertEqual(alta.data['PedCod'], reintento.data['PedCod'])
        self.assertEqual(Pedido.objects.count(), 1)
        self.articulo.refresh_from_db()
        self.assertEqual(self.articulo.ArtStkDis, Decimal('0'))

    def test_fallo_en_segunda_linea_revierte_stock_y_pedido(self):
        self.datos['detalles'].append({'ArtCod': 'Z1', 'DetCan': '1.00'})
        self.assertEqual(self.enviar().status_code, 400)
        self.articulo.refresh_from_db()
        self.assertEqual(self.articulo.ArtStkDis, Decimal('2'))
        self.assertFalse(Pedido.objects.exists())

    def test_stock_insuficiente_no_crea_reserva(self):
        self.datos['detalles'][0]['DetCan'] = '3.00'
        self.assertEqual(self.enviar().status_code, 400)
        self.articulo.refresh_from_db()
        self.assertEqual(self.articulo.ArtStkDis, 2)
        self.assertFalse(ReferenciaExterna.objects.exists())
        self.assertFalse(Pedido.objects.exists())

    def test_entrega_pendiente_no_genera_ingresos(self):
        codigo = self.enviar().data['PedCod']
        self.assertEqual(self.cambiar(codigo, 'PAGADO', RefExt='P', Monto='118.00').status_code, 200)
        for estado in ('RESERVADO', 'EN_ENVIO'):
            self.assertEqual(self.cambiar(codigo, estado).status_code, 200)
        resumen = self.client.get('/api/indicadores/').data
        self.assertEqual(resumen['estados']['EN_ENVIO'], 1)
        self.assertEqual(resumen['ingresos_completados'], '0.00')

    def test_paginacion_y_busqueda(self):
        Cliente.objects.create(CliCod='C2', CliDocNum='87654321', DocIdeTip='1', CliNom='Demo B')
        self.assertEqual(len(self.client.get('/api/clientes/').data), 2)
        ruta = '/api/clientes/?search=Demo&page_size=1&page='
        pagina = self.client.get(ruta + '2').data
        self.assertEqual(pagina['count'], 2)
        self.assertEqual(pagina['results'][0]['CliCod'], 'C2')
        self.assertEqual(self.client.get(ruta + '3').status_code, 404)
        self.enviar()
        self.assertEqual(self.client.get('/api/pedidos/?page=1&estado=PAGADO').data['count'], 0)
        self.assertEqual(self.client.get('/api/articulos/?page=1').data['count'], 1)

    def test_cantidad_negativa(self):
        self.datos['detalles'][0]['DetCan'] = '-1.00'
        self.assertEqual(self.enviar().status_code, 400)
        self.assertFalse(Pedido.objects.exists())

    def test_reintento_con_datos_distintos(self):
        self.assertEqual(self.enviar().status_code, 201)
        self.datos['detalles'][0]['DetCan'] = '1.00'
        self.assertEqual(self.enviar().status_code, 400)
        self.assertEqual(Pedido.objects.count(), 1)

    def cambiar(self, codigo, estado, **datos):
        return self.client.post(
            f'/api/pedidos/{codigo}/estados/',
            {'HisEstNue': estado, **datos}, format='json',
        )

    def test_ciclo_integrado_simulado(self):
        codigo = self.enviar().data['PedCod']
        self.assertEqual(self.cambiar(codigo, 'ENTREGADO').status_code, 400)
        self.assertEqual(self.cambiar(codigo, 'PAGADO', RefExt='P-1', Monto='119.00').status_code, 400)
        self.assertEqual(self.cambiar(codigo, 'PAGADO', RefExt='P-1', Monto='59.00').status_code, 400)
        self.assertEqual(self.cambiar(codigo, 'PAGADO', RefExt='P-1', Monto='118.00').status_code, 200)
        self.assertEqual(self.cambiar(codigo, 'PAGADO', RefExt='P-1', Monto='118.00').status_code, 200)
        for estado in ('RESERVADO', 'EN_ENVIO', 'ENTREGADO'):
            respuesta = self.cambiar(codigo, estado)
            self.assertEqual(respuesta.status_code, 200, respuesta.data)
        pedido = Pedido.objects.get(pk=codigo)
        self.assertEqual(pedido.referencias.count(), 4)
        self.assertEqual(pedido.historial.count(), 5)
        resumen = self.client.get('/api/indicadores/').data
        self.assertEqual(resumen['ingresos_completados'], '118.00')
        self.assertEqual(resumen['productos'], [{'codigo': 'A1', 'unidades': '2.00', 'importe': '100.00'}])
        self.assertEqual(resumen['ventas_diarias'], [{'fecha': pedido.PedFecEmi.isoformat(), 'importe': '118.00'}])

    def test_cancelacion_libera_stock_una_vez(self):
        codigo = self.enviar().data['PedCod']
        self.assertEqual(self.cambiar(codigo, 'ANULADO').status_code, 400)
        for _ in range(2):
            self.assertEqual(self.cambiar(codigo, 'ANULADO', HisEstMot='Cliente desistió').status_code, 200)
        self.articulo.refresh_from_db()
        self.assertEqual(self.articulo.ArtStkDis, Decimal('2'))

    def test_reserva_expirada_impide_pago(self):
        codigo = self.enviar().data['PedCod']
        ReferenciaExterna.objects.filter(PedCod_id=codigo).update(vence=timezone.now())
        self.assertEqual(self.cambiar(codigo, 'PAGADO', RefExt='P-2', Monto='118.00').status_code, 400)

    def test_permisos_y_sesion(self):
        self.assertEqual(self.client.post('/api/salir/').status_code, 204)
        self.assertEqual(self.client.get('/api/pedidos/').status_code, 403)
        usuario = get_user_model().objects.create_user(username='visitante')
        self.client.force_login(usuario)
        self.assertEqual(self.enviar().status_code, 403)
        self.assertEqual(self.client.get('/api/clientes/').status_code, 403)

    def test_busqueda_catalogo(self):
        self.assertEqual(len(self.client.get('/api/articulos/?search=demo').data), 1)
        self.assertEqual(len(self.client.get('/api/articulos/?search=inexistente').data), 0)

    def test_pago_duplicado_entre_pedidos(self):
        self.datos['detalles'][0]['DetCan'] = '1.00'
        primero = self.enviar().data['PedCod']
        self.datos['PedSolCod'] = 'demo-2'
        segundo = self.enviar().data['PedCod']
        self.assertEqual(self.cambiar(primero, 'PAGADO', RefExt='REPETIDA', Monto='59.00').status_code, 200)
        self.assertEqual(self.cambiar(segundo, 'PAGADO', RefExt='REPETIDA', Monto='59.00').status_code, 400)
        self.assertEqual(Pedido.objects.get(pk=segundo).PedEstAct, 'REGISTRADO')

    def test_login_correcto_e_incorrecto(self):
        self.operador.set_password('clave-ficticia-para-test')
        self.operador.save(update_fields=['password'])
        self.client.logout()
        self.assertFalse(self.client.login(username='operador', password='incorrecta'))
        self.assertEqual(self.client.get('/api/sesion/').status_code, 403)
        self.assertTrue(self.client.login(username='operador', password='clave-ficticia-para-test'))
        self.assertEqual(self.client.get('/api/sesion/').data['usuario'], 'operador')

    def test_comando_libera_reservas_vencidas(self):
        from django.core.management import call_command

        codigo = self.enviar().data['PedCod']
        ReferenciaExterna.objects.filter(PedCod_id=codigo).update(vence=timezone.now())
        call_command('vencer_reservas')
        call_command('vencer_reservas')
        self.articulo.refresh_from_db()
        self.assertEqual(self.articulo.ArtStkDis, Decimal('2'))
        self.assertEqual(Pedido.objects.get(pk=codigo).PedEstAct, 'ANULADO')

    def test_reserva_indisponible_permite_reintentar_sin_duplicar(self):
        with override_settings(INTEGRACION_DEMO_INDISPONIBLES=frozenset({'reserva'})):
            self.assertEqual(self.enviar().status_code, 503)
        self.assertFalse(Pedido.objects.exists())
        self.articulo.refresh_from_db()
        self.assertEqual(self.articulo.ArtStkDis, 2)
        self.assertEqual(self.enviar().status_code, 201)
        self.assertEqual(Pedido.objects.count(), 1)

    def test_cobro_rechazado_no_registra_pago_y_permite_reintento(self):
        codigo = self.enviar().data['PedCod']
        datos = {'RefExt': 'P-REINTENTO', 'Monto': '118.00'}
        with override_settings(INTEGRACION_DEMO_RECHAZAR_COBRO=True):
            self.assertEqual(self.cambiar(codigo, 'PAGADO', **datos).status_code, 422)
        pedido = Pedido.objects.get(pk=codigo)
        self.assertEqual(pedido.PedEstAct, 'REGISTRADO')
        self.assertEqual(pedido.historial.count(), 1)
        self.assertEqual(list(pedido.referencias.values_list('RefTip', flat=True)), ['RESERVA'])
        self.assertEqual(self.cambiar(codigo, 'PAGADO', **datos).status_code, 200)

    def test_despacho_indisponible_preserva_pago_reserva_e_historial(self):
        codigo = self.enviar().data['PedCod']
        self.assertEqual(self.cambiar(codigo, 'PAGADO', RefExt='P-DESPACHO', Monto='118.00').status_code, 200)
        self.assertEqual(self.cambiar(codigo, 'RESERVADO').status_code, 200)
        with override_settings(INTEGRACION_DEMO_INDISPONIBLES=frozenset({'despacho'})):
            self.assertEqual(self.cambiar(codigo, 'EN_ENVIO').status_code, 503)
        pedido = Pedido.objects.get(pk=codigo)
        self.assertEqual(pedido.PedEstAct, 'RESERVADO')
        self.assertEqual(pedido.historial.count(), 3)
        self.assertFalse(pedido.referencias.filter(RefTip='DESPACHO').exists())
        self.assertEqual(self.cambiar(codigo, 'EN_ENVIO').status_code, 200)

    @override_settings(INTEGRACION_SIMULADA=False)
    def test_sin_adaptador_real_no_registra_una_reserva(self):
        self.assertEqual(self.enviar().status_code, 503)
        self.assertFalse(Pedido.objects.exists())


@skipUnless(connection.vendor == 'postgresql', 'Requiere PostgreSQL')
class ComprasConcurrentesTests(TransactionTestCase):
    def test_dos_pedidos_compiten_por_la_ultima_unidad(self):
        Cliente.objects.create(CliCod='C1', CliDocNum='12345678', DocIdeTip='1', CliNom='Demo')
        Articulo.objects.create(ArtCod='A1', ArtNom='Demo', ArtPreUni=50, ArtStkDis=1)
        inicio = Barrier(2, timeout=10)

        def comprar(token):
            try:
                serializer = PedidoSerializer(data={
                    'PedSolCod': token, 'CliCod': 'C1', 'MedCod': 'TRANSFERENCIA',
                    'DocTipCod': '03', 'PedDirEnt': 'Demo',
                    'detalles': [{'ArtCod': 'A1', 'DetCan': '1.00'}],
                })
                serializer.is_valid(raise_exception=True)
                inicio.wait()
                try:
                    serializer.save()
                except ValidationError as error:
                    self.assertIn('detalles', error.detail)
                    return 'sin stock'
                return 'registrado'
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            resultados = list(pool.map(comprar, ('concurrente-1', 'concurrente-2')))

        self.assertCountEqual(resultados, ['registrado', 'sin stock'])
        self.assertEqual(Pedido.objects.count(), 1)
        self.assertEqual(Articulo.objects.get(pk='A1').ArtStkDis, 0)
