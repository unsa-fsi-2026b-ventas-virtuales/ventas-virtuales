from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from pedidos.integraciones import IntegracionNoDisponible
from pedidos.models import EstadoPedido, ReferenciaExterna
from pedidos.services import anular_si_vencido


class Command(BaseCommand):
    help = 'Anula pedidos sin pago y libera las reservas simuladas vencidas.'

    def handle(self, *args, **options):
        if not settings.INTEGRACION_SIMULADA:
            raise CommandError('El servicio local de reservas está deshabilitado.')

        codigos = ReferenciaExterna.objects.filter(
            RefTip=ReferenciaExterna.Tipo.RESERVA,
            vence__lte=timezone.now(),
            PedCod__PedEstAct=EstadoPedido.REGISTRADO,
        ).values_list('PedCod_id', flat=True)
        try:
            total = sum(anular_si_vencido(codigo) for codigo in list(codigos))
        except IntegracionNoDisponible as error:
            raise CommandError(str(error.detail)) from error
        self.stdout.write(f'Reservas liberadas: {total}')
