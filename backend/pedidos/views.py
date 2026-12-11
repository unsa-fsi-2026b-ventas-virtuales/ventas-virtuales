from django.conf import settings
from django.contrib.auth import logout
from django.db.models import Count, Sum
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import filters, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from .models import Articulo, Cliente, Pedido, PedidoDetalle, EstadoPedido
from .reportes import exportar_pedidos, filtrar_pedidos
from .services import cambiar_estado
from .serializers import (
    ArticuloSerializer,
    ClienteSerializer,
    PedidoSerializer,
    PedidoHistorialSerializer,
    CambioEstadoSerializer,
)


class ArticuloViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAdminUser]
    queryset = Articulo.objects.all()
    serializer_class = ArticuloSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['ArtCod', 'ArtNom']


class ClienteViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAdminUser]
    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer


class PedidoViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminUser]
    http_method_names = ['get', 'post', 'head', 'options']
    queryset = Pedido.objects.all().prefetch_related('detalles', 'historial')
    serializer_class = PedidoSerializer

    def filter_queryset(self, queryset):
        queryset = super().filter_queryset(queryset)
        return filtrar_pedidos(queryset, self.request.query_params) if self.action == 'list' else queryset

    def perform_create(self, serializer):
        serializer.save(PedRegAct=self.request.user.get_username()[:50])

    @action(detail=True, methods=['post', 'get'], url_path='estados')
    def estados(self, request, pk=None):
        pedido = self.get_object()

        if request.method == 'GET':
            historial = pedido.historial.all()
            serializer = PedidoHistorialSerializer(historial, many=True)
            return Response(serializer.data)

        serializer = CambioEstadoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        actor = request.user.get_username()[:50]
        pedido, evento = cambiar_estado(pedido.pk, serializer.validated_data, actor)

        return Response({
            'PedCod': pedido.PedCod,
            'PedEstAct': pedido.PedEstAct,
            'historial': PedidoHistorialSerializer(evento).data if evento else None,
        })


@ensure_csrf_cookie
@api_view(['GET'])
@permission_classes([IsAdminUser])
def sesion(request):
    return Response({'usuario': request.user.get_username(), 'simulada': settings.INTEGRACION_SIMULADA})


@api_view(['POST'])
@permission_classes([IsAdminUser])
def cerrar_sesion(request):
    logout(request)
    return Response(status=204)


@api_view(['GET'])
@permission_classes([IsAdminUser])
def indicadores(request):
    pedidos = filtrar_pedidos(Pedido.objects.all(), request.query_params)
    estados = {
        fila['PedEstAct']: fila['cantidad']
        for fila in pedidos.order_by().values('PedEstAct').annotate(cantidad=Count('pk'))
    }
    completados = pedidos.filter(
        PedEstAct=EstadoPedido.ENTREGADO, referencias__RefTip='COMPROBANTE',
    )
    ingresos = completados.aggregate(total=Sum('PedTotImp'))
    ventas_diarias = (
        completados.order_by().values('PedFecEmi').annotate(importe=Sum('PedTotImp'))
        .order_by('-PedFecEmi')[:30]
    )
    productos = (
        PedidoDetalle.objects.filter(PedCod__in=completados)
        .values('ArtCod').annotate(unidades=Sum('DetCan'), importe=Sum('DetSubLin'))
        .order_by('-unidades', 'ArtCod')[:5]
    )
    estados[EstadoPedido.ENTREGADO] = completados.count()
    return Response({
        'total': pedidos.count(),
        'estados': estados,
        'ingresos_completados': format(ingresos['total'] or 0, '.2f'),
        'ventas_diarias': [
            {'fecha': fila['PedFecEmi'].isoformat(), 'importe': format(fila['importe'], '.2f')}
            for fila in reversed(list(ventas_diarias))
        ],
        'productos': [
            {'codigo': fila['ArtCod'], 'unidades': format(fila['unidades'], '.2f'),
             'importe': format(fila['importe'], '.2f')}
            for fila in productos
        ],
    })


@api_view(['GET'])
@permission_classes([IsAdminUser])
def reporte_pedidos(request):
    return exportar_pedidos(request.query_params)
