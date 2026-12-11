from decimal import Decimal
from django.core.management.base import BaseCommand
from django.conf import settings
from django.core.management.base import CommandError
from django.db import transaction

from pedidos.models import Articulo, Cliente, Pedido
from pedidos.serializers import PedidoSerializer


class Command(BaseCommand):
    help = "Carga datos iniciales de prueba (Clientes, Artículos y Pedido de demostración)"

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.INTEGRACION_SIMULADA:
            raise CommandError('Activa la simulación antes de cargar datos ficticios.')
        # 1. Clientes
        clientes = [
            {
                'CliCod': 'CLI-001',
                'DocIdeTip': '6',
                'CliDocNum': '20601234567',
                'CliNom': 'COMERCIAL AREQUIPA S.A.C.',
                'CliCor': 'compras@example.invalid',
                'CliDirEnt': 'Av. Ejército 710, Yanahuara, Arequipa',
                'CliEstReg': 'A',
            },
            {
                'CliCod': 'CLI-002',
                'DocIdeTip': '1',
                'CliDocNum': '72345678',
                'CliNom': 'JUAN PEREZ QUISPE',
                'CliCor': 'cliente@example.invalid',
                'CliDirEnt': 'Calle Mercaderes 215, Cercado, Arequipa',
                'CliEstReg': 'A',
            },
            {
                'CliCod': 'CLI-003',
                'DocIdeTip': '1',
                'CliDocNum': '40112233',
                'CliNom': 'CLIENTE INACTIVO DEMO',
                'CliCor': 'inactivo@example.invalid',
                'CliDirEnt': 'Av. Venezuela s/n',
                'CliEstReg': 'I',
            },
        ]

        for c in clientes:
            Cliente.objects.update_or_create(CliCod=c['CliCod'], defaults=c)

        # 2. Artículos
        articulos = [
            {
                'ArtCod': 'ART-001',
                'ArtNom': 'Teclado mecánico industrial RGB',
                'UniMedCod': 'NIU',
                'ArtPreUni': Decimal('50.00'),
                'ArtStkDis': Decimal('25.00'),
                'ArtEstReg': 'A',
            },
            {
                'ArtCod': 'ART-002',
                'ArtNom': 'Monitor IPS de 24 pulgadas',
                'UniMedCod': 'NIU',
                'ArtPreUni': Decimal('450.00'),
                'ArtStkDis': Decimal('10.00'),
                'ArtEstReg': 'A',
            },
            {
                'ArtCod': 'ART-003',
                'ArtNom': 'Mouse inalámbrico ergonómico',
                'UniMedCod': 'NIU',
                'ArtPreUni': Decimal('80.00'),
                'ArtStkDis': Decimal('15.00'),
                'ArtEstReg': 'A',
            },
            {
                'ArtCod': 'ART-004',
                'ArtNom': 'Licencia anual de antivirus corporativo',
                'UniMedCod': 'ZZ',
                'ArtPreUni': Decimal('120.00'),
                'ArtStkDis': Decimal('50.00'),
                'ArtEstReg': 'A',
            },
        ]

        categorias = {
            'ART-001': 'Periféricos', 'ART-002': 'Pantallas',
            'ART-003': 'Periféricos', 'ART-004': 'Software',
        }
        for articulo in articulos:
            codigo = articulo['ArtCod']
            Articulo.objects.get_or_create(ArtCod=codigo, defaults=articulo)
            # Rellena la categoría de datos previos sin tocar inventario o precios.
            Articulo.objects.filter(ArtCod=codigo, categoria='').update(
                ArtNom=articulo['ArtNom'], categoria=categorias[codigo],
            )

        productos_nuevos = [
            ('ART-005', 'Audífonos inalámbricos', 'Audio', '139.00', '18'),
            ('ART-006', 'Hub USB-C de seis puertos', 'Accesorios', '89.90', '26'),
            ('ART-007', 'Cámara Wi-Fi para interiores', 'Seguridad', '159.00', '12'),
            ('ART-008', 'Base ajustable para portátil', 'Accesorios', '66.90', '20'),
            ('ART-009', 'Webcam Full HD con micrófono', 'Periféricos', '99.00', '14'),
            ('ART-010', 'Cargador rápido USB-C de 65 W', 'Accesorios', '79.90', '17'),
            ('ART-011', 'Memoria SSD portátil de 500 GB', 'Almacenamiento', '199.00', '8'),
            ('ART-012', 'Parlante Bluetooth compacto', 'Audio', '109.90', '11'),
        ]
        for codigo, nombre, categoria, precio, stock in productos_nuevos:
            Articulo.objects.get_or_create(ArtCod=codigo, defaults={
                'ArtNom': nombre, 'categoria': categoria,
                'ArtPreUni': Decimal(precio), 'ArtStkDis': Decimal(stock),
            })

        Articulo.objects.get_or_create(ArtCod='ART-AGOTADO', defaults={
            'ArtNom': 'Artículo agotado demo', 'ArtPreUni': Decimal('50.00'), 'ArtStkDis': 0,
        })
        if not Pedido.objects.filter(PedSolCod='SOL-DEMO-STOCK-118').exists():
            serializer = PedidoSerializer(data={
                'PedSolCod': 'SOL-DEMO-STOCK-118', 'CliCod': 'CLI-001', 'MonCod': 'PEN',
                'MedCod': 'TRANSFERENCIA', 'DocTipCod': '01',
                'PedDirEnt': 'Dirección ficticia de demostración',
                'detalles': [{'ArtCod': 'ART-001', 'DetCan': '2.00'}],
            })
            serializer.is_valid(raise_exception=True)
            serializer.save()

        self.stdout.write(self.style.SUCCESS('Datos ficticios de demostración preparados.'))
