from collections import Counter
from datetime import timedelta
from decimal import Decimal, ROUND_HALF_UP
from uuid import uuid4
from urllib.parse import urlsplit
from django.conf import settings
from django.db import transaction
from django.db.models import F
from django.utils.timezone import localdate, now
from rest_framework import serializers
from .models import Articulo, Cliente, Pedido, PedidoDetalle, PedidoHistorial, EstadoPedido, ReferenciaExterna


class ArticuloSerializer(serializers.ModelSerializer):
    def validate_imagen_url(self, value):
        if value and urlsplit(value).scheme != 'https':
            raise serializers.ValidationError('Usa un enlace HTTPS para la fotografía.')
        return value


    class Meta:
        model = Articulo
        fields = ['ArtCod', 'ArtNom', 'UniMedCod', 'ArtPreUni', 'ArtStkDis', 'ArtEstReg', 'imagen_url', 'categoria']
        extra_kwargs = {
            'ArtPreUni': {'min_value': Decimal('0.01')},
            'ArtStkDis': {'min_value': Decimal('0')},
            'ArtEstReg': {'required': True},
        }

    def validate_ArtEstReg(self, value):
        if value not in {'A', 'I'}:
            raise serializers.ValidationError('Selecciona Activo o Archivado.')
        return value


class VitrinaSerializer(serializers.ModelSerializer):
    disponible = serializers.SerializerMethodField()

    def get_disponible(self, articulo):
        return articulo.ArtStkDis > 0

    class Meta:
        model = Articulo
        fields = ['ArtCod', 'ArtNom', 'ArtPreUni', 'categoria', 'imagen_url', 'disponible']


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = ['CliCod', 'DocIdeTip', 'CliDocNum', 'CliNom', 'CliCor', 'CliDirEnt', 'CliEstReg']


class PedidoDetalleSerializer(serializers.ModelSerializer):
    class Meta:
        model = PedidoDetalle
        fields = ['PedDetCod', 'PedCod', 'ArtCod', 'ArtNom', 'DetCan', 'DetPreUni', 'DetSubLin']
        read_only_fields = ['PedDetCod', 'PedCod', 'ArtNom', 'DetPreUni', 'DetSubLin']


class PedidoHistorialSerializer(serializers.ModelSerializer):
    class Meta:
        model = PedidoHistorial
        fields = ['HisEstCod', 'PedCod', 'HisEstAnt', 'HisEstNue', 'HisEstMot', 'HisRegIns', 'HisRegAct']
        extra_kwargs = {
            'PedCod': {'read_only': True}
        }


class PedidoSerializer(serializers.ModelSerializer):
    detalles = PedidoDetalleSerializer(many=True, allow_empty=False, max_length=100)
    historial = PedidoHistorialSerializer(many=True, read_only=True)

    class Meta:
        model = Pedido
        fields = [
            'PedCod',
            'PedSolCod',
            'CliCod',
            'PedFecEmi',
            'MonCod',
            'MedCod',
            'DocTipCod',
            'PedDirEnt',
            'PedSubTot',
            'PedIgvImp',
            'PedTotImp',
            'PedEstAct',
            'PedRegIns',
            'PedRegAct',
            'detalles',
            'historial',
        ]

        read_only_fields = [
            'PedCod', 'PedFecEmi', 'PedSubTot', 'PedIgvImp', 'PedTotImp',
            'PedEstAct', 'PedRegIns', 'PedRegAct',
        ]
        extra_kwargs = {'PedSolCod': {'validators': []}}

    @transaction.atomic
    def create(self, validated_data):
        detalles = validated_data.pop('detalles')
        actor = validated_data.pop('PedRegAct', 'sistema')
        validated_data.setdefault('MonCod', 'PEN')
        cantidades = Counter()
        for detalle in detalles:
            if detalle['DetCan'] <= 0:
                raise serializers.ValidationError({'detalles': 'La cantidad debe ser positiva.'})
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
                raise serializers.ValidationError({'PedSolCod': 'Token usado con otros datos.'})
            return pedido

        if not settings.INTEGRACION_SIMULADA:
            raise serializers.ValidationError({'integracion': 'No hay un adaptador de Almacén configurado.'})
        if pedido.MonCod != 'PEN':
            raise serializers.ValidationError({'MonCod': 'La moneda admitida es PEN.'})
        cliente = Cliente.objects.filter(CliCod=pedido.CliCod, CliEstReg='A').first()
        if cliente is None:
            raise serializers.ValidationError({'CliCod': 'El cliente debe existir y estar activo.'})

        if pedido.DocTipCod not in {'01', '03'}:
            raise serializers.ValidationError({'DocTipCod': 'Selecciona factura o boleta.'})
        if pedido.DocTipCod == '01' and (
            cliente.DocIdeTip != '6' or len(cliente.CliDocNum) != 11
            or not cliente.CliDocNum.isascii() or not cliente.CliDocNum.isdecimal()
        ):
            raise serializers.ValidationError({'DocTipCod': 'La factura requiere un RUC de 11 dígitos.'})
        if pedido.MedCod not in {'TRANSFERENCIA', 'TARJETA', 'BILLETERA'}:
            raise serializers.ValidationError({'MedCod': 'El medio de pago no está habilitado.'})
        if len(pedido.PedDirEnt) > 250:
            raise serializers.ValidationError({'PedDirEnt': 'La dirección admite hasta 250 caracteres.'})

        subtotal = Decimal('0')
        lineas = []
        for codigo, cantidad in sorted(cantidades.items()):
            articulos = Articulo.objects.filter(
                pk=codigo, ArtEstReg='A', ArtStkDis__gte=cantidad, ArtPreUni__gt=0,
            )
            if not articulos.update(ArtStkDis=F('ArtStkDis') - cantidad):
                raise serializers.ValidationError({'detalles': f'Stock insuficiente o articulo invalido: {codigo}.'})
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
            raise serializers.ValidationError({'detalles': 'El importe debe ser positivo y estar dentro del límite admitido.'})

        pedido.referencias.create(
            RefTip=ReferenciaExterna.Tipo.RESERVA, RefExt=f'SIM-RES-{pedido.PedCod}',
            vence=now() + timedelta(minutes=30),
        )
        PedidoDetalle.objects.bulk_create(lineas)
        pedido.save(update_fields=['PedSubTot', 'PedIgvImp', 'PedTotImp'])
        PedidoHistorial.objects.create(
            HisEstCod=f'HIS-{uuid4().hex}', PedCod=pedido, HisEstNue=EstadoPedido.REGISTRADO,
            HisEstMot='Registro inicial del pedido virtual', HisRegAct=pedido.PedRegAct,
        )
        return pedido


class CambioEstadoSerializer(serializers.Serializer):
    HisEstNue = serializers.ChoiceField(choices=EstadoPedido.choices)
    HisEstMot = serializers.CharField(required=False, allow_blank=True, default='', max_length=500)
    RefExt = serializers.CharField(required=False, max_length=100)
    Monto = serializers.DecimalField(required=False, max_digits=14, decimal_places=2)
