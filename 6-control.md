# Misión 6. Control y cambios

**Proyecto:** gestion-proyecto-3 · Comercializadora Tres Mercados\
**Versión:** 1.2 · 7 de diciembre de 2026

## 1. Tablero

El trabajo se organiza en GitHub Projects ([liga al tablero]): un issue por paquete de la EDT ([issues #22 a #42](https://github.com/Medellin2112/gestion-proyecto-3/issues?q=label%3Apaquete-edt), etiqueta `paquete-edt`), con responsable, estimación (horas Esperadas del PERT), hito (Revisión 1, Revisión 2 o Entrega) y el campo **Horas reales**, que se llena al cerrar el paquete.

Los números de esta misión se recalculan con `python herramientas/valor_ganado.py`, que lee `herramientas/paquetes.csv`. Ahí se anotan las horas reales de cada paquete.

## 2. Línea base

- **BAC** (presupuesto al terminar): 87.0 h × $250 = **$21,750 MXN** (ver `3-cronograma.md`).
- Valor planeado acumulado por día (PV), según el Gantt:

| Corte | Paquetes planeados terminados | PV (h) | PV (MXN) |
|---|---|---:|---:|
| 30 nov | 1.1, 1.2 | 6.4 | $1,600 |
| 1 dic | + 1.3, 2.1, 2.2, 3.1, 3.2 | 30.6 | $7,650 |
| 2 dic (Rev 1) | + 1.4, 3.3, 3.4 | 41.1 | $10,275 |
| 3 dic | + 4.1, 4.2 | 54.6 | $13,650 |
| 4 dic (Rev 2) | + 4.3, 5.1, 1.5 | 67.2 | $16,800 |
| 5 dic | + 5.2, 6.1 | 76.6 | $19,150 |
| 6 dic | + 6.2, 6.3, 1.6 | 87.0 | $21,750 |

### Cómo se calcula

- **VG** (valor ganado) = horas Esperadas de los paquetes **terminados** (issue cerrado) × $250. Regla 0/100: un paquete no suma nada hasta que se cierra.
- **CR** (costo real) = suma del campo **Horas reales** de los issues × $250.
- **SPI** = VG / VP (≥ 1: adelantado). **CPI** = VG / CR (≥ 1: bajo presupuesto).
- **EAC** = BAC / CPI. **ETC** = EAC − CR. **VAC** = BAC − EAC.

## 3. Valor ganado por revisión

VG = horas Esperadas de los paquetes terminados (issue cerrado) × $250. CR = horas reales anotadas en los issues × $250. Los paquetes terminados salen de los issues cerrados y de los commits del repositorio.

| Fecha | VP (valor planeado) | VG (valor ganado) | CR (costo real) | SPI = VG / VP | CPI = VG / CR | Qué hacemos |
|---|---|---|---|---:|---:|---|
| Revisión 0 · 30 nov | 6.4 h = $1,600 | [6.4 h si el acta y el alcance quedaron ese día] | [ ] h | [ ] | [ ] | [ ] |
| Revisión 1 · 2 dic | 41.1 h = $10,275 | 76.4 h = $19,100 | [ ] h | 1.86 | [ ] | Vamos adelantados porque se hizo primero la ruta crítica (los 3 procesos). Usar el tiempo que sobra en la gestión (1.5, 1.6) y en el video (6.3) |
| Revisión 2 · 4 dic | 67.2 h = $16,800 | 79.6 h = $19,900 | [ ] h | 1.18 | [ ] | Seguimos adelantados. Responder la solicitud del cliente (SC-01) con la reserva; el cambio CI-01 ya gastó $800 de ella |
| Entrega · 7 dic | 87.0 h = $21,750 | [79.6 h + 3.2 h si se registró SC-01 + 4.2 h tras la aceptación] | [ ] h | [ ] | [ ] | [ ] |

Paquetes terminados en cada corte:
- **Revisión 1:** todos menos 1.5, 1.6 y 6.3 (los 3 procesos y sus pruebas quedaron el 1 de diciembre).
- **Revisión 2:** se suma 6.3 (video, subido el 2 de diciembre). Faltan 1.5 (solicitud SC-01) y 1.6 (aceptación del 7 de diciembre). El paquete 4.4 del cambio CI-01 no suma al VG porque no está en la línea base: se controla contra la reserva.

> Para llenar CR: suma el campo **Horas reales** de los issues cerrados hasta esa fecha. Ejemplo: si en la Revisión 2 llevas 30 h reales, CPI = 79.6 / 30 = 2.65.

## 4. Solicitudes de cambio

### Respuestas preparadas para los cambios más probables

Para que el 4 de diciembre la solicitud de cambio se responda en minutos. Cuando el cliente pida el cambio, copia la fila que corresponda a la solicitud SC-01 de abajo.

| Cambio probable | Qué se hace | Archivo | Horas | Costo | Ya probado |
|---|---|---|---:|---:|---|
| **Vender en un tercer canal** | Agregar una fila en `canales.csv` (comisión, cuota, si usa colchón) y crear la carpeta `flujo/entrada/<canal>/`. El inventario, la conciliación y la rentabilidad lo toman solos. | `flujo/config/canales.csv` | 1.0 | $250 | Sí: `test_tercer_canal_solo_con_configuracion` |
| **Cambia la comisión de un canal** | Editar `comision_pct` o `cuota_fija_pedido` | `flujo/config/canales.csv` | 0.5 | $125 | Sí: comisiones solo se leen de configuración |
| **Colchón de stock distinto o umbral de alta rotación** | Editar `colchon_marketplace_piezas` o `umbral_alta_rotacion_ventas_dia` | `flujo/config/parametros.json` | 0.5 | $125 | Sí: `test_colchon_solo_en_alta_rotacion...` |
| **Alerta de stock bajo con otro mínimo por producto** | Editar `punto_reorden` del producto | `flujo/config/productos.csv` | 0.5 | $125 | Sí: aviso `stock` |
| **Reporte de rentabilidad diario en vez de semanal** | Cambiar el cron del proceso 3 a `0 14 * * *` y en `proceso3_rentabilidad.py` usar el día anterior en modo programado | `.github/workflows/proceso3-rentabilidad.yml` | 2.0 | $500 | Por probar |
| **Conciliación a otra hora** | Cambiar el cron del proceso 2 (hora CDMX + 6 = UTC) | `.github/workflows/proceso2-pagos-cfdi.yml` | 0.5 | $125 | — |
| **Avisos por correo a una dirección fija** | Suscribir esa cuenta de GitHub al repositorio (Watch → All activity) o agregarla como colaboradora | Configuración del repo | 0.5 | $125 | — |

Después del cambio CI-01 la reserva queda en $1,375 (5.5 h); cualquiera de estos cambios cabe en ella. Ninguno cambia el costo de operación ($0).

### SC-01: cambio pedido por el cliente

> Se llena el 4 de diciembre con el cambio que pida el cliente. Abajo va el formato, ya ejemplificado con el cambio más probable (tercer canal) para mostrar cómo se evalúa.

| Campo | Contenido |
|---|---|
| Folio | SC-01 |
| Fecha | 2026-12-04 |
| Solicitante | Dueño de la comercializadora |
| Descripción | [cambio pedido por el cliente; ejemplo: vender también en un segundo marketplace con comisión de 12 % + $15 por pedido] |
| Justificación | [ejemplo: el dueño quiere probar un canal con menor comisión] |
| Impacto en alcance | [ejemplo: nueva fila en `config/canales.csv` y carpeta `flujo/entrada/marketplace2/`; RF-14 pasa de Podría a Debe] |
| Impacto en tiempo | [ejemplo: +2 h (configuración, 1 prueba nueva, documentación)] |
| Impacto en costo | [ejemplo: +2 h × $250 = $500, se cubre con la reserva de contingencia de $2,175] |
| Impacto en riesgos | [ejemplo: R2 sube porque llega un formato nuevo] |
| Impacto en costo de operación | [ejemplo: $0, el volumen sigue en el plan gratuito] |
| Alternativas | [ejemplo: 1) agregarlo ya por configuración; 2) dejarlo para una fase 2; 3) no hacerlo] |
| Recomendación | [ejemplo: opción 1, porque cuesta 2 h y ya está probado] |
| Decisión | [Aprobada / Rechazada / Diferida] |
| Aprobó | [Dueño] · Fecha: [ ] |
| Registro | issue `SC-01` en el tablero y versión nueva en `flujo/VERSIONES.md` |

### CI-01: correcciones sin editar el estado (aprobado)

| Campo | Contenido |
|---|---|
| Folio | CI-01 (cambio interno, no lo pidió el cliente) |
| Fecha | 2026-12-03 |
| Solicitante | Consultor, a partir del riesgo R5 y R6 detectado el 2 dic (`5-riesgos.md`, Seguimiento) |
| Descripción | Carpeta `flujo/entrada/correcciones/` para corregir datos fiscales, facturar un pedido después de la venta, reasignar o descartar pagos, aceptar diferencias y cancelar y regenerar solicitudes de CFDI |
| Justificación | Sin esto, un RFC mal escrito o un pago sin pedido solo se arreglaba editando `estado/` a mano, lo que rompe la trazabilidad (RNF-03) |
| Impacto en alcance | Nuevo RF-13 (Debería) y paquete 4.4 en la EDT |
| Impacto en tiempo | +3.2 h estimadas (PERT 2 / 3 / 5); no mueve la entrega, 4.4 no está en la ruta crítica |
| Impacto en costo | 3.2 h × $250 = $800 de la reserva de contingencia; quedan $1,375. El precio al cliente no cambia |
| Impacto en riesgos | Bajan R5 y R6: ya tienen respuesta sin intervención en `estado/` |
| Impacto en costo de operación | $0 |
| Alternativas | 1) seguir editando `estado/` a mano; 2) pedir al cliente que vuelva a mandar el pedido completo; 3) carpeta de correcciones |
| Recomendación | Opción 3: es la única que deja registro de cada corrección y no requiere tocar el estado |
| Decisión | Aprobado por el consultor el 3 dic |
| Registro | `flujo/VERSIONES.md` versión 1.4, pruebas 14 a 18 |
| Se actualizó | EDT (paquete 4.4 en `2-alcance.md`), cronograma (`3-cronograma.md`, paquete agregado y Gantt) y presupuesto (reserva de $2,175 a $1,375) |

### Registro de cambios

| Folio | Fecha | Cambio | Decisión | Horas | Versión del flujo |
|---|---|---|---|---:|---|
| CI-01 | 2026-12-03 | Correcciones desde `flujo/entrada/correcciones/` (RF-13, paquete 4.4, pruebas 14 a 18) | Aprobado; $800 de la reserva, sin cambio de precio ni de fecha | 3.2 estimadas · [reales] | 1.4 |
| SC-01 | 2026-12-04 | [ ] | [ ] | [ ] | [ ] |
