# Conciliación de los nueve diccionarios

Los Excel 1 y 2 se abrieron como copias locales de lectura. Las referencias 3–9 se leyeron por pestaña desde Google Sheets. Se revisaron los encabezados, submódulos, entidades, dominios, relaciones y reglas con foco en Ventas Virtuales. Las pestañas de leyenda se incluyeron cuando existían. Los originales permanecen intactos.

| Nº | Fuente | Relación con Ventas Virtuales |
|---|---|---|
| 1 | [Compras](https://docs.google.com/spreadsheets/d/1wuewk6DxsaNMXXueSakMrpg9lBlj2Vdk/edit) | Indirecta. Compras reconoce a Almacén como propietario de E1M_ARTICULO. |
| 2 | [Cuentas por Pagar](https://docs.google.com/spreadsheets/d/1_6uGZQ0AXnC-cFN1gjJpNhX-0Hs66bu7/edit) | Sin dependencia directa. F1T_OBLIGACION y los pagos a proveedores pertenecen a egresos. |
| 3 | [Control de Asistencia](https://docs.google.com/spreadsheets/d/1EERwUwY_V4aQH0i0hS3nk0eMpXRQHqQF3ApEp3myNB8/edit) | Sin dependencia directa. E5T_MARCACION y asistencia diaria manejan personal. |
| 4 | [Ventas Virtuales](https://docs.google.com/spreadsheets/d/1W-sFQmS-3j7Y5yrP8Ua0MYHz_f7Xv55cTntWwpw4Nwk/edit) | Fuente principal. I1T_PEDIDO, detalle, historial y referencias. |
| 5 | [Almacén](https://docs.google.com/spreadsheets/d/1pTHHpKe41iJQ0Rup9JeSisnWv22iz1AQeocAaqHrkRk/edit) | Directa. I2M_ARTICULO, I2T_STOCK_SALDO e I2T_RESERVA_STOCK. |
| 6 | [Ventas Físicas](https://docs.google.com/spreadsheets/d/1PSLBwKNnFRg6daginNTtINjqF2px0dn7D75NCTdg0us/edit) | Coordinación. Cliente, artículo, canal e identificadores de referencia compartidos. Evitar colisión para I1T_REF_EXTERNA. |
| 7 | [Distribución](https://docs.google.com/spreadsheets/d/1F0gWlr7P508NIJ_gyqoiJPfBOkegUsulYCCrrgj6zKA/edit) | Directa. I4T_DESPACHO, I4T_ENTREGA_POD e I4T_INCIDENCIA. |
| 8 | [Motor Contable](https://docs.google.com/spreadsheets/d/1SRddtG55eHh8cwvVFhUrTBLeYIRfKWTKsB7ay11RY5o/edit) | Pendiente. F2I_OPERACION recibe la operación origen, F2T_ASIENTO_CAB y detalle son propiedad de Finanzas. |
| 9 | [Módulo III financiero](https://docs.google.com/spreadsheets/d/12eJaDZB710PjK2WoeprwvBsFRDaDoy1Ob3rJte6ICgE/edit) | Indirecta. F3T_EEFF e indicadores consumen cierres del Motor Contable. |

## Decisiones de compatibilidad

- El catálogo, precios y stock local cumplen la función de un servicio simulado de Almacén. I2M_ARTICULO es el candidato a fuente de verdad. El contrato deberá definir empresa, almacén y equivalencia de ArtCod, además de la operación de reserva y su caducidad.
- Ventas Físicas y Ventas Virtuales usan nomenclaturas I1M e I1T similares. Antes de compartir esquema o eventos, acordar espacio de nombres, empresa y canal. Los pedidos del canal virtual conservan su identificador propio.
- Distribución define prueba de entrega e incidencias. El ERP local conserva la referencia de despacho y representa la entrega mediante un cambio de estado. La prueba externa, la guía de remisión y la gestión de intentos quedan a cargo de Distribución.
- El motor contable es dueño de los asientos. Ventas Virtuales podrá publicar un evento idempotente identificado por PedCod cuando exista un contrato confirmado. Las cuentas por pagar a proveedores tienen un ciclo distinto al cobro de clientes.
- El diccionario de ventas define seis estados. La demo representa la venta completada con ENTREGADO y referencias de pago, comprobante y despacho. El cobro simulado admite un único pago por el total. Las referencias usan clave interna y restricciones únicas. La definición compartida propone la clave compuesta PedCod, RefTip y RefExt.

## Trazabilidad de campos de Ventas Virtuales

A es alfanumérico y N es decimal. La tabla reproduce la nomenclatura y los tipos de la fuente. Las validaciones o relaciones implementadas se precisan debajo.

| Entidad fuente | Campo | Forma en diccionario | Modelo o destino |
|---|---|---|---|
| I1M_CLIENTE | CliCod | K · A · 64 | Cliente · i1m_cliente · GET /api/clientes/ |
| I1M_CLIENTE | DocIdeTip | FK · A · 32 | Cliente · i1m_cliente · GET /api/clientes/ |
| I1M_CLIENTE | CliDocNum | A · 64 | Cliente · i1m_cliente · GET /api/clientes/ |
| I1M_CLIENTE | CliNom | A · 200 | Cliente · i1m_cliente · GET /api/clientes/ |
| I1M_CLIENTE | CliCor | A · 150 | Cliente · i1m_cliente · GET /api/clientes/ |
| I1M_CLIENTE | CliDirEnt | A · 250 | Cliente · i1m_cliente · GET /api/clientes/ |
| I1M_CLIENTE | CliEstReg | A · 1 | Cliente · i1m_cliente · GET /api/clientes/ |
| I1M_ARTICULO | ArtCod | K · A · 64 | Articulo · i1m_articulo · GET /api/articulos/ |
| I1M_ARTICULO | ArtNom | A · 200 | Articulo · i1m_articulo · GET /api/articulos/ |
| I1M_ARTICULO | UniMedCod | FK · A · 16 | Articulo · i1m_articulo · GET /api/articulos/ |
| I1M_ARTICULO | ArtPreUni | N · 14 · 2 | Articulo · i1m_articulo · GET /api/articulos/ |
| I1M_ARTICULO | ArtStkDis | N · 12 · 2 | Articulo · i1m_articulo · GET /api/articulos/ |
| I1M_ARTICULO | ArtEstReg | A · 1 | Articulo · i1m_articulo · GET /api/articulos/ |
| I1T_PEDIDO | PedCod | K · A · 64 | Pedido · i1t_pedido · /api/pedidos/ |
| I1T_PEDIDO | PedSolCod | A · 64 | Pedido · i1t_pedido · /api/pedidos/ |
| I1T_PEDIDO | CliCod | FK · A · 64 | Pedido · i1t_pedido · /api/pedidos/ |
| I1T_PEDIDO | PedFecEmi | A · 10 | Pedido · i1t_pedido · /api/pedidos/ |
| I1T_PEDIDO | MonCod | FK · A · 3 | Pedido · i1t_pedido · /api/pedidos/ |
| I1T_PEDIDO | MedCod | FK · A · 32 | Pedido · i1t_pedido · /api/pedidos/ |
| I1T_PEDIDO | DocTipCod | FK · A · 32 | Pedido · i1t_pedido · /api/pedidos/ |
| I1T_PEDIDO | PedDirEnt | A · 250 | Pedido · i1t_pedido · /api/pedidos/ |
| I1T_PEDIDO | PedSubTot | N · 14 · 2 | Pedido · i1t_pedido · /api/pedidos/ |
| I1T_PEDIDO | PedIgvImp | N · 14 · 2 | Pedido · i1t_pedido · /api/pedidos/ |
| I1T_PEDIDO | PedTotImp | N · 14 · 2 | Pedido · i1t_pedido · /api/pedidos/ |
| I1T_PEDIDO | PedEstAct | A · 24 | Pedido · i1t_pedido · /api/pedidos/ |
| I1T_PEDIDO | PedRegIns | A · 35 | Pedido · i1t_pedido · /api/pedidos/ |
| I1T_PEDIDO | PedRegAct | A · 128 | Pedido · i1t_pedido · /api/pedidos/ |
| I1T_PEDIDO_DET | PedDetCod | K · A · 64 | PedidoDetalle · i1t_pedido_det · detalles en /api/pedidos/ |
| I1T_PEDIDO_DET | PedCod | FK · A · 64 | PedidoDetalle · i1t_pedido_det · detalles en /api/pedidos/ |
| I1T_PEDIDO_DET | ArtCod | FK · A · 64 | PedidoDetalle · i1t_pedido_det · detalles en /api/pedidos/ |
| I1T_PEDIDO_DET | DetCan | N · 12 · 2 | PedidoDetalle · i1t_pedido_det · detalles en /api/pedidos/ |
| I1T_PEDIDO_DET | DetPreUni | N · 14 · 2 | PedidoDetalle · i1t_pedido_det · detalles en /api/pedidos/ |
| I1T_PEDIDO_DET | DetSubLin | N · 14 · 2 | PedidoDetalle · i1t_pedido_det · detalles en /api/pedidos/ |
| I1T_PEDIDO_EST_HIS | HisEstCod | K · A · 64 | PedidoHistorial · i1t_pedido_est_his · /api/pedidos/{id}/estados/ |
| I1T_PEDIDO_EST_HIS | PedCod | FK · A · 64 | PedidoHistorial · i1t_pedido_est_his · /api/pedidos/{id}/estados/ |
| I1T_PEDIDO_EST_HIS | HisEstAnt | A · 24 | PedidoHistorial · i1t_pedido_est_his · /api/pedidos/{id}/estados/ |
| I1T_PEDIDO_EST_HIS | HisEstNue | A · 24 | PedidoHistorial · i1t_pedido_est_his · /api/pedidos/{id}/estados/ |
| I1T_PEDIDO_EST_HIS | HisEstMot | A · 500 | PedidoHistorial · i1t_pedido_est_his · /api/pedidos/{id}/estados/ |
| I1T_PEDIDO_EST_HIS | HisRegIns | A · 35 | PedidoHistorial · i1t_pedido_est_his · /api/pedidos/{id}/estados/ |
| I1T_PEDIDO_EST_HIS | HisRegAct | A · 128 | PedidoHistorial · i1t_pedido_est_his · /api/pedidos/{id}/estados/ |
| I1T_REF_EXTERNA | PedCod | K · A · 64 | ReferenciaExterna · i1t_ref_externa · persistencia del flujo |
| I1T_REF_EXTERNA | RefTip | K · A · 32 | ReferenciaExterna · i1t_ref_externa · persistencia del flujo |
| I1T_REF_EXTERNA | RefExt | K · A · 128 | ReferenciaExterna · i1t_ref_externa · persistencia del flujo |
| I1Z_TIPO_DOC_IDENTIDAD | DocIdeTip | K · A · 32 | Código referencial; catálogo físico pendiente |
| I1Z_TIPO_DOC_IDENTIDAD | DocIdeDes | A · 200 | Código referencial; catálogo físico pendiente |
| I1Z_TIPO_DOC_IDENTIDAD | DocIdeEstReg | A · 1 | Código referencial; catálogo físico pendiente |
| I1Z_MONEDA | MonCod | K · A · 3 | Código referencial; catálogo físico pendiente |
| I1Z_MONEDA | MonDes | A · 200 | Código referencial; catálogo físico pendiente |
| I1Z_MONEDA | MonEstReg | A · 1 | Código referencial; catálogo físico pendiente |
| I1Z_MEDIO_PAGO | MedCod | K · A · 32 | Código referencial; catálogo físico pendiente |
| I1Z_MEDIO_PAGO | MedDes | A · 200 | Código referencial; catálogo físico pendiente |
| I1Z_MEDIO_PAGO | MedEstReg | A · 1 | Código referencial; catálogo físico pendiente |
| I1Z_UNIDAD_MEDIDA | UniMedCod | K · A · 16 | Código referencial; catálogo físico pendiente |
| I1Z_UNIDAD_MEDIDA | UniMedDes | A · 200 | Código referencial; catálogo físico pendiente |
| I1Z_UNIDAD_MEDIDA | UniMedEstReg | A · 1 | Código referencial; catálogo físico pendiente |
| I1Z_TIPO_COMPROBANTE | DocTipCod | K · A · 32 | Código referencial; catálogo físico pendiente |
| I1Z_TIPO_COMPROBANTE | DocTipDes | A · 200 | Código referencial; catálogo físico pendiente |
| I1Z_TIPO_COMPROBANTE | DocTipEstReg | A · 1 | Código referencial; catálogo físico pendiente |

Las fechas son DateField y DateTimeField en Django. Los importes del modelo actual usan precisión 12,2 en lugar de 14,2. Cliente usa unicidad de CliDocNum en lugar de la pareja documental. Las referencias a cliente y artículo son códigos consultados por la aplicación. Las líneas e historial sí tienen FK respecto del pedido. La instantánea ArtNom es un campo local adicional. Los catálogos SUNAT permanecen como códigos y no como FK físicas. Véase la [matriz de integración](INTEGRATION_MATRIX.md).


## Implementado en la migración 0003

La observación histórica sobre precisión 12,2 se corrigió para precios,
subtotales, IGV y total. Stock y cantidades conservan precisión 12,2. Se
implementó la unicidad de la pareja DocIdeTip, CliDocNum. Se registra el
usuario autenticado como actor del alta. La validación para factura comprueba
el tipo RUC y la longitud numérica. La verificación tributaria externa y los
catálogos normativos físicos siguen pendientes.
