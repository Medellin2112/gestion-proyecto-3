# 4. Herramientas y arquitectura

## Comparación de 4 herramientas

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
| Riesgo principal | cron puede retrasarse en horas de carga; repos públicos sin actividad 60 días se pausan | prueba gratuita termina; límite de ejecuciones | créditos se agotan a mitad de mes | tareas se agotan |

### Puntaje ponderado (1 a 5)

| Criterio | Peso | GitHub Actions | n8n Cloud | Make | Zapier |
|---|---:|---:|---:|---:|---:|
| Costo dentro de $600 MXN | 25 % | 5 | 3 | 2 | 2 |
| Corre solo sin intervención | 25 % | 5 | 5 | 4 | 3 |
| Maneja las 2 restricciones con pruebas | 20 % | 5 | 4 | 3 | 2 |
| Vive y se versiona en GitHub | 20 % | 5 | 3 | 3 | 1 |
| Curva de aprendizaje | 10 % | 3 | 4 | 4 | 5 |
| **Total** | | **4.80** | **3.80** | **3.10** | **2.35** |

**Elección: GitHub Actions + Python 3.12.**

## Ficha del stack

| Pieza | Elección | Para qué |
|---|---|---|
| Orquestador en la nube | GitHub Actions (runner `ubuntu-latest`) | disparadores push, cron y cadena entre procesos |
| Lenguaje | Python 3.12, solo biblioteca estándar | reglas de negocio; arranca en segundos sin instalar paquetes |
| Almacenamiento | archivos CSV y JSON en el repo (`flujo/estado/`) | fuente única de datos, cada cambio queda en un commit |
| Entradas | carpetas `flujo/entrada/*` | el docente sube archivos desde la web de GitHub |
| Salidas | CSV de existencias por canal, JSON de solicitudes CFDI, reportes Markdown | lo que recibe cada canal e interesado |
| Avisos | GitHub Issues con etiqueta por interesado (`almacen`, `contador`, `dueno`) | GitHub notifica por correo; no hay HTML ni chat |
| Pruebas | `unittest` en el workflow `Pruebas` | 18 pruebas, incluida la muestra calculada a mano |
| Credenciales | `GITHUB_TOKEN` automático del workflow | no hay secretos que administrar |

## Arquitectura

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

## Decisiones de arquitectura

**D1. GitHub Actions en lugar de una plataforma sin código.** Es la única opción evaluada que cuesta $0 con el volumen real y deja código, datos, ejecuciones y avisos en el repositorio que revisa el docente. *Costo de la decisión:* hay que programar en Python, lo que se compensa con pruebas automáticas.

**D2. Disparo por archivo nuevo (push) más cron de respaldo cada 30 min.** El push da latencia de 1 a 3 minutos, muy por debajo de los 30 minutos del objetivo; el cron cubre el caso documentado de que un evento se retrase o se pierda en horas de alta carga. *Alternativa descartada:* cron cada 5 min, que gasta más minutos y no mejora la latencia real.

**D3. Cadena explícita con `gh workflow run` en lugar de `workflow_run`.** El proceso 1 solo dispara el 2 cuando hubo datos nuevos, y el 2 dispara el 3. Así las corridas vacías del cron no gastan minutos en los procesos 2 y 3, y cada proceso también tiene su propio horario (07:00 y lunes 08:00) para correr aunque no lleguen datos. GitHub no garantiza la hora del cron (riesgo R3), por eso el disparador principal es el push y la cadena.

**D4. Archivos CSV en el repo como base de datos, cada proceso dueño de sus archivos.** El proceso 1 escribe inventario, movimientos y pedidos; el 2, pagos, conciliación y CFDI; el 3, reportes. Como nunca escriben el mismo archivo, sus commits no chocan, y el historial de Git es la bitácora completa y auditable. Las reglas variables (comisiones, colchón, IVA) viven en `flujo/config/`, no en el código, para que un cambio del cliente sea de configuración.
