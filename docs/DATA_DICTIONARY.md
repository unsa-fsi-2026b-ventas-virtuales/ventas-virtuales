# Diccionarios

Identificados por metadatos: 3 Control de Asistencia, 4 título genérico, 5 Almacén, 6 Ventas Físicas, 7 Distribución, 8 Motor Contable, 9 Módulo III actualizado. Los documentos 1 y 2 son archivos Office. El análisis de celdas y la conciliación quedan pendientes.

| Modelo revisado | Tabla de la migración inicial | API |
|---|---|---|
| Pedido | i1t_pedido | /api/pedidos/ |
| PedidoDetalle | i1t_pedido_det | detalles del pedido |
| PedidoHistorial | i1t_pedido_est_his | /api/pedidos/{id}/estados/ |
| Articulo | i1m_articulo | /api/articulos/ |
| Cliente | i1m_cliente | /api/clientes/ |
## Contraste con el documento 4

El documento 4 se identificó por el encabezado de Sistemas como ERP Ingresos, módulo 1 Ventas Virtuales. Se consultaron sus siete pestañas. Los documentos 3, 5, 6, 7, 8 y 9 también devolvieron datos en sus pestañas disponibles, con una lectura inicial de hasta 75 filas por pestaña. Esta lectura es parcial para las tablas más extensas.

| Regla o entidad fuente | Implementación y diferencia |
|---|---|
| RE_PedAltaAtom, RE_PedAltaIdem | Pedido, detalle e historial inicial se registran en una transacción. PedSolCod es único. Un reintento equivalente devuelve el pedido registrado. |
| RE_DetConcur, RE_ArtStock | La API descuenta existencias locales con un UPDATE condicionado en la transacción. La reserva con Almacén y la prueba de concurrencia siguen pendientes. |
| RE_DetUnicoArt | El alta agrupa cantidades por ArtCod. Falta restricción física para escrituras directas y revisión del histórico. |
| RE_DetPreCong, RE_PedTotCuadre | La API conserva precio y nombre del catálogo y calcula los importes. El modelo usa NUMERIC(12,2), mientras el diccionario indica NUMERIC(14,2) para totales. Revisar migración de precisión. |
| RE_CliIdUni | La BD actual impone unicidad solo a CliDocNum. El diccionario especifica unicidad compuesta (DocIdeTip, CliDocNum). |
| RE_PedEstDom | El modelo conserva los seis estados del diccionario. Falta condicionar las transiciones a confirmaciones verificables y permisos. |
| I1T_REF_EXTERNA | Tabla ausente. El diccionario exige clave compuesta (PedCod, RefTip, RefExt) para enlazar Almacén, Caja, Comprobantes y Distribución. |
| I1Z_TIPO_DOC_IDENTIDAD, I1Z_MONEDA, I1Z_MEDIO_PAGO, I1Z_UNIDAD_MEDIDA, I1Z_TIPO_COMPROBANTE | Los códigos existen como atributos de texto. Las tablas referenciales y sus controles de habilitación quedan pendientes. |

Fuente principal: https://docs.google.com/spreadsheets/d/1W-sFQmS-3j7Y5yrP8Ua0MYHz_f7Xv55cTntWwpw4Nwk/edit
