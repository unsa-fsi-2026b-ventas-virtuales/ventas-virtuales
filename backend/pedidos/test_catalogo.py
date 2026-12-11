from django.contrib.auth import get_user_model
from django.test import override_settings
from rest_framework.test import APIClient, APITestCase

from .models import Articulo


class CatalogoTests(APITestCase):
    def setUp(self):
        self.staff = get_user_model().objects.create_user('operador', password='solo-pruebas', is_staff=True)
        self.datos = {
            'ArtCod': 'SKU-01', 'ArtNom': 'Teclado demo', 'ArtPreUni': '50.00',
            'ArtStkDis': '4.00', 'ArtEstReg': 'A', 'categoria': 'Periféricos',
            'imagen_url': 'https://example.invalid/producto.webp',
        }

    def test_operador_crea_edita_y_archiva_catalogo_simulado(self):
        self.client.force_login(self.staff)
        respuesta = self.client.post('/api/articulos/', self.datos, format='json')
        self.assertEqual(respuesta.status_code, 201, respuesta.data)
        self.assertEqual(respuesta.data['imagen_url'], self.datos['imagen_url'])
        respuesta = self.client.patch('/api/articulos/SKU-01/', {'ArtNom': 'Nombre actualizado'}, format='json')
        self.assertEqual(respuesta.status_code, 200, respuesta.data)
        self.assertEqual(respuesta.data['ArtStkDis'], '4.00')
        respuesta = self.client.patch('/api/articulos/SKU-01/', {'ArtEstReg': 'I'}, format='json')
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(self.client.get('/api/vitrina/').data, [])
        self.assertTrue(Articulo.objects.filter(pk='SKU-01', ArtEstReg='I').exists())

    def test_tienda_publica_no_expone_existencias_exactas_ni_clientes(self):
        Articulo.objects.create(**self.datos)
        Articulo.objects.create(**{**self.datos, 'ArtCod': 'SKU-02', 'ArtEstReg': 'I'})
        [producto] = self.client.get('/api/vitrina/').data
        self.assertTrue(producto['disponible'])
        self.assertNotIn('ArtStkDis', producto)
        self.assertEqual(self.client.get('/api/articulos/').status_code, 403)
        self.assertEqual(self.client.get('/api/clientes/').status_code, 403)

    @override_settings(INTEGRACION_SIMULADA=False)
    def test_catalogo_de_almacen_es_de_solo_lectura(self):
        Articulo.objects.create(**self.datos)
        self.client.force_login(self.staff)
        self.assertEqual(self.client.post('/api/articulos/', self.datos, format='json').status_code, 403)
        self.assertEqual(self.client.patch('/api/articulos/SKU-01/', {'ArtStkDis': 30}).status_code, 403)

    def test_rechaza_url_insegura_precio_y_stock_invalidos(self):
        self.client.force_login(self.staff)
        respuesta = self.client.post('/api/articulos/', {
            **self.datos, 'imagen_url': 'http://example.invalid/articulo.jpg',
            'ArtPreUni': '0.00', 'ArtStkDis': '-1.00',
        }, format='json')
        self.assertEqual(respuesta.status_code, 400)
        self.assertEqual(set(respuesta.data), {'imagen_url', 'ArtPreUni', 'ArtStkDis'})

    def test_acceso_de_operador_usa_csrf(self):
        navegador = APIClient(enforce_csrf_checks=True)
        datos = {'usuario': 'operador', 'clave': 'solo-pruebas'}
        self.assertEqual(navegador.post('/api/acceso/', datos, format='json').status_code, 403)
        navegador.get('/api/acceso/')
        token = navegador.cookies['csrftoken'].value
        self.assertEqual(navegador.post('/api/acceso/', {**datos, 'clave': 'errónea'},
            format='json', HTTP_X_CSRFTOKEN=token).status_code, 401)
        self.assertEqual(navegador.post('/api/acceso/', datos,
            format='json', HTTP_X_CSRFTOKEN=token).status_code, 200)
        self.assertEqual(navegador.get('/api/sesion/').data['usuario'], 'operador')

    def test_semilla_amplia_catalogo_y_preserva_inventario(self):
        from django.core.management import call_command

        call_command('poblar_datos')
        Articulo.objects.filter(pk='ART-001').update(ArtStkDis=5)
        call_command('poblar_datos')
        self.assertEqual(Articulo.objects.count(), 13)
        self.assertEqual(Articulo.objects.get(pk='ART-001').ArtStkDis, 5)
