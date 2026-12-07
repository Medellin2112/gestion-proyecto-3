"""Calcula VP, VG, CR, SPI y CPI de 6-control.md en cada corte.

VP: horas Esperadas de los paquetes con fin_planeado hasta el día del corte.
VG: horas Esperadas de los paquetes terminados ANTES del día del corte (regla 0/100).
CR: horas_reales de esos mismos paquetes (se llenan al cerrar cada issue).
Solo cuentan los paquetes de la línea base; el 4.4 se controla contra la reserva.

Uso: python herramientas/valor_ganado.py [AAAA-MM-DD ...]
"""
import sys

from comun import TARIFA, leer

CORTES = {
    "2026-11-30": "Revisión 0",
    "2026-12-02": "Revisión 1",
    "2026-12-04": "Revisión 2",
    "2026-12-07": "Entrega",
}


def corte(paquetes, fecha):
    base = [p for p in paquetes if p["base"]]
    vp = sum(p["te"] for p in base if p["fin_planeado"] <= fecha)
    hechos = [p for p in base if p["terminado"] and p["terminado"] < fecha]
    vg = sum(p["te"] for p in hechos)
    faltan_horas = [p["paquete"] for p in hechos if not p["horas_reales"]]
    cr = None if faltan_horas else sum(float(p["horas_reales"]) for p in hechos)
    return round(vp, 1), round(vg, 1), cr, faltan_horas


def main():
    paquetes = leer()
    bac = round(sum(p["te"] for p in paquetes if p["base"]), 1)
    fechas = sys.argv[1:] or list(CORTES)
    print(f"BAC = {bac} h = ${bac * TARIFA:,.0f}\n")
    print("| Corte | VP | VG | CR | SPI | CPI | EAC |")
    print("|---|---|---|---|---:|---:|---:|")
    for fecha in fechas:
        vp, vg, cr, faltan = corte(paquetes, fecha)
        spi = f"{vg / vp:.2f}" if vp else "—"
        if cr:
            cr_txt, cpi = f"{cr} h = ${cr * TARIFA:,.0f}", f"{vg / cr:.2f}"
            eac = f"${bac * TARIFA / (vg / cr):,.0f}" if vg else "—"
        else:
            cr_txt = f"[faltan horas_reales de {len(faltan)} paquetes]" if faltan else "0 h"
            cpi = eac = "—"
        nombre = CORTES.get(fecha, fecha)
        print(f"| {nombre} · {fecha} | {vp} h = ${vp * TARIFA:,.0f} | {vg} h = ${vg * TARIFA:,.0f} "
              f"| {cr_txt} | {spi} | {cpi} | {eac} |")
    reserva = round(bac * TARIFA * 0.10)
    usado = sum(p["te"] * TARIFA for p in paquetes if not p["base"] and p["terminado"])
    print(f"\nReserva: ${reserva:,} − cambios fuera de la línea base ${usado:,.0f} = ${reserva - usado:,.0f}")


if __name__ == "__main__":
    main()
