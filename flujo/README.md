# /flujo · Producto (Misión 7)

Los 3 procesos corren en **GitHub Actions** con **Python 3.12** (solo biblioteca estándar). No hay páginas web ni HTML: las entradas y salidas son archivos CSV, JSON y Markdown de este repositorio, y los avisos llegan como *issues* etiquetados para cada interesado. El código de esta carpeta es el mismo que corre en la nube; cada cambio se anota en [`versiones.md`](versiones.md) y se sube con un commit.

| Archivo o carpeta | Qué es |
|---|---|
| [`diagrama.md`](diagrama.md) | Flujo de los 3 procesos en Mermaid: disparadores, pasos, decisiones, paso de datos entre procesos y aviso de cada interesado |
| [`src/`](src/) | Código del flujo (ver abajo) |
| [`../.github/workflows/`](../.github/workflows/) | Los disparadores en la nube: un workflow por proceso y uno de pruebas |
| [`FORMATOS.md`](FORMATOS.md) | Formato de cada entrada: ventas, devoluciones, pagos, ajustes, correcciones y configuración |
| [`DESPLIEGUE.md`](DESPLIEGUE.md) | Cómo ponerlo en la nube en otra cuenta de GitHub en 10 minutos |
| [`config/`](config/) | Comisiones por canal, catálogo, inventario inicial y parámetros. Un cambio del cliente casi siempre es aquí |
| [`entrada/`](entrada/) | Donde llegan los archivos; los ya leídos pasan a `entrada/procesados/` |
| [`estado/`](estado/) | Fuente única de datos: inventario, bitácora, pedidos, pagos, conciliación y CFDI |
| [`salida/`](salida/) | Existencias por canal, solicitudes de CFDI y notas de crédito, reportes y bitácora de avisos |
| [`datos-prueba/`](datos-prueba/) | Datos inventados del caso (lote 1, lote 2 y correcciones), con casos de error y casos que activan las restricciones |
| [`datos-prueba/ensayo-aceptacion/`](datos-prueba/ensayo-aceptacion/LEEME.md) | Ensayo de la prueba de aceptación con datos nuevos guardados como Excel, y lo que debe salir |
| [`pruebas/`](pruebas/) | 18 pruebas automáticas |
| [`video/`](video/) | Video de 3 minutos y su guion |
| [`versiones.md`](versiones.md) | Qué cambió en cada versión (0.0 a 1.4) y por qué |

## Código (`src/`)

| Archivo | Qué hace |
|---|---|
| `proceso1_inventario.py` | Proceso 1: lee ventas de cada canal, devoluciones y ajustes; inventario único, colchón del marketplace, existencias por canal y avisos al almacén |
| `proceso2_pagos_cfdi.py` | Proceso 2: pagos, conciliación con la comisión de cada canal, solicitudes de CFDI y de nota de crédito, reporte diario y cierre de mes |
| `proceso3_rentabilidad.py` | Proceso 3: ganancia real por producto y canal, reporte semanal y productos que dejan de ser rentables |
| `correcciones.py` | Aplica lo que llega a `entrada/correcciones/` (cambio CI-01) |
| `comun.py` | Lectura tolerante de CSV y JSON, rutas, fechas y dinero |
| `avisos.py` | Abre el issue del aviso con su etiqueta y lo anota en `salida/avisos/` |

## Evidencia de que corre solo en la nube

| Fecha | Qué se subió | Resultado | Corrida |
|---|---|---|---|
| 2 dic 2026, 08:59 | Lote 1: ventas de tienda y marketplace y pagos | Cadena 1 → 2 → 3 en verde; 4 avisos | [proceso 1](https://github.com/Medellin2112/gestion-proyecto-3/actions/runs/46909194248) |
| 2 dic 2026, 09:17 | Lote 2: devoluciones parciales, pagos y reabasto | Cadena completa en 38 s; 2 notas de crédito | [proceso 1](https://github.com/Medellin2112/gestion-proyecto-3/actions/runs/46912802106) |
| 2 dic 2026, 09:00 | Pruebas automáticas (versión 1.2) | 12 de 12 en verde | [pruebas](https://github.com/Medellin2112/gestion-proyecto-3/actions/runs/46909393097) |
| 3 dic 2026, 10:05 | Cambio CI-01 (correcciones), versión 1.4 | 18 de 18 en verde | [pruebas](https://github.com/Medellin2112/gestion-proyecto-3/actions/runs/47146501718) |
| 3 al 7 dic 2026 | Nada: corridas programadas | 15 corridas solas, todas en verde, pero GitHub retrasó varias horas el cron (riesgo R3, ver `5-riesgos.md`) | [historial](https://github.com/Medellin2112/gestion-proyecto-3/actions?query=event%3Aschedule) |

## Cómo probarlo

1. Sube un archivo de [`datos-prueba/`](datos-prueba/) a la carpeta del mismo nombre dentro de `flujo/entrada/` (**Add file → Upload files → Commit changes**).
2. No toques nada más. En **Actions** corren `Proceso 1 · Inventario` → `Proceso 2 · Pagos y CFDI` → `Proceso 3 · Rentabilidad`, uno tras otro, en menos de un minuto.
3. Revisa `flujo/salida/` y la pestaña **Issues**.

## Pruebas

```bash
python -m unittest discover -s flujo/pruebas -v
```

18 pruebas cubren los tres procesos, el tercer canal por configuración y las correcciones, con los valores calculados a mano de `8-cierre.md`. Corren solas en Actions cada vez que cambia el código.
