# Backend – Django REST Framework

Módulo de API REST para el sistema de **Ventas Virtuales** de la Tribu Ingresos (ERP Académico · UNSA).

---

## 🚀 Guía de Ejecución (2 Terminales)

Para levantar el sistema completo y conectar el Frontend con el Backend, abre **dos terminales**:

### 🟢 Terminal 1: Iniciar la API Backend (Django)
```powershell
# Desde la raíz del proyecto o con la ruta directa:
cd "c:\Users\Asus\Documents\CARPETA DONDE CLONO\ventas-virtuales\backend"
python manage.py runserver 8000
```
> 📍 **Servicio API:** `http://localhost:8000/api/`  
> 📍 **Panel Admin Django:** `http://localhost:8000/admin/`

---

### 🔵 Terminal 2: Iniciar la Aplicación Frontend (React + Vite)
```powershell
# Desde la raíz del proyecto o con la ruta directa:
cd "c:\Users\Asus\Documents\CARPETA DONDE CLONO\ventas-virtuales\frontend"
npm run dev
```
> 📍 **Aplicación Web:** `http://localhost:5173/`  
> *(Al conectarse al puerto 8000, el indicador superior del frontend pasará automáticamente a `MODO: API`)*.

---

## ⚙️ Puesta en Marcha Inicial (Instalación y Migraciones)

Requisitos: Python 3.10+ y Node.js 20+.

```powershell
# 1. Ingresar a la carpeta del backend
cd backend

# 2. (Opcional) Crear y activar entorno virtual
python -m venv .venv
.venv\Scripts\activate        # Linux/Mac: source .venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Generar y aplicar migraciones de base de datos
python manage.py makemigrations pedidos
python manage.py migrate

# 5. Cargar datos maestros de prueba (Artículos, Clientes y Pedido inicial del PDF)
python manage.py poblar_datos
```

---

## 📌 Endpoints Principales de la API REST

| Método | Endpoint | Descripción | Regla / Estándar |
|:---:|---|---|---|
| **GET** | `/api/pedidos/` | Listado de pedidos con líneas de detalle e historial | RF-07 |
| **POST** | `/api/pedidos/` | Registro atómico de pedido y descuento de stock | `RE_PedAltaAtom`, `RE_PedAltaIdem` |
| **GET** | `/api/pedidos/{id}/` | Consulta de un pedido en particular | RF-07 |
| **POST** | `/api/pedidos/{id}/estados/` | Registro de cambio de estado y trazabilidad | `RE_HisAnul`, RF-10 |
| **GET** | `/api/pedidos/{id}/estados/` | Historial de auditoría de estados del pedido | RF-08 |
| **GET** | `/api/articulos/` | Catálogo de artículos y stock en almacén | RF-01, RF-09 |
| **GET** | `/api/clientes/` | Maestro de clientes y validación de estado activo | `RE_CliEst` |

### Configuración local en Windows

Usa Python 3.13 y Node.js 20 o superior. Desde backend, crea el entorno con
py -3.13 -m venv .venv e instala requirements.txt con el Python de ese entorno.
Copia .env.example a .env. Para PostgreSQL, crea una base y un rol con permiso de
creación de tablas, completa POSTGRES_DB, POSTGRES_USER y las demás variables,
y ejecuta los comandos desde backend con .venv\Scripts\python.exe.

    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe manage.py migrate
    .\.venv\Scripts\python.exe manage.py poblar_datos
    .\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000

Con POSTGRES_DB vacío, el backend usa SQLite para desarrollo. En otra terminal,
desde frontend, usa npm.cmd ci y npm.cmd run dev. El comando de pruebas es
.\.venv\Scripts\python.exe manage.py test. Para ejecutarlo con PostgreSQL el rol
necesita permiso para crear la base temporal de pruebas.

## Demostración con sesión

Crea un operador con manage.py createsuperuser. Abre http://localhost:5173/
después de iniciar ambos servicios. El acceso usa la sesión Django a través
del proxy Vite. Las operaciones de la aplicación requieren un usuario staff.
Usa un entorno local con datos ficticios y habilita INTEGRACION_SIMULADA=1.

Ejecuta manage.py vencer_reservas para anular pedidos sin pago cuya reserva
local haya vencido y devolver su stock. Si se requiere ejecución periódica,
programa el comando en el entorno de despliegue.

## Reportes y validaciones ampliadas

La consulta de pedidos, el tablero y el CSV comparten los parámetros desde,
hasta y estado. Las fechas son inclusivas y se refieren a la fecha de emisión
del pedido. Los importes del tablero cuentan ventas completadas de acuerdo
con el estado y las referencias de la demostración. Los productos más
vendidos se ordenan por unidades. Los importes diarios usan la fecha del
pedido y muestran hasta las 30 fechas más recientes con ventas. El CSV
requiere sesión staff, como el tablero.

La migración 0003 amplía precios y totales a decimal 14,2 y cambia la
unicidad de clientes a la pareja tipo y número de documento. El alta valida
el medio de pago, exige RUC de 11 dígitos para factura y conserva al operador
autenticado en la auditoría.

### Comandos de PowerShell

Desde la raíz del repositorio:

    ./scripts/setup.ps1
    ./scripts/seed-demo.ps1
    ./scripts/test.ps1

Para iniciar la aplicación, ejecuta estos dos comandos en terminales
distintas. Abre http://127.0.0.1:5173 y entra con un operador staff.

    ./scripts/start.ps1 -Servicio backend
    ./scripts/start.ps1 -Servicio frontend

El script de instalación conserva el archivo .env existente. Si quieres
usar PostgreSQL, configura la conexión en ese archivo antes de ejecutar
las migraciones. El rol de pruebas debe poder crear la base temporal.
