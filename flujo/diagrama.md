# Diagrama del flujo de los 3 procesos

Disparadores, pasos, decisiones, paso de datos de un proceso al siguiente y el aviso que recibe cada interesado. Las reglas de cada decisión están al final.

| Proceso | Disparador | Resultado | Aviso |
|---|---|---|---|
| **1. Inventario único** | Llega un archivo a `flujo/entrada/` (push) y cada 30 min | Inventario único, bitácora de movimientos y existencias para cada canal en [`flujo/salida/canales/`](flujo/salida/canales/) | Almacén: stock bajo, agotado, sobreventa, datos rechazados |
| **2. Pagos y CFDI** | En cadena después del 1 y programado diario a las 07:00 | Conciliación con la comisión de cada canal y solicitudes de CFDI y de nota de crédito en [`flujo/salida/cfdi/`](flujo/salida/cfdi/) | Contador: reporte diario y cierre de mes |
| **3. Rentabilidad** | En cadena después del 2 y programado los lunes a las 08:00 | Ganancia real por producto y canal en [`flujo/salida/reportes/rentabilidad/`](flujo/salida/reportes/rentabilidad/) | Dueño: reporte semanal y productos no rentables |

Disparadores, pasos, decisiones, dónde pasan los datos de un proceso al siguiente y qué recibe cada interesado:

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

## Arquitectura: dónde vive cada dato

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

## Qué lee y qué escribe cada proceso

| Proceso | Disparador | Lee | Escribe | Avisa a |
|---|---|---|---|---|
| 1. Inventario | push a `flujo/entrada/**`, cron `7,37 * * * *`, manual | ventas de tienda y marketplace, devoluciones, ajustes | `estado/inventario.csv`, `estado/movimientos.csv` (bitácora), `salida/canales/existencias_*.csv`, `salida/reportes/inventario/` | almacén: stock bajo, agotado, sobreventa, datos rechazados |
| 2. Pagos y CFDI | cadena desde el proceso 1, cron diario 13:00 UTC = 07:00 CDMX, manual | `estado/pedidos.csv`, `lineas.csv`, `devoluciones.csv`, `entrada/pagos/` | `estado/conciliacion.csv`, `estado/cfdi.csv`, `salida/cfdi/**.json`, `salida/reportes/conciliacion/AAAA-MM-DD.md` | contador: reporte diario; último día del mes, ventas facturables sin solicitud |
| 3. Rentabilidad | cadena desde el proceso 2, cron lunes 14:00 UTC = 08:00 CDMX, manual | estado de los procesos 1 y 2 | `salida/reportes/rentabilidad/AAAA-Www.md`, `rentabilidad.csv`, `ultimo.md` | dueño: reporte semanal y productos que dejan de ser rentables en el marketplace |

## Reglas de negocio de las decisiones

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
