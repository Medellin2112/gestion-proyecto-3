# Versiones del flujo

Cada cambio al flujo se sube a esta carpeta y se anota aquí. El flujo es código en el repo, así que la "exportación" de cada versión es el commit mismo.

| Versión | Fecha | Autor | Qué cambió | Commit |
|---|---|---|---|---|
| 0.0 | 2026-11-30 | Jesus Medellin | Carpeta creada; aún no hay flujo | — |
| 1.0 | 2026-12-01 | Jesus Medellin | Proceso 1 (inventario único, colchón, bitácora, avisos al almacén) con disparador push + cron de 30 min | 9e4de4e |
| 1.1 | 2026-12-01 | Jesus Medellin | Proceso 2 (conciliación con comisión por canal, solicitudes CFDI y notas de crédito, cierre de mes) encadenado al proceso 1 | 2e1bbd9 |
| 1.2 | 2026-12-01 | Jesus Medellin | Proceso 3 (rentabilidad semanal por producto y canal, alerta de productos no rentables) encadenado al proceso 2; 12 pruebas automáticas | 3856829 |
| 1.3 | 2026-12-02 | Jesus Medellin | Canales 100 % por configuración: un canal nuevo es una fila en `canales.csv` y una carpeta en `flujo/entrada/`; prueba 13 | [este commit] |
| 1.4 | 2026-12-03 | Jesus Medellin | Correcciones desde `entrada/correcciones/` (datos fiscales, facturar después, reasignar o descartar pagos, aceptar diferencias, cancelar y regenerar solicitudes); la solicitud regenerada no repite notas de crédito; pruebas 14 a 18 | [este commit] |
