# Cómo poner el flujo en la nube (≈ 10 minutos, una sola vez)

El flujo no necesita servidor ni cuenta de pago: corre en **GitHub Actions** dentro del mismo repositorio. Repositorio público = minutos gratis (ver `3-cronograma.md`, sección 5).

## 1. Copiar el repositorio

1. En GitHub: **Use this template** o **Fork** de `gestion-proyecto-3` (o súbelo con `git push` a un repositorio nuevo llamado igual).
2. Debe quedar en la rama `main`.

## 2. Dar permisos a los workflows

**Settings → Actions → General**:
- *Actions permissions*: **Allow all actions and reusable workflows**.
- *Workflow permissions*: **Read and write permissions** (los procesos guardan su estado con un commit y abren issues).

Los workflows ya piden solo lo que usan: `contents: write`, `issues: write` y `actions: write` (este último para encadenar el proceso 2 y el 3 con `gh workflow run`).

## 3. Etiquetas, hitos, issues y tablero

```bash
gh auth login
gh auth refresh -s project
bash herramientas/configurar-github.sh usuario-del-docente
```

Crea las etiquetas de los avisos (`almacen`, `contador`, `dueno`, …), los hitos de las revisiones, un issue por paquete de la EDT y el tablero de GitHub Projects. Al final imprime la liga del tablero.

## 4. Encender los horarios

GitHub apaga los `schedule` de un repositorio copiado hasta que alguien hace un commit en él. Entra a **Actions**, abre cada proceso y presiona **Enable workflow** si aparece; luego haz cualquier commit en `main`.

| Workflow | Horario (UTC) | Hora del centro de México |
|---|---|---|
| `proceso1-inventario.yml` | `7,37 * * * *` | cada 30 min |
| `proceso2-pagos-cfdi.yml` | `0 13 * * *` | diario 07:00 |
| `proceso3-rentabilidad.yml` | `0 14 * * 1` | lunes 08:00 |

GitHub puede atrasar los horarios en horas cuando tiene carga (riesgo R3 en `5-riesgos.md`). Por eso el disparador principal del proceso 1 es la llegada de un archivo (push), que corre en segundos.

## 5. Demostración de la Revisión 1 (disparador del proceso 1 en la nube)

1. Sube [`datos-prueba/lote-1/marketplace/ventas_2026-11-30.csv`](datos-prueba/lote-1/marketplace/) a `flujo/entrada/marketplace/` con **Add file → Upload files → Commit changes**.
2. En **Actions** aparece `Proceso 1 · Inventario` en menos de un minuto, sin que nadie lo corra.
3. Resultado: `flujo/salida/canales/existencias_*.csv` actualizados y, si algo quedó en stock bajo, un issue con la etiqueta `almacen`.

## 6. Prueba de aceptación con datos del docente

1. Pon los archivos del docente en la carpeta de su tipo (ver [`FORMATOS.md`](FORMATOS.md)). Si traen columnas con otros nombres, el flujo acepta los nombres alternos; si no, el archivo sale en `entrada/rechazados/` con el motivo y no se aplica a medias.
2. Sube todos en un solo commit. La cadena 1 → 2 → 3 corre sola.
3. Antes de la prueba se puede ensayar con [`datos-prueba/ensayo-aceptacion/`](datos-prueba/ensayo-aceptacion/LEEME.md).

## 7. Volver a empezar

Borra el contenido de `flujo/estado/` y `flujo/salida/` (deja los `.gitkeep`) y haz commit. La siguiente corrida arranca con `config/inventario_inicial.csv`.
