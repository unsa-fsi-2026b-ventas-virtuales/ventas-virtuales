# Modelo de datos implementado

```mermaid
erDiagram
    PEDIDO ||--|{ PEDIDO_DETALLE : contiene
    PEDIDO ||--|{ PEDIDO_HISTORIAL : registra
    PEDIDO ||--o{ REFERENCIA_EXTERNA : enlaza
    CLIENTE o|..o{ PEDIDO : codigo_externo
    ARTICULO o|..o{ PEDIDO_DETALLE : codigo_externo
    PEDIDO {
        string PedCod PK
        string PedSolCod UK
        string CliCod
        decimal PedTotImp
        string PedEstAct
    }
    PEDIDO_DETALLE {
        string PedDetCod PK
        string PedCod FK
        string ArtCod
        decimal DetPreUni
        decimal DetCan
    }
    PEDIDO_HISTORIAL {
        string HisEstCod PK
        string PedCod FK
        string HisEstNue
    }
    REFERENCIA_EXTERNA {
        int id PK
        string PedCod FK
        string RefTip
        string RefExt
    }
```

Las relaciones por código de cliente y artículo se resuelven por consulta. Las demás usan claves foráneas físicas.
