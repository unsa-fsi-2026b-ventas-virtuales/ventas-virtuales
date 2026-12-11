# Venta de prueba en Windows

Con una base de demostración migrada, ejecuta .\scripts\seed-demo.ps1 y .\scripts\start.ps1 desde la raíz. Inicia sesión como operador en http://127.0.0.1:5173/ y abre [Swagger](http://127.0.0.1:5173/api/swagger/) en otra pestaña del mismo navegador. En cada operación elige **Try it out** y **Execute**. Usa una base sin cobros previos para reproducir los totales. La semilla crea un pedido pendiente.

1. Consulta GET /api/articulos/?search=ART-001 y GET /api/clientes/?search=CLI-001. Verifica precio 50 y al menos dos unidades libres.
2. Ejecuta POST /api/pedidos/ con este cuerpo. Cambia el token para cada compra nueva. Repetirlo sin cambios recupera el mismo pedido.

~~~json
{"PedSolCod":"demo-swagger-01","CliCod":"CLI-001","MonCod":"PEN","MedCod":"TRANSFERENCIA","DocTipCod":"01","PedDirEnt":"Demo Arequipa","detalles":[{"ArtCod":"ART-001","DetCan":"2.00"}]}
~~~

La respuesta 201 incluye este fragmento. Conserva el PedCod generado.

~~~json
{"PedEstAct":"REGISTRADO","PedSubTot":"100.00","PedIgvImp":"18.00","PedTotImp":"118.00"}
~~~

3. En POST /api/pedidos/{codigo}/estados/ sustituye codigo por PedCod. Prueba primero el sobrepago.

~~~json
{"HisEstNue":"PAGADO","Monto":"119.00","RefExt":"DEMO-118-01"}
~~~

Respuesta 400. El pedido sigue registrado.

~~~json
{"Monto":"El pago debe coincidir con el saldo total en PEN."}
~~~

4. Antes de 30 minutos envía por separado los cuatro objetos siguientes, en orden. Cada uno devuelve 200. Usa una referencia de pago distinta para otra venta.

~~~json
{"HisEstNue":"PAGADO","Monto":"118.00","RefExt":"DEMO-118-01"}
~~~
~~~json
{"HisEstNue":"RESERVADO"}
~~~
~~~json
{"HisEstNue":"EN_ENVIO"}
~~~
~~~json
{"HisEstNue":"ENTREGADO"}
~~~

5. Consulta GET /api/pedidos/{codigo}/estados/ y GET /api/indicadores/?estado=ENTREGADO. Espera cinco eventos y, si es la única entrega, este fragmento.

~~~json
{"total":1,"estados":{"ENTREGADO":1},"ingresos_completados":"118.00"}
~~~

La reserva temporal descuenta stock al registrar el pedido. RESERVADO confirma después del pago y genera el comprobante simulado. El despacho deja la entrega pendiente. El cierre se representa por ENTREGADO. Para un error de stock usa un token nuevo y ART-AGOTADO. Verifica HTTP 400 y ausencia de un pedido adicional.
