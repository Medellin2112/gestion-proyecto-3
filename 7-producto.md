# 7. Producto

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

```mermaid
flowchart LR
    A[Archivo nuevo en flujo/entrada] --> P1[Proceso 1 · Inventario]
    P1 --> P2[Proceso 2 · Pagos y CFDI]
    P2 --> P3[Proceso 3 · Rentabilidad]
    P1 -.-> I1[[Issue almacén]]
    P2 -.-> I2[[Issue contador]]
    P3 -.-> I3[[Issue dueño]]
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
