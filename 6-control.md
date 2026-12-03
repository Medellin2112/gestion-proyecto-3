# 6. Control: valor ganado y cambios

## Línea base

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

## Cómo se calcula

- **EV** (valor ganado) = suma de las horas TE de los paquetes **terminados** (issue en “Hecho”) × $250.
- **AC** (costo real) = suma del campo **Horas reales** de los issues × $250.
- **SPI** = EV / PV (≥ 1: adelantado). **CPI** = EV / AC (≥ 1: bajo presupuesto).
- **EAC** = BAC / CPI. **ETC** = EAC − AC. **VAC** = BAC − EAC.

## Corte 1: martes 1 de diciembre, fin del día

Paquetes terminados: 1.1, 1.2, 1.3, 2.1, 2.2, 3.1, 3.2, y además adelantados del plan 3.3, 3.4, 1.4, 4.1, 4.2, 4.3, 5.1, 5.2, 6.1 y 6.2 (los tres procesos y sus pruebas quedaron listos el mismo día).

| Indicador | Valor |
|---|---:|
| PV | 30.6 h = $7,650 |
| EV | 76.4 h = $19,100 |
| AC | **[suma de horas reales del tablero]** h |
| SPI = EV / PV | **2.50** (muy adelantado) |
| CPI = EV / AC | **[EV ÷ AC]** |
| EAC = BAC / CPI | **[ ]** |

> Para llenar AC: en el tablero suma la columna **Horas reales** de todos los issues al cierre del día. Con ese número completa CPI y EAC. Ejemplo: si AC = 20 h, CPI = 76.4 / 20 = 3.82 y EAC = 87 / 3.82 = 22.8 h.

**Interpretación:** el proyecto va adelantado porque se priorizó el producto (ruta crítica) antes que los documentos con holgura. Lo que queda (1.5, 1.6, 6.3) no está en riesgo; la reserva de contingencia se guarda para el cambio del cliente de la Revisión 2 y el riesgo que active el docente.

## Corte 2: viernes 4 de diciembre (Revisión 2)

| Indicador | Valor |
|---|---:|
| PV | 67.2 h = $16,800 |
| EV | [ ] |
| AC | [ ] |
| SPI / CPI | [ ] / [ ] |

## Respuestas preparadas para los cambios más probables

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

Todos caben en la reserva de contingencia ($2,175 = 8.7 h). Ninguno cambia el costo de operación ($0).

## Solicitud de cambio

> Se llena el 4 de diciembre con el cambio que pida el cliente. Abajo va el formato, ya ejemplificado con el cambio más probable (tercer canal) para mostrar cómo se evalúa.

| Campo | Contenido |
|---|---|
| Folio | SC-01 |
| Fecha | 2026-12-04 |
| Solicitante | Dueño de la comercializadora |
| Descripción | [cambio pedido por el cliente; ejemplo: vender también en un segundo marketplace con comisión de 12 % + $15 por pedido] |
| Justificación | [ejemplo: el dueño quiere probar un canal con menor comisión] |
| Impacto en alcance | [ejemplo: nueva fila en `config/canales.csv` y carpeta `flujo/entrada/marketplace2/`; RF-14 pasa de Could a Must] |
| Impacto en tiempo | [ejemplo: +2 h (configuración, 1 prueba nueva, documentación)] |
| Impacto en costo | [ejemplo: +2 h × $250 = $500, se cubre con la reserva de contingencia de $2,175] |
| Impacto en riesgos | [ejemplo: R2 sube porque llega un formato nuevo] |
| Impacto en operación | [ejemplo: $0, el volumen sigue en el plan gratuito] |
| Decisión | [Aprobada / Rechazada / Diferida] |
| Aprobó | [Dueño] · Fecha: [ ] |
| Registro | issue `SC-01` en el tablero y versión nueva en `flujo/VERSIONES.md` |

## Registro de cambios

| Folio | Fecha | Cambio | Decisión | Horas | Versión del flujo |
|---|---|---|---|---:|---|
| CI-01 | 2026-12-03 | Mejora interna: correcciones desde `flujo/entrada/correcciones/` (datos fiscales, facturar después, reasignar o descartar pagos, aceptar diferencias, cancelar y regenerar solicitudes). Nuevo RF-15 y 5 pruebas. | Aprobado por el equipo; no cambia costo para el cliente ni la fecha de entrega | [anota tus horas reales] | 1.4 |
| SC-01 | 2026-12-04 | [ ] | [ ] | [ ] | [ ] |
