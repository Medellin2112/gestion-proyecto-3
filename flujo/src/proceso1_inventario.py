"""Proceso 1. Inventario único multicanal.

Se dispara cuando llega un archivo nuevo a `flujo/entrada/` (push) y además
cada 30 minutos como respaldo. En cada corrida:

1. Lee los archivos nuevos de cada canal de `config/canales.csv` (carpeta
   `entrada/<canal>/`, JSON o CSV), de devoluciones y de ajustes de almacén.
2. Descarta archivos ya procesados (huella SHA-256) y líneas de pedido
   duplicadas (canal + pedido + SKU).
3. Aplica los movimientos en orden de fecha al inventario único y escribe
   cada uno en la bitácora `estado/movimientos.csv`.
4. Calcula lo que se publica en cada canal (los que usan colchón lo restan en
   productos de alta rotación) y genera los archivos de existencias para
   cada canal en `salida/canales/`.
5. Avisa al almacén de stock bajo, agotados, sobreventas y archivos
   rechazados.

Devuelve código 0 y escribe `hubo_cambios=true|false` en GITHUB_OUTPUT para
que el workflow decida si encadena el proceso 2.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
from collections import defaultdict
from datetime import timedelta
from decimal import Decimal
from pathlib import Path

from avisos import avisar
from comun import (ENTRADA, ESTADO, SALIDA, ahora, cargar_canales, cargar_parametros,
                   cargar_productos, dinero, entero, escribir_csv, iso, leer_csv,
                   leer_texto, normalizar_columna, parse_fecha_hora, sha256, si_no,
                   CONFIG)

COL_BASE = ["sku", "nombre", "existencia"]
COL_FIN = ["alta_rotacion", "estado", "actualizado"]


def columnas_inventario(canales: dict) -> list[str]:
    return COL_BASE + [f"publicado_{c}" for c in canales] + COL_FIN
COL_MOVIMIENTOS = ["id_movimiento", "fecha", "tipo", "canal", "referencia", "sku",
                   "cantidad", "existencia_resultante", "archivo"]
COL_PEDIDOS = ["canal", "id_pedido", "fecha", "cliente", "envio_cobrado", "costo_envio",
               "requiere_factura", "rfc", "razon_social", "cp_fiscal", "regimen_fiscal",
               "uso_cfdi", "email", "forma_pago", "archivo"]
COL_LINEAS = ["canal", "id_pedido", "fecha", "sku", "cantidad", "precio_unitario"]
COL_DEVOLUCIONES = ["id_devolucion", "canal", "id_pedido", "sku", "cantidad", "fecha",
                    "motivo", "archivo"]
COL_ARCHIVOS = ["archivo", "sha256", "tipo", "procesado_en", "resultado", "detalle"]
COL_RECHAZOS = ["fecha_corrida", "archivo", "referencia", "motivo"]

# Nombres alternos de columnas que aceptamos (por si el docente cambia el formato).
ALIAS = {
    "id_pedido": ["id_pedido", "id_orden", "orden", "pedido", "order_id", "id", "folio"],
    "fecha": ["fecha", "fecha_venta", "fecha_pedido", "fecha_hora", "created_at", "date"],
    "sku": ["sku", "codigo", "clave", "id_producto", "producto_sku"],
    "cantidad": ["cantidad", "piezas", "unidades", "qty", "quantity"],
    "precio_unitario": ["precio_unitario", "precio", "precio_venta", "unit_price", "price"],
    "envio_cobrado": ["envio_cobrado", "envio", "costo_envio_cliente", "shipping"],
    "costo_envio": ["costo_envio", "costo_paqueteria", "guia", "shipping_cost"],
    "requiere_factura": ["requiere_factura", "factura", "facturar", "pide_factura"],
    "rfc": ["rfc", "rfc_receptor"],
    "razon_social": ["razon_social", "nombre_fiscal", "receptor"],
    "cp_fiscal": ["cp_fiscal", "codigo_postal", "cp", "domicilio_fiscal"],
    "regimen_fiscal": ["regimen_fiscal", "regimen"],
    "uso_cfdi": ["uso_cfdi", "uso"],
    "email": ["email", "correo"],
    "cliente": ["cliente", "comprador", "nombre_cliente"],
    "forma_pago": ["forma_pago", "metodo_pago"],
    "canal": ["canal", "origen"],
    "motivo": ["motivo", "razon"],
    "id_devolucion": ["id_devolucion", "folio_devolucion", "devolucion"],
}
OBLIGATORIAS_VENTA = ["id_pedido", "fecha", "sku", "cantidad", "precio_unitario"]


def campo(fila: dict, nombre: str, defecto=""):
    for alias in ALIAS.get(nombre, [nombre]):
        if alias in fila and str(fila[alias]).strip() != "":
            return fila[alias]
    return defecto


def falta_columnas(filas: list[dict], obligatorias: list[str]) -> list[str]:
    columnas = set(filas[0].keys()) if filas else set()
    return [c for c in obligatorias if not any(a in columnas for a in ALIAS.get(c, [c]))]


# ------------------------------------------------------------------ lectura
def leer_ventas(ruta: Path, canal: str) -> tuple[list[dict], list[dict]]:
    """Devuelve (pedidos, lineas) normalizados de un archivo de ventas."""
    if ruta.suffix.lower() == ".json":
        datos = json.loads(leer_texto(ruta))
        if isinstance(datos, dict):
            datos = datos.get("pedidos") or datos.get("orders") or [datos]
        filas = []
        for p in datos:
            p = {normalizar_columna(k): v for k, v in p.items()}
            fiscal = {normalizar_columna(k): v for k, v in (p.get("factura") or {}).items()}
            base = {k: v for k, v in p.items() if k not in ("lineas", "factura", "items")}
            if fiscal:
                base.update(fiscal)
                base["requiere_factura"] = fiscal.get("requiere", fiscal.get("requiere_factura", "si"))
            for linea in p.get("lineas") or p.get("items") or []:
                linea = {normalizar_columna(k): v for k, v in linea.items()}
                filas.append({**base, **linea})
    else:
        from comun import leer_csv as _leer
        filas = _leer(ruta)
    if not filas:
        raise ValueError("el archivo no trae ventas")
    faltan = falta_columnas(filas, OBLIGATORIAS_VENTA)
    if faltan:
        raise ValueError(f"faltan columnas obligatorias: {', '.join(faltan)}")

    pedidos, lineas = {}, []
    for f in filas:
        f = {k: (str(v).strip() if v is not None else "") for k, v in f.items()}
        idp = str(campo(f, "id_pedido"))
        fecha = iso(parse_fecha_hora(campo(f, "fecha")))
        if idp not in pedidos:
            requiere = si_no(campo(f, "requiere_factura", "no"))
            pedidos[idp] = {
                "canal": canal, "id_pedido": idp, "fecha": fecha,
                "cliente": campo(f, "cliente"),
                "envio_cobrado": dinero(campo(f, "envio_cobrado", "0")),
                "costo_envio": dinero(campo(f, "costo_envio", "0")),
                "requiere_factura": requiere,
                "rfc": str(campo(f, "rfc")).upper(),
                "razon_social": str(campo(f, "razon_social")).upper(),
                "cp_fiscal": campo(f, "cp_fiscal"),
                "regimen_fiscal": campo(f, "regimen_fiscal"),
                "uso_cfdi": str(campo(f, "uso_cfdi")).upper(),
                "email": campo(f, "email"),
                "forma_pago": campo(f, "forma_pago"),
                "archivo": ruta.name,
            }
        lineas.append({
            "canal": canal, "id_pedido": idp, "fecha": fecha,
            "sku": str(campo(f, "sku")).upper(),
            "cantidad": entero(campo(f, "cantidad")),
            "precio_unitario": dinero(campo(f, "precio_unitario")),
        })
    return list(pedidos.values()), lineas


def leer_devoluciones(ruta: Path) -> list[dict]:
    filas = leer_csv(ruta)
    faltan = falta_columnas(filas, ["canal", "id_pedido", "sku", "cantidad", "fecha"])
    if faltan:
        raise ValueError(f"faltan columnas obligatorias: {', '.join(faltan)}")
    salida = []
    for f in filas:
        fecha = iso(parse_fecha_hora(campo(f, "fecha")))
        d = {
            "canal": str(campo(f, "canal")).lower(),
            "id_pedido": str(campo(f, "id_pedido")),
            "sku": str(campo(f, "sku")).upper(),
            "cantidad": entero(campo(f, "cantidad")),
            "fecha": fecha,
            "motivo": campo(f, "motivo"),
            "archivo": ruta.name,
        }
        d["id_devolucion"] = campo(f, "id_devolucion") or \
            f"DEV-{d['canal']}-{d['id_pedido']}-{d['sku']}-{fecha[:10]}-{d['cantidad']}"
        salida.append(d)
    return salida


def leer_ajustes(ruta: Path) -> list[dict]:
    filas = leer_csv(ruta)
    faltan = falta_columnas(filas, ["sku", "cantidad", "fecha"])
    if faltan:
        raise ValueError(f"faltan columnas obligatorias: {', '.join(faltan)}")
    return [{"sku": str(campo(f, "sku")).upper(), "cantidad": entero(campo(f, "cantidad")),
             "fecha": iso(parse_fecha_hora(campo(f, "fecha"))), "motivo": campo(f, "motivo"),
             "archivo": ruta.name} for f in filas]


# ------------------------------------------------------------------ estado
def cargar_inventario(productos: dict) -> dict[str, int]:
    ruta = ESTADO / "inventario.csv"
    if ruta.exists():
        inv = {f["sku"]: entero(f["existencia"]) for f in leer_csv(ruta)}
    else:
        inv = {f["sku"].upper(): entero(f["existencia"])
               for f in leer_csv(CONFIG / "inventario_inicial.csv")}
    for sku in productos:
        inv.setdefault(sku, 0)
    return inv


def archivos_nuevos(canales: dict) -> list[tuple[str, Path]]:
    """Cada canal de config/canales.csv tiene su carpeta de ventas en entrada/<canal>/."""
    carpetas = list(canales) + ["devoluciones", "ajustes"]
    nuevos = []
    for carpeta in carpetas:
        tipo = carpeta
        d = ENTRADA / carpeta
        if not d.exists():
            continue
        for ruta in sorted(d.iterdir()):
            if ruta.is_file() and ruta.suffix.lower() in (".csv", ".json", ".txt") \
                    and not ruta.name.startswith("."):
                nuevos.append((tipo, ruta))
    return nuevos


def mover(ruta: Path, destino: str) -> None:
    carpeta = ENTRADA / destino / ruta.parent.name
    carpeta.mkdir(parents=True, exist_ok=True)
    final = carpeta / ruta.name
    if final.exists():
        final = carpeta / f"{ruta.stem}-{ahora().strftime('%Y%m%d%H%M%S')}{ruta.suffix}"
    shutil.move(str(ruta), str(final))


# ------------------------------------------------------------------ cálculo
def calcular_publicacion(inv: dict, movimientos: list[dict], productos: dict,
                         parametros: dict, canales: dict) -> list[dict]:
    """Existencias que se publican en cada canal."""
    colchon = parametros["colchon_marketplace_piezas"]
    umbral = Decimal(str(parametros["umbral_alta_rotacion_ventas_dia"]))
    dias = parametros["dias_ventana_rotacion"]
    ventas = [m for m in movimientos if m["tipo"] == "venta"]
    referencia = max([parse_fecha_hora(m["fecha"]) for m in ventas], default=ahora())
    desde = referencia - timedelta(days=dias)
    vendidas = defaultdict(int)
    for m in ventas:
        if parse_fecha_hora(m["fecha"]) > desde:
            vendidas[m["sku"]] += -entero(m["cantidad"])
    forzados = {f["sku"].upper() for f in leer_csv(CONFIG / "productos.csv")
                if si_no(f.get("alta_rotacion_forzada"))}

    filas = []
    for sku in sorted(inv):
        existencia = inv[sku]
        prod = productos.get(sku, {"nombre": "(SKU sin catálogo)", "punto_reorden": 0})
        alta = sku in forzados or Decimal(vendidas[sku]) / Decimal(dias) > umbral
        publicado = {f"publicado_{c}": max(0, existencia - (colchon if alta and cfg["usa_colchon"] else 0))
                     for c, cfg in canales.items()}
        if existencia <= 0:
            estado = "agotado"
        elif existencia <= prod["punto_reorden"]:
            estado = "stock_bajo"
        else:
            estado = "disponible"
        filas.append({"sku": sku, "nombre": prod["nombre"], "existencia": existencia,
                      **publicado, "alta_rotacion": alta, "estado": estado, "actualizado": iso(ahora())})
    return filas


# ------------------------------------------------------------------ corrida
def ejecutar() -> dict:
    parametros = cargar_parametros()
    productos = cargar_productos()
    canales = cargar_canales()
    corrida = iso(ahora())

    registro_lista = leer_csv(ESTADO / "archivos.csv")
    huellas = {f["sha256"] for f in registro_lista if f["resultado"] != "rechazado"}
    pedidos = leer_csv(ESTADO / "pedidos.csv")
    lineas = leer_csv(ESTADO / "lineas.csv")
    devoluciones = leer_csv(ESTADO / "devoluciones.csv")
    movimientos = leer_csv(ESTADO / "movimientos.csv")
    rechazos = leer_csv(ESTADO / "rechazos.csv")
    inv = cargar_inventario(productos)
    estado_previo = {f["sku"]: f["estado"] for f in leer_csv(ESTADO / "inventario.csv")}

    claves_pedido = {(p["canal"], p["id_pedido"]) for p in pedidos}
    claves_linea = {(l["canal"], l["id_pedido"], l["sku"]) for l in lineas}
    claves_dev = {d["id_devolucion"] for d in devoluciones}

    resumen = {"archivos": [], "ventas": 0, "piezas_vendidas": 0, "devoluciones": 0,
               "ajustes": 0, "duplicados": 0, "rechazos": [], "sobreventas": []}
    eventos = []  # (fecha, orden, tipo, datos)

    for tipo, ruta in archivos_nuevos(canales):
        huella = sha256(ruta)
        rel = f"{tipo}/{ruta.name}"
        if huella in huellas:
            registro_lista.append({"archivo": rel, "sha256": huella, "tipo": tipo,
                                   "procesado_en": corrida, "resultado": "duplicado",
                                   "detalle": "mismo contenido que un archivo ya procesado"})
            resumen["archivos"].append((rel, "duplicado (se ignoró)"))
            mover(ruta, "procesados")
            continue
        try:
            if tipo in canales:
                canal = tipo
                nuevos_p, nuevas_l = leer_ventas(ruta, canal)
                for p in nuevos_p:
                    if (p["canal"], p["id_pedido"]) not in claves_pedido:
                        claves_pedido.add((p["canal"], p["id_pedido"]))
                        pedidos.append(p)
                for l in nuevas_l:
                    eventos.append((l["fecha"], 0, "venta", {**l, "archivo": ruta.name}))
                detalle = f"{len(nuevas_l)} líneas"
            elif tipo == "devoluciones":
                devs = leer_devoluciones(ruta)
                for d in devs:
                    eventos.append((d["fecha"], 1, "devolucion", d))
                detalle = f"{len(devs)} devoluciones"
            else:
                ajs = leer_ajustes(ruta)
                for a in ajs:
                    eventos.append((a["fecha"], 2, "ajuste", a))
                detalle = f"{len(ajs)} ajustes"
            registro_lista.append({"archivo": rel, "sha256": huella, "tipo": tipo,
                                   "procesado_en": corrida, "resultado": "procesado",
                                   "detalle": detalle})
            huellas.add(huella)
            resumen["archivos"].append((rel, detalle))
            mover(ruta, "procesados")
        except Exception as e:  # formato inesperado: se aparta y se avisa
            registro_lista.append({"archivo": rel, "sha256": huella, "tipo": tipo,
                                   "procesado_en": corrida, "resultado": "rechazado",
                                   "detalle": str(e)})
            resumen["rechazos"].append((rel, "archivo completo", str(e)))
            resumen["archivos"].append((rel, f"RECHAZADO: {e}"))
            mover(ruta, "rechazados")

    eventos.sort(key=lambda e: (e[0], e[1]))
    vendidas_linea = {(l["canal"], l["id_pedido"], l["sku"]): entero(l["cantidad"]) for l in lineas}
    devueltas_linea = defaultdict(int)
    for d in devoluciones:
        devueltas_linea[(d["canal"], d["id_pedido"], d["sku"])] += entero(d["cantidad"])

    def mover_inventario(fecha, tipo, canal, referencia, sku, cantidad, archivo):
        inv[sku] = inv.get(sku, 0) + cantidad
        movimientos.append({"id_movimiento": f"M{len(movimientos) + 1:06d}", "fecha": fecha,
                            "tipo": tipo, "canal": canal, "referencia": referencia, "sku": sku,
                            "cantidad": cantidad, "existencia_resultante": inv[sku],
                            "archivo": archivo})

    for fecha, _, tipo, d in eventos:
        if tipo == "venta":
            clave = (d["canal"], d["id_pedido"], d["sku"])
            if clave in claves_linea:
                resumen["duplicados"] += 1
                continue
            if d["sku"] not in productos:
                resumen["rechazos"].append((d["archivo"], f"{d['canal']} {d['id_pedido']}",
                                            f"SKU {d['sku']} no existe en el catálogo"))
                continue
            if d["cantidad"] <= 0 or d["precio_unitario"] < 0:
                resumen["rechazos"].append((d["archivo"], f"{d['canal']} {d['id_pedido']}",
                                            "cantidad o precio inválido"))
                continue
            antes = inv.get(d["sku"], 0)
            claves_linea.add(clave)
            vendidas_linea[clave] = d["cantidad"]
            lineas.append({k: d[k] for k in COL_LINEAS})
            mover_inventario(fecha, "venta", d["canal"], d["id_pedido"], d["sku"],
                             -d["cantidad"], d["archivo"])
            resumen["ventas"] += 1
            resumen["piezas_vendidas"] += d["cantidad"]
            if d["cantidad"] > antes:
                resumen["sobreventas"].append({"sku": d["sku"], "canal": d["canal"],
                                               "pedido": d["id_pedido"], "pedidas": d["cantidad"],
                                               "habia": antes, "fecha": fecha})
        elif tipo == "devolucion":
            clave = (d["canal"], d["id_pedido"], d["sku"])
            if d["id_devolucion"] in claves_dev:
                resumen["duplicados"] += 1
                continue
            vendido = vendidas_linea.get(clave)
            if vendido is None:
                resumen["rechazos"].append((d["archivo"], d["id_devolucion"],
                                            "la devolución no corresponde a ninguna venta registrada"))
                continue
            if d["cantidad"] <= 0 or devueltas_linea[clave] + d["cantidad"] > vendido:
                resumen["rechazos"].append((d["archivo"], d["id_devolucion"],
                                            f"se devuelven más piezas de las vendidas ({vendido})"))
                continue
            claves_dev.add(d["id_devolucion"])
            devueltas_linea[clave] += d["cantidad"]
            devoluciones.append(d)
            mover_inventario(fecha, "devolucion", d["canal"], d["id_pedido"], d["sku"],
                             d["cantidad"], d["archivo"])
            resumen["devoluciones"] += 1
        else:
            if d["sku"] not in productos:
                resumen["rechazos"].append((d["archivo"], d["sku"], "SKU no existe en el catálogo"))
                continue
            mover_inventario(fecha, "ajuste", "almacen", d["motivo"] or "ajuste", d["sku"],
                             d["cantidad"], d["archivo"])
            resumen["ajustes"] += 1

    for archivo, ref, motivo in resumen["rechazos"]:
        rechazos.append({"fecha_corrida": corrida, "archivo": archivo, "referencia": ref,
                         "motivo": motivo})

    publicacion = calcular_publicacion(inv, movimientos, productos, parametros, canales)

    # ---------------------------------------------------------- guardar
    escribir_csv(ESTADO / "inventario.csv", publicacion, columnas_inventario(canales))
    escribir_csv(ESTADO / "movimientos.csv", movimientos, COL_MOVIMIENTOS)
    escribir_csv(ESTADO / "pedidos.csv", pedidos, COL_PEDIDOS)
    escribir_csv(ESTADO / "lineas.csv", lineas, COL_LINEAS)
    escribir_csv(ESTADO / "devoluciones.csv", devoluciones, COL_DEVOLUCIONES)
    escribir_csv(ESTADO / "archivos.csv", registro_lista, COL_ARCHIVOS)
    escribir_csv(ESTADO / "rechazos.csv", rechazos, COL_RECHAZOS)
    for canal in canales:
        col = f"publicado_{canal}"
        filas = [{"sku": f["sku"], "existencia_publicada": f[col],
                  "estado": "agotado" if f[col] <= 0 else "activo", "actualizado": f["actualizado"]}
                 for f in publicacion]
        escribir_csv(SALIDA / "canales" / f"existencias_{canal}.csv", filas,
                     ["sku", "existencia_publicada", "estado", "actualizado"])

    hubo_cambios = bool(resumen["archivos"])
    if hubo_cambios:
        escribir_reporte(corrida, resumen, publicacion, canales)
        enviar_avisos(resumen, publicacion, estado_previo, canales)
    return {"hubo_cambios": hubo_cambios, **resumen}


def escribir_reporte(corrida: str, resumen: dict, publicacion: list[dict], canales: dict) -> None:
    r = [f"# Proceso 1: corrida {corrida}", "",
         f"- Líneas de venta nuevas: **{resumen['ventas']}** ({resumen['piezas_vendidas']} piezas)",
         f"- Devoluciones: **{resumen['devoluciones']}**",
         f"- Ajustes de almacén: **{resumen['ajustes']}**",
         f"- Duplicados ignorados: **{resumen['duplicados']}**",
         f"- Sobreventas: **{len(resumen['sobreventas'])}**",
         f"- Registros rechazados: **{len(resumen['rechazos'])}**", "",
         "## Archivos", "", "| Archivo | Resultado |", "|---|---|"]
    r += [f"| {a} | {d} |" for a, d in resumen["archivos"]]
    r += ["", "## Inventario único y lo publicado en cada canal", "",
          "| SKU | Producto | Existencia | " + " | ".join(c.capitalize() for c in canales)
          + " | Alta rotación | Estado |",
          "|---|---|---:|" + "---:|" * len(canales) + "---|---|"]
    r += [f"| {f['sku']} | {f['nombre']} | {f['existencia']} | "
          + " | ".join(str(f[f'publicado_{c}']) for c in canales)
          + f" | {'sí' if f['alta_rotacion'] else 'no'} | {f['estado']} |"
          for f in publicacion]
    if resumen["rechazos"]:
        r += ["", "## Rechazos", "", "| Archivo | Referencia | Motivo |", "|---|---|---|"]
        r += [f"| {a} | {ref} | {m} |" for a, ref, m in resumen["rechazos"]]
    texto = "\n".join(r) + "\n"
    carpeta = SALIDA / "reportes" / "inventario"
    carpeta.mkdir(parents=True, exist_ok=True)
    (carpeta / "ultima_corrida.md").write_text(texto, encoding="utf-8")
    (carpeta / f"corrida_{corrida.replace(':', '')}.md").write_text(texto, encoding="utf-8")


def enviar_avisos(resumen: dict, publicacion: list[dict], estado_previo: dict,
                  canales: dict) -> None:
    for s in resumen["sobreventas"]:
        avisar("almacen", "sobreventa",
               f"Sobreventa {s['sku']} pedido {s['canal']} {s['pedido']}",
               f"El pedido **{s['pedido']}** del canal **{s['canal']}** ({s['fecha']}) pidió "
               f"{s['pedidas']} piezas de **{s['sku']}** y solo había {s['habia']}.\n\n"
               "Acción: surtir con reabasto o cancelar con el cliente. El SKU ya quedó agotado "
               "en los dos canales.")
    for f in publicacion:
        previo = estado_previo.get(f["sku"])
        if f["estado"] in ("stock_bajo", "agotado") and previo != f["estado"]:
            avisar("almacen", "stock",
                   f"Stock {'agotado' if f['estado'] == 'agotado' else 'bajo'}: {f['sku']}",
                   f"**{f['sku']} {f['nombre']}** quedó en {f['existencia']} piezas.\n\n"
                   "Publicado: " + " · ".join(f"{c}: {f[f'publicado_{c}']}" for c in canales) + ".")
    if resumen["rechazos"]:
        filas = "\n".join(f"| {a} | {ref} | {m} |" for a, ref, m in resumen["rechazos"])
        avisar("almacen", "datos-rechazados", f"Datos rechazados en la corrida {iso(ahora())[:16]}",
               "Estos registros no se aplicaron al inventario:\n\n| Archivo | Referencia | Motivo |\n"
               f"|---|---|---|\n{filas}\n\nCorrige el archivo y súbelo otra vez a `flujo/entrada/`.")


def main() -> int:
    resultado = ejecutar()
    print(f"Proceso 1 terminado. Cambios: {resultado['hubo_cambios']}. "
          f"Ventas: {resultado['ventas']}, devoluciones: {resultado['devoluciones']}, "
          f"sobreventas: {len(resultado['sobreventas'])}, rechazos: {len(resultado['rechazos'])}")
    salida = os.environ.get("GITHUB_OUTPUT")
    if salida:
        with open(salida, "a") as f:
            f.write(f"hubo_cambios={'true' if resultado['hubo_cambios'] else 'false'}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
