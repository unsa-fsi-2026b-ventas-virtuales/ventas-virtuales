# Ventas Virtuales | ERP académico de la UNSA

[![Verificación del ERP](https://github.com/unsa-fsi-2026b-ventas-virtuales/ventas-virtuales/actions/workflows/verificar.yml/badge.svg?branch=main)](https://github.com/unsa-fsi-2026b-ventas-virtuales/ventas-virtuales/actions/workflows/verificar.yml)
[![Instalación en Windows](https://github.com/unsa-fsi-2026b-ventas-virtuales/ventas-virtuales/actions/workflows/windows.yml/badge.svg?branch=main)](https://github.com/unsa-fsi-2026b-ventas-virtuales/ventas-virtuales/actions/workflows/windows.yml)

**Tribu Ingresos** · Fundamentos de Sistemas de Información · Grupo B · 2026-B

El visitante explora la tienda y consulta la disponibilidad de los productos. Desde el panel interno, un operador elige al cliente, prepara el pedido y sigue la venta hasta la entrega.

[Instalar en Windows](#primeros-pasos) · [Probar una venta](#venta-de-prueba) · [Resolver problemas](#solución-de-problemas) · [Ver la arquitectura](#arquitectura) · [Consultar la documentación](#documentación)

![Catálogo del operador con buscador, categorías, precios y existencias](docs/capturas/catalogo.png)

> **Entorno de demostración.** Los pedidos se guardan en tu base local. El sistema simula las respuestas de Almacén, Caja de Ingresos, Comprobantes y Distribución. Usa datos ficticios. No se realizan cargos bancarios ni se emiten comprobantes fiscales.

## Primeros pasos

### 1. Comprueba los requisitos

Instala [Git para Windows](https://git-scm.com/download/win), [Python 3.13](https://www.python.org/downloads/windows/) con el lanzador `py` y [Node.js](https://nodejs.org/) con npm (versión de Node 20 o superior). La prueba automática de Windows usa Node 24. Para la primera ejecución basta con SQLite, incluido con Python.

Abre PowerShell y comprueba que estos comandos muestran las versiones instaladas.

```powershell
git --version
py -3.13 --version
node --version
npm.cmd --version
```

### 2. Descarga la versión estable e instala las dependencias

```powershell
git clone --branch main https://github.com/unsa-fsi-2026b-ventas-virtuales/ventas-virtuales.git
Set-Location ventas-virtuales
.\scripts\setup.ps1
.\scripts\seed-demo.ps1
```

- [setup.ps1](scripts/setup.ps1) prepara `backend/.venv`, instala los [paquetes de Python](backend/requirements.txt), crea `backend/.env` si falta, aplica las migraciones y ejecuta `npm ci` con el [archivo de versiones](frontend/package-lock.json).
- [seed-demo.ps1](scripts/seed-demo.ps1) carga 13 artículos, clientes ficticios y un pedido de ejemplo. Si repites la carga, conserva el inventario existente.

Cuando aparezca **Datos ficticios de demostración preparados**, continúa desde la misma carpeta. Para empezar directamente con PostgreSQL, consulta la [configuración opcional](#postgresql-opcional) antes de cargar los datos.

### 3. Crea tu cuenta local e inicia el ERP

```powershell
.\backend\.venv\Scripts\python.exe backend\manage.py createsuperuser
.\scripts\start.ps1
```

Elige tu usuario y contraseña cuando Django los solicite. La contraseña no se muestra mientras escribes. Cada base local tiene sus propias cuentas. Para una instalación compartida, el administrador puede crear cuentas individuales de personal autorizado (`staff`). Mantén las credenciales y el archivo `.env` fuera de Git.

| Acceso local | Para qué sirve |
| --- | --- |
| [Tienda pública](http://127.0.0.1:5173/tienda) | Consultar artículos activos sin iniciar sesión. Muestra disponibilidad sin revelar cantidades exactas. |
| [Panel de ventas](http://127.0.0.1:5173/) | Iniciar sesión, consultar clientes, gestionar el catálogo de prueba y procesar pedidos. |
| [Swagger](http://127.0.0.1:5173/api/swagger/) | Explorar la API desde la sesión del operador y probar los [ejemplos JSON](docs/DEMO_API.md). |
| [Esquema OpenAPI](http://127.0.0.1:5173/api/esquema/) | Consultar el contrato de la API. |

Los enlaces locales funcionan en la computadora que ejecuta el ERP. Abre el panel en el puerto **5173**. Django atiende la API en el **8000**.

<details>
<summary>Ver el inicio de sesión y la tienda en pantalla móvil</summary>

<p align="center">
  <img src="docs/capturas/acceso.png" width="66%" alt="Acceso del operador con enlace a la tienda pública">
  <img src="docs/capturas/tienda-movil.png" width="22%" alt="Vitrina pública en un teléfono">
</p>

</details>

### 4. Detén o vuelve a iniciar los servicios

Al terminar, ejecuta `.\scripts\stop.ps1`. Para la siguiente sesión basta con `.\scripts\start.ps1`. Ambos scripts aceptan `-Servicio backend` o `-Servicio frontend` para controlar un proceso por separado.

## Venta de prueba

**Caso de ejemplo.** Comercial Arequipa S.A.C. solicita dos teclados con factura y entrega en Yanahuara.

1. En **Clientes**, busca el RUC ficticio `20601234567` y selecciona **Elegir para pedido**.
2. En **Catálogo**, busca `teclado` y agrega dos unidades del artículo `ART-001`. Abre **Ver carrito**.
3. Comprueba la dirección, la factura y la transferencia. Con los precios iniciales, dos unidades de S/ 50 dan S/ 100 de subtotal y S/ 18 de IGV. Selecciona **Registrar pedido**.

   ![Carrito con dos teclados, factura, transferencia y total de S/ 118](docs/capturas/carrito.png)

4. En el pedido recién creado, escribe una referencia ficticia que no hayas usado antes. Prueba con **S/ 119**. El sistema rechaza el importe y conserva el estado **Por cobrar**.
5. Corrige el monto a **S/ 118** y selecciona **Confirmar pago**. Continúa con **Confirmar reserva y comprobante**, **Registrar despacho** y **Confirmar entrega**.
6. En **Pedidos**, filtra por **Entregado**, revisa el historial y descarga el CSV. La venta suma S/ 118 al indicador de ingresos completados. Los pedidos que siguen por cobrar quedan fuera de ese importe.

![Pedido entregado con historial y total de ingresos completados](docs/capturas/entrega.png)

El número de pedidos depende de los datos que ya tenga tu instalación. El panel muestra diez pedidos por página. El CSV y los indicadores abarcan todo el resultado filtrado.

<details>
<summary>Qué ocurre con el stock y los pedidos sin pago</summary>

Al registrar el pedido, el sistema aparta las unidades durante 30 minutos. Mientras esté por cobrar puedes anularlo con un motivo. Para procesar las reservas vencidas y devolver esas unidades al inventario, ejecuta desde la raíz del proyecto:

```powershell
.\backend\.venv\Scripts\python.exe backend\manage.py vencer_reservas
```

</details>

## PostgreSQL opcional

1. Crea una base dedicada en PostgreSQL 16 y un usuario con acceso a ella. Si el ERP está en ejecución, detén los servicios.
2. Si aún no existe `backend/.env`, copia [backend/.env.example](backend/.env.example) con ese nombre. Completa `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST` y `POSTGRES_PORT`. Conserva `INTEGRACION_SIMULADA=1`.
3. Repite la instalación, la carga de datos y la creación del operador en esa base. Inicia los servicios. Los datos de SQLite no se trasladan automáticamente.

Con `POSTGRES_DB` vacío, el backend selecciona SQLite.

## Pruebas

```powershell
.\scripts\test.ps1
```

El script revisa las migraciones, ejecuta las pruebas de Django y compila el frontend. Para comprobar también el recorrido de venta con Microsoft Edge instalado, añade Playwright al entorno virtual.

```powershell
.\backend\.venv\Scripts\python.exe -m pip install playwright
.\scripts\test.ps1 -Navegador
```

Para verificar la concurrencia de dos pedidos por la última unidad usa `.\scripts\test.ps1 -Postgres -Navegador` con PostgreSQL configurado y un rol de pruebas con `CREATEDB`. Usa una base exclusiva para pruebas y evita ejecuciones simultáneas. El recorrido en Edge utiliza puertos temporales y una base desechable.

## Solución de problemas

| Síntoma | Qué revisar |
| --- | --- |
| PowerShell no encuentra `py` o `npm.cmd` | Reabre la terminal tras la instalación y comprueba las versiones del paso 1. |
| Aparece la administración de Django | Entra al [panel de ventas](http://127.0.0.1:5173/) con ambos servicios activos. Comprueba que Vite utiliza el puerto 5173. |
| El acceso falla o devuelve 403 | Verifica la cuenta en la base activa, el permiso de personal y `DJANGO_CSRF_TRUSTED_ORIGINS`. Usa el mismo origen durante toda la sesión. |
| Un puerto está ocupado | Si ya habías iniciado el proyecto, usa `.\scripts\stop.ps1`. También puedes ejecutar `.\scripts\start.ps1 -PuertoApi 8001 -PuertoWeb 5174` y abrir el panel en el puerto 5174. |
| No aparecen artículos | Comprueba la base seleccionada, activa la simulación y ejecuta `.\scripts\seed-demo.ps1`. Reinicia los servicios al cambiar `.env`. |

<details>
<summary>Probar fallos de integración y recuperación</summary>

En `backend/.env`, configura `INTEGRACION_DEMO_INDISPONIBLES=despacho` para simular una interrupción (HTTP 503). Puedes combinar `reserva,cobro,comprobante,despacho,entrega`. Para simular un rechazo de Caja (HTTP 422), usa `INTEGRACION_DEMO_RECHAZAR_COBRO=1`. Reinicia Django, comprueba el error, retira la configuración de fallo y reinicia antes de reintentar.

</details>

## Objetivo

El módulo de la Tribu Ingresos reúne el pedido, sus artículos y el historial de atención. El operador puede distinguir una solicitud pendiente de una venta entregada y comprobar qué referencia corresponde a cada operación.

## Alcance del MVP

| Área | Función disponible | Dependencia pendiente |
| --- | --- | --- |
| Clientes y tienda | Vitrina pública y selección de clientes de prueba en un directorio de solo lectura | Directorio compartido y compra autónoma |
| Almacén | Catálogo local, búsqueda, edición, fotos mediante URL HTTPS y archivo de artículos en modo demo | Catálogo maestro, saldos y reservas remotas |
| Caja de Ingresos | Pago único simulado por el saldo exacto en soles | Confirmación externa y conciliación |
| Comprobantes y Distribución | Referencias locales, historial de despacho y entrega | Emisión fiscal y constancia de entrega externa |
| Ventas Físicas y Finanzas | Pedidos del canal virtual, indicadores y CSV | Códigos comunes y envío de la operación al Motor Contable |

## Arquitectura

```mermaid
flowchart LR
    U["Visitante u operador"] --> UI["React y TypeScript"]
    UI -->|Axios| API["Django REST Framework"]
    API --> S["Servicio de pedidos"]
    S --> DB[("SQLite o PostgreSQL")]
    S --> A["Adaptador local"]
    A --> D["Reserva, pago, comprobante y entrega simulados"]
```

Consulta los [diagramas de la versión ejecutable](docs/ARQUITECTURA_EJECUTABLE.md) y la [matriz de intercambio de datos](docs/INTEGRATION_MATRIX.md). Desactivar la simulación bloquea las operaciones que necesitan un proveedor externo.

## Stack tecnológico

El frontend combina React, TypeScript, Vite, Tailwind CSS y estilos propios. El backend usa Django y Django REST Framework. SQLite permite probar el flujo sin instalar un servidor de base de datos. PostgreSQL permite verificar la reserva concurrente de existencias.

## Estructura del repositorio

- [backend](backend/) contiene los modelos, migraciones, validaciones, servicios, API y pruebas.
- [frontend](frontend/) contiene la tienda, el panel del operador y los estilos.
- [scripts](scripts/) reúne las herramientas de instalación y verificación en Windows.
- [docs](docs/) reúne los requisitos, contratos, diagramas y capturas.
- [deliverables](deliverables/) conserva los materiales académicos y las evidencias de trabajo.
- [GitHub Actions](.github/workflows/) automatiza las verificaciones del proyecto.

## Flujo de trabajo

La rama estable es `main`. Los cambios se proponen en ramas de trabajo mediante pull requests con evidencia de prueba y revisión antes de integrar. Consulta las [convenciones del equipo](docs/flujo-de-trabajo.md) y el [tablero de seguimiento](https://github.com/orgs/unsa-fsi-2026b-ventas-virtuales/projects/2/views/2).

## Equipo y roles

**Universidad Nacional de San Agustín de Arequipa**

Escuela Profesional de Ingeniería de Sistemas, Facultad de Ingeniería de Producción y Servicios

Docente Juan Carlos Juarez Bueno · Metodología Scrum

| Integrante | Rol | Responsabilidad principal |
|------------|-----|---------------------------|
| Ponce Llerena Renato Xavier | **Product Owner** | Visión, alcance y prioridades del Product Backlog; valida el diccionario de datos y el MVP |
| Mayta Quispe Paola Adamari | **Scrum Master** | Facilita la coordinación, el tablero, las actas y la remoción de impedimentos |
| Bedregal Coaguila Karla Miluska | **Arquitectura** | Estructura del monorepo, entornos, integración con el ERP y diccionario de datos |
| Llaique Chullunquia Jack Franco | **Backend** | Servicios de pedidos, detalle y estados; contratos de intercambio (API REST) |
| Chavez Cuno Deivick Paul Eddi | **Frontend** | Prototipos y pantallas de catálogo, carrito, registro y consulta de pedidos |
| Soria Soncco Rodolfo | **QA** | Casos de prueba de pedido, stock, totales, validaciones y cambios de estado |
| Huaynacho Mango Jerry Anderson | **DevOps** | Entornos, automatización, instalación y verificación continua |
| Quispe Mamani Jose Gabriel | **Patrones de diseño / Referencia ERP** | Patrones de objeto y comparación con flujos de Odoo / SAP Business One |

**Subgrupos de trabajo**

| Subgrupo | Integrantes | Entrega inicial |
|----------|-------------|-----------------|
| Producto e investigación | Renato, José Gabriel, Jerry | Alcance, comparación ERP, indicadores y consultas al docente |
| Experiencia y diseño | Deivick, Jack | Prototipo de flujo y propuesta de entidades / transacciones |
| Integración y calidad | Karla, Rodolfo | Dependencias técnicas, riesgos y casos de prueba |
| Coordinación transversal | Paola | Tablero, actas, bloqueos y consolidación |

Indicaciones detalladas para cada rol en [`docs/roles.md`](docs/roles.md).

## Documentación

[Responsabilidades y evidencias](ROLE_COVERAGE.md) · [Criterios de aceptación](docs/CONTROL_PRODUCTO.md) · [Nueve diccionarios](docs/CONCILIACION_DICCIONARIOS.md) · [Informe de pruebas](docs/TEST_REPORT.md)

| Documento | Contenido |
|-----------|-----------|
| [Alcance](docs/alcance.md) | Descripción, MVP, comparación con SAP B1 / Odoo, consultas al docente |
| [Requisitos](docs/requisitos.md) | RF-01…RF-10, RNF-01…RNF-06, HU-01…HU-07 |
| [Arquitectura](docs/arquitectura.md) | Contexto, capas, flujo del pedido, modelo de datos, tablas SUNAT |
| [Integración](docs/integracion.md) | Dependencias con otros módulos y acuerdos pendientes |
| [Roles](docs/roles.md) | Responsabilidades, entregables e indicaciones por rol |
| [Flujo de trabajo](docs/flujo-de-trabajo.md) | Ramas, commits, Pull Requests y Definition of Done |

---

<sub>Proyecto académico · UNSA · Fundamentos de Sistemas de Información · 2026-B</sub>
