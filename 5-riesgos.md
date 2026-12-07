# Misión 5. Riesgos

**Proyecto:** gestion-proyecto-3 · Comercializadora Tres Mercados\
**Versión:** 1.2 · 7 de diciembre de 2026

## 1. Registro de riesgos

Escala: probabilidad (P) e impacto (I) de 1 a 5. Exposición = P × I.

Ordenados de mayor a menor exposición (P × I). Categorías: técnico, proveedor, interesados, datos y calendario. El proyecto es individual, así que el responsable de todos es el mismo; la columna dice a quién le toca actuar.

| ID | Riesgo (causa → efecto) | Categoría | P (1-5) | I (1-5) | P × I | Señal de alerta | Respuesta | Responsable |
|---|---|---|---:|---:|---:|---|---|---|
| R2 | El docente cambia el formato del archivo del marketplace (columnas, separador, acentos) → el proceso 1 no lee las ventas | Datos | 4 | 4 | **16** | aviso `datos-rechazados` y archivo en `entrada/rechazados/` | Mitigar: lectura tolerante y nombres alternos de columnas (`ALIAS`) | Jesus Medellin |
| R1 | Se vende la misma pieza en los dos canales dentro de la ventana de sincronización → sobreventa | Interesados (almacén contra dueño) | 3 | 5 | **15** | aviso `sobreventa` | Mitigar: push en 1 a 3 min y colchón de 2 piezas en alta rotación | Jesus Medellin |
| R4 | Una devolución se cuenta dos veces (archivo reenviado) → inventario, nota de crédito y ganancia mal | Datos | 3 | 5 | **15** | archivo marcado como duplicado en la corrida | Evitar: huella de archivo e id de devolución únicos | Jesus Medellin |
| R11 | El cliente pide un cambio de alcance en la Revisión 2 (tercer canal, otra alerta, reporte diario) | Interesados | 5 | 3 | **15** | solicitud del cliente el 4 dic | Aceptar: reglas en `flujo/config/` y reserva de contingencia | Jesus Medellin |
| R3 | El horario (cron) de GitHub se atrasa o no corre → reporte fuera de hora | Proveedor | 3 | 4 | 12 | no aparece la corrida programada en Actions | Mitigar: el push es el disparador principal; correr a mano si hace falta | Jesus Medellin |
| R5 | Datos fiscales incompletos o RFC inválido → venta facturable sin solicitud al cierre | Datos | 4 | 3 | 12 | lista de pendientes en el aviso del contador | Mitigar: corrección `datos_fiscales` en `entrada/correcciones/` | Jesus Medellin |
| R7 | Pedidos repetidos en el mismo archivo o entre archivos → se descuenta doble | Datos | 3 | 4 | 12 | contador de duplicados en la corrida | Evitar: llave canal + pedido + SKU | Jesus Medellin |
| R10 | Atraso del calendario por ser una sola persona (otras materias, enfermedad) | Calendario | 3 | 4 | 12 | SPI menor a 0.9 | Mitigar: hacer primero la ruta crítica | Jesus Medellin |
| R6 | Pago sin pedido o pedido sin pago → conciliación incompleta | Datos | 3 | 3 | 9 | sección «Pagos sin pedido» del reporte | Mitigar: `reasignar_pago` o `descartar_pago` en correcciones | Jesus Medellin |
| R12 | Los datos del docente traen SKU que no existen en el catálogo | Datos | 3 | 3 | 9 | rechazo «SKU no existe» | Mitigar: se rechaza la línea y se avisa; alta del producto en `productos.csv` | Jesus Medellin |
| R9 | Dos procesos guardan al mismo tiempo → choque de commits y una corrida falla | Técnico | 2 | 3 | 6 | job en rojo en Actions | Evitar: cada proceso escribe sus propios archivos y reintenta el guardado | Jesus Medellin |
| R8 | Se rebasa el plan gratuito de Actions si el repo pasa a privado → costo extra | Proveedor | 2 | 2 | 4 | uso en Settings → Billing | Aceptar: el repo es público y el uso estimado cabe en lo gratuito | Jesus Medellin |

### Matriz de probabilidad e impacto

| P \ I | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| **5** | | | R11 | | |
| **4** | | | R5 | R2 | |
| **3** | | | R6, R12 | R3, R7, R10 | R1, R4 |
| **2** | | R8 | R9 | | |
| **1** | | | | | |

## 2. Respuesta de los 4 riesgos más altos

| Riesgo | Estrategia | Respuesta (ya implementada en el flujo) | Plan de contingencia | Riesgo residual | Responsable |
|---|---|---|---|---|
| **R2 Cambio de formato** (16) | Mitigar | Lectura tolerante: CSV con coma o punto y coma, UTF-8 o Latin-1, y nombres alternos de columnas (`ALIAS` en `proceso1_inventario.py`). Si aun así faltan columnas, el archivo completo se aparta a `entrada/rechazados/` y se avisa; nunca se aplica a medias. | Agregar el nombre nuevo de la columna a `ALIAS` (cambio de una línea) y volver a subir el archivo. | P 2 · I 3 | Jesus Medellin |
| **R1 Sobreventa** (15) | Mitigar | Disparo por push (1 a 3 min, no 30); colchón de 2 piezas en el marketplace para productos de alta rotación; agotado en los dos canales al llegar a 0; alerta inmediata al almacén con pedido y faltante. | El almacén surte con reabasto o cancela con el cliente; el dueño sube el colchón en `parametros.json`. | P 2 · I 4 | Jesus Medellin |
| **R4 Devolución doble** (15) | Evitar | Huella SHA-256 por archivo, id de devolución único, y rechazo si se devuelven más piezas que las vendidas. La nota de crédito se genera una sola vez por devolución. | Si aun así entra una devolución de más: regresar el inventario con un ajuste en `flujo/entrada/ajustes/` y avisar al contador para que no timbre esa nota de crédito. Nunca se edita `estado/` a mano. | P 1 · I 5 | Jesus Medellin |
| **R11 Cambio en la Revisión 2** (15) | Aceptar activamente | Comisiones, colchón, margen y canales están en `flujo/config/`: un tercer canal es una fila en `canales.csv` y una carpeta. Se usa la reserva de contingencia (10 %) y el formato de solicitud de cambio de `6-control.md`. | Si el cambio no cabe antes del 7 dic, se negocia como fase 2 (prioridad: Podría). | P 5 · I 2 | Jesus Medellin |

### Qué hacer si se activa un riesgo

Qué hacer en cada caso, para responder rápido y dejar evidencia. Cuando ocurra, anota la fila en la tabla de **Seguimiento**.

| Si pasa esto | Cómo te enteras | Qué haces | Evidencia que guardas |
|---|---|---|---|
| **Cambia el formato del archivo** (columnas con otro nombre, `;` en vez de `,`, acentos) | Issue `datos-rechazados`; el archivo queda en `flujo/entrada/rechazados/` | 1) Abre el archivo y mira el nombre nuevo de la columna. 2) Agrégalo a `ALIAS` en `flujo/src/proceso1_inventario.py`. 3) Vuelve a subir el archivo a `flujo/entrada/<canal>/`. | Commit del alias, corrida en verde |
| **Archivo duplicado o reenviado** | Reporte de inventario: "duplicado (se ignoró)" | Nada: el flujo ya lo ignora. Solo anótalo. | `estado/archivos.csv` |
| **SKU que no existe** | Issue `datos-rechazados` | Si es un producto nuevo, agrégalo a `flujo/config/productos.csv` y vuelve a subir el archivo. Si es un error, avisa al cliente. | Commit del catálogo |
| **Venta mayor a la existencia (sobreventa)** | Issue `sobreventa` | Registrar reabasto en `flujo/entrada/ajustes/` o cancelar con el cliente. Considerar subir el colchón en `parametros.json`. | Issue cerrado con la decisión |
| **Devolución mayor a lo vendido o sin venta** | Rechazo en el reporte de inventario | Pedir al cliente el dato correcto y subir un archivo corregido. | `estado/rechazos.csv` |
| **Datos fiscales incompletos o RFC inválido** | Lista de pendientes en el Issue del contador | Pedir los datos al cliente y subir una fila `datos_fiscales` a `flujo/entrada/correcciones/`; el proceso 2 genera la solicitud en esa misma cadena. | `estado/cfdi_pendientes.csv` |
| **Pago sin pedido o con monto distinto** | Reporte de conciliación del día | Revisar si la comisión del canal cambió (actualizar `canales.csv`). Si falta dinero, subir el pago complementario a `pagos/`; si es un pago de otro pedido o ajeno, subir `reasignar_pago` o `descartar_pago` a `correcciones/`; si la diferencia se acepta, `aceptar_diferencia` con su motivo. | Reporte de conciliación |
| **El cron no corrió o GitHub tardó** | No aparece la corrida programada en Actions | Correrlo a mano: Actions → el proceso → **Run workflow**. El push sigue funcionando como disparador principal. | Liga a la corrida manual |
| **Falla un workflow** (rojo en Actions) | Correo de GitHub y ✗ en Actions | Abrir el log del paso que falló, corregir y presionar **Re-run jobs**. Los procesos son idempotentes: correr de nuevo no duplica nada. | Liga a la corrida corregida |

## 3. Riesgos que ya ocurrieron

| Fecha | Riesgo | Qué pasó | Respuesta aplicada | Costo en horas |
|---|---|---|---|---:|
| 2026-12-02 | R2, R7, R12 | El lote 1 trae una fila repetida y un SKU que no existe | El proceso 1 los rechazó solo y avisó al almacén | 0 |
| 2026-12-02 | R5, R6 | En el lote 1, T-1003 pide factura con RFC inválido, T-1002 paga $3.64 menos y llega el pago PAS-0099 sin pedido | El proceso 2 los detectó y los listó al contador. Para corregirlos sin editar `estado/` se aprobó el cambio CI-01 (`6-control.md`) | 3.2 (estimadas, de la reserva) |
| 3 al 7 dic | R3 | El horario de GitHub corrió el proceso 1 solo 11 veces en 4 días y la corrida de las 07:00 llegó 8 h o más tarde ([historial](https://github.com/Medellin2112/gestion-proyecto-3/actions?query=event%3Aschedule)) | Ninguna en el flujo: el push dispara el proceso 1 en 1 a 3 min y encadena el 2 y el 3. Se documentó y se ajustó D2 en `4-herramientas.md` | 0.5 (estimada) |

## 4. Riesgo activado por el docente

| Campo | Qué pasó |
|---|---|
| Fecha | [ ] |
| Riesgo del registro | [ID y nombre] |
| Cómo nos enteramos (señal) | [ ] |
| Respuesta aplicada | [qué se hizo, con liga al commit o a la corrida] |
| Costo en horas | [ ] h |
| ¿Funcionó la respuesta preparada? | [ ] |
