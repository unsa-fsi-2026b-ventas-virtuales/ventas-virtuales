from decimal import Decimal

from rest_framework.test import APITestCase

from .models import Articulo, Cliente, Pedido


class AltaPedidoTests(APITestCase):
    def setUp(self):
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

    def test_cantidad_negativa(self):
        self.datos['detalles'][0]['DetCan'] = '-1.00'
        self.assertEqual(self.enviar().status_code, 400)
        self.assertFalse(Pedido.objects.exists())

    def test_reintento_con_datos_distintos(self):
        self.assertEqual(self.enviar().status_code, 201)
        self.datos['detalles'][0]['DetCan'] = '1.00'
        self.assertEqual(self.enviar().status_code, 400)
        self.assertEqual(Pedido.objects.count(), 1)
