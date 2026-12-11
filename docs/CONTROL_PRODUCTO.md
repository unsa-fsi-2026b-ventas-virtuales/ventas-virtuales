# Backlog, aceptación y tablero

Objetivo del canal virtual: convertir una selección de artículos en una venta entregada, con saldo exacto, stock protegido y trazabilidad. Los identificadores remiten a [los requisitos de origen](requisitos.md). La siguiente matriz diferencia el alcance deseado del disponible.

| Prioridad y caso de uso | Historia y regla de aceptación | Resultado verificable |
|---|---|---|
| P0 · RF-01, HU-01 | Como visitante consulto artículos activos sin revelar existencias exactas. | /tienda y test_tienda_publica_no_expone_existencias_exactas_ni_clientes |
| P0 · RF-02 a 06, HU-02/03 | Como operador elijo cliente activo y cantidades. Dos ART-001 suman 100 + 18. El servidor descarta precios enviados. | App.tsx, registrar_pedido y test_totales_historicos_e_idempotencia. El autoservicio del comprador queda pendiente. |
| P0 · RF-09, HU-06 | Si falta stock no se guarda el pedido. Dos solicitudes por la última unidad producen una venta como máximo. | Almacén simulado. ComprasConcurrentesTests y test_stock_insuficiente_no_crea_reserva |
| P0 · RF-10, HU-07 | Como operador cobro el total en PEN una vez antes del vencimiento. Una referencia usada en otro pedido se rechaza. | Caja simulada. test_pago_duplicado_entre_pedidos |
| P0 · RF-07/08, HU-04/05 | Como operador consulto pedido, historial y comprobante asociado al cierre. Solo una entrega confirmada suma ingresos. | Seguimiento interno, filtros, CSV e indicadores. Consulta privada del comprador pendiente. |
| P1 · RNF-01 a 04 | Navegación móvil, CSRF, sesión staff y reversión íntegra ante errores. | Edge, test_catalogo.py y tests.py. Segregación de caja y logística por acordar. |
| P1 · RNF-05/06 | Conservar importes 14,2 y documento compuesto. Cambiar proveedor sin modificar las vistas. | Migración 0003 y test_patrones.py. Claves y mensajes externos por validar. |

## Kanban de validación

Los números son issues de GitHub. Esta instantánea organiza trabajo propuesto, sin atribuir revisiones realizadas.

| Por validar | En revisión | Bloqueado | Verificado localmente |
|---|---|---|---|
| #5 aceptación, #7 interfaz, #8 QA, #10 Windows y #11 patrones | PR #3 solicitado a Jack, seguimiento #4 | Integración real #6 y #9 por contratos. Fusión por aprobación independiente. | Alta, pago, entrega, consultas, Swagger y base PostgreSQL. |

Orden de cierre: reproducir la instalación y los casos críticos, recoger evidencia por issue, resolver diferencias con los propietarios, repetir CI y obtener aprobación independiente. Cerrar cada issue solo con evidencia o una decisión documentada. Para el producto local exigir migraciones al día, compilación, prueba concurrente y recorrido completo sin fallos. Para producción exigir además contratos, seguridad y conciliación remota.

## Riesgos e impedimentos

| Riesgo | Efecto | Acción y seguimiento |
|---|---|---|
| Reserva vencida sin tarea periódica | Stock retenido | Programar vencer_reservas y verificar liberación única, #10 |
| Confirmación duplicada o servicio caído | Cobro doble o avance incompleto | Unicidad, transacción y reintento en demo. Acordar reconciliación remota, #6 |
| Claves incompatibles entre canales | Cruce de empresas o referencias | Validar el mapa de nueve fuentes y nombres con propietarios, #9 |
| Identidad sin confirmar | Asignación incorrecta | Confirmar las cuentas de Jerry y Jose antes de asignar #10 y #11 |
| Acceso limitado a Projects | Tablero sin sincronización | Usar esta tabla y los issues. Con permiso de Projects crear una vista Board en la organización, vincular el repositorio, agregar #4 a #11 y PR #3, y agrupar por estado. |

La [matriz de integración](INTEGRATION_MATRIX.md) detalla mensajes provisionales. La [lista de control](../CHECKLIST_ERP.md) registra los límites de entrega.
