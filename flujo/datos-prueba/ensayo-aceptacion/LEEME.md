# Ensayo de la prueba de aceptación

Datos **nuevos** (otros pedidos, clientes y pagos que los de los lotes 1 y 2), para comprobar antes de la prueba con datos del docente que nada está fijo en el código. El archivo del marketplace está guardado como lo guarda Excel en español: separado con `;`, con BOM y fin de línea de Windows (riesgo R2, ver `5-riesgos.md`).

| Paso | Archivos | Qué tienen a propósito |
|---|---|---|
| `paso-1/` (lunes 7 dic) | `tienda/pedidos_2026-12-07.json`, `marketplace/ventas_2026-12-07.csv`, `pagos/pagos_2026-12-07.csv` | 2 pedidos de tienda y 3 del marketplace; una venta de 12 lámparas cuando solo hay 10; un SKU que no existe; un pago con $50 de menos; un pedido sin pago |
| `paso-2/` (martes 8 dic) | `devoluciones/devoluciones_2026-12-08.csv` | devolución parcial de 1 de 2 audífonos de un pedido ya facturado |

## Cómo se corre

1. Sube el contenido de `paso-1/` a `flujo/entrada/`, cada archivo en la carpeta de su nombre, en **un solo commit**.
2. No toques nada. La cadena 1 → 2 → 3 corre sola en Actions.
3. Sube `paso-2/devoluciones/` a `flujo/entrada/devoluciones/`. Vuelve a correr la cadena.
4. Para dejar los datos como estaban, sigue `DESPLIEGUE.md`, sección 7.

## Qué debe salir

| Paso | Resultado esperado |
|---|---|
| Inventario (proceso 1, paso 1) | 4 pedidos aplicados (5 líneas). `M-6003` rechazado: «SKU XYZ-999 no existe en el catálogo»; el resto del archivo sí se aplica. `LAM-007` queda en −2: aviso de **sobreventa** y de **agotado**, existencia publicada 0 en los dos canales |
| Conciliación (proceso 2, paso 1) | `T-2001` y `M-6001` conciliados; `T-2002` con **diferencia de −$50.00** (esperado $1,730.27 = $1,798 − comisión de $67.73); `M-6002` **pendiente de pago** ($6,084.80 esperados) |
| CFDI (proceso 2, paso 1) | 2 solicitudes de ingreso: `T-2001` por $1,147.00 y `M-6001` por $1,298.00. `T-2002` y `M-6002` no piden factura |
| Devolución (paso 2) | `AUD-001` regresa al inventario (38 → 39). Solicitud de **nota de crédito** por $649.00 relacionada con la solicitud de `M-6001` |
| Rentabilidad (proceso 3) | Semana 2026-W50: `AUD-001` en el marketplace con 2 vendidas y 1 devuelta, ganancia $157.13 (28.1 %); se resta la comisión reembolsada y no el envío |

## Resultado

Corrido fuera de la nube el 7 de diciembre de 2026 con los mismos scripts que usan los workflows (`FLUJO_RAIZ` en una carpeta temporal): salió exactamente lo de la tabla. Falta correrlo en la nube y poner aquí la liga de la corrida en Actions.
