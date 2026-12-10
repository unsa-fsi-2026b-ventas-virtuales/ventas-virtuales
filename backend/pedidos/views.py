from django.conf import settings
from django.contrib.auth import logout
from django.db.models import Count, Sum
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import filters, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from .models import Articulo, Cliente, Pedido, EstadoPedido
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
    estados = {
        fila['PedEstAct']: fila['cantidad']
        for fila in Pedido.objects.values('PedEstAct').annotate(cantidad=Count('pk'))
    }
    completados = Pedido.objects.filter(
        PedEstAct=EstadoPedido.ENTREGADO, referencias__RefTip='COMPROBANTE',
    )
    ingresos = completados.aggregate(total=Sum('PedTotImp'))
    estados[EstadoPedido.ENTREGADO] = completados.count()
    return Response({
        'total': Pedido.objects.count(),
        'estados': estados,
        'ingresos_completados': format(ingresos['total'] or 0, '.2f'),
    })
