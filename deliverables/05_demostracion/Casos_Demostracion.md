# Casos de demostración

## Venta exitosa

Entra a la aplicación con un usuario staff. Crea un pedido de dos unidades de
ART-001. Verifica subtotal S/ 100.00, IGV S/ 18.00 y total S/ 118.00. Registra
PAGADO con una referencia ficticia nueva y el importe total. Pasa a RESERVADO
para confirmar la reserva y registrar el comprobante simulado. Continúa con
EN_ENVIO y ENTREGADO. Comprueba el historial y los ingresos completados.

## Control de pagos

En un pedido nuevo de S/ 118.00, intenta confirmar S/ 119.00 y luego S/ 59.00.
Ambos intentos se rechazan. Registra el total con una referencia ficticia.
Repite la referencia en otro pedido. Debe rechazarse como duplicada.

## Contingencia

Busca ART-AGOTADO en el catálogo. Comprueba que no se puede agregar. En un
pedido activo sin pago, solicita ANULADO con un motivo. Verifica que el
catálogo vuelva a mostrar las unidades liberadas. Una reserva tiene una
vigencia de 30 minutos. Para comprobar el vencimiento en una ejecución de
pruebas, usa test_comando_libera_reservas_vencidas.

La confirmación de pago, el comprobante y el despacho se simulan localmente.
