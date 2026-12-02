#!/usr/bin/env bash
# Guarda en el repo lo que produjo un proceso. Uso: guardar_cambios.sh "mensaje"
# Cada proceso escribe archivos distintos, así que el rebase no choca; si el
# push falla por red o porque otro proceso subió algo, reintenta hasta 4 veces.
set -euo pipefail
mensaje="$1"
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git add -A flujo
if git diff --cached --quiet; then
  echo "Sin cambios que guardar."
  exit 0
fi
git commit -q -m "$mensaje"
for intento in 1 2 3 4; do
  if git pull -q --rebase origin "${GITHUB_REF_NAME:-main}" && git push -q origin "HEAD:${GITHUB_REF_NAME:-main}"; then
    echo "Cambios guardados: $mensaje"
    exit 0
  fi
  echo "Push falló (intento $intento); reintentando en $((intento * 5)) s"
  sleep $((intento * 5))
done
echo "No se pudo guardar después de 4 intentos" >&2
exit 1
