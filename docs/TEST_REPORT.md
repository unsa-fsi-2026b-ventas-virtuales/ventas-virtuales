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
