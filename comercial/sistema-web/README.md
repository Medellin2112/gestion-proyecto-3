# Sistema web (complemento comercial)

Pantallas para mostrarle al cliente lo que produce el flujo: inventario, pedidos y pagos, facturas, ganancias y avisos. Lee en vivo los CSV de `flujo/estado/` y `flujo/salida/` de este repositorio.

> Es un complemento para la venta al cliente (`comercial/`). El producto evaluado del proyecto es el flujo de `/flujo`, que corre solo en la nube sin páginas web.

![Pantalla de resumen](captura-resumen.png)

## Qué puede hacer

- **Resumen:** indicadores del día, ganancia de la semana por canal, estado de los pedidos y pagos por revisar.
- **Tablas:** se ordenan con clic en el encabezado, tienen buscador, totales y botón *Descargar CSV* (abre en Excel).
- **Detalle del pedido:** clic en cualquier pedido muestra productos, comisión, envío, pagos, datos de factura, CFDI y devoluciones.
- **Detalle del producto:** existencia, lo publicado en cada canal, ganancia por semana e historial de movimientos.
- **Pagos sin pedido:** depósitos del canal que no corresponden a ningún pedido.
- **Simulador de precios:** cambia precio, comisión, cuota o envío por canal y ve la ganancia por pieza y el precio mínimo para el margen deseado, con las mismas reglas del flujo.
- **Filtros recordados**, modo claro/oscuro, impresión y actualización automática cada 2 minutos.

**Cómo verlo:** activa GitHub Pages en *Settings → Pages → Branch: main / (root)* y abre
`https://medellin2112.github.io/gestion-proyecto-3/comercial/sistema-web/`

También funciona descargando `index.html` y abriéndolo en el navegador.
