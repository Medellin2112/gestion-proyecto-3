# Formatos de entrada del flujo

Cada archivo se sube a la carpeta de su tipo dentro de `flujo/entrada/`. El proceso 1 lo lee, lo mueve a `entrada/procesados/` y, si no cumple el formato, a `entrada/rechazados/` con un aviso al almacén. Hay ejemplos de cada uno en [`datos-prueba/`](datos-prueba/).

**Formato tolerante.** Se acepta coma o punto y coma, UTF-8 (con o sin BOM) o Latin-1, fin de línea de Windows y nombres alternos de columnas (`id_orden` o `id_pedido`, `fecha_venta` o `fecha`). Lo comprueba el [ensayo de la prueba de aceptación](datos-prueba/ensayo-aceptacion/LEEME.md).

## 1. Ventas, devoluciones, pagos y ajustes

| Carpeta | Formato | Columnas obligatorias |
|---|---|---|
| `tienda/` | JSON (`{"pedidos": [...]}` con `lineas` y `factura`) o CSV como el del marketplace | id_pedido, fecha, sku, cantidad, precio_unitario |
| `marketplace/` (y la carpeta de cualquier canal nuevo) | CSV, una fila por línea de pedido | id_orden, fecha_venta, sku, cantidad, precio_unitario. Opcionales: envio_cobrado, costo_envio, requiere_factura, rfc, razon_social, cp_fiscal, regimen_fiscal, uso_cfdi, email |
| `devoluciones/` | CSV | canal, id_pedido, sku, cantidad, fecha. Opcionales: id_devolucion, motivo |
| `pagos/` | CSV | id_pago, id_pedido, monto. Opcionales: fecha, canal, metodo |
| `ajustes/` | CSV (reabasto o merma, cantidad con signo) | fecha, sku, cantidad |
| `correcciones/` | CSV, una fila por corrección (ver abajo) | tipo y las columnas de ese tipo |

Ver ejemplos reales en [`datos-prueba/`](datos-prueba/).

## 2. Correcciones

Nada se arregla editando `estado/` a mano. Para corregir algo se sube un CSV a `entrada/correcciones/`. Lo aplica el proceso 2 en la misma cadena y deja cada fila en `estado/correcciones.csv` con su resultado (aplicada, o rechazada y por qué). Ejemplo: [`datos-prueba/correcciones/`](datos-prueba/correcciones/).

| tipo | Columnas | Qué hace |
|---|---|---|
| `datos_fiscales` (o `facturar`) | canal, id_pedido, rfc, razon_social, cp_fiscal, regimen_fiscal, uso_cfdi, email | Corrige los datos fiscales de un pedido y lo marca como facturable. Si ya está conciliado, sale su solicitud de CFDI en esa corrida. Sirve también para facturar un pedido que no pidió factura al comprar. |
| `reasignar_pago` | id_pago, id_pedido, canal (opcional) | Pasa un pago al pedido correcto. |
| `descartar_pago` | id_pago, motivo | Saca de la conciliación un pago que no es de una venta (depósito ajeno, duplicado, reembolso). |
| `aceptar_diferencia` | canal, id_pedido, motivo | Da por conciliado un pedido con diferencia o sin pago, con el motivo a la vista. Si falta dinero, lo normal es subir el pago complementario a `pagos/`. |
| `cancelar_solicitud` | folio, motivo | Cancela una solicitud de CFDI de ingreso. La nueva solicitud sale cuando llega después una fila `datos_fiscales` (aunque sea con los mismos datos) y queda relacionada como sustitución (tipo 04). |

Las filas se aplican en orden; si `canal` va vacío se deduce del pedido. El inventario se corrige con `ajustes/` y las devoluciones con `devoluciones/`.

## 3. Configuración (`flujo/config/`)

| Archivo | Qué contiene |
|---|---|
| `config/canales.csv` | comisión %, cuota fija, si liquida neto, si reembolsa comisión en devolución, días para pagar, si usa colchón |
| `config/productos.csv` | catálogo con costo, punto de reorden y claves SAT |
| `config/inventario_inicial.csv` | existencias del arranque (solo se usa si no hay `estado/inventario.csv`) |
| `config/parametros.json` | colchón, umbral de alta rotación, tolerancia, IVA, margen mínimo y datos del emisor |

Agregar un tercer canal = una fila en `canales.csv` y una carpeta de entrada.
