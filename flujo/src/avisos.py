"""Avisos automáticos a los interesados.

Cada aviso se guarda en la bitácora `salida/avisos/bitacora_<interesado>.csv` y, cuando el
flujo corre en GitHub Actions, también se publica como *issue* del repositorio
con la etiqueta del interesado (`almacen`, `contador`, `dueno`). GitHub manda
un correo a quien vigila el repositorio, así que nadie tiene que entrar a
revisar nada.

Si ya existe un issue abierto con el mismo título, se actualiza en lugar de
abrir otro, para no llenar el tablero de duplicados.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

from comun import SALIDA, ahora, iso, leer_csv, escribir_csv

COLUMNAS = ["fecha", "interesado", "tipo", "titulo", "publicado_en"]
API = os.environ.get("GITHUB_API_URL", "https://api.github.com")


def avisar(interesado: str, tipo: str, titulo: str, cuerpo: str) -> str:
    """Registra y publica un aviso. Devuelve la URL del issue o 'bitacora'."""
    destino = _publicar_issue(interesado, tipo, titulo, cuerpo) or "bitacora"
    ruta = SALIDA / "avisos" / f"bitacora_{interesado}.csv"
    filas = leer_csv(ruta)
    filas.append({"fecha": iso(ahora()), "interesado": interesado, "tipo": tipo,
                  "titulo": titulo, "publicado_en": destino})
    escribir_csv(ruta, filas, COLUMNAS)
    print(f"[aviso:{interesado}] {titulo} -> {destino}")
    return destino


def _publicar_issue(interesado: str, tipo: str, titulo: str, cuerpo: str) -> str | None:
    token = os.environ.get("GITHUB_TOKEN")
    repo = os.environ.get("GITHUB_REPOSITORY")
    if not token or not repo or os.environ.get("FLUJO_SIN_ISSUES"):
        return None
    etiquetas = [interesado, tipo]
    try:
        existente = _buscar_issue_abierto(repo, token, titulo, interesado)
        if existente:
            _llamar("PATCH", f"/repos/{repo}/issues/{existente['number']}", token,
                    {"body": cuerpo, "labels": etiquetas})
            return existente["html_url"]
        nuevo = _llamar("POST", f"/repos/{repo}/issues", token,
                        {"title": titulo, "body": cuerpo, "labels": etiquetas})
        return nuevo["html_url"]
    except Exception as e:  # un aviso fallido nunca debe tumbar el proceso
        print(f"ADVERTENCIA: no se pudo publicar el aviso en GitHub: {e}", file=sys.stderr)
        return None


def _buscar_issue_abierto(repo: str, token: str, titulo: str, etiqueta: str):
    pagina = 1
    while pagina <= 5:
        consulta = urllib.parse.urlencode({"state": "open", "labels": etiqueta,
                                           "per_page": 100, "page": pagina})
        issues = _llamar("GET", f"/repos/{repo}/issues?{consulta}", token)
        for issue in issues:
            if issue.get("title") == titulo and "pull_request" not in issue:
                return issue
        if len(issues) < 100:
            return None
        pagina += 1
    return None


def _llamar(metodo: str, ruta: str, token: str, datos: dict | None = None):
    cuerpo = json.dumps(datos).encode() if datos is not None else None
    req = urllib.request.Request(API + ruta, data=cuerpo, method=metodo, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "flujo-comercializadora",
    })
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode() or "null")
