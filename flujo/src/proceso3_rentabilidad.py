"""Proceso 3. Rentabilidad real por producto y por canal.

Corre cada lunes a las 08:00 (hora de CDMX) y además en cadena después del
proceso 2. Recalcula todas las semanas (lunes a domingo) con los datos del
inventario, la conciliación y las devoluciones, y escribe un reporte por
semana en `salida/reportes/rentabilidad/`.

Reglas del cálculo (todas las cifras sin IVA, salvo la comisión que el canal
cobra sobre el precio con IVA):

- Ingreso = cantidad × precio / (1 + IVA).
- Comisión = % del canal × importe con IVA + cuota fija por pedido,
  repartida entre las líneas del pedido según su importe.
- Envío neto = envío cobrado sin IVA − costo de la guía, repartido igual.
- Costo = cantidad × costo unitario.
- Una devolución parcial se resta en la semana en que ocurre: ingreso y
  costo de las piezas devueltas y, si el canal la reembolsa, la parte
  porcentual de la comisión. El envío no se reembolsa.
- Ganancia = ingreso − comisión + envío neto − costo.
"""
from __future__ import annotations

import os
import sys
from collections import defaultdict
from datetime import timedelta
from decimal import Decimal

from avisos import avisar
from comun import (ESTADO, SALIDA, cargar_canales, cargar_parametros, cargar_productos, dinero,
                   entero, escribir_csv, fmt, hoy, leer_csv, lunes_de, parse_fecha_hora, semana_iso)

CAMPOS = ["unidades", "devueltas", "ingreso", "comision", "envio_neto", "costo", "ganancia"]
COL_CSV = ["semana", "canal", "sku", "producto", "unidades", "devueltas", "ingreso", "comision",
           "envio_neto", "costo", "ganancia", "margen_pct"]


def calcular(pedidos, lineas, devoluciones, canales, productos, parametros) -> dict:
    """Devuelve {semana: {(canal, sku): {campo: Decimal}}} sin redondear."""
    tasa = Decimal(str(parametros["tasa_iva"]))
    uno_mas_iva = Decimal(1) + tasa
    por_pedido = defaultdict(list)
    for l in lineas:
        por_pedido[(l["canal"], l["id_pedido"])].append(l)
    datos = defaultdict(lambda: defaultdict(lambda: defaultdict(Decimal)))

    for p in pedidos:
        ls = por_pedido.get((p["canal"], p["id_pedido"]), [])
        if not ls:
            continue
        canal = canales[p["canal"]]
        importes = [entero(l["cantidad"]) * dinero(l["precio_unitario"]) for l in ls]
        total = sum(importes)
        envio_neto = dinero(p["envio_cobrado"]) / uno_mas_iva - dinero(p["costo_envio"])
        for l, importe in zip(ls, importes):
            parte = importe / total if total else Decimal(1) / len(ls)
            semana = semana_iso(parse_fecha_hora(l["fecha"]).date())
            cant = entero(l["cantidad"])
            fila = datos[semana][(p["canal"], l["sku"])]
            fila["unidades"] += cant
            fila["ingreso"] += importe / uno_mas_iva
            fila["comision"] += importe * canal["comision_pct"] + canal["cuota_fija_pedido"] * parte
            fila["envio_neto"] += envio_neto * parte
            fila["costo"] += cant * productos[l["sku"]]["costo_unitario"]

    precio = {(l["canal"], l["id_pedido"], l["sku"]): dinero(l["precio_unitario"]) for l in lineas}
    for d in devoluciones:
        canal = canales[d["canal"]]
        cant = entero(d["cantidad"])
        pu = precio[(d["canal"], d["id_pedido"], d["sku"])]
        semana = semana_iso(parse_fecha_hora(d["fecha"]).date())
        fila = datos[semana][(d["canal"], d["sku"])]
        fila["devueltas"] += cant
        fila["ingreso"] -= cant * pu / uno_mas_iva
        fila["costo"] -= cant * productos[d["sku"]]["costo_unitario"]
        if canal["reembolsa_comision_devolucion"]:
            fila["comision"] -= cant * pu * canal["comision_pct"]

    for semana in datos.values():
        for fila in semana.values():
            fila["ganancia"] = fila["ingreso"] - fila["comision"] + fila["envio_neto"] - fila["costo"]
    return datos


def redondear(fila: dict) -> dict:
    r = {c: dinero(fila[c]) for c in ("ingreso", "comision", "envio_neto", "costo", "ganancia")}
    r["unidades"] = int(fila["unidades"])
    r["devueltas"] = int(fila["devueltas"])
    r["margen_pct"] = (r["ganancia"] * 100 / r["ingreso"]).quantize(Decimal("0.1")) \
        if r["ingreso"] > 0 else Decimal("0.0")
    return r


def reporte_semana(semana, filas, productos, parametros, conciliacion) -> tuple[str, list[dict]]:
    margen_min = Decimal(str(parametros["margen_minimo_pct"]))
    anio, num = semana.split("-W")
    lunes = lunes_de(parse_fecha_hora(f"{anio}-01-04").date()) + timedelta(weeks=int(num) - 1)
    domingo = lunes + timedelta(days=6)
    tabla, csv_filas = [], []
    totales = defaultdict(lambda: defaultdict(Decimal))
    for (canal, sku), crudo in sorted(filas.items(), key=lambda x: (x[0][1], x[0][0])):
        r = redondear(crudo)
        nombre = productos[sku]["nombre"]
        tabla.append((canal, sku, nombre, r))
        csv_filas.append({"semana": semana, "canal": canal, "sku": sku, "producto": nombre, **r})
        for c in ("ingreso", "comision", "envio_neto", "costo", "ganancia"):
            totales[canal][c] += r[c]
        totales[canal]["unidades"] += r["unidades"]

    pendientes = [c for c in conciliacion
                  if lunes <= parse_fecha_hora(c["fecha"]).date() <= domingo
                  and c["estado"] != "conciliado"]
    l = [f"# Rentabilidad real por producto y canal: semana {semana}",
         f"Del {lunes.isoformat()} al {domingo.isoformat()}. Cifras sin IVA, en MXN.", "",
         "## Resumen por canal", "",
         "| Canal | Piezas | Ingreso | Comisión | Envío neto | Costo | Ganancia | Margen |",
         "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for canal, t in sorted(totales.items()):
        margen = (t["ganancia"] * 100 / t["ingreso"]) if t["ingreso"] else Decimal(0)
        l.append(f"| {canal} | {int(t['unidades'])} | {fmt(t['ingreso'])} | {fmt(t['comision'])} | "
                 f"{fmt(t['envio_neto'])} | {fmt(t['costo'])} | **{fmt(t['ganancia'])}** | {margen:.1f} % |")
    alertas = [(c, s, n, r) for c, s, n, r in tabla
               if c != "tienda" and (r["ganancia"] < 0 or r["margen_pct"] < margen_min)]
    l += ["", f"## Productos que dejan de ser rentables en el marketplace u otros canales externos (margen < {margen_min} %)", ""]
    if alertas:
        l += ["| SKU | Producto | Canal | Ganancia | Margen | Mismo producto en tienda |", "|---|---|---|---:|---:|---|"]
        for c, s, n, r in alertas:
            tienda = next((rt for ct, st, _, rt in tabla if ct == "tienda" and st == s), None)
            comp = f"{fmt(tienda['ganancia'])} ({tienda['margen_pct']} %)" if tienda else "sin ventas"
            l.append(f"| {s} | {n} | {c} | {fmt(r['ganancia'])} | {r['margen_pct']} % | {comp} |")
    else:
        l.append("Ninguno esta semana.")
    l += ["", "## Detalle por producto y canal", "",
          "| SKU | Producto | Canal | Vendidas | Devueltas | Ingreso | Comisión | Envío neto | Costo | Ganancia | Margen |",
          "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for c, s, n, r in tabla:
        l.append(f"| {s} | {n} | {c} | {r['unidades']} | {r['devueltas']} | {fmt(r['ingreso'])} | "
                 f"{fmt(r['comision'])} | {fmt(r['envio_neto'])} | {fmt(r['costo'])} | "
                 f"{fmt(r['ganancia'])} | {r['margen_pct']} % |")
    l += ["", f"Pedidos de la semana aún sin conciliar: **{len(pendientes)}**"
          + (" (" + ", ".join(f"{p['canal']} {p['id_pedido']}" for p in pendientes) + ")" if pendientes else ""),
          "", "Las devoluciones se restan en la semana en que ocurren. Ver reglas en `flujo/README.md`."]
    return "\n".join(l) + "\n", csv_filas


def ejecutar() -> dict:
    parametros = cargar_parametros()
    canales = cargar_canales()
    productos = cargar_productos()
    pedidos = leer_csv(ESTADO / "pedidos.csv")
    lineas = leer_csv(ESTADO / "lineas.csv")
    devoluciones = leer_csv(ESTADO / "devoluciones.csv")
    conciliacion = leer_csv(ESTADO / "conciliacion.csv")

    datos = calcular(pedidos, lineas, devoluciones, canales, productos, parametros)
    carpeta = SALIDA / "reportes" / "rentabilidad"
    carpeta.mkdir(parents=True, exist_ok=True)
    textos, todas = {}, []
    for semana in sorted(datos):
        texto, filas = reporte_semana(semana, datos[semana], productos, parametros, conciliacion)
        (carpeta / f"{semana}.md").write_text(texto, encoding="utf-8")
        textos[semana] = texto
        todas += filas
    escribir_csv(carpeta / "rentabilidad.csv", todas, COL_CSV)

    if os.environ.get("FLUJO_MODO") == "programado":
        objetivo = semana_iso(hoy() - timedelta(days=7))
    else:
        objetivo = max(textos) if textos else None
    if objetivo and objetivo in textos:
        (carpeta / "ultimo.md").write_text(textos[objetivo], encoding="utf-8")
        avisar("dueno", "rentabilidad", f"Rentabilidad semana {objetivo}", textos[objetivo])
    elif objetivo:
        avisar("dueno", "rentabilidad", f"Rentabilidad semana {objetivo}",
               f"No hubo ventas ni devoluciones en la semana {objetivo}.")
    return {"semanas": sorted(datos), "objetivo": objetivo, "filas": todas}


def main() -> int:
    r = ejecutar()
    print(f"Proceso 3 terminado. Semanas: {', '.join(r['semanas']) or 'ninguna'}. "
          f"Reporte enviado: {r['objetivo']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
