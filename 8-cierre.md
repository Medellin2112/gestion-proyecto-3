# 8. Calidad y cierre

## Pruebas

### Pruebas automáticas

Corren en el workflow **Pruebas** cada vez que cambia el código (`python -m unittest discover -s flujo/pruebas -v`). Cada una arma una carpeta limpia, sube archivos y corre los procesos igual que en la nube.

| # | Prueba | Requisito | Resultado esperado | Estado |
|---|---|---|---|---|
| 1 | `test_descuenta_ventas_de_los_dos_canales` | RF-01, RF-02, RF-03 | AUD-001 queda en 37 (40 − 2 tienda − 1 marketplace); fila duplicada no cuenta | ✅ |
| 2 | `test_rechaza_sku_inexistente_y_archivo_mal_formado` | RF-06 | SKU XYZ-999 rechazado; archivo sin columnas va a `rechazados/` | ✅ |
| 3 | `test_es_idempotente` | RF-05 | el mismo archivo con otro nombre no vuelve a descontar | ✅ |
| 4 | `test_colchon_solo_en_alta_rotacion_y_alerta_de_sobreventa` | RF-03, RF-04 | CAR-003 (25 ventas en 7 días): tienda 35, marketplace 33; LAM-007 agotado y aviso de sobreventa | ✅ |
| 5 | `test_devolucion_mayor_a_lo_vendido_se_rechaza` | RF-06, RF-07 | no se aplica; queda en rechazos | ✅ |
| 6 | `test_concilia_con_comision_de_cada_canal` | RF-08 | T-1001 espera $1,508.26; M-5001 espera $949.95; T-1002 con diferencia | ✅ |
| 7 | `test_solicitud_cfdi_solo_con_datos_validos` | RF-09 | solicitudes para T-1001 y M-5001; T-1003 pendiente por RFC | ✅ |
| 8 | `test_nota_de_credito_por_devolucion_parcial_ya_facturada` | RF-10 | notas de $599.00 y $249.00, sin duplicarse al correr otra vez | ✅ |
| 9 | `test_devolucion_antes_de_facturar_sale_neta` | RF-09, RF-07 | la solicitud sale por 2 cables, total $1,475.00 | ✅ |
| 10 | `test_cierre_de_mes_avisa_al_contador` | RF-11 | el 30 de noviembre se manda la lista al contador | ✅ |
| 11 | `test_muestra_calculada_a_mano` | RF-12, RNF-05 | 0 diferencias contra la muestra de abajo | ✅ |
| 12 | `test_marca_productos_no_rentables_en_marketplace` | RF-13 | CAB-004 vendido a $49 con guía de $80 aparece en la alerta | ✅ |
| 13 | `test_tercer_canal_solo_con_configuracion` | RF-14 | un canal nuevo en `canales.csv` descuenta inventario, se concilia con su comisión (12 % + $15) y aparece en rentabilidad | ✅ |
| 14 | `test_reasigna_y_descarta_pagos_y_acepta_diferencia` | RF-15 | T-1002 queda conciliado con su motivo; PAS-0099 descartado; reasignar a un pedido inexistente se rechaza sin tocar nada | ✅ |
| 15 | `test_corrige_rfc_y_crea_la_factura_pendiente` | RF-15, RF-09 | con el RFC corregido sale la solicitud de T-1003 y no quedan pendientes | ✅ |
| 16 | `test_factura_de_un_pedido_que_no_la_pidio` | RF-15 | T-1002 obtiene su solicitud; M-5002 espera su pago; un RFC inválido se rechaza | ✅ |
| 17 | `test_cancela_y_vuelve_a_generar_con_otro_rfc` | RF-15, RF-10 | la solicitud vieja queda cancelada y la nueva la sustituye (relación 04) | ✅ |
| 18 | `test_cancelar_sola_espera_los_datos_nuevos` | RF-15 | cancelar sin datos nuevos deja el pedido pendiente hasta que llegan | ✅ |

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

## Indicadores

| Indicador | Meta (acta) | Cómo se mide | Resultado |
|---|---|---|---|
| **Latencia de sincronización** | < 30 min | hora del commit del archivo vs. commit `proceso1:` | [min, de la corrida de aceptación] |
| **Pagos conciliados** | 100 % revisados cada día (programado 07:00) | `salida/reportes/conciliacion/AAAA-MM-DD.md` | 100 % de pedidos revisados en cada corrida; los que no cuadran salen listados con su motivo. La hora real del cron varió por R3 |
| **Ventas facturables con solicitud** | 100 % de las que traen datos completos | `estado/cfdi.csv` vs. `estado/cfdi_pendientes.csv` | 100 % en datos de prueba (T-1003 queda pendiente por RFC inválido, como debe) |
| **Diferencias en rentabilidad** | 0 | prueba 11 | 0 |
| **Costo mensual de operación** | ≤ $600 MXN | `3-cronograma.md` | $0 |
| **Sobreventas en datos de prueba** | 0 | avisos `sobreventa` | 0 en los lotes 1 y 2 |

## Retorno de la inversión (ROI)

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

No incluye el ahorro por cancelaciones y malas calificaciones evitadas en el marketplace, que haría el ROI mayor.

## Lecciones aprendidas

| Qué pasó | Lección | Qué haría igual o distinto |
|---|---|---|
| Se construyó el producto antes que los documentos con holgura | Atacar la ruta crítica primero dejó margen para el cambio del cliente y el riesgo del docente | Igual |
| Las comisiones y el colchón quedaron en archivos de configuración | Un cambio del cliente se vuelve configuración y no código | Igual; también movería los alias de columnas a `config/` |
| Las pruebas automáticas usan valores calculados a mano | Detectan cualquier cambio que rompa una regla de negocio antes de subirlo | Igual; agregaría una prueba por cada riesgo activado |
| Cada proceso escribe sus propios archivos | Evita choques de commits entre workflows | Igual |
| El cron de GitHub se retrasó horas del 3 al 7 dic (R3) | Usar push como disparador principal y cron solo de respaldo fue lo que mantuvo la latencia bajo 30 min | Distinto: para horarios exactos agregaría un disparador externo desde el inicio |
| Un RFC mal escrito o un pago sin pedido no tenían forma de corregirse sin editar el estado | Toda corrección debe entrar como dato, igual que las ventas, para no romper la trazabilidad | Distinto: incluir las correcciones (RF-15) en la línea base desde el acta |
| Los canales quedaron 100 % en configuración antes de la Revisión 2 | El cambio más probable del cliente (tercer canal) se resolvió sin tocar código y con una prueba que ya existía | Igual: anticipar el cambio probable y dejarlo probado |
| [lección del cambio real que pidió el cliente el 4 dic] | [ ] | [ ] |
| [lección del riesgo que activó el docente] | [ ] | [ ] |

## Acta de aceptación

| Campo | Contenido |
|---|---|
| Proyecto | Automatización de inventario, facturación y rentabilidad multicanal |
| Cliente | Comercializadora Tres Mercados (tienda en línea + marketplace) |
| Consultora | Flujo Claro Consultores |
| Consultor | Jesus Medellin |
| Fecha de la prueba | 7 de diciembre de 2026 |
| Entregables | Repositorio `gestion-proyecto-3`: documentos 1 a 8, flujo en `/flujo`, tablero y video |

| Criterio de aceptación (del acta de constitución) | Cumple | Evidencia |
|---|---|---|
| El flujo corre solo en la nube con datos no vistos | [Sí / No] | [liga a la corrida] |
| Inventario único sin sobreventas y sincronizado < 30 min | [Sí / No] | `salida/canales/` |
| Conciliación al 100 % y solicitudes de CFDI y nota de crédito | [Sí / No] | `salida/cfdi/` |
| Reporte de rentabilidad con comisión por canal y devoluciones parciales | [Sí / No] | `salida/reportes/rentabilidad/` |
| Costo de operación ≤ $600 MXN al mes | Sí | `3-cronograma.md` |

**Decisión:** [Aceptado / Aceptado con observaciones / Rechazado]

**Observaciones:** [ ]

| Firma | Nombre | Fecha |
|---|---|---|
| Cliente (dueño) | | |
| Consultor | Jesus Medellin | |
