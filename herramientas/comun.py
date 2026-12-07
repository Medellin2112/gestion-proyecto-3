"""Lectura de herramientas/paquetes.csv, la única fuente de horas del proyecto."""
import csv
from pathlib import Path

TARIFA = 250  # MXN por hora, ver 3-cronograma.md sección 4
ARCHIVO = Path(__file__).with_name("paquetes.csv")


def esperada(p):
    """Tiempo esperado PERT redondeado a 1 decimal, como en las tablas."""
    return round((float(p["o"]) + 4 * float(p["m"]) + float(p["p"])) / 6, 1)


def leer():
    with ARCHIVO.open(encoding="utf-8") as f:
        paquetes = list(csv.DictReader(f))
    for p in paquetes:
        p["te"] = esperada(p)
        p["deps"] = p["depende_de"].split()
        p["base"] = p["linea_base"] == "si"
    return paquetes
