# 2. Alcance: requisitos y EDT

## Requisitos funcionales (MoSCoW)

| ID | Requisito | Proceso | MoSCoW | Cómo se prueba |
|---|---|---|---|---|
| RF-01 | Leer las ventas de la tienda en línea (JSON o CSV) y del marketplace (CSV) que llegan a `flujo/entrada/`. | 1 | **Must** | `test_descuenta_ventas_de_los_dos_canales` |
| RF-02 | Mantener un **inventario único**: cada venta de cualquier canal descuenta del mismo inventario y queda en una bitácora de movimientos. | 1 | **Must** | `estado/movimientos.csv` |
| RF-03 | Generar las existencias a publicar en el otro canal en **menos de 30 min** desde que llega la venta, con colchón en el marketplace para productos de alta rotación. | 1 | **Must** | `test_colchon_solo_en_alta_rotacion...` |
| RF-04 | Marcar **agotado** en los dos canales cuando la existencia llega a 0 y avisar de stock bajo y sobreventas al almacén. | 1 | **Must** | aviso `sobreventa` en la bitácora |
| RF-05 | No procesar dos veces el mismo archivo ni la misma línea de pedido (idempotencia). | 1 | **Must** | `test_es_idempotente` |
| RF-06 | Rechazar y avisar archivos con formato inválido, SKU inexistente o devoluciones mayores a lo vendido, sin aplicarlos a medias. | 1 | **Should** | `test_rechaza_...`, `test_devolucion_mayor...` |
| RF-07 | Registrar una **devolución parcial** por línea de pedido: regresa la pieza al inventario. | 1 | **Must** | `estado/devoluciones.csv` |
| RF-08 | Conciliar cada día (programado a las 07:00, y en cadena cada vez que llegan datos) el 100 % de los pagos contra pedidos, considerando la **comisión distinta de cada canal**. | 2 | **Must** | `test_concilia_con_comision_de_cada_canal` |
| RF-09 | Generar la **solicitud de CFDI 4.0** para cada pedido conciliado que pidió factura y trae datos fiscales válidos; listar los pendientes con su motivo. | 2 | **Must** | `test_solicitud_cfdi_solo_con_datos_validos` |
| RF-10 | Generar la **solicitud de nota de crédito** por cada devolución parcial de un pedido ya facturado, sin duplicarla. | 2 | **Must** | `test_nota_de_credito_por_devolucion_parcial...` |
| RF-11 | El último día del mes, enviar al contador la lista de ventas facturables sin solicitud. | 2 | **Should** | `test_cierre_de_mes_avisa_al_contador` |
| RF-12 | Cada lunes (programado a las 08:00, y en cadena cada vez que llegan datos), calcular la **ganancia real por producto y canal** con comisiones, envíos y devoluciones parciales en la semana en que ocurren. | 3 | **Must** | `test_muestra_calculada_a_mano` |
| RF-13 | Señalar al dueño los productos que dejan de ser rentables en el marketplace (margen < 10 %) comparados con la tienda. | 3 | **Should** | `test_marca_productos_no_rentables...` |
| RF-14 | Agregar un canal nuevo solo con configuración (`config/canales.csv`), sin cambiar código. | Todos | **Could** | revisión de código |
| RF-15 | **Corregir sin tocar el estado a mano:** desde un archivo en `flujo/entrada/correcciones/`, corregir datos fiscales, facturar un pedido después de la venta, reasignar o descartar pagos, aceptar diferencias y cancelar y regenerar solicitudes de CFDI, dejando cada corrección registrada. Entró el 3 dic por el cambio CI-01 (`6-control.md`), paquete 4.4. | 2 | **Should** | pruebas 14 a 18 (`test_reasigna_y_descarta_pagos...`, `test_corrige_rfc...`, `test_cancela_y_vuelve...`) |
| — | Timbrar el CFDI ante el SAT, conectarse a cuentas reales, páginas o paneles web. | — | **Won't** (esta versión) | fuera del alcance del acta |

## Requisitos no funcionales

| ID | Requisito | Meta | Cómo se mide |
|---|---|---|---|
| RNF-01 | **Autonomía:** corre en la nube sin que nadie escriba ni presione nada. | 0 pasos manuales después de subir el archivo | historial de Actions |
| RNF-02 | **Costo de operación** | ≤ $600 MXN al mes (meta: $0) | ver `3-cronograma.md` |
| RNF-03 | **Latencia del proceso 1** | < 30 min de que llega el archivo a que se publican existencias (meta: < 5 min con push) | hora del commit de entrada vs. hora del commit `proceso1:` |
| RNF-04 | **Trazabilidad:** todo cambio de inventario y toda solicitud se puede rastrear al archivo de origen. | 100 % de movimientos con archivo de origen | `estado/movimientos.csv`, columna `archivo` |
| RNF-05 | **Exactitud:** 0 diferencias contra el cálculo manual de muestra. | 0 diferencias | pruebas automáticas |
| RNF-06 | **Sin HTML ni páginas web**; datos 100 % inventados. | cumple | revisión del repo |

## EDT (estructura de desglose del trabajo)

Ningún paquete pasa de 8 horas. Las horas de cada paquete son el tiempo esperado TE del PERT de `3-cronograma.md`, y suman las **87.0 h** de la línea base. Cada paquete es un issue del tablero con su estimación. El paquete 4.4 entró después por el cambio CI-01 (ver `6-control.md`) y se paga con la reserva de contingencia, por eso no suma a la línea base.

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

## Diccionario de la EDT (entregable de cada paquete)

| Paquete | Entregable | Criterio de terminado |
|---|---|---|
| 1.1 | `1-acta.md` | objetivos medibles, matriz de interesados, conflicto resuelto |
| 1.2 | `2-alcance.md` | 14 RF de la línea base (+ RF-15 por el cambio CI-01), 6 RNF, EDT ≤ 8 h por paquete |
| 1.3 | `3-cronograma.md` | PERT, ruta crítica, Gantt, presupuestos con fuente |
| 1.4 | `5-riesgos.md` | ≥ 8 riesgos, top 4 con respuesta |
| 1.5 | `6-control.md` | SPI, CPI y solicitud de cambio |
| 1.6 | `8-cierre.md` | pruebas, 4 indicadores, ROI, lecciones, acta firmable |
| 2.1 | `4-herramientas.md` | 4 herramientas con fuente, ficha, arquitectura, 4 decisiones |
| 2.2 | `flujo/config/`, `flujo/README.md` | formatos de entrada y salida documentados |
| 3.1–3.4 | `flujo/src/proceso1_inventario.py`, workflow del proceso 1 | pruebas del proceso 1 en verde y corrida en Actions |
| 4.1–4.3 | `flujo/src/proceso2_pagos_cfdi.py`, workflow del proceso 2 | pruebas del proceso 2 en verde |
| 4.4 | `flujo/src/correcciones.py`, carpeta `flujo/entrada/correcciones/` | pruebas 14 a 18 en verde (cambio CI-01) |
| 5.1–5.2 | `flujo/src/proceso3_rentabilidad.py`, workflow del proceso 3 | 0 diferencias contra la muestra manual |
| 6.1 | `flujo/pruebas/`, `flujo/ejemplos/` | 18 pruebas en verde en Actions |
| 6.2 | `flujo/README.md`, `flujo/VERSIONES.md` | versión anotada por cambio |
| 6.3 | liga al video en el README | 3 min, muestra la cadena completa |
