# Plan de cierre técnico

1. Mantener la revisión trazable en CHECKLIST_ERP.md y contrastar las decisiones provisionales con los diccionarios.
2. Verificar recuperación frente a contingencias, proteger operaciones, documentar API y ejecutar pruebas.
3. Reproducir instalación en un clon limpio y comprobar la venta en Edge y la persistencia en PostgreSQL mediante CI.
4. Publicar en la rama de entrega y respetar la revisión obligatoria antes de fusionar a main.

## Validación por roles

1. Repetir los casos de docs/DEMO_API.md con datos ficticios en PostgreSQL.
2. Revisar los ocho pendientes de ROLE_COVERAGE.md y cerrar cada issue con evidencia.
3. Conciliar contratos con los propietarios de los módulos y mantener la simulación identificada.
4. Integrar por PR solo tras CI y aprobación independiente.
