"""Calcula la tabla PERT, la ruta crítica y la línea base de 3-cronograma.md.

Lee herramientas/horas.csv, la única fuente de horas del proyecto: O, M, P,
dependencias, fin planeado, día en que se terminó cada paquete, horas reales
y su issue. valor_ganado.py y roi.py usan las funciones de este archivo.

Uso: python herramientas/pert.py
"""
import csv
import math
from pathlib import Path

TARIFA = 250  # MXN por hora, ver 3-cronograma.md sección 4
ARCHIVO = Path(__file__).with_name("horas.csv")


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


def calcular(paquetes):
    base = [p for p in paquetes if p["base"]]
    por_id = {p["paquete"]: p for p in base}
    # Paso hacia adelante (el CSV ya viene en orden de dependencias).
    for p in base:
        p["es"] = max((por_id[d]["ef"] for d in p["deps"]), default=0.0)
        p["ef"] = round(p["es"] + p["te"], 1)
    fin = max(p["ef"] for p in base)
    # Paso hacia atrás.
    for p in reversed(base):
        sucesores = [q for q in base if p["paquete"] in q["deps"]]
        p["lf"] = min((q["ls"] for q in sucesores), default=fin)
        p["ls"] = round(p["lf"] - p["te"], 1)
        p["holgura"] = round(p["ls"] - p["es"], 1)
    return base, fin


def ruta_critica(base):
    criticos = [p for p in base if p["holgura"] == 0]
    return sorted(criticos, key=lambda p: p["es"])


def main():
    base, fin = calcular(leer())
    print("| Paquete | Actividad | O | M | P | Esperada | Depende de | ES | EF | LS | LF | Holgura | ¿Ruta crítica? |")
    print("|---|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---|")
    for p in base:
        critica = "**Sí**" if p["holgura"] == 0 else "No"
        deps = ", ".join(p["deps"]) or "—"
        print(f"| {p['paquete']} | {p['actividad']} | {p['o']} | {p['m']} | {p['p']} | {p['te']} | {deps} "
              f"| {p['es']} | {p['ef']} | {p['ls']} | {p['lf']} | {p['holgura']} | {critica} |")
    total = round(sum(p["te"] for p in base), 1)
    criticos = ruta_critica(base)
    sigma = math.sqrt(sum(((float(p["p"]) - float(p["o"])) / 6) ** 2 for p in criticos))
    print()
    print(f"Esfuerzo total (BAC): {total} h = ${total * TARIFA:,.0f} MXN")
    print(f"Reserva 10 %: ${total * TARIFA * 0.10:,.0f} MXN")
    print(f"Duración de la ruta crítica: {fin} h, desviación estándar {sigma:.1f} h")
    print("Ruta crítica: " + " → ".join(p["paquete"] for p in criticos))


if __name__ == "__main__":
    main()
