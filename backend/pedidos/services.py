from uuid import uuid4

from django.db import IntegrityError, transaction
from django.db.models import F
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from .integraciones import Operacion, integracion_actual
from .models import Articulo, EstadoPedido as Estado, Pedido, ReferenciaExterna as Referencia


TRANSICIONES = {
    Estado.REGISTRADO: {Estado.PAGADO, Estado.ANULADO},
    Estado.PAGADO: {Estado.RESERVADO},
    Estado.RESERVADO: {Estado.EN_ENVIO},
    Estado.EN_ENVIO: {Estado.ENTREGADO},
}


def registrar_estado(pedido, estado, motivo, actor):
    anterior = pedido.PedEstAct
    pedido.PedEstAct = estado
    pedido.save(update_fields=['PedEstAct'])
    return pedido.historial.create(
        HisEstCod=f'HIS-{uuid4().hex}', HisEstAnt=anterior, HisEstNue=estado,
        HisEstMot=motivo or f'Transición a {estado} en modo simulado',
        HisRegAct=actor,
    )


def liberar_reserva(pedido):
    for detalle in pedido.detalles.order_by('ArtCod'):
        actualizado = Articulo.objects.filter(pk=detalle.ArtCod).update(
            ArtStkDis=F('ArtStkDis') + detalle.DetCan,
        )
        if not actualizado:
            raise ValidationError({'detalles': 'No se pudo liberar una referencia de stock.'})


@transaction.atomic
def cambiar_estado(codigo, datos, actor):
    integracion = integracion_actual()
    pedido = Pedido.objects.select_for_update().get(pk=codigo)
    estado = datos['HisEstNue']
    motivo = datos['HisEstMot']
    if pedido.PedEstAct == estado:
        if estado == Estado.PAGADO and (datos.get('Monto') != pedido.PedTotImp or not pedido.referencias.filter(
            RefTip=Referencia.Tipo.PAGO, RefExt=datos.get('RefExt'),
        ).exists()):
            raise ValidationError({'RefExt': 'La referencia no coincide con el pago registrado.'})
        return pedido, pedido.historial.filter(HisEstNue=estado).last()
    if estado not in TRANSICIONES.get(pedido.PedEstAct, set()):
        raise ValidationError({'HisEstNue': 'La transición solicitada no está habilitada.'})

    reserva = pedido.referencias.filter(RefTip=Referencia.Tipo.RESERVA).first()
    if reserva is None:
        raise ValidationError({'reserva': 'Pedido histórico sin reserva trazable.'})
    if estado == Estado.ANULADO:
        if not motivo:
            raise ValidationError({'HisEstMot': 'La anulación requiere un motivo.'})
        integracion.comprobar(Operacion.RESERVA)
        liberar_reserva(pedido)
    elif estado == Estado.PAGADO:
        if reserva.vence <= timezone.now():
            raise ValidationError({'reserva': 'La reserva venció.'})
        if datos.get('Monto') != pedido.PedTotImp:
            raise ValidationError({'Monto': 'El pago debe coincidir con el saldo total en PEN.'})
        referencia = datos.get('RefExt')
        if not referencia:
            raise ValidationError({'RefExt': 'Indica la referencia del pago simulado.'})
        integracion.comprobar(Operacion.COBRO)
        try:
            with transaction.atomic():
                pedido.referencias.create(RefTip=Referencia.Tipo.PAGO, RefExt=referencia)
        except IntegrityError as error:
            raise ValidationError({'RefExt': 'La referencia del pago ya fue utilizada.'}) from error
    elif estado == Estado.RESERVADO:
        integracion.comprobar(Operacion.COMPROBANTE)
        pedido.referencias.create(RefTip=Referencia.Tipo.COMPROBANTE, RefExt=f'SIM-COMP-{codigo}')
    elif estado == Estado.EN_ENVIO:
        integracion.comprobar(Operacion.DESPACHO)
        pedido.referencias.create(RefTip=Referencia.Tipo.DESPACHO, RefExt=f'SIM-DESP-{codigo}')
    elif estado == Estado.ENTREGADO:
        integracion.comprobar(Operacion.ENTREGA)
        exigidas = {Referencia.Tipo.PAGO, Referencia.Tipo.COMPROBANTE, Referencia.Tipo.DESPACHO}
        if not exigidas.issubset(pedido.referencias.values_list('RefTip', flat=True)):
            raise ValidationError({'referencias': 'Faltan confirmaciones para completar la venta.'})

    return pedido, registrar_estado(pedido, estado, motivo, actor)


@transaction.atomic
def anular_si_vencido(codigo):
    pedido = Pedido.objects.select_for_update().get(pk=codigo)
    if pedido.PedEstAct != Estado.REGISTRADO or not pedido.referencias.filter(
        RefTip=Referencia.Tipo.RESERVA, vence__lte=timezone.now(),
    ).exists():
        return False

    integracion_actual().comprobar(Operacion.RESERVA)
    liberar_reserva(pedido)
    registrar_estado(pedido, Estado.ANULADO, 'Reserva vencida sin pago', 'tarea_reservas')
    return True
