# Video de 3 minutos (Misión 7)

**Archivo:** [video-proyecto3.mp4](video-proyecto3.mp4) (2 min 52 s, 1280×720, con subtítulos y sin voz).

Muestra una corrida real del 2 de diciembre de 2026: se suben al repo dos devoluciones parciales, dos pagos y un reabasto (commit `2ae5c4c`). Sin tocar nada más, la cadena **Proceso 1 → Proceso 2 → Proceso 3** terminó en 38 segundos ([corrida del proceso 1](https://github.com/Medellin2112/gestion-proyecto-3/actions/runs/46912802106)). Las pantallas muestran los archivos reales que dejó esa corrida.

## Guion para grabar la voz

Lee el texto de la tercera columna mientras corre el video. Puedes grabar la voz encima con Clipchamp (viene en Windows), CapCut o el editor de fotos del celular, y subir el resultado a YouTube como **No listado** para poner la liga en el README.

| Tiempo | Pantalla | Qué decir |
|---|---|---|
| 0:00 – 0:06 | Portada | Buenos días. Soy Jesus Medellin, de Flujo Claro Consultores. Les presento la automatización de inventario, facturación y rentabilidad para Comercializadora Tres Mercados. |
| 0:06 – 0:20 | El problema del cliente | Tres Mercados vende el mismo inventario en dos canales. Hoy el almacén sufre sobreventas, el contador cuadra todo a mano y el dueño no conoce su ganancia real. |
| 0:20 – 0:35 | La solución: 3 procesos encadenados en la nube | La solución son tres procesos que corren solos en GitHub Actions. Cada uno dispara al siguiente, y además cada uno tiene su propio horario. |
| 0:35 – 0:45 | Todo vive en el repositorio | Todo vive en el repositorio: la configuración, las entradas, el código, el estado y las salidas. Nada corre en una computadora personal. |
| 0:45 – 0:58 | Único paso humano: subir los archivos | El único paso humano es subir los archivos. Aquí llegan dos devoluciones parciales, dos pagos del marketplace y un reabasto. Nadie toca nada más. |
| 0:58 – 1:14 | GitHub Actions: la cadena corre sola | En Actions se ve la cadena: el archivo dispara el proceso 1; al terminar, él dispara el proceso 2 y este el proceso 3. Todo terminó en menos de un minuto. |
| 1:14 – 1:29 | Proceso 1 · Inventario único | El proceso 1 regresó las piezas devueltas al inventario y sumó el reabasto. La tabla muestra lo que se publica en la tienda y en el marketplace. |
| 1:29 – 1:39 | Existencias para el otro canal | Este es el archivo de existencias para el marketplace. A los productos de alta rotación se les resta un colchón de dos piezas para no sobrevender. |
| 1:39 – 1:54 | Proceso 2 · Conciliación de pagos y CFDI | El proceso 2 concilia cada pago con la comisión de su canal. Detecta el pago corto de T-1002 y un pago sin pedido, y deja pendiente la factura con RFC inválido. |
| 1:54 – 2:07 | Nota de crédito por devolución parcial | Como el pedido M-5001 ya tenía solicitud de factura, la devolución de un cargador generó una solicitud de nota de crédito ligada a esa factura. El contador solo timbra. |
| 2:07 – 2:22 | Proceso 3 · Ganancia real por producto y canal | El proceso 3 calcula la ganancia real de la semana, sin IVA y descontando la comisión de cada canal, envíos y devoluciones parciales. Señala los productos poco rentables en el marketplace. |
| 2:22 – 2:32 | Avisos automáticos a cada interesado | Cada interesado recibe sus avisos como Issues con su etiqueta: el almacén, el contador y el dueño. GitHub les manda un correo, sin páginas web. |
| 2:32 – 2:42 | Calidad: 12 pruebas automáticas en verde | Doce pruebas automáticas corren en la nube. Una de ellas compara el resultado contra un cálculo de rentabilidad hecho a mano. |
| 2:42 – 2:52 | Resultado | Resultado: inventario sincronizado en menos de un minuto, cero pasos manuales, costo de operación de cero pesos y la inversión se recupera en dos meses. Gracias. |

## Si prefieres grabarlo en vivo

1. Abre el repo en el navegador y empieza a grabar la pantalla (Windows: `Win + Alt + R`, o la Xbox Game Bar).
2. Sube un archivo de `flujo/datos-prueba/lote-2/marketplace/` a `flujo/entrada/marketplace/`.
3. Muestra la pestaña **Actions** mientras corren los 3 procesos.
4. Abre `flujo/salida/canales/existencias_marketplace.csv`, el reporte de conciliación del día, una nota de crédito en `flujo/salida/cfdi/notas_credito/` y `flujo/salida/reportes/rentabilidad/ultimo.md`.
5. Termina en **Issues** y con los números del resultado: menos de 1 minuto, 0 pasos manuales, $0 al mes, ROI de 488 %.
