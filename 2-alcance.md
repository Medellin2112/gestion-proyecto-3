# Misión 2. Alcance

**Proyecto:** gestion-proyecto-3 · Comercializadora Tres Mercados\
**Versión:** 1.1 · 3 de diciembre de 2026 · línea base con el cambio CI-01 (RF-13, paquete 4.4); cualquier otro cambio pasa por una solicitud en `6-control.md`

## 1. Requisitos funcionales (MoSCoW)

Prioridad MoSCoW: **Debe**, **Debería**, **Podría**, **No esta vez**. Las dos restricciones del proyecto (comisión distinta por canal y devoluciones parciales) son requisitos **Debe** y están marcadas con (R).

Los valores de «se cumple si…» salen de los datos de prueba de `flujo/datos-prueba/` (lote 1 y lote 2). Cada uno se comprueba en `8-cierre.md`.

| ID | Requisito | Prioridad | Se cumple si… | Paquete de la EDT |
|---|---|---|---|---|
| RF-01 | Leer las ventas de la tienda en línea (JSON o CSV) y del marketplace (CSV) que llegan a `flujo/entrada/`. | Debe | con el lote 1 se registran los pedidos T-1001 a T-1003 de la tienda y M-5001 a M-5003 del marketplace; la línea de M-5004 con un SKU que no existe se rechaza (RF-05) | 3.1 |
| RF-02 | Mantener un inventario único: cada venta de cualquier canal descuenta del mismo inventario una sola vez y queda en la bitácora. | Debe | AUD-001 baja de 40 a 37 (2 en la tienda y 1 en el marketplace), la fila repetida de FUN-005 no descuenta dos veces y subir el mismo archivo con otro nombre no cambia nada | 3.2 |
| RF-03 | Publicar las existencias para el otro canal en menos de 30 min, con un colchón de 2 piezas en el marketplace solo para productos de alta rotación. | Debe | el archivo de existencias se actualiza en menos de 30 min desde el commit del archivo de ventas, y CAR-003 (25 ventas en 7 días) queda en 35 para la tienda y 33 para el marketplace | 3.2, 3.3 |
| RF-04 | Marcar agotado en los dos canales cuando la existencia llega a 0 y avisar al almacén de stock bajo y sobreventas. | Debe | LAM-007 sale agotado en los dos archivos de existencias y se abre el aviso de sobreventa para el almacén | 3.4 |
| RF-05 | Rechazar archivos con formato inválido, SKU que no existe o devoluciones mayores a lo vendido, sin aplicarlos a medias. | Debería | el SKU XYZ-999 y una devolución mayor a lo vendido quedan en `rechazos.csv`, un archivo sin columnas va a `entrada/rechazados/` y el inventario no cambia | 3.1 |
| RF-06 | (R) Registrar una devolución parcial por línea de pedido: la pieza regresa al inventario. | Debe | la devolución de 1 de los 2 cargadores CAR-003 del pedido M-5001 regresa 1 pieza al inventario | 3.2 |
| RF-07 | (R) Conciliar cada día los pagos contra los pedidos con la comisión de cada canal. | Debe | se espera $1,508.26 de T-1001 (tienda: 3.6 % + $3) y $949.95 de M-5001 (marketplace: 15 % + $25), y T-1002 sale con diferencia de −$3.64 | 4.1 |
| RF-08 | Generar la solicitud de CFDI 4.0 de cada pedido conciliado que pidió factura y tiene datos fiscales válidos; los demás quedan listados con su motivo. | Debe | salen las solicitudes de T-1001 ($1,564.00) y M-5001, y T-1003 queda pendiente por RFC inválido | 4.2 |
| RF-09 | (R) Generar la solicitud de nota de crédito por cada devolución parcial de un pedido ya facturado, sin repetirla. | Debe | salen notas de crédito de $599.00 (T-1001) y $249.00 (M-5001) y al correr otra vez siguen siendo 2 | 4.2 |
| RF-10 | El último día del mes, mandar al contador la lista de ventas facturables sin solicitud. | Debería | el 30 de noviembre se abre el aviso de cierre de mes para el contador con la lista | 4.3 |
| RF-11 | (R) Cada lunes, calcular la ganancia real por producto y canal con comisiones, envíos y devoluciones parciales en la semana en que ocurren. | Debe | CAR-003 en el marketplace da $41.06, igual que el cálculo a mano de `8-cierre.md` | 5.1 |
| RF-12 | Avisar al dueño qué productos dejan de ser rentables en el marketplace (margen menor a 10 %). | Debería | CAB-004 vendido a $49 con guía de $80 aparece en la alerta del dueño | 5.2 |
| RF-13 | Corregir datos ya cargados con un archivo en `flujo/entrada/correcciones/` (datos fiscales, pagos, diferencias, cancelar solicitudes), sin editar `estado/` a mano. Entró por el cambio CI-01. | Debería | con el RFC corregido de T-1003 sale su solicitud, el pago PAS-0099 descartado deja de salir como pago sin pedido y cada corrección queda en `correcciones.csv` | 4.4 |
| RF-14 | Agregar un canal de venta solo con configuración, sin cambiar código. | Podría | con una fila nueva en `canales.csv` (12 % + $15) el canal nuevo descuenta inventario, se concilia y sale en el reporte de rentabilidad | 2.2 |

**No esta vez:** timbrar el CFDI ante el SAT, conectarse a cuentas reales del banco o del marketplace, y cualquier página o panel web (ver «Fuera del alcance» en `1-acta.md`).

## 2. Requisitos no funcionales

| ID | Requisito | Prioridad | Se cumple si… | Paquete de la EDT |
|---|---|---|---|---|
| RNF-01 | Autonomía: los 3 procesos corren en la nube sin que nadie escriba ni presione nada. | Debe | en Actions, desde el commit del archivo hasta el final del proceso 3, no hay ninguna corrida manual | 3.3 |
| RNF-02 | Costo de operación dentro del presupuesto del cliente. | Debe | el costo mensual calculado en `3-cronograma.md` es menor o igual a $600 MXN | 2.1 |
| RNF-03 | Trazabilidad: cada movimiento de inventario y cada solicitud de CFDI dice de qué archivo salió. | Debe | el 100 % de las filas de `movimientos.csv` y `cfdi.csv` tienen la columna `archivo` llena | 3.2, 4.2 |
| RNF-04 | Exactitud: el flujo da lo mismo que el cálculo a mano. | Debe | las pruebas automáticas pasan y la muestra a mano tiene 0 diferencias | 6.1 |

## 3. EDT (estructura de desglose del trabajo)

Ningún paquete pasa de 8 horas. Las horas de cada paquete son el tiempo esperado TE del PERT de `3-cronograma.md`, y suman las **87.0 h** de la línea base. Cada paquete es un issue del tablero con su estimación (#22 a #42, etiqueta `paquete-edt`). El paquete 4.4 entró después por el cambio CI-01 (ver `6-control.md`) y se paga con la reserva de contingencia, por eso no suma a la línea base.

```mermaid
flowchart TD
    P["Automatización multicanal<br/>Comercializadora Tres Mercados<br/>87.0 h línea base + 3.2 h del cambio CI-01"]
    P --> G["1. Gestión"]
    P --> D["2. Diseño"]
    P --> P1["3. Proceso 1: Inventario"]
    P --> P2["4. Proceso 2: Pagos y CFDI"]
    P --> P3["5. Proceso 3: Rentabilidad"]
    P --> Q["6. Calidad y entrega"]
    G --> G1["1.1 Acta e interesados · 3.2 h"]
    G --> G2["1.2 Requisitos y EDT · 3.2 h"]
    G --> G3["1.3 PERT, Gantt y presupuestos · 4.2 h"]
    G --> G4["1.4 Registro de riesgos · 3.0 h"]
    G --> G5["1.5 Valor ganado y cambio · 3.2 h"]
    G --> G6["1.6 Cierre y acta de aceptación · 4.2 h"]
    D --> D1["2.1 Herramientas y arquitectura · 4.3 h"]
    D --> D2["2.2 Modelo de datos y formatos · 3.2 h"]
    P1 --> A1["3.1 Lectura y normalización · 6.2 h"]
    P1 --> A2["3.2 Inventario único y publicación · 6.3 h"]
    P1 --> A3["3.3 Disparador en la nube · 4.3 h"]
    P1 --> A4["3.4 Avisos al almacén · 3.2 h"]
    P2 --> B1["4.1 Pagos y conciliación · 6.2 h"]
    P2 --> B2["4.2 CFDI y notas de crédito · 7.3 h"]
    P2 --> B3["4.3 Reporte diario y cierre · 3.2 h"]
    P2 --> B4["4.4 Correcciones (cambio CI-01) · 3.2 h"]
    P3 --> C1["5.1 Cálculo de rentabilidad · 6.2 h"]
    P3 --> C2["5.2 Reporte y alertas · 3.2 h"]
    Q --> Q1["6.1 Datos y pruebas · 6.2 h"]
    Q --> Q2["6.2 Documentación y versiones · 3.0 h"]
    Q --> Q3["6.3 Video de 3 min · 3.2 h"]
```

### Diccionario de la EDT

| Paquete | Entregable | Criterio de terminado |
|---|---|---|
| 1.1 | `1-acta.md` | objetivos medibles, matriz de interesados, conflicto resuelto |
| 1.2 | `2-alcance.md` | 14 RF y 4 RNF con criterio «se cumple si…», EDT ≤ 8 h por paquete |
| 1.3 | `3-cronograma.md` | PERT, ruta crítica, Gantt, presupuestos con fuente |
| 1.4 | `5-riesgos.md` | ≥ 8 riesgos, top 4 con respuesta |
| 1.5 | `6-control.md` | SPI, CPI y solicitud de cambio |
| 1.6 | `8-cierre.md` | pruebas, 4 indicadores, ROI, lecciones, acta firmable |
| 2.1 | `4-herramientas.md` | 4 herramientas con fuente, ficha, arquitectura, 4 decisiones |
| 2.2 | `flujo/config/`, `flujo/README.md` | formatos de entrada y salida documentados |
| 3.1–3.4 | `flujo/src/proceso1_inventario.py`, workflow del proceso 1 | pruebas del proceso 1 en verde y corrida en Actions |
| 4.1–4.3 | `flujo/src/proceso2_pagos_cfdi.py`, workflow del proceso 2 | pruebas del proceso 2 en verde |
| 4.4 | `flujo/src/correcciones.py`, carpeta `flujo/entrada/correcciones/` | RF-13 pasa sus pruebas (cambio CI-01) |
| 5.1–5.2 | `flujo/src/proceso3_rentabilidad.py`, workflow del proceso 3 | 0 diferencias contra la muestra manual |
| 6.1 | `flujo/pruebas/`, `flujo/datos-prueba/` | 18 pruebas en verde en Actions |
| 6.2 | `flujo/README.md`, `flujo/versiones.md` | versión anotada por cambio |
| 6.3 | liga al video en el README | 3 min, muestra la cadena completa |

## 4. Cambios aprobados

| Cambio | Fecha | Qué cambió en el alcance | Detalle |
|---|---|---|---|
| CI-01 | 3 dic | Nuevo RF-13 y paquete 4.4 (3.2 h, de la reserva) | `6-control.md` |
| SC-01 | 4 dic | [lo que pidió el cliente] | `6-control.md` |
