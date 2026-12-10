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
                'ArtNom': 'Teclado Mecánico Industrial RGB (Ejemplo PDF)',
                'UniMedCod': 'NIU',
                'ArtPreUni': Decimal('50.00'),
                'ArtStkDis': Decimal('25.00'),
                'ArtEstReg': 'A',
            },
            {
                'ArtCod': 'ART-002',
                'ArtNom': 'Monitor IPS 24" Full HD 75Hz',
                'UniMedCod': 'NIU',
                'ArtPreUni': Decimal('450.00'),
                'ArtStkDis': Decimal('10.00'),
                'ArtEstReg': 'A',
            },
            {
                'ArtCod': 'ART-003',
                'ArtNom': 'Mouse Inalámbrico Ergonómico',
                'UniMedCod': 'NIU',
                'ArtPreUni': Decimal('80.00'),
                'ArtStkDis': Decimal('15.00'),
                'ArtEstReg': 'A',
            },
            {
                'ArtCod': 'ART-004',
                'ArtNom': 'Licencia Antivirus Corporativo Anual',
                'UniMedCod': 'ZZ',
                'ArtPreUni': Decimal('120.00'),
                'ArtStkDis': Decimal('50.00'),
                'ArtEstReg': 'A',
            },
        ]

        for a in articulos:
            Articulo.objects.get_or_create(ArtCod=a['ArtCod'], defaults=a)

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
