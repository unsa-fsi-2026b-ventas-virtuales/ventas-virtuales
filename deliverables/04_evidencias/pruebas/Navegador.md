# Verificación de navegador

Edge de escritorio con Playwright, Django y Vite en loopback y base SQLite desechable. La ejecución usó un operador staff ficticio.

| Caso | Observación |
|---|---|
| Inicio de sesión inválido y válido | La clave incorrecta devuelve un error. La correcta abre el ERP. |
| Carrito y alta | Dos unidades a S/ 50.00. La API responde HTTP 201 por S/ 118.00. |
| Entrega prematura | HTTP 400 al entregar un pedido registrado sin pago. |
| Pago superior al saldo | HTTP 400 al confirmar S/ 119.00 para un saldo de S/ 118.00. |
| Venta completa | Pago por S/ 118.00, reserva, despacho y entrega devuelven HTTP 200. |
| Tablero y cierre | Ingreso completado de S/ 118.00 en base limpia y retorno a la pantalla de ingreso. |

La primera corrida detectó un origen CSRF inválido para el proxy Vite. El origen se hizo configurable y se aprobó la repetición completa.

[Evidencia en PNG](../capturas) · [CI con PostgreSQL 16](https://github.com/unsa-fsi-2026b-ventas-virtuales/ventas-virtuales/actions/runs/48596232026).

## Verificación de reportes

En una base limpia se completó otra venta de S/ 118.00 y se aplicó el filtro
ENTREGADO desde la pantalla de pedidos. Edge mostró un pedido y descargó un
CSV con exactamente una fila de datos. Se verificaron el código del pedido,
el estado y el importe guardado. [Captura del reporte](../capturas/04_reporte_filtrado.png).
