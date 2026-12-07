#!/usr/bin/env bash
# Arma en GitHub lo que no es código: etiquetas, hitos, un issue por paquete de
# la EDT (lee herramientas/horas.csv) y el tablero de GitHub Projects con el
# campo "Horas reales". Se puede correr varias veces: lo que ya existe se salta.
#
# Requisitos: GitHub CLI (https://cli.github.com) con sesión iniciada:
#   gh auth login
#   gh auth refresh -s project      # permiso para crear el tablero
#
# Uso (desde la carpeta gestion-proyecto-3):
#   bash herramientas/configurar-github.sh [usuario-github-del-profe]
set -euo pipefail

PROFE="${1:-}"
OWNER="$(gh api user --jq .login)"
REPO="$OWNER/gestion-proyecto-3"
TITULO_TABLERO="gestion-proyecto-3"
cd "$(dirname "$0")/.."

echo "== 1. Etiquetas"
for e in "tablero:1d76db" "paquete-edt:0e8a16" "almacen:fbca04" "contador:5319e7" "dueno:b60205" \
         "stock:fef2c0" "datos-rechazados:e99695" "conciliacion:c5def5" "rentabilidad:bfdadc"; do
  gh api "repos/$REPO/labels" -f name="${e%%:*}" -f color="${e##*:}" >/dev/null 2>&1 || true
done

echo "== 2. Hitos"
hito() {  # hito "Título" "AAAA-MM-DD"
  local n
  n=$(gh api "repos/$REPO/milestones?state=all" --jq ".[] | select(.title==\"$1\") | .number")
  [ -n "$n" ] || n=$(gh api "repos/$REPO/milestones" -f title="$1" -f due_on="$2T13:00:00Z" --jq .number)
  echo "$n"
}
H1=$(hito "Revisión 1" 2026-12-02); H2=$(hito "Revisión 2" 2026-12-04); H3=$(hito "Entrega" 2026-12-07)

echo "== 3. Un issue por paquete de la EDT"
python3 - "$REPO" "$H1" "$H2" "$H3" <<'PY'
import csv, json, subprocess, sys
repo, h1, h2, h3 = sys.argv[1:]
sys.path.insert(0, "herramientas")
from pert import leer
existentes = json.loads(subprocess.check_output(
    ["gh", "api", f"repos/{repo}/issues?state=all&labels=paquete-edt&per_page=100"]))
titulos = {i["title"].split()[0]: i["number"] for i in existentes}
for p in leer():
    if p["paquete"] in titulos:
        print(f"   {p['paquete']} ya existe (#{titulos[p['paquete']]})"); continue
    hito = h1 if p["fin_planeado"] <= "2026-12-02" else h2 if p["fin_planeado"] <= "2026-12-04" else h3
    cuerpo = (f"Paquete {p['paquete']} de la EDT (`2-alcance.md`).\n\n"
              f"- Estimación PERT (O / M / P): {p['o']} / {p['m']} / {p['p']} h → **{p['te']} h**\n"
              f"- Depende de: {', '.join(p['deps']) or '—'}\n- Fin planeado: {p['fin_planeado']}\n"
              f"- Horas reales: [llenar al cerrar]")
    n = subprocess.check_output(["gh", "api", f"repos/{repo}/issues", "-f", f"title={p['paquete']} {p['actividad']}",
        "-f", f"body={cuerpo}", "-F", f"milestone={hito}", "-f", "labels[]=paquete-edt",
        "-f", "labels[]=tablero", "--jq", ".number"], text=True).strip()
    print(f"   {p['paquete']} creado (#{n})")
PY

echo "== 4. Tablero de GitHub Projects"
NUM=$(gh project list --owner "$OWNER" --format json --jq ".projects[] | select(.title==\"$TITULO_TABLERO\") | .number")
if [ -z "$NUM" ]; then
  NUM=$(gh project create --owner "$OWNER" --title "$TITULO_TABLERO" --format json --jq .number)
  gh project field-create "$NUM" --owner "$OWNER" --name "Horas reales" --data-type NUMBER >/dev/null
  gh project field-create "$NUM" --owner "$OWNER" --name "Estimación (h)" --data-type NUMBER >/dev/null
fi
gh project link "$NUM" --owner "$OWNER" --repo "$REPO" >/dev/null 2>&1 || true
for n in $(gh api "repos/$REPO/issues?state=all&labels=tablero&per_page=100" --jq '.[].number'); do
  gh project item-add "$NUM" --owner "$OWNER" --url "https://github.com/$REPO/issues/$n" >/dev/null
done
URL=$(gh project view "$NUM" --owner "$OWNER" --format json --jq .url)
echo "   Tablero: $URL  (pega esta liga en README.md y en 6-control.md)"

if [ -n "$PROFE" ]; then
  echo "== 5. Docente como colaborador ($PROFE)"
  gh api -X PUT "repos/$REPO/collaborators/$PROFE" -f permission=push >/dev/null
fi
echo "Listo."
