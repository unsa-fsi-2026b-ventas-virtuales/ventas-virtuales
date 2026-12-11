from pathlib import Path

from django.http import FileResponse
from django.views.generic import TemplateView
from django.views.decorators.csrf import ensure_csrf_cookie
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PedidoViewSet, ArticuloViewSet, ClienteViewSet, sesion, cerrar_sesion, indicadores, reporte_pedidos, acceso, vitrina

router = DefaultRouter()
router.register(r'pedidos', PedidoViewSet, basename='pedido')
router.register(r'articulos', ArticuloViewSet, basename='articulo')
router.register(r'productos', ArticuloViewSet, basename='producto')
router.register(r'clientes', ClienteViewSet, basename='cliente')

def esquema(request):
    return FileResponse(
        Path(__file__).with_name('openapi.json').open('rb'),
        content_type='application/json',
    )


urlpatterns = [
    path('swagger/', ensure_csrf_cookie(TemplateView.as_view(template_name='pedidos/swagger.html'))),
    path('esquema/', esquema, name='esquema-openapi'),
    path('acceso/', acceso),
    path('vitrina/', vitrina),
    path('sesion/', sesion),
    path('salir/', cerrar_sesion),
    path('reportes/pedidos.csv', reporte_pedidos),
    path('indicadores/', indicadores),
    path('', include(router.urls)),
]

