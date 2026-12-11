# Ventas Virtuales · ERP Académico

> Módulo de **Ventas Virtuales** de la **Tribu Ingresos** del ERP académico.
> Gestiona los pedidos realizados por canal digital: desde la consulta del catálogo hasta el seguimiento del pedido, integrándose con los demás módulos del ERP sin duplicar sus funciones.

| | |
|---|---|
| **Universidad** | Universidad Nacional de San Agustín de Arequipa |
| **Escuela** | Ingeniería de Sistemas · Facultad de Ingeniería de Producción y Servicios |
| **Asignatura** | Fundamentos de Sistemas de Información · Grupo B · 2026-B |
| **Docente** | Juarez Bueno Juan Carlos |
| **Metodología** | Scrum |

---

## Contenido
1. [Objetivo](#objetivo)
2. [Alcance del MVP](#alcance-del-mvp)
3. [Arquitectura](#arquitectura)
4. [Stack tecnológico](#stack-tecnológico)
5. [Estructura del repositorio](#estructura-del-repositorio)
6. [Primeros pasos](#primeros-pasos)
7. [Flujo de trabajo](#flujo-de-trabajo)
8. [Equipo y roles](#equipo-y-roles)
9. [Documentación](#documentación)

---

## Objetivo
Analizar, diseñar y construir un **Producto Mínimo Viable (MVP)** de Ventas Virtuales que permita registrar y dar seguimiento a pedidos por internet, coordinando su atención con Almacén, Clientes, Caja de Ingresos, Comprobantes, Distribución y la Tribu Financiera.

## Alcance del MVP

| Incluido | Fuera del alcance (lo resuelven otros módulos o versiones futuras) |
|----------|---------------------------------------------------------------------|
| Consulta de productos (catálogo) | Gestión de inventario y movimientos de stock → **Almacén** |
| Carrito de compras | Confirmación y registro de pagos → **Caja de Ingresos** |
| Registro de pedidos con detalle | Emisión de comprobantes y Registro de Ventas → **Comprobantes** |
| Asociación del pedido con el cliente | Gestión de entregas → **Distribución** |
| Cálculo de subtotales e importe total | Asientos contables → **Tribu Financiera** |
| Consulta y seguimiento del estado del pedido | Pasarelas bancarias reales, promociones, recomendaciones |

Detalle completo en [`docs/alcance.md`](docs/alcance.md) y [`docs/requisitos.md`](docs/requisitos.md).

## Arquitectura

```mermaid
flowchart LR
    U([Cliente / Personal de ventas]) --> FE

    subgraph VV["Módulo Ventas Virtuales"]
        FE["Frontend<br/>React + Vite + TS<br/>Tailwind CSS"]
        BE["Backend<br/>Django REST Framework"]
        DB[("PostgreSQL<br/>Pedido · Detalle · Estado")]
        FE -- "HTTP / JSON (Axios)" --> BE
        BE --> DB
    end

    BE <-- "API REST" --> ALM[Almacén]
    BE <-- "API REST" --> CLI[Clientes]
    BE <-- "API REST" --> CAJ[Caja de Ingresos]
    BE <-- "API REST" --> COM[Comprobantes]
    BE <-- "API REST" --> DIS[Distribución]
    BE <-- "API REST" --> VF[Ventas Físicas]
    BE -. "operaciones de venta" .-> FIN[Tribu Financiera]
```

Diagramas de contexto, capas, flujo del pedido, modelo de datos y tablas SUNAT en [`docs/arquitectura.md`](docs/arquitectura.md).

## Stack tecnológico

| Capa | Tecnología | Uso |
|------|------------|-----|
| Frontend | React + Vite + TypeScript | Componentes para catálogo, carrito, formularios y tablas |
| Estilos | Tailwind CSS | Interfaz sencilla y responsive (RNF-01) |
| Consumo de API | Axios | Comunicación con el backend vía REST |
| Backend | Python + Django REST Framework | API REST, validaciones y lógica de pedidos |
| Base de datos | PostgreSQL | Persistencia de pedidos, detalles y estados |
| Prototipado | Figma | Diseño de pantallas antes de programar |
| Pruebas de API | Postman | Verificación de los endpoints del CRUD |
| Versionado | Git + GitHub | Trabajo colaborativo por ramas y Pull Requests |

## Estructura del repositorio

```
ventas-virtuales/
├── backend/            API REST (Django REST Framework)
├── frontend/           Aplicación web (React + Vite + TypeScript + Tailwind)
├── docs/
│   ├── alcance.md          Alcance, MVP, comparación ERP y consultas al docente
│   ├── requisitos.md       RF, RNF e historias de usuario
│   ├── arquitectura.md     Diagramas y modelo de datos
│   ├── integracion.md      Dependencias y acuerdos con otros módulos
│   ├── roles.md            Responsabilidades e indicaciones por rol
│   └── flujo-de-trabajo.md Ramas, commits, Pull Requests y Definition of Done
└── .github/            Plantillas de Pull Request e Issues
```

## Primeros pasos

### Requisitos de Windows

- Git para clonar el repositorio.
- Python 3.13 con el lanzador py y soporte para entornos virtuales.
- Node.js 20 o superior con npm.
- PostgreSQL 16 si necesitas reproducir la base de la CI. Para una primera demostración puedes usar SQLite.

Las dependencias de Django, Django REST Framework y el controlador de PostgreSQL están en backend/requirements.txt. React, TypeScript, Vite y Tailwind se instalan a partir del archivo frontend/package-lock.json.

### Instalación

En PowerShell, ejecuta:

~~~powershell
git clone --branch feat/entrega-ventas-virtuales https://github.com/unsa-fsi-2026b-ventas-virtuales/ventas-virtuales.git
cd ventas-virtuales
.\scripts\setup.ps1
.\scripts\seed-demo.ps1
~~~

setup.ps1 crea backend/.venv, instala las dependencias, copia backend/.env.example si todavía no existe backend/.env, aplica las migraciones e instala el frontend. seed-demo.ps1 carga 13 artículos, clientes ficticios y un pedido de ejemplo. Puedes repetir la carga sin reponer las existencias de ventas ya realizadas.

Para usar PostgreSQL, crea una base y un rol local. Completa POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_HOST y POSTGRES_PORT en backend/.env y vuelve a ejecutar setup.ps1 y seed-demo.ps1. El rol necesita capacidad para crear una base temporal si vas a ejecutar las pruebas. Mantén INTEGRACION_SIMULADA=1 para la demostración. Con POSTGRES_DB vacío se selecciona SQLite. Los valores de backend/.env son personales y el archivo se excluye de Git.

### Cuenta del equipo y acceso

Para crear un operador en tu instalación:

~~~powershell
cd backend
.\.venv\Scripts\python.exe manage.py createsuperuser
cd ..
~~~

Elige tu usuario y contraseña. Cada integrante crea su propia cuenta en su base local. Si comparten una instalación, el responsable de esa base puede crear cuentas staff individuales y comunicar las credenciales por privado. El repositorio público solo incluye el ejemplo de configuración.

Desde la raíz, inicia los dos servicios con un comando.

~~~powershell
.\scripts\start.ps1
~~~

Detén ambos con `.\scripts\stop.ps1`. Ambos scripts aceptan `-Servicio backend` o `-Servicio frontend`. El arranque comprueba los puertos y guarda registros locales ignorados por Git. Usa la misma carpeta para detenerlos.

Entra al [panel de Ventas Virtuales](http://127.0.0.1:5173/). La [vista de tienda](http://127.0.0.1:5173/tienda) permite explorar los productos activos y ver su disponibilidad sin iniciar sesión. El equipo usa el panel para registrar pedidos asociados a clientes y simular el pago, despacho y entrega. La tienda actual es una vitrina de consulta y el registro del pedido lo realiza el operador.

### Catálogo y prueba rápida

- En el panel el equipo puede buscar y filtrar, crear, editar y archivar artículos de demostración. Puede guardar un enlace HTTPS a una foto. El catálogo conserva los artículos archivados para mantener su historial.
- El panel muestra las existencias exactas y la vitrina distingue Disponible y Agotado. El catálogo real pertenece a Almacén. Con la simulación desactivada se bloquean las escrituras de artículos.
- Para probar el flujo, agrega dos teclados de S/ 50.00 antes del IGV. El pedido suma S/ 118.00. Confirma el pago por el total con una referencia ficticia nueva, confirma la reserva, registra el despacho y confirma la entrega.
- Para comprobar el código ejecuta .\scripts\test.ps1. Para caducar reservas pendientes de pago, ejecuta manage.py vencer_reservas desde backend con el Python de .venv.

Si el navegador no puede conectarse, comprueba que ambos servicios sigan activos y que los puertos 8000 y 5173 estén disponibles. Si aparece un error al iniciar sesión, revisa la cuenta local, backend/.env y DJANGO_CSRF_TRUSTED_ORIGINS. Los comandos deben ejecutarse desde las rutas indicadas.


## Flujo de trabajo

```mermaid
gitGraph
    commit id: "inicio"
    branch develop
    checkout develop
    branch feature/crud-pedidos
    commit id: "modelo Pedido"
    commit id: "endpoints CRUD"
    checkout develop
    merge feature/crud-pedidos
    checkout main
    merge develop tag: "v0.1 CRUD"
```

- `main` → versión estable; solo recibe Pull Requests aprobados.
- `develop` → integración del trabajo del sprint.
- `feature/*`, `fix/*`, `docs/*` → ramas de trabajo creadas desde `develop`.

Convenciones completas en [`docs/flujo-de-trabajo.md`](docs/flujo-de-trabajo.md).

## Equipo y roles

| Integrante | Rol | Responsabilidad principal |
|------------|-----|---------------------------|
| Ponce Llerena Renato Xavier | **Product Owner** | Visión, alcance y prioridades del Product Backlog; valida el diccionario de datos y el MVP |
| Mayta Quispe Paola Adamari | **Scrum Master** | Facilita la coordinación, el tablero, las actas y la remoción de impedimentos |
| Bedregal Coaguila Karla Miluska | **DevOps y Arquitectura** | Estructura del monorepo, entornos, integración con el ERP y diccionario de datos |
| Llaique Chullunquia Jack Franco | **Backend** | Servicios de pedidos, detalle y estados; contratos de intercambio (API REST) |
| Chavez Cuno Deivick Paul Eddi | **Frontend** | Prototipos y pantallas de catálogo, carrito, registro y consulta de pedidos |
| Soria Soncco Rodolfo | **QA** | Casos de prueba de pedido, stock, totales, validaciones y cambios de estado |
| Huaynacho Mango Jerry Anderson | **BI** | Indicadores de pedidos y ventas virtuales; administración del repositorio |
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

### Contrato y contingencias de integración

El [esquema OpenAPI local](http://127.0.0.1:5173/api/esquema/) documenta las
rutas principales. En backend/.env puedes configurar
INTEGRACION_DEMO_INDISPONIBLES=reserva,cobro,comprobante,despacho,entrega
con solo los servicios que quieras dejar temporalmente fuera de línea. Las
operaciones afectadas devuelven 503. INTEGRACION_DEMO_RECHAZAR_COBRO=1
devuelve 422 en la confirmación de pago. Reinicia Django después de cambiar
la configuración. Retira el fallo y repite la solicitud para demostrar la
recuperación. Cuando la simulación está desactivada, el sistema informa que
falta un adaptador externo.

Para ejecutar la prueba reproducible de navegador, instala Microsoft Edge
y Playwright en el entorno virtual. El script inicia dos servicios en puertos
locales aleatorios, usa una base de datos desechable y comprueba toda la venta:

~~~powershell
.\backend\.venv\Scripts\python.exe -m pip install playwright
.\backend\.venv\Scripts\python.exe scripts\verificar-navegador.py
~~~

## Verificación por rol y demostración PostgreSQL

Consulta la [matriz de ocho roles](ROLE_COVERAGE.md), el [tablero y alcance](docs/CONTROL_PRODUCTO.md), los [diagramas de ejecución](docs/ARQUITECTURA_EJECUTABLE.md) y la [demo en Swagger con JSON](docs/DEMO_API.md).

Para conservar ventas manuales usa una base PostgreSQL 16 dedicada y vacía. Configura POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_HOST y POSTGRES_PORT en backend/.env antes de ejecutar setup.ps1. Usa INTEGRACION_SIMULADA=1. Aplica la semilla y crea un operador en esa base. Reinicia los procesos tras cambiar el entorno. Una configuración sin POSTGRES_DB usa SQLite.

Para verificar todo automáticamente instala Edge y Playwright como se indica arriba. Usa una cuenta de pruebas con CREATEDB y una base exclusiva para QA, sin otras ejecuciones simultáneas. Django crea y destruye su base de pruebas. El recorrido en Edge crea otra base aleatoria erp_e2e_, aplica migraciones y la elimina al terminar. Los pedidos manuales permanecen en la base configurada.

~~~powershell
.\scripts\test.ps1 -Postgres -Navegador
~~~

Sin -Navegador se ejecutan Django y la compilación. Sin -Postgres el recorrido del navegador usa SQLite temporal. El panel de pedidos pagina diez resultados por consulta. GET de clientes, artículos y pedidos admite page y page_size (máximo 100). Sin ambos parámetros conserva la lista original. El CSV y los indicadores consideran el filtro completo.
