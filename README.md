# gestion-proyecto-3

![Flujo Claro Consultores](comercial/imagen/logo-flujo-claro.png)

**Consultora:** Flujo Claro Consultores · **Consultor:** Jesus Medellin
**Cliente:** Comercializadora Tres Mercados (vende en su tienda en línea y en un marketplace)

Automatización en la nube (GitHub Actions + Python) de tres procesos encadenados que corren solos:

1. **Inventario:** cada venta, en cualquier canal, descuenta el inventario único y publica las existencias del otro canal en minutos (máximo 30).
2. **Pagos y facturas:** cada día (programado a las 07:00, y además cada vez que llegan datos) concilia pagos contra pedidos (con la comisión de cada canal) y genera las solicitudes de CFDI y de nota de crédito.
3. **Rentabilidad:** cada lunes (programado a las 08:00) el dueño recibe la ganancia real por producto y canal, con comisiones, envíos y devoluciones parciales.

**Probarlo:** sube un archivo a `flujo/entrada/marketplace/` (o `tienda/`, `pagos/`, `devoluciones/`, `correcciones/`) desde la web de GitHub y mira la pestaña **Actions** y los **Issues**. Instrucciones en [flujo/README.md](flujo/README.md).

[![Proceso 1](../../actions/workflows/proceso1-inventario.yml/badge.svg)](../../actions/workflows/proceso1-inventario.yml) [![Proceso 2](../../actions/workflows/proceso2-pagos-cfdi.yml/badge.svg)](../../actions/workflows/proceso2-pagos-cfdi.yml) [![Proceso 3](../../actions/workflows/proceso3-rentabilidad.yml/badge.svg)](../../actions/workflows/proceso3-rentabilidad.yml) [![Pruebas](../../actions/workflows/pruebas.yml/badge.svg)](../../actions/workflows/pruebas.yml)

## Documentos
| Misión | Archivo |
|---|---|
| 1. Acta e interesados | [1-acta.md](1-acta.md) |
| 2. Alcance: requisitos y EDT | [2-alcance.md](2-alcance.md) |
| 3. Cronograma y costos | [3-cronograma.md](3-cronograma.md) |
| 4. Herramientas y arquitectura | [4-herramientas.md](4-herramientas.md) |
| 5. Riesgos | [5-riesgos.md](5-riesgos.md) |
| 6. Control y cambios | [6-control.md](6-control.md) |
| 7. Producto | [7-producto.md](7-producto.md) · [flujo/](flujo/) · [video](flujo/video/video-proyecto3.mp4) |
| 8. Calidad y cierre | [8-cierre.md](8-cierre.md) |
| Paquete comercial | [comercial/](comercial/): identidad, propuesta, contrato, carta y estrategia de venta |

**Video:** [flujo/video/video-proyecto3.mp4](flujo/video/video-proyecto3.mp4) · [guion](flujo/video/README.md)
**Tablero:** [liga al GitHub Project]
