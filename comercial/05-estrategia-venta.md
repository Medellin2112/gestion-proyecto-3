# Cómo lo vamos a vender

> Plan comercial de Flujo Claro Consultores para vender la automatización a Comercializadora Tres Mercados y a otros comercios parecidos. Datos ficticios.

## 1. A quién le vendemos

**Cliente ideal:** un comercio pequeño o mediano en México que:
- vende el mismo inventario en **dos o más canales** (tienda en línea, marketplace, tienda física);
- tiene entre **20 y 300 pedidos al día**;
- tiene de 3 a 30 empleados y un contador externo;
- ya sufre sobreventas, conciliaciones a mano o no sabe su margen real por canal.

**Quién decide y quién influye:**

| Persona | Rol en la compra | Qué le importa | Mensaje para esa persona |
|---|---|---|---|
| Dueño | **Decide y paga** | Ganancia, reputación en el marketplace, costo | “Sabrá cada lunes qué producto le deja dinero y cuál no, y se paga en 2 meses.” |
| Encargado de almacén | Usuario, puede frenar la compra | No vender lo que no hay | “No más cancelaciones: el otro canal se actualiza en minutos y le llega una alerta si algo se agota.” |
| Contador | Usuario, influye mucho | Que ninguna venta quede sin factura | “Cada mañana tiene los pagos cuadrados y las solicitudes de CFDI listas; usted solo timbra.” |

## 2. Propuesta de valor (en una frase)

**“Tu inventario, tus pagos y tus ganancias, cuadrados solos todos los días, por $0 al mes de operación.”**

## 3. Oferta y precio

| Paquete | Precio sin IVA | Para quién |
|---|---:|---|
| Esencial: inventario único | $10,000 | Quien solo sufre sobreventas |
| **Completo: 3 procesos** | **$23,925** | El cliente ideal; es el que se recomienda |
| Soporte mensual | $1,000 al mes | Quien quiere ajustes sin cotizar cada vez |

**Por qué este precio:** sale de 87 h de trabajo a $250 por hora, una tarifa de mercado con fuente en `3-cronograma.md`. Contra 76 h al mes de trabajo manual que se eliminan, se recupera en 2 meses. Las plataformas sin código cobran una mensualidad para siempre (ver `4-herramientas.md`). Aquí el cliente paga una vez y opera gratis.

**Incentivos para cerrar:**
- Diagnóstico gratis de 1 hora.
- Si firma dentro de la vigencia de la propuesta (15 días), el primer mes de soporte va gratis.
- 30 días de garantía: si no cumple los criterios de aceptación, se corrige sin costo.

## 4. Cómo llegamos a los clientes

| Canal | Acción | Meta mensual |
|---|---|---:|
| Contactos directos | Carta de presentación (`04-carta-presentacion.md`) y llamada de seguimiento a comercios que venden en marketplace | 20 contactos |
| Contadores externos | Alianza: el contador recomienda y recibe 10 % de comisión por cliente cerrado | 3 contadores aliados |
| LinkedIn y grupos de vendedores de marketplace | Publicar el caso Tres Mercados con números: sobreventas evitadas y horas ahorradas | 4 publicaciones |
| Demostración en vivo | Video de 3 minutos del flujo funcionando | 1 video |
| Referidos | Cliente satisfecho que recomienda: 1 mes de soporte gratis | 1 referido |

## 5. Proceso de venta paso a paso

```mermaid
flowchart LR
    A[1. Contacto<br/>carta + llamada] --> B[2. Diagnóstico gratis<br/>1 h]
    B --> C[3. Demostración en vivo<br/>15 min con sus datos]
    C --> D[4. Propuesta<br/>en 24 h]
    D --> E[5. Resolver dudas<br/>y negociar]
    E --> F[6. Firma de contrato<br/>+ 50 % de anticipo]
    F --> G[7. Entrega en 7 días<br/>+ acta de aceptación]
    G --> H[8. Soporte y<br/>pedir referidos]
```

1. **Contacto:** enviar la carta y llamar a los 2 o 3 días.
2. **Diagnóstico gratis:** preguntar cuántos pedidos tienen, cuántas sobreventas al mes, cuánto tarda la conciliación y si conocen su margen por canal. Con esas respuestas se calcula el ahorro del cliente.
3. **Demostración en vivo:** subir un archivo de ventas al repositorio y mostrar cómo en 3 minutos se actualizan el inventario, la conciliación y el reporte, sin tocar nada.
4. **Propuesta:** enviarla en 24 h, con el ahorro calculado con sus propios números.
5. **Negociación:** se puede ajustar el alcance (paquete Esencial) o la forma de pago, pero no la tarifa por hora.
6. **Cierre:** contrato (`03-contrato.md`) y anticipo del 50 %.
7. **Entrega:** 7 días y acta de aceptación firmada.
8. **Después de la venta:** ofrecer soporte mensual y pedir un referido.

## 6. Guion de la demostración (15 minutos)

| Minuto | Qué se muestra | Qué se dice |
|---|---|---|
| 0–2 | El problema con sus números | “Hoy tienen X sobreventas al mes y su contador dedica Y horas a cuadrar.” |
| 2–5 | Se sube un archivo de ventas del marketplace | “Esto es lo único que alguien hace. Lo demás pasa solo.” |
| 5–8 | Actions: procesos 1, 2 y 3 corriendo; existencias de los dos canales | “El otro canal ya tiene las existencias nuevas. Si algo se agota, el almacén recibe una alerta.” |
| 8–11 | Conciliación y una solicitud de CFDI y de nota de crédito | “Su contador recibe esto cada mañana a las 7.” |
| 11–13 | Reporte de rentabilidad por canal | “Los audífonos dejan 51 % de margen en su tienda y 36 % en el marketplace. Con esto usted decide precios.” |
| 13–15 | Inversión, ROI y siguiente paso | “Se paga en 2 meses y cuesta $0 al mes. ¿Arrancamos el lunes?” |

## 7. Objeciones y respuestas

| Objeción | Respuesta |
|---|---|
| “Es caro.” | Cuesta lo mismo que 2 meses del trabajo manual que elimina, y después opera gratis. Una plataforma sin código cobra mensualidad para siempre. |
| “Ya usamos Excel.” | Excel no se entera solo de las ventas ni avisa a tiempo. Esto lee los mismos archivos que hoy exportan y hace el trabajo a las 7 de la mañana. |
| “¿Y si cambia el formato del marketplace?” | El flujo acepta varios formatos. Si llega uno que no entiende, lo aparta sin aplicarlo y avisa. El ajuste entra en el soporte mensual. |
| “¿Y mis datos?” | Viven en un repositorio privado del cliente, con historial de cada cambio, y el contrato incluye confidencialidad y cumplimiento de la ley de datos personales. |
| “¿Factura sola?” | Prepara la solicitud completa del CFDI 4.0. El contador revisa y timbra; así se evita facturar algo mal sin revisión. |
| “¿Y si quiero otro canal?” | Es configuración: una fila nueva y una carpeta. Se cotiza en horas, no como proyecto nuevo. |

## 8. Metas e indicadores de venta (primer trimestre)

| Indicador | Meta |
|---|---:|
| Contactos nuevos al mes | 20 |
| Diagnósticos realizados | 8 al mes (40 %) |
| Demostraciones | 5 al mes |
| Propuestas enviadas | 4 al mes |
| Contratos cerrados | 2 al mes (50 % de las propuestas) |
| Clientes con soporte mensual | 60 % de los cerrados |
| Ingreso del trimestre | 6 × $23,925 + soporte ≈ **$150,000** |
