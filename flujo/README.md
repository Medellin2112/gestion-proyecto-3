# Producto: flujo automatizado (Misión 7)

Tres procesos encadenados que corren solos en **GitHub Actions** con **Python 3.12** (solo biblioteca estándar). No hay páginas web ni HTML: las entradas y salidas son archivos CSV, JSON y Markdown dentro de este repositorio, y los avisos llegan como *issues* etiquetados para cada interesado.

## Cómo probarlo (prueba de aceptación)

1. En GitHub, entra a `flujo/entrada/marketplace/` (o `tienda/`, `pagos/`, `devoluciones/`, `ajustes/`) y usa **Add file → Upload files** para subir el archivo de prueba. Haz *commit* directo a `main`.
2. No toques nada más. En la pestaña **Actions** verás correr, uno tras otro:
   `Proceso 1 · Inventario` → `Proceso 2 · Pagos y CFDI` → `Proceso 3 · Rentabilidad`.
3. En 2 a 4 minutos aparecen los resultados (ver tabla de salidas) y los avisos en **Issues**.

También corren solos por horario: el proceso 1 cada 30 min, el proceso 2 diario a las 07:00 y el proceso 3 los lunes a las 08:00 (hora del centro de México). En `ejemplos/` hay dos lotes de datos de prueba listos para subir.

## Diagrama del flujo

```mermaid
flowchart TD
    subgraph S1["Proceso 1 · Inventario"]
        T1(["Disparo: archivo nuevo en flujo/entrada/ (push) o cada 30 min"]) --> A1["Leer ventas de cada canal, devoluciones y ajustes"]
        A1 --> Q1{"¿Archivo ya procesado?"}
        Q1 -- Sí --> A2["Ignorarlo y anotarlo como duplicado"]
        Q1 -- No --> Q2{"¿Columnas y SKU válidos?"}
        Q2 -- No --> A3["Mover a entrada/rechazados/"]
        A3 --> V1[["Almacén: datos rechazados"]]
        Q2 -- Sí --> A4["Descontar del inventario único y anotar en la bitácora"]
        A4 --> Q3{"¿Stock bajo, agotado o vendido de más?"}
        Q3 -- Sí --> V2[["Almacén: stock bajo, agotado o sobreventa"]]
        A4 --> A5["Existencias por canal; marketplace con colchón si es de alta rotación"]
    end
    A4 -- "pedidos, líneas y devoluciones en estado/" --> T2
    subgraph S2["Proceso 2 · Pagos y CFDI"]
        T2(["Disparo: en cadena después del 1 o diario 07:00"]) --> B1["Registrar pagos nuevos y aplicar correcciones"]
        B1 --> B2["Esperado = total cobrado − comisión del canal"]
        B2 --> Q4{"¿Lo pagado coincide con lo esperado (± $1)?"}
        Q4 -- No --> B3["Pedido con diferencia o sin pago"]
        Q4 -- Sí --> Q5{"¿Pidió factura y sus datos fiscales son válidos?"}
        Q5 -- No --> B4["Pendiente con su motivo"]
        Q5 -- Sí --> B5["Solicitud de CFDI 4.0"]
        B5 --> Q6{"¿Hubo devolución parcial después de facturar?"}
        Q6 -- Sí --> B6["Solicitud de nota de crédito"]
        B3 & B4 & B5 & B6 --> V3[["Contador: reporte diario; fin de mes: ventas sin solicitud"]]
    end
    B2 -- "conciliación y CFDI en estado/" --> T3
    subgraph S3["Proceso 3 · Rentabilidad"]
        T3(["Disparo: en cadena después del 2 o lunes 08:00"]) --> C1["Ganancia = ingreso − comisión + envío neto − costo, por producto y canal"]
        C1 --> V4[["Dueño: reporte semanal"]]
        C1 --> Q7{"¿Margen en el marketplace menor a 10 %?"}
        Q7 -- Sí --> V5[["Dueño: producto que deja de ser rentable"]]
    end
```

## Arquitectura (archivos y avisos)

```mermaid
flowchart LR
    subgraph Entradas["flujo/entrada/ (llegan archivos)"]
        T[tienda/*.json o *.csv]
        M[marketplace/*.csv]
        D[devoluciones/*.csv]
        A[ajustes/*.csv]
        P[pagos/*.csv]
    end
    subgraph GA["GitHub Actions (nube)"]
        P1["Proceso 1 · Inventario<br/>push · cada 30 min"]
        P2["Proceso 2 · Pagos y CFDI<br/>cadena · diario 07:00"]
        P3["Proceso 3 · Rentabilidad<br/>cadena · lunes 08:00"]
    end
    subgraph Estado["flujo/estado/ (fuente única)"]
        INV[(inventario<br/>movimientos<br/>pedidos · líneas<br/>devoluciones)]
        CON[(pagos<br/>conciliación<br/>cfdi)]
    end
    subgraph Salidas["flujo/salida/"]
        C1[canales/existencias_*.csv]
        C2[cfdi/solicitudes y notas_credito]
        C3[reportes/*]
    end
    I1[[Issue: almacén]]
    I2[[Issue: contador]]
    I3[[Issue: dueño]]
    T & M & D & A --> P1
    P --> P2
    P1 --> INV --> P2
    P2 --> CON --> P3
    INV --> P3
    P1 -- "gh workflow run" --> P2 -- "gh workflow run" --> P3
    P1 --> C1 & I1
    P2 --> C2 & I2
    P3 --> C3 & I3
```

## Qué hace cada proceso

| Proceso | Disparador | Lee | Escribe | Avisa a |
|---|---|---|---|---|
| 1. Inventario | push a `flujo/entrada/**`, cron `7,37 * * * *`, manual | ventas de tienda y marketplace, devoluciones, ajustes | `estado/inventario.csv`, `estado/movimientos.csv` (bitácora), `salida/canales/existencias_*.csv`, `salida/reportes/inventario/` | almacén: stock bajo, agotado, sobreventa, datos rechazados |
| 2. Pagos y CFDI | cadena desde el proceso 1, cron diario 13:00 UTC = 07:00 CDMX, manual | `estado/pedidos.csv`, `lineas.csv`, `devoluciones.csv`, `entrada/pagos/` | `estado/conciliacion.csv`, `estado/cfdi.csv`, `salida/cfdi/**.json`, `salida/reportes/conciliacion/AAAA-MM-DD.md` | contador: reporte diario; último día del mes, ventas facturables sin solicitud |
| 3. Rentabilidad | cadena desde el proceso 2, cron lunes 14:00 UTC = 08:00 CDMX, manual | estado de los procesos 1 y 2 | `salida/reportes/rentabilidad/AAAA-Www.md`, `rentabilidad.csv`, `ultimo.md` | dueño: reporte semanal y productos que dejan de ser rentables en el marketplace |

## Reglas de negocio

**Inventario único.** Cada venta descuenta del mismo inventario sin importar el canal. Se procesan en orden de fecha. Lo publicado en cada canal es:
- Tienda: `max(0, existencia)`.
- Marketplace: `max(0, existencia − colchón)`. El colchón (2 piezas) aplica solo a productos de **alta rotación**: más de 3 ventas por día en los últimos 7 días, o marcados en `config/productos.csv`.
- Con existencia ≤ 0 el producto queda **agotado** en los dos canales. Con existencia ≤ punto de reorden, **stock bajo**.

**Sin duplicados.** Un archivo con el mismo contenido (huella SHA-256) no se procesa dos veces. Una línea de pedido se identifica por canal + pedido + SKU, y un pago por su id.

**Formato tolerante.** Acepta CSV con coma o punto y coma, UTF-8 o Latin-1, y nombres alternos de columnas (`id_orden` o `id_pedido`, `fecha_venta` o `fecha`, etc.). Si faltan columnas obligatorias, el archivo se mueve a `entrada/rechazados/` y se avisa; nunca se aplica a medias.

**Comisión por canal** (`config/canales.csv`, nunca en el código): `comisión = % × importe de productos con IVA + cuota fija por pedido`. La pasarela de la tienda y el marketplace depositan el neto, así que en la conciliación se espera `total cobrado − comisión`. Tolerancia: $1.00.

**Devolución parcial** (por línea de pedido):
1. Inventario: la pieza regresa.
2. CFDI: si el pedido ya tenía solicitud de factura, se genera una **solicitud de nota de crédito** relacionada (tipo de relación 01). Si aún no se facturaba, la solicitud sale solo por las piezas que se quedó el cliente.
3. Rentabilidad: se resta en la semana en que ocurre el ingreso y el costo de las piezas devueltas, y la parte porcentual de la comisión si el canal la reembolsa (el marketplace sí, la pasarela no). El envío no se reembolsa.

**Ganancia real** (cifras sin IVA): `ingreso − comisión + (envío cobrado − costo de guía) − costo del producto`. La comisión y el envío de un pedido se reparten entre sus líneas según su importe.

**CFDI.** Solo se generan *solicitudes* en JSON con los datos del CFDI 4.0 para que el contador timbre. Requisitos: pedido conciliado, RFC con formato válido, razón social, CP de 5 dígitos, régimen y uso de CFDI del catálogo.

## Formatos de entrada

| Carpeta | Formato | Columnas obligatorias |
|---|---|---|
| `tienda/` | JSON (`{"pedidos": [...]}` con `lineas` y `factura`) o CSV como el del marketplace | id_pedido, fecha, sku, cantidad, precio_unitario |
| `marketplace/` (y la carpeta de cualquier canal nuevo) | CSV, una fila por línea de pedido | id_orden, fecha_venta, sku, cantidad, precio_unitario. Opcionales: envio_cobrado, costo_envio, requiere_factura, rfc, razon_social, cp_fiscal, regimen_fiscal, uso_cfdi, email |
| `devoluciones/` | CSV | canal, id_pedido, sku, cantidad, fecha. Opcionales: id_devolucion, motivo |
| `pagos/` | CSV | id_pago, id_pedido, monto. Opcionales: fecha, canal, metodo |
| `ajustes/` | CSV (reabasto o merma, cantidad con signo) | fecha, sku, cantidad |
| `correcciones/` | CSV, una fila por corrección (ver abajo) | tipo y las columnas de ese tipo |

Ver ejemplos reales en [`ejemplos/`](ejemplos/).

## Correcciones

Nada se arregla editando `estado/` a mano. Para corregir algo se sube un CSV a `entrada/correcciones/`. Lo aplica el proceso 2 en la misma cadena y deja cada fila en `estado/correcciones.csv` con su resultado (aplicada, o rechazada y por qué). Ejemplo: [`ejemplos/correcciones/`](ejemplos/correcciones/).

| tipo | Columnas | Qué hace |
|---|---|---|
| `datos_fiscales` (o `facturar`) | canal, id_pedido, rfc, razon_social, cp_fiscal, regimen_fiscal, uso_cfdi, email | Corrige los datos fiscales de un pedido y lo marca como facturable. Si ya está conciliado, sale su solicitud de CFDI en esa corrida. Sirve también para facturar un pedido que no pidió factura al comprar. |
| `reasignar_pago` | id_pago, id_pedido, canal (opcional) | Pasa un pago al pedido correcto. |
| `descartar_pago` | id_pago, motivo | Saca de la conciliación un pago que no es de una venta (depósito ajeno, duplicado, reembolso). |
| `aceptar_diferencia` | canal, id_pedido, motivo | Da por conciliado un pedido con diferencia o sin pago, con el motivo a la vista. Si falta dinero, lo normal es subir el pago complementario a `pagos/`. |
| `cancelar_solicitud` | folio, motivo | Cancela una solicitud de CFDI de ingreso. La nueva solicitud sale cuando llega después una fila `datos_fiscales` (aunque sea con los mismos datos) y queda relacionada como sustitución (tipo 04). |

Las filas se aplican en orden; si `canal` va vacío se deduce del pedido. El inventario se corrige con `ajustes/` y las devoluciones con `devoluciones/`.

## Configuración

| Archivo | Qué contiene |
|---|---|
| `config/canales.csv` | comisión %, cuota fija, si liquida neto, si reembolsa comisión en devolución, días para pagar, si usa colchón |
| `config/productos.csv` | catálogo con costo, punto de reorden y claves SAT |
| `config/inventario_inicial.csv` | existencias del arranque (solo se usa si no hay `estado/inventario.csv`) |
| `config/parametros.json` | colchón, umbral de alta rotación, tolerancia, IVA, margen mínimo y datos del emisor |

Agregar un tercer canal = una fila en `canales.csv` y una carpeta de entrada.

## Pruebas

```bash
python -m unittest discover -s flujo/pruebas -v
```

18 pruebas cubren los tres procesos, el cambio de tercer canal y las correcciones, incluidos los valores calculados a mano (ver `8-cierre.md`). Corren solas en Actions cada vez que cambia el código.

## Reiniciar los datos para una demostración

Borra el contenido de `flujo/estado/` y `flujo/salida/` (deja los `.gitkeep`) y haz commit. La siguiente corrida arranca con `config/inventario_inicial.csv`.
