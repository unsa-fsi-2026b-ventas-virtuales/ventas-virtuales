from django.conf import settings
from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from json import JSONDecodeError, loads
from django.db import transaction
from django.db.models import Count, Sum
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework.pagination import PageNumberPagination
from rest_framework import filters, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from .models import Articulo, Cliente, Pedido, PedidoDetalle, EstadoPedido
from .reportes import exportar_pedidos, filtrar_pedidos
from .services import cambiar_estado
from .serializers import (
    ArticuloSerializer,
    VitrinaSerializer,
    ClienteSerializer,
    PedidoSerializer,
    PedidoHistorialSerializer,
    CambioEstadoSerializer,
)


class PaginaOpcional(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100

    def get_page_size(self, request):
        if {'page', 'page_size'}.isdisjoint(request.query_params):
            return None  # Compatibilidad con los consumidores que esperan una lista.
        return super().get_page_size(request)


class ArticuloViewSet(viewsets.ModelViewSet):
    http_method_names = ["get", "post", "patch", "head", "options"]
    pagination_class = PaginaOpcional
    permission_classes = [IsAdminUser]
    queryset = Articulo.objects.order_by('ArtNom', 'ArtCod')
    serializer_class = ArticuloSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['ArtCod', 'ArtNom', 'categoria']

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        if request.method in {'POST', 'PATCH'} and not settings.INTEGRACION_SIMULADA:
            raise PermissionDenied('El módulo de Almacén controla el catálogo.')

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    def get_queryset(self):
        queryset = super().get_queryset()
        return queryset.select_for_update() if self.action in {'update', 'partial_update'} else queryset

    def perform_update(self, serializer):
        if 'ArtCod' in serializer.initial_data and serializer.initial_data['ArtCod'] != serializer.instance.pk:
            raise PermissionDenied('El código del artículo es fijo.')
        serializer.save()


@api_view(['GET'])
@permission_classes([AllowAny])
def vitrina(request):
    articulos = Articulo.objects.filter(ArtEstReg='A').order_by('ArtNom', 'ArtCod')
    return Response(VitrinaSerializer(articulos, many=True).data)


@require_http_methods(['GET', 'POST'])
@ensure_csrf_cookie
@csrf_protect
def acceso(request):
    if request.method == 'GET':
        return JsonResponse({'acceso': 'operador'})
    try:
        datos = loads(request.body)
        usuario = datos.get('usuario')
        clave = datos.get('clave')
        if not isinstance(usuario, str) or not isinstance(clave, str):
            raise ValueError
    except (JSONDecodeError, UnicodeError, AttributeError, ValueError):
        return JsonResponse({'mensaje': 'Escribe tu usuario y contraseña.'}, status=400)
    operador = authenticate(request, username=usuario.strip(), password=clave)
    if operador is None or not operador.is_staff:
        return JsonResponse({'mensaje': 'Usuario o contraseña incorrectos.'}, status=401)
    login(request, operador)
    return JsonResponse({'usuario': operador.get_username()})


class ClienteViewSet(viewsets.ReadOnlyModelViewSet):
    pagination_class = PaginaOpcional
    permission_classes = [IsAdminUser]
    queryset = Cliente.objects.order_by('CliNom', 'CliCod')
    filter_backends = [filters.SearchFilter]
    search_fields = ['CliNom', 'CliCod', 'CliDocNum']
    serializer_class = ClienteSerializer


class PedidoViewSet(viewsets.ModelViewSet):
    pagination_class = PaginaOpcional
    permission_classes = [IsAdminUser]
    http_method_names = ['get', 'post', 'head', 'options']
    queryset = Pedido.objects.order_by('-PedRegIns', '-PedCod').prefetch_related('detalles', 'historial')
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
