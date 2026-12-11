# Avance al 10 de diciembre de 2026

- Rama feat/finalizacion-ventas-virtuales desde a515213, que contiene origin/main. El envío de prueba a GitHub fue aceptado.
- Línea base: migraciones SQLite aplicadas, cero pruebas existentes y frontend compilado tras npm ci.
- Alta de pedido: existencias y precio del catálogo local, cliente activo, totales del servidor, historial atómico e idempotencia. La interfaz usa el identificador y total devueltos.
- Cuatro pruebas API aprobadas con SQLite, más compilación de frontend. Véase docs/TEST_REPORT.md.
- Configuración PostgreSQL y ejemplo de entorno agregados. Falta levantar PostgreSQL, aplicar migraciones allí y probar compras concurrentes.
- Documento 4 identificado como Ventas Virtuales. Primeras diferencias registradas en docs/DATA_DICTIONARY.md. Los documentos 1 y 2 requieren lectura como Excel.
- Pendientes prioritarios: autenticación, permisos, reservas con vencimiento, pagos, despacho, entrega, comprobantes, cierre de venta y pruebas de punta a punta. Las transiciones heredadas siguen abiertas. Pendientes también la evidencia de navegador y los entregables académicos.

## Rama de entrega feat/entrega-ventas-virtuales

Se reaplicaron los dos cambios previos sobre el historial original mediante
commits nuevos con la identidad confirmada por Paola. La simulación persiste
reservas (30 minutos), pago por el total, comprobante y despacho. La entrega
requiere las referencias correspondientes. Las anulaciones previas al pago
liberan existencias. El comando vencer_reservas realiza la liberación de
reservas vencidas. Los pedidos históricos sin referencia requieren conciliación.

La integración sigue siendo local. La referencia externa usa un identificador
interno y restricciones únicas. El prototipo admite una referencia por tipo y
por pedido. Los módulos propietarios todavía deben confirmar el contrato final.
Pendientes: conciliación de diccionarios, servicios reales, simulación detallada
de fallos externos, prueba PostgreSQL concurrente, navegador y sustentación.

## Evidencias y sustentación

- Se revisaron las nueve fuentes y se creó docs/CONCILIACION_DICCIONARIOS.md con identificación y trazabilidad.
- Se completó el recorrido Edge con base local desechable. Se corrigió un fallo CSRF visto en el inicio de sesión real y se repitió con éxito.
- GitHub Actions completó el trabajo con PostgreSQL 16 y la prueba concurrente. El enlace está en deliverables/04_evidencias/pruebas/Navegador.md.
- El material académico está en deliverables. Incluye carátula, informe de una cara más portada, presentación editable de 20 diapositivas, guion general, ocho guiones, diagramas y guía de demo.
- La grabación del MP4 queda a cargo de los integrantes. Las integraciones y la conciliación de contratos reales siguen pendientes. La demo verifica confirmaciones locales.

## Finalización del producto

El enfoque actual es software. La rama agrega contingencias de las
integraciones simuladas, respuestas 422/503, contrato OpenAPI y un recorrido
repetible en Edge. Los fallos verificados conservan existencias, estado e
historial y permiten reintentar. CHECKLIST_ERP.md recoge los hallazgos
pendientes de los criterios adjuntos. El listado externo de 26 áreas todavía
no se adjuntó. Los contratos reales y la revisión para main siguen pendientes.

## Auditoría de los ocho roles

El estado vigente está en ROLE_COVERAGE.md. Se registraron los issues #4–11 con seis asignaciones verificadas. Faltan cuentas confirmadas para DevOps y Patrones. El token disponible carece de alcance Projects, por lo que el tablero está en docs/CONTROL_PRODUCTO.md.

Se agregaron Swagger local con CSRF, directorio de clientes, paginación, arranque conjunto y cierre controlado. El alta transaccional pasó al servicio y las referencias al adaptador. El primer ensayo tras la extracción detectó una referencia errónea al estado inicial. Se corrigió en a7d8b13 y se repitió la suite completa. Pasaron 37 pruebas con PostgreSQL 16.16 en Windows, compilación y flujo en Edge. Véase docs/TEST_REPORT.md.

La aprobación del PR #3, los contratos de terceros y la conciliación de claves siguen pendientes. Ningún resultado acredita contribuciones personales de los responsables asignados.
