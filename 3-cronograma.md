# Misión 3. Cronograma y costos

**Proyecto:** gestion-proyecto-3 · Comercializadora Tres Mercados\
**Versión:** 1.1 · 3 de diciembre de 2026 · línea base de 87.0 h; el paquete 4.4 se paga con la reserva

## 1. Estimación de tres puntos (PERT)

Tiempos en horas. Esperada = (O + 4M + P) / 6. ES y EF son el inicio y el fin más tempranos; LS y LF, los más tardíos (horas acumuladas). Holgura = LS − ES; los paquetes con holgura 0 forman la ruta crítica.

| Paquete | Actividad | O (h) | M (h) | P (h) | Esperada (h) | Depende de | ES | EF | LS | LF | Holgura | ¿Ruta crítica? |
|---|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---|
| 1.1 | Acta e interesados | 2 | 3 | 5 | 3.2 | — | 0 | 3.2 | 0.0 | 3.2 | 0.0 | **Sí** |
| 1.2 | Requisitos MoSCoW y EDT | 2 | 3 | 5 | 3.2 | 1.1 | 3.2 | 6.4 | 3.2 | 6.4 | 0.0 | **Sí** |
| 1.3 | PERT, Gantt y presupuestos | 3 | 4 | 6 | 4.2 | 1.2 | 6.4 | 10.6 | 40.9 | 45.1 | 34.5 | No |
| 2.1 | Comparación de herramientas y arquitectura | 3 | 4 | 7 | 4.3 | 1.2 | 6.4 | 10.7 | 6.4 | 10.7 | 0.0 | **Sí** |
| 2.2 | Modelo de datos y formatos de entrada | 2 | 3 | 5 | 3.2 | 2.1 | 10.7 | 13.9 | 10.7 | 13.9 | 0.0 | **Sí** |
| 3.1 | P1: lectura y normalización de archivos | 4 | 6 | 9 | 6.2 | 2.2 | 13.9 | 20.1 | 13.9 | 20.1 | 0.0 | **Sí** |
| 3.2 | P1: inventario único, bitácora y publicación | 4 | 6 | 10 | 6.3 | 3.1 | 20.1 | 26.4 | 20.1 | 26.4 | 0.0 | **Sí** |
| 3.3 | P1: disparador en la nube y guardado | 2 | 4 | 8 | 4.3 | 3.2 | 26.4 | 30.7 | 35.6 | 39.9 | 9.2 | No |
| 3.4 | P1: avisos al almacén | 2 | 3 | 5 | 3.2 | 3.3 | 30.7 | 33.9 | 39.9 | 43.1 | 9.2 | No |
| 1.4 | Registro de riesgos | 2 | 3 | 4 | 3.0 | 1.3 | 10.6 | 13.6 | 45.1 | 48.1 | 34.5 | No |
| 4.1 | P2: registro de pagos y conciliación | 4 | 6 | 9 | 6.2 | 3.2 | 26.4 | 32.6 | 26.4 | 32.6 | 0.0 | **Sí** |
| 4.2 | P2: solicitudes de CFDI y notas de crédito | 5 | 7 | 11 | 7.3 | 4.1 | 32.6 | 39.9 | 32.6 | 39.9 | 0.0 | **Sí** |
| 4.3 | P2: reporte diario y cierre de mes | 2 | 3 | 5 | 3.2 | 4.2 | 39.9 | 43.1 | 39.9 | 43.1 | 0.0 | **Sí** |
| 5.1 | P3: cálculo de rentabilidad | 4 | 6 | 9 | 6.2 | 4.1 | 32.6 | 38.8 | 33.7 | 39.9 | 1.1 | No |
| 5.2 | P3: reporte semanal y alertas al dueño | 2 | 3 | 5 | 3.2 | 5.1 | 38.8 | 42.0 | 39.9 | 43.1 | 1.1 | No |
| 1.5 | Valor ganado y solicitud de cambio | 2 | 3 | 5 | 3.2 | 1.4, 3.4 | 33.9 | 37.1 | 48.1 | 51.3 | 14.2 | No |
| 6.1 | Datos de prueba y pruebas automáticas | 4 | 6 | 9 | 6.2 | 3.4, 4.3, 5.2 | 43.1 | 49.3 | 43.1 | 49.3 | 0.0 | **Sí** |
| 6.2 | Documentación del flujo y versiones | 2 | 3 | 4 | 3.0 | 6.1 | 49.3 | 52.3 | 49.3 | 52.3 | 0.0 | **Sí** |
| 6.3 | Video de 3 minutos | 2 | 3 | 5 | 3.2 | 6.2 | 52.3 | 55.5 | 52.3 | 55.5 | 0.0 | **Sí** |
| 1.6 | Pruebas, indicadores, ROI y acta de aceptación | 3 | 4 | 6 | 4.2 | 6.1, 1.5 | 49.3 | 53.5 | 51.3 | 55.5 | 2.0 | No |

La tabla se genera con `python herramientas/pert.py` a partir de `herramientas/paquetes.csv`.

**Esfuerzo total:** 87.0 h (suma de la columna Esperada; son las mismas horas de la EDT en `2-alcance.md`). **Duración de la ruta crítica:** 55.5 h, con desviación estándar de 2.4 h.

### Paquete agregado por un cambio aprobado

No forma parte de la línea base (87.0 h). Se estimó con el mismo método y se paga con la reserva de contingencia (ver `6-control.md`, CI-01).

| Paquete | Actividad | O (h) | M (h) | P (h) | Esperada (h) | Depende de | ¿Ruta crítica? | Cuándo |
|---|---|---:|---:|---:|---:|---|---|---|
| 4.4 | P2: correcciones desde `flujo/entrada/correcciones/` (RF-13) | 2 | 3 | 5 | 3.2 | 4.2 | No (no mueve la entrega) | 3 dic |

## 2. Ruta crítica

`1.1 → 1.2 → 2.1 → 2.2 → 3.1 → 3.2 → 4.1 → 4.2 → 4.3 → 6.1 → 6.2 → 6.3`

Lectura: el producto (procesos 1 y 2) manda en el calendario; los documentos de gestión 1.3, 1.4 y 1.5 tienen holgura. Como el proyecto lo hace **una sola persona**, las actividades no se traslapan de verdad: el calendario real se mide por las 87 h de esfuerzo, y la ruta crítica dice qué paquetes no pueden retrasarse sin mover la entrega.

## 3. Calendario (Gantt)

Es la **línea base** (el plan aprobado el 30 de noviembre). El avance real contra este plan se mide en `6-control.md`.

```mermaid
gantt
    title Proyecto 3 · Comercializadora Tres Mercados (30 nov – 7 dic 2026)
    dateFormat  YYYY-MM-DD
    axisFormat  %d %b
    section Gestión
    1.1 Acta e interesados             :g1, 2026-11-30, 1d
    1.2 Requisitos y EDT               :g2, 2026-11-30, 1d
    1.3 PERT, Gantt y presupuestos     :g3, 2026-12-01, 1d
    1.4 Riesgos                        :g4, 2026-12-02, 1d
    1.5 Valor ganado y cambio          :g5, 2026-12-04, 1d
    1.6 Cierre y acta de aceptación    :g6, 2026-12-06, 1d
    section Diseño
    2.1 Herramientas y arquitectura    :d1, 2026-12-01, 1d
    2.2 Modelo de datos                :d2, 2026-12-01, 1d
    section Proceso 1
    3.1 Lectura y normalización        :crit, a1, 2026-12-01, 1d
    3.2 Inventario único               :crit, a2, 2026-12-01, 1d
    3.3 Disparador en la nube          :a3, 2026-12-02, 1d
    3.4 Avisos al almacén              :a4, 2026-12-02, 1d
    section Proceso 2
    4.1 Pagos y conciliación           :crit, b1, 2026-12-03, 1d
    4.2 CFDI y notas de crédito        :crit, b2, 2026-12-03, 1d
    4.3 Reporte diario y cierre        :crit, b3, 2026-12-04, 1d
    4.4 Correcciones (cambio CI-01)    :b4, 2026-12-03, 1d
    section Proceso 3
    5.1 Cálculo de rentabilidad        :c1, 2026-12-04, 1d
    5.2 Reporte y alertas              :c2, 2026-12-05, 1d
    section Calidad
    6.1 Datos y pruebas                :crit, q1, 2026-12-05, 1d
    6.2 Documentación y versiones      :crit, q2, 2026-12-06, 1d
    6.3 Video                          :crit, q3, 2026-12-06, 1d
    section Hitos
    Revisión 1                         :milestone, m1, 2026-12-02, 0d
    Revisión 2 (cambio del cliente)    :milestone, m2, 2026-12-04, 0d
    Entrega 7:00 a.m.                  :milestone, m3, 2026-12-07, 0d
```

## 4. Presupuesto de construcción

**Tarifa por hora.** Sueldo de referencia de un desarrollador Python en México: **$154.39 por hora** ($26,246 al mes), según [Jooble, “Salario de Desarrollador python en México”](https://mx.jooble.org/salary/desarrollador-python), con estadísticas al 18 de noviembre de 2026, consultado el 1 de diciembre de 2026.

| Concepto | Factor | Tarifa |
|---|---:|---:|
| Sueldo por hora (fuente arriba) | — | $154.39 |
| Carga social y prestaciones (supuesto de la consultora) | × 1.35 | $208.43 |
| Gastos generales y utilidad de la consultora (supuesto) | × 1.20 | $250.11 |
| **Tarifa usada** | | **$250.00 / h** |

| Concepto | Horas | Monto (MXN) |
|---|---:|---:|
| Gestión (1.1 a 1.6) | 21.0 | $5,250.00 |
| Diseño (2.1, 2.2) | 7.5 | $1,875.00 |
| Proceso 1 (3.1 a 3.4) | 20.0 | $5,000.00 |
| Proceso 2 (4.1 a 4.3) | 16.7 | $4,175.00 |
| Proceso 3 (5.1, 5.2) | 9.4 | $2,350.00 |
| Calidad y entrega (6.1 a 6.3) | 12.4 | $3,100.00 |
| **Subtotal (línea base de costo, BAC)** | **87.0** | **$21,750.00** |
| Reserva de contingencia 10 % (riesgos del top 4 y cambios aprobados) | | $2,175.00 |
| **Presupuesto de construcción** | | **$23,925.00** |

Uso de la reserva hasta hoy: cambio CI-01, 3.2 h = $800 (`6-control.md`). Quedan **$1,375 (5.5 h)** para el cambio del cliente y el riesgo del docente. El presupuesto total no cambia.

## 5. Presupuesto de operación mensual

Supuesto de volumen: ~40 pedidos al día, archivos de pocos KB.

| Concepto | Uso al mes | Precio y fuente (consultado el 1 dic 2026) | Costo al mes |
|---|---|---|---:|
| GitHub Actions, repositorio **público** | ~1,700 min | Gratis: “Standard GitHub-hosted runners in public repositories” no consumen minutos. [GitHub Docs: Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions) | **$0** |
| GitHub Actions, si el repo es **privado** | ~1,700 min Linux | Plan Free incluye $12 USD de cómputo al mes; Linux 2 núcleos a $0.006 USD/min (≈ 2,000 min). [misma fuente](https://docs.github.com/en/billing/concepts/product-billing/github-actions) | **$0** (≈ $10.20 USD de uso, dentro de lo incluido) |
| Almacenamiento (repo de pocos MB) | < 50 MB | Incluido en GitHub Free | $0 |
| Avisos (issues + correo de GitHub) | — | Incluido | $0 |
| **Total** | | | **$0 MXN** (límite del cliente: $600) |

**Cómo se calculan los minutos:** proceso 1 cada 30 min = 1,440 corridas al mes × ≤ 1 min; más ~90 cadenas de procesos 2 y 3 por archivos nuevos, 30 corridas diarias y 4 semanales ≈ 1,700 min. Aun redondeando cada corrida a 1 minuto completo, queda bajo los ~2,000 min incluidos.

**Holgura contra el límite:** si el volumen creciera 10 veces y el repo fuera privado, el excedente sería del orden de 15,000 min × $0.006 = $90 USD; para ese caso la respuesta es hacer público el repo de datos inventados o bajar el cron a cada hora (el push ya cubre la latencia).

## 6. Cambios aprobados y uso de la reserva

| Cambio | Horas | Costo | Reserva restante |
|---|---:|---:|---:|
| Inicio | — | — | $2,175 (8.7 h) |
| CI-01 · correcciones (paquete 4.4) | 3.2 | $800 | $1,375 (5.5 h) |
| SC-01 · [cambio del cliente] | [ ] | [ ] | [ ] |
