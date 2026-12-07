# Misión 1. Acta de constitución e interesados

**Proyecto:** gestion-proyecto-3 · Comercializadora Tres Mercados\
**Versión:** 1.0 · 30 de noviembre de 2026

| Campo | Contenido |
|---|---|
| Proyecto | Automatización de inventario, facturación y rentabilidad multicanal |
| Cliente | Comercializadora Tres Mercados (tienda en línea propia + marketplace) |
| Consultora | Flujo Claro Consultores |
| Consultor responsable | Jesus Medellin |
| Fecha de inicio | 30 de noviembre de 2026 |
| Fecha límite | 7 de diciembre de 2026, 7:00 a.m. |

## 1. Acta de constitución

### Propósito
La comercializadora vende el mismo inventario en dos canales. Hoy un canal no se entera de las ventas del otro a tiempo, la conciliación de pagos y la facturación se hacen a mano y el dueño no sabe cuánto gana de verdad por producto en cada canal. El proyecto automatiza tres procesos encadenados para que el inventario sea único, ninguna venta facturable se quede sin factura y el dueño decida con números reales.

### Objetivos medibles
1. **Inventario:** el 100 % de las ventas de cualquier canal descuentan el inventario único y actualizan las existencias del otro canal en **menos de 30 minutos**, con **0 sobreventas** en los datos de prueba.
2. **Pagos y facturas:** cada día a las **07:00** se concilia el **100 %** de los pagos contra pedidos, y se genera la solicitud de CFDI para el **100 %** de los pedidos que la pidieron con datos fiscales completos.
3. **Rentabilidad:** cada lunes a las **08:00** el dueño recibe la ganancia real por producto y por canal, descontando comisiones, envíos y devoluciones, con **0 diferencias** contra un cálculo manual de muestra.
4. **Operación:** el costo mensual de servicios en la nube es **≤ $600 MXN**.

### Alcance general
- Proceso 1, Inventario: lectura de ventas de la tienda en línea y de los archivos del marketplace, inventario único, actualización de existencias del otro canal y bitácora de movimientos.
- Proceso 2, Pagos y facturas: conciliación diaria pago ↔ pedido, reporte de diferencias y solicitud de CFDI (y de nota de crédito por devolución parcial ya facturada).
- Proceso 3, Rentabilidad: reporte semanal por producto y canal con comisión de cada canal, envíos y devoluciones parciales.
- Avisos automáticos a cada interesado.
- Todo corre en la nube sin intervención humana; código y exportes en GitHub.

### Lo que queda fuera
- Timbrado del CFDI ante el SAT (solo se genera la solicitud con los datos).
- Conexión a cuentas reales del marketplace, banco o tienda (se usan archivos y datos simulados del docente).
- Páginas web, paneles en HTML o chatbots.
- Gestión de envíos, paqueterías o compras a proveedores.
- Operar más de dos canales de venta. El flujo queda preparado para agregar uno por configuración (RF-14), pero darlo de alta entra por solicitud de cambio.

### Supuestos
- El docente entrega los archivos del marketplace en un formato estable (CSV o similar) y con una ubicación fija.
- Cada producto tiene un SKU único que es el mismo en los dos canales.
- La comisión de cada canal es un porcentaje y/o una cuota fija por venta, y se conoce de antemano.
- Los datos fiscales del cliente llegan con el pedido cuando pide factura.
- Los datos son inventados y el volumen es el de una comercializadora pequeña (~40 pedidos al día, supuesto usado en la Misión 3).

### Presupuesto
- **Operación:** hasta $600 MXN al mes en servicios (límite del cliente).
- **Construcción:** se calcula en la Misión 3 (horas PERT × tarifa justificada con fuente).

### Criterio de éxito
El día de la entrega, con datos de prueba que no se han visto antes, el docente dispara el proceso, nadie vuelve a tocar nada y los tres procesos llegan solos al resultado correcto, respetando las dos restricciones (comisión distinta por canal y devoluciones parciales). Con eso el cliente firma el acta de aceptación.

---

## 2. Análisis de interesados

### Matriz de poder e interés

| Interesado | Poder (alto/bajo) | Interés (alto/bajo) | Qué quiere | Qué cede | Estrategia |
|---|---|---|---|---|---|
| Dueño | Alto | Alto | Saber qué productos dejan de ser rentables en el marketplace | Las ventas que bloquea el stock de seguridad del marketplace | **Gestionar de cerca:** valida el formato del reporte del lunes y aprueba los cambios |
| Encargado de almacén | Bajo | Alto | No vender nunca lo que no hay | Vender hasta la última pieza en el marketplace; el colchón se aplica solo a productos de alta rotación | **Mantener informado:** alerta inmediata de stock bajo y bitácora de cada movimiento |
| Contador externo | Bajo | Alto | Que ninguna venta facturable se quede sin factura al cierre del mes | Que el flujo genere solicitudes de CFDI, no timbres, y que las pendientes se resuelvan en un corte de fin de mes | **Mantener informado:** lista diaria de solicitudes y reporte de pendientes antes del cierre |

> Nota: almacén y contador tienen poder *bajo* porque no deciden el presupuesto ni el alcance; los dos tienen interés *alto* porque el flujo cambia su trabajo diario.

## 3. Resolución del conflicto

**El conflicto.** El inventario del otro canal se actualiza hasta 30 minutos después de una venta. En esa ventana puede venderse la misma pieza dos veces. Para cumplir con el almacén ("nunca vender lo que no hay") hay que publicar en el marketplace menos piezas de las que hay, y eso le quita ventas al dueño. Además, una devolución parcial de un pedido ya facturado cambia la ganancia del dueño y obliga al contador a emitir una nota de crédito.

**La decisión.**
1. Se publica en el marketplace `existencia − colchón`. El colchón es de 2 piezas **solo** para productos con más de 3 ventas por día (promedio de los últimos 7 días); para los demás es 0.
2. Cuando la existencia de un producto llega a 0 en el inventario único, se marca agotado en los dos canales en la siguiente sincronización.
3. Una devolución parcial se registra por línea de pedido: regresa la pieza al inventario, genera la solicitud de nota de crédito si ya había factura y se resta en el reporte de rentabilidad de la semana en que ocurre.
4. El último día del mes el contador recibe la lista de ventas facturables sin solicitud de CFDI (debe salir vacía).

**Qué cede cada uno.**
- **Dueño:** acepta perder algunas ventas en productos de alta rotación a cambio de no tener cancelaciones ni mala calificación en el marketplace.
- **Encargado de almacén:** acepta que el riesgo no es 0 en productos de baja rotación sin colchón, a cambio de una alerta en cuanto ocurra una sobreventa.
- **Contador:** acepta revisar y timbrar él mismo, a partir de las solicitudes, en lugar de recibir facturas ya timbradas.
