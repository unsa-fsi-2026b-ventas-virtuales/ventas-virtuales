from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol

from django.conf import settings
from rest_framework.exceptions import APIException


class Operacion(StrEnum):
    RESERVA = 'reserva'
    COBRO = 'cobro'
    COMPROBANTE = 'comprobante'
    DESPACHO = 'despacho'
    ENTREGA = 'entrega'


class IntegracionNoDisponible(APIException):
    status_code = 503
    default_code = 'integracion_no_disponible'


class CobroRechazado(APIException):
    status_code = 422
    default_code = 'cobro_rechazado'
    default_detail = 'Caja rechazó el pago simulado. El pedido sigue pendiente de cobro.'


class IntegracionVentas(Protocol):
    def comprobar(self, operacion: Operacion) -> None: ...
    def referencia(self, operacion: Operacion, pedido: str) -> str: ...


@dataclass(frozen=True)
class IntegracionSimulada:
    indisponibles: frozenset[str]
    cobro_rechazado: bool

    def comprobar(self, operacion: Operacion) -> None:
        if operacion in self.indisponibles:
            raise IntegracionNoDisponible(
                f'El servicio de {operacion.value} no está disponible. Inténtalo nuevamente.'
            )
        if operacion == Operacion.COBRO and self.cobro_rechazado:
            raise CobroRechazado()


    def referencia(self, operacion: Operacion, pedido: str) -> str:
        self.comprobar(operacion)
        prefijo = {
            Operacion.RESERVA: 'RES',
            Operacion.COMPROBANTE: 'COMP',
            Operacion.DESPACHO: 'DESP',
        }[operacion]
        return f'SIM-{prefijo}-{pedido}'


class IntegracionSinConfigurar:
    def referencia(self, operacion: Operacion, pedido: str) -> str:
        raise IntegracionNoDisponible(f'Falta el proveedor de {operacion.value} para el pedido.')

    def comprobar(self, operacion: Operacion) -> None:
        raise IntegracionNoDisponible(
            f'No hay un adaptador externo configurado para {operacion.value}.'
        )


def integracion_actual() -> IntegracionVentas:
    if not settings.INTEGRACION_SIMULADA:
        return IntegracionSinConfigurar()
    return IntegracionSimulada(
        settings.INTEGRACION_DEMO_INDISPONIBLES, settings.INTEGRACION_DEMO_RECHAZAR_COBRO,
    )
