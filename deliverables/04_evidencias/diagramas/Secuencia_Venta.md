# Venta virtual en modo simulado

```mermaid
sequenceDiagram
    actor O as Operador
    participant I as React
    participant S as API y servicios
    participant B as Base de datos
    O->>I: Confirma carrito
    I->>S: Alta con token
    S->>B: Valida saldo y registra reserva e historial
    S-->>I: Identificador y total en PEN
    O->>S: Pago por el total y referencia
    S->>B: Registra pago único
    O->>S: Confirma reserva y despacho
    S->>B: Registra comprobante y despacho
    O->>S: Confirma entrega
    S->>B: Verifica referencias y registra entrega
    S-->>I: Historial e indicadores actualizados
```
