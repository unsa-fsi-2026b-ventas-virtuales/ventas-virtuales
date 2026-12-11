# Checklist técnico del ERP Ventas Virtuales

El listado externo de 26 áreas mencionado en el encargo todavía está pendiente de recepción. Esta matriz provisional desglosa los requisitos adjuntos y conserva las diferencias que necesitan confirmación de los equipos propietarios.

| Área | Estado | Evidencia o brecha, archivos y siguiente acción |
|---|---|---|
| 1. Entorno Windows | COMPLETADO Y VERIFICADO | scripts/setup.ps1 y scripts/test.ps1. Instalación y pruebas desde PowerShell. |
| 2. Configuración y secretos | COMPLETADO Y VERIFICADO | backend/config/settings.py, .env.example y .gitignore. Credenciales locales fuera del repositorio. |
| 3. PostgreSQL y migraciones | COMPLETADO Y VERIFICADO | La CI levanta PostgreSQL 16 y aplica migraciones desde cero. |
| 4. Datos de demostración | COMPLETADO Y VERIFICADO | poblar_datos.py carga datos ficticios y conserva las existencias en una segunda carga. |
| 5. Diccionarios y trazabilidad | PARCIALMENTE IMPLEMENTADO | Prioridad alta. docs/CONCILIACION_DICCIONARIOS.md contrasta las nueve fuentes y el modelo propio. Persisten diferencias de claves, catálogos referenciales y validación conjunta. |
| 6. Catálogo de operador | COMPLETADO Y VERIFICADO | Test de creación, modificación y archivo. Almacén conserva la autoridad en modo real. |
| 7. Vitrina pública | COMPLETADO Y VERIFICADO | Edge y pruebas API verifican catálogo sin sesión ni cantidades exactas. |
| 8. Carrito | COMPLETADO Y VERIFICADO | Edge verifica dos unidades, subtotal, IGV y total; React mantiene el carrito hasta confirmar. |
| 9. Autenticación y CSRF | COMPLETADO Y VERIFICADO | Tests de acceso correcto, denegación sin token y sesión staff. |
| 10. Roles | PARCIALMENTE IMPLEMENTADO | Prioridad media. pedidos/views.py distingue operador y visitante. Definir y acordar permisos separados de Caja, Almacén y Distribución antes de integrar. |
| 11. Clientes | PARCIALMENTE IMPLEMENTADO | Prioridad alta para modo real. Cliente local y unicidad documental verificados. pedidos/models.py requiere reemplazar el maestro de demo por adaptador al maestro compartido. |
| 12. Alta idempotente y transaccional | COMPLETADO Y VERIFICADO | Tests del token reutilizado y rollback cuando falla una línea. |
| 13. Importes y comprobante | COMPLETADO Y VERIFICADO | Django recalcula precios, IGV, total, valida comprobante y persiste precisión decimal. La verificación tributaria remota queda fuera del modo demo. |
| 14. Stock y concurrencia | COMPLETADO Y VERIFICADO | La prueba PostgreSQL compite por la última unidad con dos transacciones. |
| 15. Reserva y vencimiento | COMPLETADO Y VERIFICADO | Caducidad, liberación e idempotencia de la anulación. El comando se puede ejecutar periódicamente según el despliegue. |
| 16. Cobros | COMPLETADO Y VERIFICADO | Demo admite pago único por el saldo, rechaza sobrepago y duplicados y permite simular rechazo. |
| 17. Comprobantes | PARCIALMENTE IMPLEMENTADO | Prioridad alta para modo real. services.py persiste referencia local; falta confirmar contrato de emisión con el equipo propietario. |
| 18. Despacho y entrega | COMPLETADO Y VERIFICADO | Demo conserva referencias e historial y bloquea transiciones prematuras. |
| 19. Cierre de venta | COMPLETADO Y VERIFICADO | La entrega exige pago, comprobante y despacho. No se agrega un estado ajeno al diccionario. |
| 20. Indicadores e historial | COMPLETADO Y VERIFICADO | API y Edge verifican ingreso del caso y trazabilidad; reportes usan datos persistidos. |
| 21. Filtros, CSV y paginación | COMPLETADO Y VERIFICADO | API paginada opcional para artículos, clientes y pedidos. React pagina los pedidos y conserva el filtro. Los indicadores y CSV abarcan el conjunto filtrado. |
| 22. OpenAPI y Swagger | COMPLETADO Y VERIFICADO | /api/swagger/ usa recursos locales y sesión del operador. docs/DEMO_API.md incluye peticiones y respuestas. |
| 23. Integraciones y recuperación | PARCIALMENTE IMPLEMENTADO | Prioridad alta para modo real. Las contingencias locales revierten cambios y permiten reintentar. pedidos/integraciones.py tiene selección explícita, sin conectores remotos ni conciliación entre servicios. |
| 24. Pruebas críticas | COMPLETADO Y VERIFICADO | Django, PostgreSQL CI y flujo de navegador. docs/TEST_REPORT.md recoge resultados y entorno. |
| 25. Compilación y frontend | COMPLETADO Y VERIFICADO | npm run build, pruebas de interfaz en Edge y diseño operativo diferenciado de la vitrina. |
| 26. Git y entrega | BLOQUEADO PARA MAIN | La rama de entrega está publicada. La protección de main exige revisión de otro colaborador. El PR #3 conserva los cambios y la solicitud de revisión. |

Consultar [evidencias por rol](ROLE_COVERAGE.md) y [tablero](docs/CONTROL_PRODUCTO.md).
