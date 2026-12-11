import csv
from datetime import date
from io import StringIO

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from rest_framework.test import APITestCase

from .models import Articulo, Cliente, Pedido


class ValidacionPedidoTests(APITestCase):
    def setUp(self):
        self.client.force_login(get_user_model().objects.create_user(username='auditora', is_staff=True))
        Cliente.objects.create(CliCod='C1', CliDocNum='12345678', DocIdeTip='1', CliNom='Demo')
        self.articulo = Articulo.objects.create(ArtCod='A1', ArtNom='Demo', ArtPreUni=50, ArtStkDis=2)
        self.datos = {
            'PedSolCod': 'prueba', 'CliCod': 'C1', 'MedCod': 'TRANSFERENCIA',
            'DocTipCod': '03', 'PedDirEnt': 'Demo',
            'detalles': [{'ArtCod': 'A1', 'DetCan': '1.00'}],
        }

    def enviar(self):
        return self.client.post('/api/pedidos/', self.datos, format='json')

    def test_factura_requiere_ruc_y_el_fallo_conserva_stock(self):
        self.datos['DocTipCod'] = '01'
        self.assertIn('DocTipCod', self.enviar().data)
        self.assertFalse(Pedido.objects.exists())
        self.articulo.refresh_from_db()
        self.assertEqual(self.articulo.ArtStkDis, 2)

    def test_medio_y_direccion_invalidos(self):
        self.datos['MedCod'] = 'OTRO'
        self.assertIn('MedCod', self.enviar().data)
        self.datos['MedCod'] = 'TARJETA'
        self.datos['PedDirEnt'] = 'a' * 251
        self.assertIn('PedDirEnt', self.enviar().data)

    def test_trazabilidad_usa_la_sesion_y_normaliza_el_pedido(self):
        self.datos['PedRegAct'] = 'otro_usuario'
        creado = self.enviar()
        self.assertEqual(creado.status_code, 201, creado.data)
        self.assertEqual(creado.data['PedRegAct'], 'auditora')
        self.assertEqual(creado.data['historial'][0]['HisRegAct'], 'auditora')
        self.datos['MonCod'] = 'PEN'
        self.assertEqual(self.enviar().data['PedCod'], creado.data['PedCod'])

    def test_documento_es_unico_por_tipo(self):
        Cliente.objects.create(CliCod='C2', CliDocNum='12345678', DocIdeTip='4', CliNom='Demo')
        with self.assertRaises(IntegrityError), transaction.atomic():
            Cliente.objects.create(CliCod='C3', CliDocNum='12345678', DocIdeTip='1', CliNom='Demo')

    def test_precision_monetaria_del_diccionario(self):
        self.articulo.ArtPreUni = '12345678901.10'
        self.articulo.save(update_fields=['ArtPreUni'])
        resultado = self.enviar()
        self.assertEqual(resultado.status_code, 201, resultado.data)
        self.assertEqual(resultado.data['PedTotImp'], '14567901103.30')

    def test_listado_indicadores_y_csv_comparten_filtros(self):
        primero = self.enviar().data['PedCod']
        self.datos['PedSolCod'] = 'otro'
        segundo = self.enviar().data['PedCod']
        Pedido.objects.filter(pk=primero).update(PedFecEmi=date(2026, 10, 1))
        Pedido.objects.filter(pk=segundo).update(PedFecEmi=date(2026, 11, 1))
        consulta = '?desde=2026-10-01&hasta=2026-10-31&estado=REGISTRADO'
        listado = self.client.get('/api/pedidos/' + consulta)
        self.assertEqual([pedido['PedCod'] for pedido in listado.data], [primero])
        self.assertEqual(self.client.get('/api/indicadores/' + consulta).data['total'], 1)
        csv_resultado = self.client.get('/api/reportes/pedidos.csv' + consulta)
        self.assertEqual(csv_resultado.status_code, 200)
        filas = list(csv.DictReader(StringIO(csv_resultado.content.decode('utf-8-sig'))))
        self.assertEqual([(fila['Pedido'], fila['Total']) for fila in filas], [(primero, '59.00')])

    def test_filtros_invalidos_y_reporte_protegido(self):
        self.assertEqual(self.client.get('/api/pedidos/?estado=OTRO').status_code, 400)
        self.assertEqual(self.client.get('/api/indicadores/?desde=2026-11-01&hasta=2026-10-01').status_code, 400)
        self.client.logout()
        self.assertEqual(self.client.get('/api/reportes/pedidos.csv').status_code, 403)

    def test_exportacion_no_interpreta_codigo_como_formula(self):
        self.enviar()
        Pedido.objects.update(CliCod=' =1+1')
        csv_resultado = self.client.get('/api/reportes/pedidos.csv')
        [fila] = csv.DictReader(StringIO(csv_resultado.content.decode('utf-8-sig')))
        self.assertEqual(fila['Cliente'], "' =1+1")
