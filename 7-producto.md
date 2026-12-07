# Misión 7. Producto

**Proyecto:** gestion-proyecto-3 · Comercializadora Tres Mercados\
**Versión:** 1.4 · 7 de diciembre de 2026 · flujo versión 1.4 (`flujo/VERSIONES.md`)

**Entregable:** los 3 procesos corriendo solos en la nube y un video de 3 minutos.

| Pieza | Dónde está |
|---|---|
| Flujo completo (código, configuración, entradas, estado y salidas) | [`/flujo`](flujo/) · cómo funciona: [`flujo/README.md`](flujo/README.md) |
| Workflows en la nube (GitHub Actions) | [`.github/workflows/`](.github/workflows/) |
| Ejecuciones | [pestaña Actions](../../actions) |
| Video de 3 minutos | [`flujo/video/video-proyecto3.mp4`](flujo/video/video-proyecto3.mp4) · [guion](flujo/video/README.md) |
| Versiones del flujo | [`flujo/VERSIONES.md`](flujo/VERSIONES.md) |
| Pruebas automáticas | [`flujo/pruebas/`](flujo/pruebas/) (18 pruebas) |

## Los 3 procesos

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

## Evidencia de que corre solo en la nube

| Fecha | Qué se subió | Resultado | Corrida |
|---|---|---|---|
| 2 dic 2026, 08:59 | Lote 1: ventas de tienda y marketplace y pagos | Cadena 1 → 2 → 3 en verde; 4 avisos | [proceso 1](https://github.com/Medellin2112/gestion-proyecto-3/actions/runs/46909194248) |
| 2 dic 2026, 09:17 | Lote 2: devoluciones parciales, pagos y reabasto | Cadena completa en 38 s; 2 notas de crédito | [proceso 1](https://github.com/Medellin2112/gestion-proyecto-3/actions/runs/46912802106) |
| 2 dic 2026, 09:00 | Pruebas automáticas (versión 1.2) | 12 de 12 en verde | [pruebas](https://github.com/Medellin2112/gestion-proyecto-3/actions/runs/46909393097) |
| 3 dic 2026, 10:05 | Cambio CI-01 (correcciones), versión 1.4 | 18 de 18 en verde | [pruebas](https://github.com/Medellin2112/gestion-proyecto-3/actions/runs/47146501718) |
| 3 al 7 dic 2026 | Nada: corridas programadas | 15 corridas solas, todas en verde, pero GitHub retrasó varias horas el cron (riesgo R3, ver `5-riesgos.md`) | [historial](https://github.com/Medellin2112/gestion-proyecto-3/actions?query=event%3Aschedule) |

## Cómo probarlo

1. Sube un archivo de [`flujo/ejemplos/`](flujo/ejemplos/) a la carpeta del mismo nombre dentro de `flujo/entrada/` (**Add file → Upload files → Commit changes**).
2. No toques nada más. En **Actions** corren los procesos 1, 2 y 3 uno tras otro, en menos de un minuto.
3. Revisa `flujo/salida/` y la pestaña **Issues**.
4. Para corregir algo (un RFC mal escrito, un pago sin pedido, una diferencia), sube [`flujo/ejemplos/correcciones/`](flujo/ejemplos/correcciones/) a `flujo/entrada/correcciones/`. El resultado de cada corrección queda en `flujo/estado/correcciones.csv`.

Las reglas de negocio, los formatos de entrada y la configuración están en [`flujo/README.md`](flujo/README.md).
