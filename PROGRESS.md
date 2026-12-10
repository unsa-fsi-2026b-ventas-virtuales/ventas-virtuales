# Avance al 10 de diciembre de 2026

- Rama feat/finalizacion-ventas-virtuales desde a515213, que contiene origin/main. El envío de prueba a GitHub fue aceptado.
- Línea base: migraciones SQLite aplicadas, cero pruebas existentes y frontend compilado tras npm ci.
- Alta de pedido: existencias y precio del catálogo local, cliente activo, totales del servidor, historial atómico e idempotencia. La interfaz usa el identificador y total devueltos.
- Cuatro pruebas API aprobadas con SQLite, más compilación de frontend. Véase docs/TEST_REPORT.md.
- Configuración PostgreSQL y ejemplo de entorno agregados. Falta levantar PostgreSQL, aplicar migraciones allí y probar compras concurrentes.
- Documento 4 identificado como Ventas Virtuales. Primeras diferencias registradas en docs/DATA_DICTIONARY.md. Los documentos 1 y 2 requieren lectura como Excel.
- Pendientes prioritarios: autenticación, permisos, reservas con vencimiento, pagos, despacho, entrega, comprobantes, cierre de venta y pruebas de punta a punta. Las transiciones heredadas siguen abiertas. Pendientes también la evidencia de navegador y los entregables académicos.
