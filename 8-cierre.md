# Misión 8. Calidad y cierre

**Proyecto:** gestion-proyecto-3 · Comercializadora Tres Mercados\
**Versión:** 1.2 · 7 de diciembre de 2026

## 1. Pruebas por requisito

Cada requisito de `2-alcance.md` se prueba con su criterio «se cumple si…». Las pruebas automáticas están en `flujo/pruebas/test_flujo.py` y corren en el workflow **Pruebas** cada vez que cambia el código. (R) = restricción del proyecto.

| Prueba | Requisito | Datos de entrada | Esperado | Obtenido | Pasa | Cómo se prueba |
|---|---|---|---|---|---|---|
| P1 | RF-01 | lote 1 (tienda JSON + marketplace CSV) | T-1001 a T-1003 y M-5001 a M-5003 registrados | los 6 pedidos registrados | Sí | `test_descuenta_ventas_de_los_dos_canales` |
| P2 | RF-02 | lote 1, y el mismo archivo con otro nombre | AUD-001 queda en 37; FUN-005 no descuenta doble; el archivo repetido no cambia nada | 37; sin doble descuento; archivo marcado como duplicado | Sí | `test_descuenta_ventas_…`, `test_es_idempotente` |
| P3 | RF-03 | 25 ventas de CAR-003 en 7 días | tienda 35, marketplace 33 (colchón de 2) | 35 y 33 | Sí | `test_colchon_solo_en_alta_rotacion_y_alerta_de_sobreventa` |
| P4 | RF-04 | venta de LAM-007 mayor a la existencia | agotado en los 2 canales y aviso de sobreventa | agotado y aviso creado | Sí | misma prueba que P3 |
| P5 | RF-05 | SKU XYZ-999, archivo sin columnas y devolución mayor a lo vendido | los 3 rechazados sin tocar el inventario | rechazados; inventario sin cambio | Sí | `test_rechaza_sku_inexistente_y_archivo_mal_formado`, `test_devolucion_mayor_a_lo_vendido_se_rechaza` |
| P6 | RF-06 (R) | lote 2: devuelve 1 de 2 CAR-003 de M-5001 | 1 pieza regresa al inventario | regresa 1 pieza (CAR-003 de 58 a 59) | Sí | `estado/movimientos.csv`, fila «devolucion» de M-5001 |
| P7 | RF-07 (R) | lote 1: pedidos y pagos | T-1001 espera $1,508.26; M-5001 $949.95; T-1002 diferencia −$3.64 | $1,508.26; $949.95; −$3.64 | Sí | `test_concilia_con_comision_de_cada_canal` |
| P8 | RF-08 | lote 1 con datos fiscales | solicitudes de T-1001 ($1,564.00) y M-5001; T-1003 pendiente por RFC | igual | Sí | `test_solicitud_cfdi_solo_con_datos_validos` |
| P9 | RF-09 (R) | lote 1 y después lote 2; se corre 2 veces | notas de crédito de $599.00 y $249.00, sin repetirse | 2 notas, $599.00 y $249.00 | Sí | `test_nota_de_credito_por_devolucion_parcial_ya_facturada` |
| P10 | RF-10 | corrida del 30 de noviembre | aviso de cierre de mes al contador | aviso creado | Sí | `test_cierre_de_mes_avisa_al_contador` |
| P11 | RF-11 (R) | M-5001 con devolución de 1 cargador | ganancia de CAR-003 en marketplace $41.06 (muestra a mano) | $41.06 | Sí | `test_muestra_calculada_a_mano` |
| P12 | RF-12 | CAB-004 a $49 con guía de $80 | sale en la alerta de no rentables | sale en la alerta | Sí | `test_marca_productos_no_rentables_en_marketplace` |
| P13 | RF-13 | correcciones para T-1003, T-1002, PAS-0099 y cancelar SOL-I-000001 | sale la solicitud de T-1003, T-1002 conciliado con motivo, PAS-0099 descartado, la solicitud nueva sustituye a la cancelada | igual; 5 pruebas | Sí | pruebas 14 a 18 de `test_flujo.py` |
| P14 | RF-14 | fila nueva en `canales.csv` con 12 % + $15 | el canal descuenta inventario, se concilia y sale en rentabilidad | igual | Sí | `test_tercer_canal_solo_con_configuracion` |
| P15 | RNF-01 | lote 1 subido desde la web de GitHub | la cadena 1 → 2 → 3 termina sin corridas manuales | terminó sola ([corrida](https://github.com/Medellin2112/gestion-proyecto-3/actions/runs/46909194248)) | Sí | Actions |
| P16 | RNF-02 | volumen de ~40 pedidos al día | ≤ $600 al mes | $0 | Sí | `3-cronograma.md` |
| P17 | RNF-03 | `movimientos.csv` y `cfdi.csv` del repo | 100 % con archivo de origen | 13 de 13 y 4 de 4 | Sí | revisión de los CSV |
| P18 | RNF-04 | 18 pruebas automáticas | todas pasan | 18 de 18 ([corrida](https://github.com/Medellin2112/gestion-proyecto-3/actions/runs/47146501718)) | Sí | workflow `Pruebas` |

### Muestra calculada a mano (rentabilidad)

Cargador CAR-003 en el marketplace, pedido M-5001 (AUD-001 × 1 a $649 y CAR-003 × 2 a $249; guía $70; sin envío cobrado). El 2 de diciembre se devuelve 1 cargador. Marketplace: 15 % + $25 por pedido, reembolsa la parte porcentual en devoluciones.

| Concepto | Cálculo | Manual | Flujo |
|---|---|---:|---:|
| Ingreso vendido | 2 × 249 / 1.16 | 429.31 | |
| Ingreso devuelto | − 1 × 249 / 1.16 | − 214.66 | |
| **Ingreso neto** | | **214.66** | 214.66 |
| Comisión de la venta | 498 × 0.15 + 25 × 498 / 1,147 | 74.70 + 10.85 = 85.55 | |
| Comisión reembolsada | − 249 × 0.15 | − 37.35 | |
| **Comisión neta** | | **48.20** | 48.20 |
| **Envío neto** | − 70 × 498 / 1,147 | **− 30.39** | − 30.39 |
| **Costo** | (2 − 1) × 95 | **95.00** | 95.00 |
| **Ganancia** | 214.66 − 48.20 − 30.39 − 95.00 | **41.06** (41.07 por redondeo parcial) | 41.06 |

El flujo redondea solo al final (sobre el valor exacto), por eso da 41.06; la diferencia de un centavo del cálculo parcial es de redondeo, no de regla. Diferencias reales: **0**.

### Prueba de aceptación en la nube (7 de diciembre)

1. El docente sube sus archivos a `flujo/entrada/...` desde la web de GitHub.
2. Nadie toca nada. En Actions corren Proceso 1 → Proceso 2 → Proceso 3.
3. Se revisa: `flujo/salida/canales/`, `flujo/salida/cfdi/`, `flujo/salida/reportes/` y los Issues de almacén, contador y dueño.

| Corrida | Fecha y hora | Archivos | Resultado | Liga a la corrida |
|---|---|---|---|---|
| Revisión 1 | 2 dic, 08:59 | lote 1 | Cadena completa en verde; 4 avisos creados | [proceso 1](https://github.com/Medellin2112/gestion-proyecto-3/actions/runs/46909194248) |
| Demostración | 2 dic, 09:17 | lote 2 (devoluciones, pagos, reabasto) | Cadena completa en 38 s; 2 notas de crédito | [proceso 1](https://github.com/Medellin2112/gestion-proyecto-3/actions/runs/46912802106) |
| Aceptación | 7 dic | datos del docente | [ ] | [ ] |

### Lista para la prueba de aceptación (lunes 7, 7:00 a.m.)

**Un día antes:**
- [ ] Actions en verde en los 4 workflows y última corrida programada sin error.
- [ ] `flujo/entrada/` sin archivos pendientes (solo `.gitkeep`).
- [ ] El docente es colaborador del repo.
- [ ] Opcional: reiniciar el estado para que la prueba empiece limpia (ver `flujo/README.md`, “Reiniciar los datos”).

**Durante la prueba:**
- [ ] El docente sube sus archivos a `flujo/entrada/<canal>/`, `pagos/` o `devoluciones/`. Nadie toca nada más.
- [ ] Anotar la hora del commit del docente y la hora en que termina el Proceso 3 (latencia).
- [ ] Revisar `flujo/salida/canales/`: existencias de cada canal, agotados en 0.
- [ ] Revisar `flujo/salida/reportes/conciliacion/`: pagos conciliados con la comisión de cada canal.
- [ ] Revisar `flujo/salida/cfdi/`: solicitudes de CFDI y notas de crédito por devoluciones parciales.
- [ ] Revisar `flujo/salida/reportes/rentabilidad/ultimo.md`: ganancia por producto y canal.
- [ ] Revisar Issues: avisos de almacén, contador y dueño.
- [ ] Copiar las ligas en la tabla de corridas de arriba y llenar el acta de aceptación.

## 2. Indicadores antes y después

«Antes» es cómo trabaja hoy el cliente, a mano (supuestos del cliente, datos inventados). «Después» es lo medido con el flujo.

| Indicador | Antes | Después | Cómo se midió |
|---|---|---|---|
| Tiempo por operación: de la venta a las existencias del otro canal | hasta 1 día (el almacén actualiza una vez al día) | 38 s la cadena completa | [corrida del lote 2](https://github.com/Medellin2112/gestion-proyecto-3/actions/runs/46912802106) |
| Errores: pedidos con pago que no cuadra sin detectar | se revisan a mano, sin lista | 0: el 100 % sale en el reporte con su motivo (T-1002, PAS-0099) | `salida/reportes/conciliacion/` |
| Almacén: sobreventas | sin control (supuesto: varias al mes) | 0 en los lotes 1 y 2; la única venta sin existencia generó aviso | avisos `sobreventa` |
| Contador: ventas facturables sin solicitud al cierre | se arman a mano, 1.5 h al día | 0 con datos completos; la que falla (T-1003) sale con su motivo | `estado/cfdi_pendientes.csv` |
| Dueño: horas para saber la ganancia real por producto y canal | 3 h por semana en hoja de cálculo | 0 h: el reporte llega solo | `salida/reportes/rentabilidad/` |
| Costo mensual de operar | $0 en servicios, pero 76 h de trabajo manual al mes | $0 en servicios | `3-cronograma.md` |

## 3. Retorno de la inversión (ROI)

Horas de trabajo manual que hoy hace la comercializadora (supuestos del cliente, datos inventados) valuadas a $154.39 por hora ([Jooble](https://mx.jooble.org/salary/desarrollador-python), consultado el 1 dic 2026; se usa la misma fuente como referencia de costo por hora administrativo-técnico):

| Tarea manual que desaparece | Horas al mes |
|---|---:|
| Almacén: actualizar existencias del otro canal, 1 h al día | 30 |
| Contador o auxiliar: conciliar pagos y armar datos de facturas, 1.5 h por día hábil | 33 |
| Dueño: armar el reporte de ganancia, 3 h por semana | 13 |
| **Total** | **76 h** |

| Concepto | Monto |
|---|---:|
| Ahorro mensual: 76 h × $154.39 | $11,733.64 |
| Ahorro en el primer año | $140,803.68 |
| Inversión: construcción ($23,925) + operación ($0 × 12) | $23,925.00 |
| **ROI del primer año** = (140,803.68 − 23,925) / 23,925 | **488.5 %** |
| **Recuperación** = 23,925 / 11,733.64 | **2.0 meses** |

Se recalcula con `python herramientas/roi.py`.

No incluye el ahorro por cancelaciones y malas calificaciones evitadas en el marketplace, que haría el ROI mayor.

## 4. Lecciones aprendidas

| Qué pasó | Por qué | Qué haría distinto |
|---|---|---|
| **Estimé mal:** no planeé cómo corregir datos mal capturados (RFC, pago sin pedido) y hubo que agregar el paquete 4.4 (3.2 h) | en el acta supuse que los datos fiscales siempre llegan bien con el pedido | incluir las correcciones en el alcance desde el principio |
| **Riesgo que no vi venir con su peso real:** el horario de GitHub se atrasó horas (R3) | le puse probabilidad 3 y pasó todos los días | darle probabilidad 5 y no prometer horas exactas en el acta sin un disparador externo |
| **Estimé mal:** agregué un sistema web que el acta dejaba fuera y lo tuve que quitar | me salí del alcance sin revisar el acta | revisar cada idea nueva contra «Fuera del alcance» antes de hacerla |
| Hacer primero la ruta crítica (los 3 procesos) | dio margen para el cambio del cliente y el riesgo del docente | igual |
| Dejar las comisiones y el colchón en `flujo/config/` | un cambio del cliente es configuración, no código | igual |
| [lección del cambio que pidió el cliente el 4 dic] | [ ] | [ ] |
| [lección del riesgo que activó el docente] | [ ] | [ ] |

## 5. Acta de aceptación

| Campo | Contenido |
|---|---|
| Proyecto | Automatización de inventario, facturación y rentabilidad multicanal |
| Cliente | Comercializadora Tres Mercados (tienda en línea + marketplace) |
| Consultora | Flujo Claro Consultores |
| Consultor | Jesus Medellin |
| Fecha de la prueba | 7 de diciembre de 2026 |

### Lo entregado

 repositorio `gestion-proyecto-3` con los documentos 1 a 8, el flujo en `/flujo` (código, configuración, diagrama y versiones), los 4 workflows en Actions, 18 pruebas automáticas y el video de 3 minutos.

### Lo pendiente

 timbrado del CFDI ante el SAT y conexión a cuentas reales (fuera del alcance desde el acta). [agrega lo que quede pendiente después de la prueba]

### Criterios cumplidos

| Criterio de aceptación (del acta de constitución) | Cumple | Evidencia |
|---|---|---|
| El flujo corre solo en la nube con datos que no se habían visto | [Sí / No] | [liga a la corrida con los datos del docente] |
| Inventario único sin sobreventas y sincronizado en menos de 30 min | [Sí / No] | `salida/canales/` y hora de la corrida |
| Conciliación al 100 % con la comisión de cada canal y solicitudes de CFDI y nota de crédito | [Sí / No] | `salida/cfdi/` |
| Reporte de rentabilidad con comisión por canal y devoluciones parciales | [Sí / No] | `salida/reportes/rentabilidad/` |
| Costo de operación ≤ $600 MXN al mes | Sí | `3-cronograma.md` |

### Resultado de la prueba de aceptación

**Decisión:** [Aceptado / Aceptado con observaciones / Rechazado]

**Observaciones:** [ ]

| Firma | Nombre | Fecha |
|---|---|---|
| Cliente (docente) | | |
| Consultor | Jesus Medellin | |
