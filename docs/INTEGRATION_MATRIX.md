# Integraciones

La matriz inicial del equipo está en [integracion.md](integracion.md). El catálogo y clientes usan datos locales en la rama base. Los contratos de Almacén, Clientes, Caja de Ingresos, Comprobantes, Distribución, Ventas Físicas y Motor Contable están pendientes de conciliación y verificación con sus propietarios.

## Estado al cierre de la demostración

| Propietario | Ventas Virtuales envía | Ventas Virtuales recibe | Estado y acuerdo pendiente |
|---|---|---|---|
| Almacén | PedCod texto, ArtCod texto y cantidad decimal 12,2 | Código de reserva, vencimiento y stock disponible | Local simulado. Confirmar EmpCod, almacén, liberación y confirmación con el módulo propietario. |
| Clientes | CliCod texto | Documento, estado, nombre y dirección | Maestro local de demostración. Confirmar código, identidad compuesta y control de acceso. |
| Caja de Ingresos | PedCod, importe exacto en PEN | RefExt, importe y confirmación de cobro | Local simulado. El prototipo admite un único pago por el total. Confirmar eventos, rechazo y conciliación. |
| Comprobantes | PedCod, tipo de documento, cliente e importes | RefExt de comprobante | Se genera una referencia local al confirmar reserva después del pago. Confirmar emisión y reversión reales. |
| Distribución | PedCod, dirección y líneas de pedido | RefExt de despacho y estado de entrega | Envío y entrega locales simulados. Confirmar guía, prueba de entrega, incidencias y reintentos. |
| Ventas Físicas | Canal virtual e identificación del pedido cuando se acuerde | Convenciones de cliente, artículo y referencias | Coordinación semántica. Acordar identificadores y separación de tablas compartidas. |
| Motor Contable | Evento de operación confirmada, canal, importe y referencias | Identificador y resultado de contabilización, por acordar | Integración pendiente. Contabilidad conserva sus propios asientos. |

Los nombres del cuadro son propuestas de contrato basadas en los diccionarios.
Las operaciones reales requieren validación conjunta. La lectura completa de
fuentes y el mapa de campos están en [CONCILIACION_DICCIONARIOS.md](CONCILIACION_DICCIONARIOS.md).
