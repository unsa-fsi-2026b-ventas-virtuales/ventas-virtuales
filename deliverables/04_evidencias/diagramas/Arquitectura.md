# Arquitectura y servicios

```mermaid
flowchart LR
  Operador --> UI[React y Vite]
  UI -->|HTTP JSON y sesión| API[Django REST Framework]
  API --> Servicio[Capa de servicios y alta transaccional]
  Servicio --> DB[(PostgreSQL)]
  Servicio --> Sim[Referencias simuladas de Almacén, Caja, Comprobantes y Distribución]
```

Almacén y Clientes son propietarios de sus maestros. Los asientos corresponden al Motor Contable.
