import csv

from django.http import HttpResponse
from rest_framework import serializers

from .models import EstadoPedido, Pedido


class FiltrosPedidos(serializers.Serializer):
    desde = serializers.DateField(required=False)
    hasta = serializers.DateField(required=False)
    estado = serializers.ChoiceField(choices=EstadoPedido.choices, required=False)

    def validate(self, datos):
        if 'desde' in datos and 'hasta' in datos and datos['desde'] > datos['hasta']:
            raise serializers.ValidationError({'hasta': 'La fecha final debe ser igual o posterior a la inicial.'})
        return datos


def filtrar_pedidos(pedidos, parametros):
    filtros = FiltrosPedidos(data=parametros)
    filtros.is_valid(raise_exception=True)
    datos = filtros.validated_data
    if 'desde' in datos:
        pedidos = pedidos.filter(PedFecEmi__gte=datos['desde'])
    if 'hasta' in datos:
        pedidos = pedidos.filter(PedFecEmi__lte=datos['hasta'])
    if 'estado' in datos:
        pedidos = pedidos.filter(PedEstAct=datos['estado'])
    return pedidos


def campo_csv(texto):
    if texto.lstrip().startswith(('=', '+', '-', '@')) or texto.startswith(('\t', '\r', '\n')):
        return "'" + texto
    return texto


def exportar_pedidos(parametros):
    pedidos = filtrar_pedidos(Pedido.objects.all(), parametros)
    respuesta = HttpResponse(content_type='text/csv; charset=utf-8')
    respuesta['Content-Disposition'] = 'attachment; filename="pedidos.csv"'
    respuesta.write('\ufeff')
    filas = csv.writer(respuesta)
    filas.writerow(['Pedido', 'Cliente', 'Fecha', 'Estado', 'Moneda', 'Subtotal', 'IGV', 'Total'])
    for pedido in pedidos.iterator():
        filas.writerow([
            campo_csv(pedido.PedCod), campo_csv(pedido.CliCod), pedido.PedFecEmi.isoformat(),
            pedido.PedEstAct, campo_csv(pedido.MonCod), pedido.PedSubTot,
            pedido.PedIgvImp, pedido.PedTotImp,
        ])
    return respuesta
