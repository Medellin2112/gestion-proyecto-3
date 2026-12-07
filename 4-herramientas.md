# Misión 4. Herramientas y arquitectura

**Proyecto:** gestion-proyecto-3 · Comercializadora Tres Mercados\
**Versión:** 1.1 · 7 de diciembre de 2026 · versiones exactas tomadas del log de Actions

## 1. Comparación de 4 opciones

Precios y límites consultados el **1 de diciembre de 2026** en las ligas indicadas. Las cifras en USD o EUR se dejan en su moneda original; para convertir se usa el [tipo de cambio FIX de Banxico](https://www.banxico.org.mx/tipcamb/tipCamMIAction.do) del día de la compra.

| Criterio | GitHub Actions + Python | n8n Cloud | Make | Zapier |
|---|---|---|---|---|
| Plan más barato que sirve | Gratis en repo público; privado: $12 USD de cómputo incluidos al mes en GitHub Free ([fuente](https://docs.github.com/en/billing/concepts/product-billing/github-actions)) | Starter, 20 € al mes facturado anual, 2,500 ejecuciones al mes; sin plan gratuito en la nube, solo prueba ([fuente](https://n8n.io/pricing)) | Free: 1,000 créditos al mes ([fuente](https://www.make.com/en/pricing)) | Free: 100 tareas al mes, revisión cada 15 min, solo Zaps de 2 pasos; Professional desde $19.99 USD al mes ([fuente](https://zapier.com/pricing)) |
| ¿Alcanza el volumen? (proceso 1 cada 30 min = 1,440 ejecuciones/mes + procesos 2 y 3) | **Sí**, ~1,700 min dentro de lo gratis | Sí en Starter (2,500), con poco margen | **No**: cada ejecución consume varios créditos; 1,440 corridas × varios módulos rebasa 1,000 | **No**: 100 tareas y 2 pasos no alcanzan |
| Costo mensual estimado | **$0** | 20 € (dentro de $600 MXN, pero no es $0) | plan de pago necesario | plan de pago necesario |
| Disparadores | push (archivo nuevo), cron cada 5 min o más, manual, cadena entre workflows ([fuente](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)) | cron, webhook, Drive | cron, webhook | sondeo 15 min en Free |
| Reglas complejas (comisión por canal, devolución parcial, CFDI) | código Python con pruebas automáticas | nodos + Code node | módulos + funciones | limitado en Free |
| Vive en GitHub (regla del proyecto) | **Sí**, código, datos, ejecuciones y avisos en el mismo repo | Se exporta el JSON del flujo | Se exporta el blueprint | No se exporta fácil |
| Versionado y revisión del docente | historial de commits por corrida | manual | manual | manual |
| Dependencia del proveedor (si sube su precio o cierra) | Bajo: el código es Python normal y corre igual en otro servicio con cron (GitLab CI, un servidor propio) | Medio: el flujo se exporta en JSON y n8n se puede instalar en un servidor propio | Alto: el blueprint solo funciona dentro de Make | Alto: los Zaps no se pueden llevar a otra herramienta |
| Riesgo principal | cron puede retrasarse en horas de carga; repos públicos sin actividad 60 días se pausan | prueba gratuita termina; límite de ejecuciones | créditos se agotan a mitad de mes | tareas se agotan |

### Matriz ponderada (1 a 5)

Criterios mínimos que pide el proyecto. Cada calificación sale de la tabla de arriba.

| Criterio | Peso | GitHub Actions | n8n Cloud | Make | Zapier |
|---|---:|---:|---:|---:|---:|
| Cumple las 2 restricciones (comisión por canal, devolución parcial) con pruebas | 20 % | 5 | 4 | 3 | 2 |
| Tiene los disparadores necesarios (archivo nuevo, horario, cadena) | 15 % | 5 | 5 | 4 | 3 |
| Corre en la nube con la computadora apagada | 10 % | 5 | 5 | 5 | 5 |
| Costo mensual con el volumen del cliente | 20 % | 5 | 3 | 2 | 2 |
| Límites del plan gratuito | 10 % | 4 | 2 | 1 | 1 |
| Dependencia del proveedor | 10 % | 4 | 3 | 2 | 1 |
| Se puede exportar y versionar en GitHub | 15 % | 5 | 3 | 3 | 1 |
| **Total** | 100 % | **4.80** | **3.60** | **2.85** | **2.10** |

**Elección: GitHub Actions + Python 3.12.**

## 2. Ficha del stack

Versiones tomadas del log de la corrida del 6 de diciembre ([proceso 2](https://github.com/Medellin2112/gestion-proyecto-3/actions/runs/47701319251)).

| Pieza | Tipo | Versión exacta | Qué hace | Alternativa descartada |
|---|---|---|---|---|
| GitHub Actions | Servicio | runner `ubuntu-latest` = imagen ubuntu-26.04, versión 20261129.15.1 | corre los 3 procesos en la nube por push, horario o cadena | n8n Cloud (costo y exportación) |
| Python | Lenguaje de programación | CPython 3.12.16 | reglas de negocio de los 3 procesos | JavaScript en Node: no aporta ventaja para este flujo |
| Biblioteca estándar de Python (`csv`, `json`, `decimal`, `zoneinfo`, `hashlib`) | Librería | la de CPython 3.12.16 | leer archivos, dinero sin errores de redondeo, hora de México, huella de archivos | pandas: más pesado y hay que instalarlo en cada corrida |
| `actions/checkout` y `actions/setup-python` | Librería (acciones de GitHub) | v4 y v5 | bajar el repo e instalar Python en el runner | instalar Python a mano en cada workflow |
| GitHub CLI (`gh`) | Herramienta | la incluida en la imagen ubuntu-26.04 20261129.15.1 | encadenar procesos (`gh workflow run`) y abrir los avisos | evento `workflow_run`: dispara aunque no haya datos nuevos |
| CSV, JSON y Markdown | Formato de datos | CSV UTF-8, JSON (solicitudes CFDI 4.0), Markdown (reportes) | estado del negocio, solicitudes de factura y reportes | base de datos SQLite: no se ve el cambio en cada commit |
| GitHub Issues | Servicio | GitHub.com | avisos al almacén, contador y dueño (GitHub manda correo) | bot de Telegram: sería un chat y necesita un token más |
| `unittest` | Librería | la de CPython 3.12.16 | 18 pruebas automáticas en el workflow `Pruebas` | pytest: hay que instalarlo |
| `GITHUB_TOKEN` | Secreto de la herramienta | lo crea GitHub en cada corrida | permiso para guardar commits, abrir issues y disparar workflows; no hay claves en el código | token personal guardado en secretos: caduca y hay que rotarlo |

## 3. Arquitectura

```mermaid
flowchart TB
    Docente([Docente / canales]) -- "sube CSV/JSON" --> E[flujo/entrada/]
    E -- push --> W1
    Cron1((cada 30 min)) --> W1
    Cron2((diario 07:00)) --> W2
    Cron3((lunes 08:00)) --> W3
    subgraph Actions[GitHub Actions]
        W1[Proceso 1 · Inventario] -- "gh workflow run<br/>si hubo cambios" --> W2[Proceso 2 · Pagos y CFDI]
        W2 -- "gh workflow run" --> W3[Proceso 3 · Rentabilidad]
    end
    W1 <--> S1[(estado: inventario,<br/>movimientos, pedidos)]
    W2 <--> S2[(estado: pagos,<br/>conciliación, cfdi)]
    S1 --> W2
    S1 & S2 --> W3
    W1 --> O1[salida/canales/existencias_*.csv]
    W2 --> O2[salida/cfdi/*.json]
    W3 --> O3[salida/reportes/rentabilidad/]
    W1 -.-> I1[[Issue almacén]]
    W2 -.-> I2[[Issue contador]]
    W3 -.-> I3[[Issue dueño]]
```

El detalle de entradas, salidas y reglas está en [`flujo/README.md`](flujo/README.md).

## 4. Decisiones de diseño

| # | Qué había que decidir | Opciones | Qué elegí | Consecuencia |
|---|---|---|---|---|
| D1 | Con qué herramienta construir | GitHub Actions + Python, n8n, Make, Zapier | GitHub Actions + Python (matriz: 4.80) | $0 al mes y todo vive en el repo; a cambio hay que programar, y eso se cubre con pruebas automáticas |
| D2 | Cómo se dispara el proceso 1 | push de un archivo nuevo, horario cada 5 min, horario cada 30 min | push + horario cada 30 min de respaldo | el inventario se actualiza en 1 a 3 min; el horario de GitHub se atrasa (riesgo R3), por eso no es el disparador principal |
| D3 | Cómo pasa la salida de un proceso al siguiente | evento `workflow_run`, `gh workflow run` desde el paso final, un solo workflow con los 3 procesos | `gh workflow run`, solo si hubo datos nuevos | las corridas vacías no gastan minutos; cada proceso tiene además su propio horario (07:00 y lunes 08:00) |
| D4 | Dónde se guardan los datos | base de datos en la nube, Google Sheets, CSV en el repo | CSV en `flujo/estado/`, cada proceso dueño de sus archivos | los commits de distintos procesos no chocan y el historial de Git es la bitácora; las reglas que cambian (comisiones, colchón, IVA) viven en `flujo/config/` |
| D5 | Cómo se corrige un dato mal capturado (RFC, pago sin pedido) | editar `estado/` a mano, volver a subir el archivo, un archivo de correcciones | archivo de correcciones en `flujo/entrada/correcciones/` (cambio CI-01) | toda corrección queda registrada con su resultado y nunca se edita el estado a mano |
