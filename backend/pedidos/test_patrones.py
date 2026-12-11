from django.test import SimpleTestCase, override_settings

from .integraciones import (
    CobroRechazado, IntegracionNoDisponible, Operacion, integracion_actual,
)


class AdaptadorTests(SimpleTestCase):
    @override_settings(INTEGRACION_SIMULADA=True, INTEGRACION_DEMO_INDISPONIBLES={'despacho'},
                       INTEGRACION_DEMO_RECHAZAR_COBRO=True)
    def test_proveedor_simulado(self):
        proveedor = integracion_actual()
        self.assertEqual(proveedor.referencia(Operacion.RESERVA, 'P1'), 'SIM-RES-P1')
        with self.assertRaises(IntegracionNoDisponible):
            proveedor.referencia(Operacion.DESPACHO, 'P1')
        with self.assertRaises(CobroRechazado):
            proveedor.comprobar(Operacion.COBRO)

    @override_settings(INTEGRACION_SIMULADA=False)
    def test_sin_proveedor_no_fabrica_referencias(self):
        with self.assertRaises(IntegracionNoDisponible):
            integracion_actual().referencia(Operacion.COMPROBANTE, 'P1')
