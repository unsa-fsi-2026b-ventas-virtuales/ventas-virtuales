# Pruebas ejecutadas

Windows, Python 3.13, Django 5.2.20 y SQLite. La migracion inicial se aplico con exito. La rama base ejecutaba cero casos. npm ci instalo las dependencias y npm.cmd run build compilo TypeScript y Vite antes y despues del cambio.

| ID | Entrada y precondicion | Resultado esperado y obtenido |
|---|---|---|
| AP-01 | Cliente activo, dos unidades de S/ 50, importes y estado manipulados, mismo token dos veces | S/ 118, estado REGISTRADO, mismo identificador y stock descontado una vez |
| AP-02 | Una linea valida seguida de un articulo inexistente | HTTP 400, stock original y cero pedidos |
| AP-03 | Cantidad negativa | HTTP 400 y cero pedidos |
| AP-04 | Mismo token con cantidad diferente | HTTP 400 y un solo pedido |

Evidencia reproducible con manage.py test -v 2. Pendientes PostgreSQL, concurrencia real, navegador y servicios externos.
