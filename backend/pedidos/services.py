from collections import Counter
from datetime import timedelta
from decimal import Decimal, ROUND_HALF_UP
from django.utils.timezone import localdate, now
from uuid import uuid4

from django.db import IntegrityError, transaction
from django.db.models import F
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from .integraciones import Operacion, integracion_actual
from .models import Articulo, Cliente, PedidoDetalle, PedidoHistorial, EstadoPedido as Estado, Pedido, ReferenciaExterna as Referencia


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
        referencia = integracion.referencia(Operacion.COMPROBANTE, codigo)
        pedido.referencias.create(RefTip=Referencia.Tipo.COMPROBANTE, RefExt=referencia)
    elif estado == Estado.EN_ENVIO:
        referencia = integracion.referencia(Operacion.DESPACHO, codigo)
        pedido.referencias.create(RefTip=Referencia.Tipo.DESPACHO, RefExt=referencia)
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


@transaction.atomic
def registrar_pedido(validated_data):
    detalles = validated_data.pop('detalles')
    actor = validated_data.pop('PedRegAct', 'sistema')
    validated_data.setdefault('MonCod', 'PEN')
    cantidades = Counter()
    for detalle in detalles:
        if detalle['DetCan'] <= 0:
            raise ValidationError({'detalles': 'La cantidad debe ser positiva.'})
        cantidades[detalle['ArtCod']] += detalle['DetCan']

    pedido, creado = Pedido.objects.get_or_create(
        PedSolCod=validated_data['PedSolCod'],
        defaults={
            **validated_data, 'PedCod': f'PED-{uuid4().hex}', 'PedRegAct': actor,
            'PedFecEmi': localdate(), 'PedSubTot': 0, 'PedIgvImp': 0, 'PedTotImp': 0,
        },
    )
    if not creado:
        cantidades_guardadas = Counter()
        for detalle in pedido.detalles.all():
            cantidades_guardadas[detalle.ArtCod] += detalle.DetCan
        if cantidades != cantidades_guardadas or any(
            getattr(pedido, campo) != valor for campo, valor in validated_data.items()
        ):
            raise ValidationError({'PedSolCod': 'Token usado con otros datos.'})
        return pedido

    if pedido.MonCod != 'PEN':
        raise ValidationError({'MonCod': 'La moneda admitida es PEN.'})
    cliente = Cliente.objects.filter(CliCod=pedido.CliCod, CliEstReg='A').first()
    if cliente is None:
        raise ValidationError({'CliCod': 'El cliente debe existir y estar activo.'})

    if pedido.DocTipCod not in {'01', '03'}:
        raise ValidationError({'DocTipCod': 'Selecciona factura o boleta.'})
    if pedido.DocTipCod == '01' and (
        cliente.DocIdeTip != '6' or len(cliente.CliDocNum) != 11
        or not cliente.CliDocNum.isascii() or not cliente.CliDocNum.isdecimal()
    ):
        raise ValidationError({'DocTipCod': 'La factura requiere un RUC de 11 dígitos.'})
    if pedido.MedCod not in {'TRANSFERENCIA', 'TARJETA', 'BILLETERA'}:
        raise ValidationError({'MedCod': 'El medio de pago no está habilitado.'})
    if len(pedido.PedDirEnt) > 250:
        raise ValidationError({'PedDirEnt': 'La dirección admite hasta 250 caracteres.'})

    reserva = integracion_actual().referencia(Operacion.RESERVA, pedido.pk)
    subtotal = Decimal('0')
    lineas = []
    for codigo, cantidad in sorted(cantidades.items()):
        articulos = Articulo.objects.filter(
            pk=codigo, ArtEstReg='A', ArtStkDis__gte=cantidad, ArtPreUni__gt=0,
        )
        if not articulos.update(ArtStkDis=F('ArtStkDis') - cantidad):
            raise ValidationError({'detalles': f'Stock insuficiente o articulo invalido: {codigo}.'})
        articulo = Articulo.objects.get(pk=codigo)
        importe = (articulo.ArtPreUni * cantidad).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        subtotal += importe
        lineas.append(PedidoDetalle(
            PedDetCod=f'DET-{uuid4().hex}', PedCod=pedido, ArtCod=codigo,
            ArtNom=articulo.ArtNom, DetCan=cantidad, DetPreUni=articulo.ArtPreUni,
            DetSubLin=importe,
        ))

    pedido.PedSubTot = subtotal
    pedido.PedIgvImp = (subtotal * Decimal('0.18')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    pedido.PedTotImp = subtotal + pedido.PedIgvImp
    if not Decimal('0') < pedido.PedTotImp <= Decimal('999999999999.99'):
        raise ValidationError({'detalles': 'El importe debe ser positivo y estar dentro del límite admitido.'})

    pedido.referencias.create(
        RefTip=Referencia.Tipo.RESERVA, RefExt=reserva,
        vence=now() + timedelta(minutes=30),
    )
    PedidoDetalle.objects.bulk_create(lineas)
    pedido.save(update_fields=['PedSubTot', 'PedIgvImp', 'PedTotImp'])
    PedidoHistorial.objects.create(
        HisEstCod=f'HIS-{uuid4().hex}', PedCod=pedido, HisEstNue=EstadoPedido.REGISTRADO,
        HisEstMot='Registro inicial del pedido virtual', HisRegAct=pedido.PedRegAct,
    )
    return pedido
