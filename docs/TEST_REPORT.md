# Resultados actuales de verificación

Windows nativo, Python 3.13, PostgreSQL 16.16 temporal en localhost, Edge y Vite. Tras corregir la referencia al estado inicial en a7d8b13 se ejecutaron 37 pruebas Django, con 37 aprobadas y ninguna omitida. Sin cambios pendientes de migración. TypeScript y Vite compilaron correctamente. La prueba de navegador es adicional al conteo Django.

El clon local limpio de ec8f779 comprobó setup, seed-demo, start, stop y test. El proxy devolvió HTTP 200 para Swagger y se liberaron los dos puertos de prueba. Esa revisión tenía 35 pruebas, con 34 aprobadas en SQLite y una omitida por requerir PostgreSQL. Los resultados históricos más abajo corresponden a etapas anteriores.

## Matriz de regresión

Ejecutar desde la raíz con PowerShell mediante scripts/test.ps1 -Postgres -Navegador. Los nombres sin ruta corresponden a backend/pedidos/tests.py.

| Caso | Comprobación | Evidencia | Resultado |
|---|---|---|---|
| Venta exitosa | 100 + 18, cinco eventos, cuatro referencias y un ingreso | test_ciclo_integrado_simulado | Aprobado |
| Stock insuficiente | Pedir tres con dos disponibles conserva stock y no crea pedido | test_stock_insuficiente_no_crea_reserva | Aprobado |
| Última unidad | Dos transacciones, una sola compra | ComprasConcurrentesTests | Aprobado en PostgreSQL |
| Reserva vencida | Bloquear pago y liberar solo una vez | test_reserva_expirada_impide_pago y test_comando_libera_reservas_vencidas | Aprobado |
| Pago duplicado | Referencia repetida en otro pedido bloqueada | test_pago_duplicado_entre_pedidos | Aprobado |
| Pago rechazado | 422 y reintento sin cobro anterior | test_cobro_rechazado_no_registra_pago_y_permite_reintento | Aprobado |
| Entrega pendiente | EN_ENVIO suma cero ingresos | test_entrega_pendiente_no_genera_ingresos | Aprobado |
| Servicio caído | Fallo de reserva o despacho sin avance parcial | test_reserva_indisponible_permite_reintentar_sin_duplicar y test_despacho_indisponible_preserva_pago_reserva_e_historial | Aprobado |
| Sesión y permisos | CSRF, operador, visitante y modo externo | test_catalogo.py, test_permisos_y_sesion | Aprobado |
| Estrategias | Proveedor simulado y bloqueo sin configuración | test_patrones.py | Aprobado |
| Consultas | Búsqueda, filtros, CSV, página inexistente | test_reportes.py, test_paginacion_y_busqueda | Aprobado |
| Interfaz y API | Alta y archivo de artículo, Swagger GET y POST, elección móvil, 11 pedidos en dos páginas, filtro y CSV descargado | scripts/verificar-navegador.py | Aprobado en Edge y PostgreSQL |
| Flujo en navegador | Elegir cliente, carrito, sobrepago de 119, pago de 118, despacho, entrega, recarga, historial y salida | scripts/verificar-navegador.py | Aprobado en Edge y PostgreSQL |

Las referencias externas y fallos son simulados. La base, HTTP y el navegador se ejecutan realmente. La prueba no mide cobertura de líneas ni disponibilidad de terceros.

## Registro de etapas previas

# Pruebas ejecutadas

Windows, Python 3.13, Django 5.2.20 y SQLite. La migracion inicial se aplico con exito. La rama base ejecutaba cero casos. npm ci instalo las dependencias y npm.cmd run build compilo TypeScript y Vite antes y despues del cambio.

| ID | Entrada y precondicion | Resultado esperado y obtenido |
|---|---|---|
| AP-01 | Cliente activo, dos unidades de S/ 50, importes y estado manipulados, mismo token dos veces | S/ 118, estado REGISTRADO, mismo identificador y stock descontado una vez |
| AP-02 | Una linea valida seguida de un articulo inexistente | HTTP 400, stock original y cero pedidos |
| AP-03 | Cantidad negativa | HTTP 400 y cero pedidos |
| AP-04 | Mismo token con cantidad diferente | HTTP 400 y un solo pedido |

Evidencia reproducible con manage.py test -v 2. Pendientes PostgreSQL, concurrencia real, navegador y servicios externos.

## Entrega simulada

La suite ejecutó 12 pruebas en SQLite. Además de AP-01 a AP-04, cubrió
transiciones válidas e inválidas, total de pago superior o parcial, repetición
del mismo pago, duplicación entre pedidos, cancelación con restitución, reserva
expirada, liberación idempotente, login válido e inválido, permisos de staff,
cierre de sesión, búsqueda e ingresos de pedidos entregados.

El comando poblar_datos se ejecutó dos veces. La migración 0002 se aplicó en
SQLite. La CI se configuró para PostgreSQL 16. El resultado de esa ejecución
depende del runner de GitHub.

## Regresión de reportes y modelo

En Windows pasaron 20 pruebas con SQLite y se omitió la prueba de concurrencia
exclusiva de PostgreSQL. Se volvió a aplicar la migración en una base limpia
para Edge. La captura del reporte registra el filtro por estado y la descarga
se comprobó leyendo el CSV. Las pruebas cubren filtros inconsistentes,
permisos, precisión 14,2, factura, unicidad documental y valores que una hoja
de cálculo podría interpretar como fórmulas.
