import json

from django.test import SimpleTestCase
from django.urls import resolve


class EsquemaTests(SimpleTestCase):
    def test_esquema_accesible_y_rutas_resueltas(self):
        respuesta = self.client.get('/api/esquema/')
        self.assertEqual(respuesta.status_code, 200)
        documento = json.loads(b''.join(respuesta.streaming_content))
        self.assertEqual(documento['openapi'], '3.0.3')
        base = documento['servers'][0]['url']
        for ruta in documento['paths']:
            with self.subTest(ruta=ruta):
                self.assertIsNotNone(resolve(base + ruta.replace('{codigo}', 'demo')))
        self.assertIn(
            '503',
            documento['paths']['/pedidos/{codigo}/estados/']['post']['responses'],
        )
