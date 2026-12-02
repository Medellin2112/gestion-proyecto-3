"""Utilidades compartidas por los tres procesos.

Todo usa solo la biblioteca estándar de Python, para que el flujo arranque
en segundos en GitHub Actions sin instalar nada.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import re
from datetime import date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from zoneinfo import ZoneInfo

ZONA = ZoneInfo("America/Mexico_City")
RAIZ = Path(os.environ.get("FLUJO_RAIZ", Path(__file__).resolve().parents[1]))

CONFIG = RAIZ / "config"
ENTRADA = RAIZ / "entrada"
ESTADO = RAIZ / "estado"
SALIDA = RAIZ / "salida"

CENTAVO = Decimal("0.01")


# ---------------------------------------------------------------- números
def dinero(valor) -> Decimal:
    """Convierte a Decimal con 2 decimales (redondeo comercial)."""
    if isinstance(valor, Decimal):
        d = valor
    else:
        texto = str(valor if valor is not None else "").strip().replace("$", "").replace(",", "")
        d = Decimal(texto or "0")
    return d.quantize(CENTAVO, rounding=ROUND_HALF_UP)


def entero(valor) -> int:
    texto = str(valor if valor is not None else "").strip()
    if not texto:
        return 0
    return int(Decimal(texto))


def si_no(valor) -> bool:
    return str(valor or "").strip().lower() in {"si", "sí", "s", "true", "1", "yes", "y", "x"}


# ---------------------------------------------------------------- fechas
def ahora() -> datetime:
    """Hora actual en CDMX. FLUJO_AHORA permite fijarla en pruebas."""
    fija = os.environ.get("FLUJO_AHORA")
    if fija:
        return parse_fecha_hora(fija)
    return datetime.now(ZONA).replace(microsecond=0)


def hoy() -> date:
    return ahora().date()


def parse_fecha_hora(texto: str) -> datetime:
    texto = str(texto).strip().replace("Z", "+00:00")
    formatos = ["%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S",
                "%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M", "%d/%m/%Y %H:%M", "%d/%m/%Y %H:%M:%S",
                "%Y-%m-%d", "%d/%m/%Y"]
    try:
        dt = datetime.fromisoformat(texto)
    except ValueError:
        dt = None
        for f in formatos:
            try:
                dt = datetime.strptime(texto, f)
                break
            except ValueError:
                continue
        if dt is None:
            raise ValueError(f"Fecha no reconocida: {texto!r}")
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=ZONA)
    return dt.astimezone(ZONA).replace(microsecond=0)


def iso(dt: datetime) -> str:
    return dt.astimezone(ZONA).strftime("%Y-%m-%dT%H:%M:%S")


def semana_iso(d: date) -> str:
    anio, semana, _ = d.isocalendar()
    return f"{anio}-W{semana:02d}"


def lunes_de(d: date) -> date:
    return d - timedelta(days=d.weekday())


# ---------------------------------------------------------------- CSV
def leer_csv(ruta: Path) -> list[dict]:
    if not ruta.exists():
        return []
    texto = leer_texto(ruta)
    if not texto.strip():
        return []
    muestra = texto[:2000]
    delimitador = ";" if muestra.count(";") > muestra.count(",") else ","
    lector = csv.DictReader(io.StringIO(texto), delimiter=delimitador)
    filas = []
    for fila in lector:
        limpia = {normalizar_columna(k): (v.strip() if isinstance(v, str) else v)
                  for k, v in fila.items() if k is not None}
        if any(v for v in limpia.values()):
            filas.append(limpia)
    return filas


def escribir_csv(ruta: Path, filas: list[dict], columnas: list[str]) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=columnas, extrasaction="ignore", lineterminator="\n")
        escritor.writeheader()
        for fila in filas:
            escritor.writerow({c: _texto(fila.get(c, "")) for c in columnas})


def _texto(v) -> str:
    if isinstance(v, bool):
        return "si" if v else "no"
    if isinstance(v, Decimal):
        return f"{v:.2f}"
    return "" if v is None else str(v)


def leer_texto(ruta: Path) -> str:
    datos = ruta.read_bytes()
    for codificacion in ("utf-8-sig", "latin-1"):
        try:
            return datos.decode(codificacion)
        except UnicodeDecodeError:
            continue
    return datos.decode("utf-8", errors="replace")


def normalizar_columna(nombre: str) -> str:
    nombre = nombre.strip().lower()
    reemplazos = {"á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u", "ñ": "n"}
    for a, b in reemplazos.items():
        nombre = nombre.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "_", nombre).strip("_")


def sha256(ruta: Path) -> str:
    return hashlib.sha256(ruta.read_bytes()).hexdigest()


# ---------------------------------------------------------------- configuración
def cargar_parametros() -> dict:
    return json.loads((CONFIG / "parametros.json").read_text(encoding="utf-8"))


def cargar_canales() -> dict[str, dict]:
    canales = {}
    for fila in leer_csv(CONFIG / "canales.csv"):
        canales[fila["canal"]] = {
            "canal": fila["canal"],
            "nombre": fila.get("nombre", fila["canal"]),
            "comision_pct": Decimal(fila["comision_pct"]),
            "cuota_fija_pedido": dinero(fila["cuota_fija_pedido"]),
            "liquida_neto": si_no(fila.get("liquida_neto")),
            "reembolsa_comision_devolucion": si_no(fila.get("reembolsa_comision_devolucion")),
            "dias_para_pago": entero(fila.get("dias_para_pago") or 0),
            "usa_colchon": si_no(fila.get("usa_colchon")),
        }
    return canales


def cargar_productos() -> dict[str, dict]:
    productos = {}
    for fila in leer_csv(CONFIG / "productos.csv"):
        productos[fila["sku"]] = {
            "sku": fila["sku"],
            "nombre": fila["nombre"],
            "costo_unitario": dinero(fila["costo_unitario"]),
            "punto_reorden": entero(fila.get("punto_reorden") or 0),
            "clave_prod_serv": fila.get("clave_prod_serv", "01010101"),
            "clave_unidad": fila.get("clave_unidad", "H87"),
        }
    return productos


def iva_incluido(total: Decimal, tasa: Decimal) -> tuple[Decimal, Decimal]:
    """Separa un importe con IVA incluido en (subtotal, iva)."""
    subtotal = dinero(total / (Decimal(1) + tasa))
    return subtotal, dinero(total - subtotal)


def fmt(v: Decimal) -> str:
    """Formato de moneda para reportes Markdown."""
    signo = "-" if v < 0 else ""
    return f"{signo}${abs(v):,.2f}"
