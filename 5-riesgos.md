# 5. Registro de riesgos

Escala: probabilidad (P) e impacto (I) de 1 a 5. Exposición = P × I. Responsable: Jesus Medellin (consultor único).

| ID | Riesgo (causa → efecto) | Categoría | P | I | Exp. | Disparador (señal) |
|---|---|---|---:|---:|---:|---|
| R1 | Venta en la ventana de sincronización en dos canales → **sobreventa** | Negocio | 3 | 5 | **15** | aviso `sobreventa` en Issues |
| R2 | El docente **cambia el formato** del archivo del marketplace (columnas, separador, codificación) → el proceso 1 no lee ventas | Datos | 4 | 4 | **16** | aviso `datos-rechazados`, archivo en `entrada/rechazados/` |
| R3 | El **cron se retrasa o se pierde** en horas de alta carga de GitHub → reporte fuera de hora | Tecnología | 3 | 4 | **12** | corrida programada ausente en Actions |
| R4 | **Devolución contada doble** (archivo reenviado) → inventario, nota de crédito y ganancia incorrectos | Datos | 3 | 5 | **15** | prueba `test_es_idempotente`, diferencias en el reporte |
| R5 | **Datos fiscales incompletos** o RFC inválido → venta facturable sin solicitud al cierre | Negocio | 4 | 3 | 12 | lista de pendientes del contador |
| R6 | **Pago sin pedido** o pedido sin pago → conciliación incompleta | Negocio | 3 | 3 | 9 | sección “Pagos sin pedido” del reporte |
| R7 | **Pedidos duplicados** en el mismo archivo o entre archivos → se descuenta doble | Datos | 3 | 4 | 12 | contador de duplicados en la corrida |
| R8 | Rebasar el **plan gratuito** de Actions (si el repo es privado) → costo extra | Costo | 2 | 2 | 4 | uso en Settings → Billing |
| R9 | **Choque de commits** entre procesos que corren al mismo tiempo → una corrida falla al guardar | Tecnología | 2 | 3 | 6 | job en rojo en Actions |
| R10 | **Atraso del calendario** por ser una sola persona (enfermedad, otras materias) | Gestión | 3 | 4 | 12 | SPI < 0.9 en el valor ganado |
| R11 | El cliente pide un **cambio de alcance** en la Revisión 2 (tercer canal, alerta, reporte diario) | Gestión | 5 | 3 | **15** | solicitud del cliente el 4 dic |
| R12 | Los datos del docente traen **SKU que no existen** en el catálogo | Datos | 3 | 3 | 9 | rechazo “SKU no existe” |

## Matriz de probabilidad e impacto

| P \ I | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| **5** | | | R11 | | |
| **4** | | | R5 | R2 | |
| **3** | | | R6, R12 | R3, R7, R10 | R1, R4 |
| **2** | | R8 | R9 | | |
| **1** | | | | | |

## Top 4 con respuesta

| Riesgo | Estrategia | Respuesta (ya implementada en el flujo) | Plan de contingencia | Riesgo residual |
|---|---|---|---|---|
| **R2 Cambio de formato** (16) | Mitigar | Lectura tolerante: CSV con coma o punto y coma, UTF-8 o Latin-1, y nombres alternos de columnas (`ALIAS` en `proceso1_inventario.py`). Si aun así faltan columnas, el archivo completo se aparta a `entrada/rechazados/` y se avisa; nunca se aplica a medias. | Agregar el nombre nuevo de la columna a `ALIAS` (cambio de una línea) y volver a subir el archivo. | P 2 · I 3 |
| **R1 Sobreventa** (15) | Mitigar | Disparo por push (1 a 3 min, no 30); colchón de 2 piezas en el marketplace para productos de alta rotación; agotado en los dos canales al llegar a 0; alerta inmediata al almacén con pedido y faltante. | El almacén surte con reabasto o cancela con el cliente; el dueño sube el colchón en `parametros.json`. | P 2 · I 4 |
| **R4 Devolución doble** (15) | Evitar | Huella SHA-256 por archivo, id de devolución único, y rechazo si se devuelven más piezas que las vendidas. La nota de crédito se genera una sola vez por devolución. | Si aun así entra una devolución de más: regresar el inventario con un ajuste en `flujo/entrada/ajustes/` y avisar al contador para que no timbre esa nota de crédito. Nunca se edita `estado/` a mano. | P 1 · I 5 |
| **R11 Cambio en la Revisión 2** (15) | Aceptar activamente | Comisiones, colchón, margen y canales están en `flujo/config/`: un tercer canal es una fila en `canales.csv` y una carpeta. Se usa la reserva de contingencia (10 %) y el formato de solicitud de cambio de `6-control.md`. | Si el cambio no cabe antes del 7 dic, se negocia como fase 2 (MoSCoW: Could). | P 5 · I 2 |

## Plan si el docente activa un riesgo (entre el 4 y el 7 de diciembre)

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

## Seguimiento

| Fecha | Riesgo | Qué pasó | Acción |
|---|---|---|---|
| 2026-12-01 | R2, R7, R12 | Datos de prueba del lote 1 traen una fila duplicada y un SKU inexistente | Detectados y rechazados por el proceso 1; aviso al almacén |
| 2026-12-02 | R5, R6 | Lote 1: T-1003 pide factura con RFC inválido, T-1002 paga $3.64 menos y llega el pago PAS-0099 sin pedido | Detectados por el proceso 2 y listados al contador. Para resolverlos sin editar `estado/` se aprobó el cambio CI-01 (correcciones, `6-control.md`) |
| 3 al 7 dic | **R3 se materializó** | GitHub corrió el cron de 30 min solo 11 veces en 4 días y la corrida de las 07:00 llegó con 8 h o más de retraso ([historial](https://github.com/Medellin2112/gestion-proyecto-3/actions?query=event%3Aschedule)) | Sin impacto en el inventario: el push dispara el proceso 1 en 1 a 3 min y encadena el 2 y el 3. El horario queda como respaldo; si el cliente exige la hora exacta, se agrega un disparador externo (fase 2) |
| _entre 4 y 7 dic_ | _riesgo que active el docente_ | | |
