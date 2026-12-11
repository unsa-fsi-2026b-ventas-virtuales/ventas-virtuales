from decimal import Decimal
from urllib.parse import urlsplit

from rest_framework import serializers

from .services import registrar_pedido
from .models import Articulo, Cliente, Pedido, PedidoDetalle, PedidoHistorial, EstadoPedido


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

    def create(self, validated_data):
        return registrar_pedido(validated_data)


class CambioEstadoSerializer(serializers.Serializer):
    HisEstNue = serializers.ChoiceField(choices=EstadoPedido.choices)
    HisEstMot = serializers.CharField(required=False, allow_blank=True, default='', max_length=500)
    RefExt = serializers.CharField(required=False, max_length=100)
    Monto = serializers.DecimalField(required=False, max_digits=14, decimal_places=2)
