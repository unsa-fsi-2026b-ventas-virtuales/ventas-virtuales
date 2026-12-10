# Arquitectura comprobable de Ventas Virtuales

La propuesta de arquitectura.md describe también el destino de integración. Estos diagramas delimitan el sistema ejecutable actual.

## Componentes y despliegue

~~~mermaid
flowchart LR
 subgraph Windows
  Edge --> Vite["Vite 5173 · React App.tsx"]
  Vite -->|proxy /api y /static| Django["Django 8000 · urls.py / views.py"]
  Django --> DRF["serializers.py · validar entrada"]
  DRF --> Servicio["services.py · alta y transiciones"]
  Django --> Servicio
  Django --> Reportes["reportes.py · filtros y CSV"]
  Servicio --> ORM["models.py"]
  Reportes --> ORM
  Servicio --> Factory["integracion_actual"]
 end
 ORM --> PG[(PostgreSQL)]
 ORM -. alternativa local .-> SQLite[(SQLite)]
~~~

La demo usa procesos nativos en localhost. La CI utiliza un servicio PostgreSQL 16 en un runner Linux. La interfaz Swagger se sirve desde Django con recursos locales. Las cookies y el encabezado CSRF viajan por el mismo origen.

## Relaciones físicas y lógicas

~~~mermaid
erDiagram
 I1M_CLIENTE |o..o{ I1T_PEDIDO : CliCod
 I1M_ARTICULO |o..o{ I1T_PEDIDO_DET : ArtCod
 I1T_PEDIDO ||--|{ I1T_PEDIDO_DET : PedCod
 I1T_PEDIDO ||--|{ I1T_PEDIDO_EST_HIS : PedCod
 I1T_PEDIDO ||--o{ I1T_REF_EXTERNA : PedCod
~~~

Las líneas discontinuas indican códigos resueltos por aplicación en catálogos de prueba. Las continuas representan FK. El servicio crea al menos una línea y un evento por alta. Las referencias usan unicidad por tipo y código externo y por pedido y tipo. La clave interna difiere de la propuesta compartida. Consultar [las nueve fuentes](CONCILIACION_DICCIONARIOS.md) y [los propietarios](INTEGRATION_MATRIX.md).

## Patrones e integración

~~~mermaid
flowchart TD
 V[PedidoViewSet y PedidoSerializer] --> S[registrar_pedido / cambiar_estado]
 S --> F[integracion_actual]
 F -->|modo demo| A[IntegracionSimulada]
 F -->|sin proveedor| B[IntegracionSinConfigurar]
 A -. implementa .-> I[IntegracionVentas]
 B -. implementa .-> I
 A --> R[Reserva, comprobante y despacho SIM]
 A --> C[Cobro y entrega locales]
 B --> E[503]
~~~

| Decisión | Problema y ejecución | Verificación |
|---|---|---|
| Service Layer en pedidos/services.py | El alta se comparte entre API y semilla. registrar_pedido asegura una transacción. cambiar_estado bloquea el pedido y anular_si_vencido libera una vez. | AltaPedidoTests y ComprasConcurrentesTests en tests.py |
| Factory en pedidos/integraciones.py | integracion_actual() selecciona proveedor según INTEGRACION_SIMULADA. Evita fabricar comprobantes al desactivar la demo. | test_patrones.AdaptadorTests |
| Adapter y estrategias intercambiables | El protocolo IntegracionVentas expone comprobar y referencia. IntegracionSimulada traduce operaciones a códigos SIM y errores 422/503. IntegracionSinConfigurar bloquea operaciones. Ambas implementaciones se eligen en ejecución sin otra jerarquía. | Cambiar INTEGRACION_DEMO_INDISPONIBLES=despacho y reiniciar. test_despacho_indisponible_preserva_pago_reserva_e_historial verifica la reversión. |

Las rutas de la tabla son relativas a backend. El protocolo actual permite sustituir la simulación para comprobar disponibilidad y generar referencias. Un conector remoto requiere ampliar los mensajes con líneas, importes, empresa, autenticación, vencimiento e idempotencia. La atomicidad local no cubre llamadas remotas. Antes de integrarlas se debe acordar compensación o conciliación. No existe envío a Motor Contable ni escritura en Ventas Físicas.

## Secuencias

~~~mermaid
sequenceDiagram
 participant UI as Operador
 participant API as PedidoViewSet
 participant S as Servicio
 participant DB as PostgreSQL
 UI->>API: POST pedidos con PedSolCod
 API->>S: registrar_pedido
 S->>DB: Obtener o crear por token único
 alt Reintento idéntico
  DB-->>S: Pedido previo
 else Alta nueva
  S->>DB: Descontar si alcanza y guardar reserva de 30 min
  S->>DB: Líneas, importes e historial
 end
 S-->>UI: Pedido registrado
 UI->>API: POST estados por cada paso
 API->>S: cambiar_estado con actor de sesión
 S->>DB: Pago, comprobante, despacho y entrega
 UI->>API: GET indicadores
 API-->>UI: Ingresos entregados con comprobante
~~~

~~~mermaid
sequenceDiagram
 participant UI as Operador
 participant S as cambiar_estado
 participant M as IntegracionSimulada
 participant DB as PostgreSQL
 UI->>S: PAGADO con saldo exacto
 S->>DB: Bloquear pedido y verificar vigencia
 S->>M: comprobar COBRO
 M-->>S: CobroRechazado
 S->>DB: Revertir transacción
 S-->>UI: 422, sigue REGISTRADO
~~~
