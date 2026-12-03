"""Proceso 2. Conciliación de pagos y solicitudes de CFDI.

Corre cada día a las 07:00 (hora de CDMX) y además en cadena después del
proceso 1. Usa los pedidos que dejó el proceso 1 y los pagos que llegan a
`flujo/entrada/pagos/`:

1. Registra los pagos nuevos (sin duplicar por id de pago).
2. Concilia cada pedido: lo esperado depende de la comisión del canal,
   porque la pasarela de la tienda y el marketplace depositan el neto.
3. Genera la solicitud de CFDI de ingreso para cada pedido conciliado que
   pidió factura y trae datos fiscales válidos. Si hubo una devolución antes
   de facturar, la solicitud ya sale por las piezas que se quedó el cliente.
4. Genera la solicitud de nota de crédito (CFDI de egreso) por cada
   devolución parcial de un pedido que ya tenía solicitud de factura.
5. Aplica las correcciones de `flujo/entrada/correcciones/` (ver correcciones.py):
   reasignar o descartar pagos, aceptar diferencias, corregir datos fiscales,
   pedir factura de un pedido ya vendido o cancelar una solicitud.
6. Escribe el reporte del día y avisa al contador. El último día del mes
   le manda la lista de ventas facturables sin solicitud (debe salir vacía).
"""
from __future__ import annotations

import calendar
import json
import os
import re
import shutil
import sys
from collections import defaultdict
from decimal import Decimal

from avisos import avisar
import correcciones as corr
from comun import (ENTRADA, ESTADO, SALIDA, ahora, cargar_canales, cargar_parametros,
                   cargar_productos, dinero, entero, escribir_csv, fmt, hoy, iso, iva_incluido,
                   leer_csv, parse_fecha_hora, sha256, si_no)

COL_PAGOS = ["id_pago", "fecha", "canal", "id_pedido", "monto", "metodo", "archivo", "estado", "nota"]
COL_CONCILIACION = ["canal", "id_pedido", "fecha", "importe_productos", "envio_cobrado",
                    "total_cobrado", "comision", "esperado", "pagado", "diferencia", "estado",
                    "pagos", "nota"]
COL_CFDI = ["folio", "tipo", "canal", "id_pedido", "id_devolucion", "fecha_solicitud",
            "subtotal", "iva", "total", "folio_relacionado", "archivo", "estado",
            "devoluciones_incluidas"]
COL_PENDIENTES = ["canal", "id_pedido", "fecha", "motivo"]

RE_RFC = re.compile(r"^[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}$")
REGIMENES = {"601", "603", "605", "606", "607", "608", "610", "611", "612", "614", "615",
             "616", "620", "621", "622", "623", "624", "625", "626"}
USOS = {"G01", "G02", "G03", "I01", "I02", "I03", "I04", "I05", "I06", "I07", "I08",
        "D01", "D02", "D03", "D04", "D05", "D06", "D07", "D08", "D09", "D10", "S01",
        "CP01", "CN01"}
CLAVE_ENVIO = "78102203"  # Servicios de envío, recogida o entrega de correo
MOTIVO_PAGO = {"pendiente_pago": "pago aún en plazo", "sin_pago": "sin pago",
               "diferencia": "pago con diferencia"}
FORMA_PAGO = {"tarjeta": "04", "transferencia": "03", "efectivo": "01", "": "99"}


def validar_fiscales(p: dict) -> list[str]:
    errores = []
    if not RE_RFC.match(p.get("rfc", "")):
        errores.append("RFC inválido o vacío")
    if not p.get("razon_social"):
        errores.append("falta razón social")
    if not re.fullmatch(r"\d{5}", p.get("cp_fiscal", "")):
        errores.append("código postal fiscal inválido")
    if p.get("regimen_fiscal") not in REGIMENES:
        errores.append("régimen fiscal inválido")
    if p.get("uso_cfdi") not in USOS:
        errores.append("uso de CFDI inválido")
    return errores


def registrar_pagos(pagos: list[dict], registro: list[dict], corrida: str) -> int:
    ids = {p["id_pago"] for p in pagos}
    huellas = {f["sha256"] for f in registro}
    nuevos = 0
    carpeta = ENTRADA / "pagos"
    if not carpeta.exists():
        return 0
    for ruta in sorted(carpeta.iterdir()):
        if not ruta.is_file() or ruta.name.startswith("."):
            continue
        huella = sha256(ruta)
        destino = "procesados"
        try:
            if huella in huellas:
                resultado, detalle = "duplicado", "mismo contenido que un archivo ya procesado"
            else:
                filas = leer_csv(ruta)
                if not filas or not {"id_pago", "id_pedido", "monto"} <= set(filas[0]):
                    raise ValueError("faltan columnas id_pago, id_pedido o monto")
                cuenta = 0
                for f in filas:
                    if f["id_pago"] in ids:
                        continue
                    ids.add(f["id_pago"])
                    pagos.append({"id_pago": f["id_pago"],
                                  "fecha": iso(parse_fecha_hora(f.get("fecha") or corrida)),
                                  "canal": (f.get("canal") or "").lower(),
                                  "id_pedido": f["id_pedido"], "monto": dinero(f["monto"]),
                                  "metodo": f.get("metodo", ""), "archivo": ruta.name})
                    cuenta += 1
                nuevos += cuenta
                resultado, detalle = "procesado", f"{cuenta} pagos"
        except Exception as e:
            resultado, detalle, destino = "rechazado", str(e), "rechazados"
        registro.append({"archivo": f"pagos/{ruta.name}", "sha256": huella, "tipo": "pagos",
                         "procesado_en": corrida, "resultado": resultado, "detalle": detalle})
        d = ENTRADA / destino / "pagos"
        d.mkdir(parents=True, exist_ok=True)
        final = d / ruta.name
        if final.exists():
            final = d / f"{ruta.stem}-{ahora().strftime('%Y%m%d%H%M%S')}{ruta.suffix}"
        shutil.move(str(ruta), str(final))
        huellas.add(huella)
    return nuevos


def conciliar(pedidos, lineas, pagos, canales, parametros, fecha_corte, aceptadas=None):
    aceptadas = aceptadas or {}
    pagos = [p for p in pagos if p.get("estado") != "descartado"]
    tolerancia = dinero(parametros["tolerancia_conciliacion"])
    por_pedido = defaultdict(list)
    for l in lineas:
        por_pedido[(l["canal"], l["id_pedido"])].append(l)
    pagos_por = defaultdict(list)
    for p in pagos:
        pagos_por[p["id_pedido"]].append(p)

    resultado, usados = [], set()
    for p in pedidos:
        canal = canales[p["canal"]]
        ls = por_pedido.get((p["canal"], p["id_pedido"]), [])
        if not ls:
            continue
        importe = dinero(sum(entero(l["cantidad"]) * dinero(l["precio_unitario"]) for l in ls))
        envio = dinero(p["envio_cobrado"])
        total = importe + envio
        comision = dinero(importe * canal["comision_pct"] + canal["cuota_fija_pedido"])
        esperado = total - comision if canal["liquida_neto"] else total
        propios = [x for x in pagos_por.get(p["id_pedido"], [])
                   if not x["canal"] or x["canal"] == p["canal"]]
        usados.update(x["id_pago"] for x in propios)
        pagado = dinero(sum(dinero(x["monto"]) for x in propios))
        diferencia = pagado - esperado
        if propios and abs(diferencia) <= tolerancia:
            estado = "conciliado"
        elif propios:
            estado = "diferencia"
        else:
            dias = (fecha_corte - parse_fecha_hora(p["fecha"]).date()).days
            estado = "pendiente_pago" if dias <= canal["dias_para_pago"] else "sin_pago"
        nota = ""
        acepta = aceptadas.get((p["canal"], p["id_pedido"]))
        if acepta and estado != "conciliado":
            nota = f"{estado.replace('_', ' ')} aceptada: {acepta['motivo']} ({acepta['id_correccion']})"
            estado = "conciliado"
        resultado.append({"canal": p["canal"], "id_pedido": p["id_pedido"], "fecha": p["fecha"],
                          "importe_productos": importe, "envio_cobrado": envio,
                          "total_cobrado": total, "comision": comision, "esperado": esperado,
                          "pagado": pagado, "diferencia": diferencia, "estado": estado,
                          "pagos": " ".join(x["id_pago"] for x in propios), "nota": nota})
    huerfanos = [x for x in pagos if x["id_pago"] not in usados]
    return resultado, huerfanos


def _concepto(sku, descripcion, clave, unidad, cantidad, precio_con_iva, tasa):
    importe_con_iva = dinero(precio_con_iva * cantidad)
    subtotal, iva = iva_incluido(importe_con_iva, tasa)
    return {"no_identificacion": sku, "descripcion": descripcion, "clave_prod_serv": clave,
            "clave_unidad": unidad, "cantidad": cantidad,
            "valor_unitario": str(dinero(subtotal / cantidad)) if cantidad else "0.00",
            "importe": str(subtotal), "objeto_imp": "02",
            "traslados": [{"impuesto": "002", "tipo_factor": "Tasa", "tasa_o_cuota": f"{tasa:.6f}",
                           "base": str(subtotal), "importe": str(iva)}],
            "_subtotal": subtotal, "_iva": iva}


def _guardar_solicitud(tipo, folio, pedido, conceptos, parametros, extra):
    subtotal = dinero(sum(c.pop("_subtotal") for c in conceptos))
    iva = dinero(sum(c.pop("_iva") for c in conceptos))
    doc = {
        "folio_solicitud": folio,
        "tipo_comprobante": tipo,
        "fecha_solicitud": iso(ahora()),
        "nota": "Solicitud para timbrar por el contador. Este flujo no timbra ante el SAT.",
        "emisor": parametros["emisor"],
        "receptor": {"rfc": pedido["rfc"], "nombre": pedido["razon_social"],
                     "domicilio_fiscal": pedido["cp_fiscal"],
                     "regimen_fiscal": pedido["regimen_fiscal"],
                     "uso_cfdi": pedido["uso_cfdi"] if tipo == "I" else "G02",
                     "email": pedido.get("email", "")},
        "pedido": {"canal": pedido["canal"], "id_pedido": pedido["id_pedido"],
                   "fecha": pedido["fecha"]},
        "forma_pago": FORMA_PAGO.get(pedido.get("forma_pago", "").lower(), "99"),
        "metodo_pago": "PUE", "moneda": "MXN",
        "conceptos": conceptos,
        "subtotal": str(subtotal), "total_impuestos_trasladados": str(iva),
        "total": str(subtotal + iva), **extra,
    }
    carpeta = SALIDA / "cfdi" / ("solicitudes" if tipo == "I" else "notas_credito")
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / f"{folio}.json"
    ruta.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return subtotal, iva, ruta


def generar_cfdi(pedidos, lineas, devoluciones, conciliacion, productos, parametros, cfdis):
    tasa = Decimal(str(parametros["tasa_iva"]))
    estado = {(c["canal"], c["id_pedido"]): c["estado"] for c in conciliacion}
    lineas_por = defaultdict(list)
    for l in lineas:
        lineas_por[(l["canal"], l["id_pedido"])].append(l)
    devs_por = defaultdict(list)
    for d in devoluciones:
        devs_por[(d["canal"], d["id_pedido"])].append(d)
    ingreso = {(c["canal"], c["id_pedido"]): c for c in cfdis
               if c["tipo"] == "I" and c.get("estado") != "cancelada"}
    nc_hechas = {c["id_devolucion"] for c in cfdis if c["tipo"] == "E"}
    nuevas, pendientes = [], []

    def folio(tipo):
        n = sum(1 for c in cfdis if c["tipo"] == tipo) + 1
        return f"SOL-{tipo}-{n:06d}"

    for p in pedidos:
        if not si_no(p["requiere_factura"]):
            continue
        clave = (p["canal"], p["id_pedido"])
        ls = lineas_por.get(clave, [])
        if not ls:
            continue
        if clave in ingreso:
            incluidas = set(ingreso[clave].get("devoluciones_incluidas", "").split())
            for d in devs_por.get(clave, []):
                if d["id_devolucion"] in nc_hechas or d["id_devolucion"] in incluidas:
                    continue
                linea = next(l for l in ls if l["sku"] == d["sku"])
                prod = productos[d["sku"]]
                c = _concepto(d["sku"], f"Devolución {prod['nombre']}", prod["clave_prod_serv"],
                              prod["clave_unidad"], entero(d["cantidad"]),
                              dinero(linea["precio_unitario"]), tasa)
                f = folio("E")
                sub, iva, ruta = _guardar_solicitud("E", f, p, [c], parametros, {
                    "cfdi_relacionado": {"tipo_relacion": "01",
                                         "folio_solicitud": ingreso[clave]["folio"]},
                    "devolucion": {"id": d["id_devolucion"], "fecha": d["fecha"],
                                   "motivo": d.get("motivo", "")}})
                fila = {"folio": f, "tipo": "E", "canal": p["canal"], "id_pedido": p["id_pedido"],
                        "id_devolucion": d["id_devolucion"], "fecha_solicitud": iso(ahora()),
                        "subtotal": sub, "iva": iva, "total": sub + iva,
                        "folio_relacionado": ingreso[clave]["folio"],
                        "archivo": str(ruta.relative_to(SALIDA.parent))}
                cfdis.append(fila)
                nuevas.append(fila)
                nc_hechas.add(d["id_devolucion"])
            continue

        if estado.get(clave) != "conciliado":
            pendientes.append({"canal": p["canal"], "id_pedido": p["id_pedido"], "fecha": p["fecha"],
                               "motivo": MOTIVO_PAGO.get(estado.get(clave), "sin pago")})
            continue
        if p.get("_espera_datos"):
            pendientes.append({"canal": p["canal"], "id_pedido": p["id_pedido"], "fecha": p["fecha"],
                               "motivo": "datos fiscales: factura cancelada, captura los datos de la nueva"})
            continue
        errores = validar_fiscales(p)
        if errores:
            pendientes.append({"canal": p["canal"], "id_pedido": p["id_pedido"], "fecha": p["fecha"],
                               "motivo": "datos fiscales: " + ", ".join(errores)})
            continue
        devuelto = defaultdict(int)
        for d in devs_por.get(clave, []):
            devuelto[d["sku"]] += entero(d["cantidad"])
        conceptos = []
        for l in ls:
            cant = entero(l["cantidad"]) - devuelto[l["sku"]]
            if cant > 0:
                prod = productos[l["sku"]]
                conceptos.append(_concepto(l["sku"], prod["nombre"], prod["clave_prod_serv"],
                                           prod["clave_unidad"], cant,
                                           dinero(l["precio_unitario"]), tasa))
        if not conceptos:
            continue  # devuelto completo antes de facturar: no hay nada que facturar
        if dinero(p["envio_cobrado"]) > 0:
            conceptos.append(_concepto("ENVIO", "Servicio de envío", CLAVE_ENVIO, "E48", 1,
                                       dinero(p["envio_cobrado"]), tasa))
        f = folio("I")
        previa = next((c["folio"] for c in reversed(cfdis) if c["tipo"] == "I"
                       and (c["canal"], c["id_pedido"]) == clave), "")
        extra = {"cfdi_relacionado": {"tipo_relacion": "04", "folio_solicitud": previa}} if previa else {}
        sub, iva, ruta = _guardar_solicitud("I", f, p, conceptos, parametros, extra)
        fila = {"folio": f, "tipo": "I", "canal": p["canal"], "id_pedido": p["id_pedido"],
                "id_devolucion": "", "fecha_solicitud": iso(ahora()), "subtotal": sub,
                "iva": iva, "total": sub + iva, "folio_relacionado": previa,
                "archivo": str(ruta.relative_to(SALIDA.parent)), "estado": "",
                "devoluciones_incluidas": " ".join(d["id_devolucion"]
                                                   for d in devs_por.get(clave, []))}
        cfdis.append(fila)
        nuevas.append(fila)
        ingreso[clave] = fila
    return nuevas, pendientes


def ejecutar() -> dict:
    parametros = cargar_parametros()
    canales = cargar_canales()
    productos = cargar_productos()
    corrida = iso(ahora())
    fecha_corte = hoy()

    registro = leer_csv(ESTADO / "archivos_pagos.csv")
    pagos = leer_csv(ESTADO / "pagos.csv")
    nuevos_pagos = registrar_pagos(pagos, registro, corrida)
    pedidos = leer_csv(ESTADO / "pedidos.csv")
    lineas = leer_csv(ESTADO / "lineas.csv")
    devoluciones = leer_csv(ESTADO / "devoluciones.csv")
    cfdis = leer_csv(ESTADO / "cfdi.csv")
    correcciones = leer_csv(ESTADO / "correcciones.csv")
    nuevas_corr = corr.registrar(correcciones, registro, pedidos, pagos, cfdis, validar_fiscales,
                                 corrida)
    pedidos = corr.pedidos_corregidos(pedidos, correcciones)

    conciliacion, huerfanos = conciliar(pedidos, lineas, pagos, canales, parametros, fecha_corte,
                                        corr.diferencias_aceptadas(correcciones))
    nuevas, pendientes = generar_cfdi(pedidos, lineas, devoluciones, conciliacion, productos,
                                      parametros, cfdis)

    escribir_csv(ESTADO / "archivos_pagos.csv", registro,
                 ["archivo", "sha256", "tipo", "procesado_en", "resultado", "detalle"])
    escribir_csv(ESTADO / "pagos.csv", pagos, COL_PAGOS)
    escribir_csv(ESTADO / "conciliacion.csv", conciliacion, COL_CONCILIACION)
    escribir_csv(ESTADO / "cfdi.csv", cfdis, COL_CFDI)
    escribir_csv(ESTADO / "cfdi_pendientes.csv", pendientes, COL_PENDIENTES)
    escribir_csv(ESTADO / "correcciones.csv", correcciones, corr.COL_CORRECCIONES)

    fin_de_mes = fecha_corte.day == calendar.monthrange(fecha_corte.year, fecha_corte.month)[1]
    texto = reporte(fecha_corte, conciliacion, huerfanos, nuevas, pendientes, nuevos_pagos,
                    nuevas_corr)
    carpeta = SALIDA / "reportes" / "conciliacion"
    carpeta.mkdir(parents=True, exist_ok=True)
    (carpeta / f"{fecha_corte.isoformat()}.md").write_text(texto, encoding="utf-8")

    avisar("contador", "conciliacion", f"Conciliación y CFDI del {fecha_corte.isoformat()}", texto)
    if fin_de_mes or os.environ.get("FLUJO_FORZAR_CIERRE"):
        lista = "\n".join(f"| {p['canal']} | {p['id_pedido']} | {p['fecha'][:10]} | {p['motivo']} |"
                          for p in pendientes) or "| — | — | — | Ninguna. Todas las ventas facturables tienen solicitud. |"
        avisar("contador", "cierre-mes", f"Cierre de {fecha_corte.strftime('%Y-%m')}: ventas facturables sin solicitud",
               "Ventas que pidieron factura y aún no tienen solicitud de CFDI:\n\n"
               "| Canal | Pedido | Fecha | Motivo |\n|---|---|---|---|\n" + lista)
    return {"conciliacion": conciliacion, "huerfanos": huerfanos, "nuevas": nuevas,
            "pendientes": pendientes, "nuevos_pagos": nuevos_pagos,
            "correcciones": nuevas_corr}


def reporte(fecha, conciliacion, huerfanos, nuevas, pendientes, nuevos_pagos, correcciones=()) -> str:
    cuenta = defaultdict(int)
    for c in conciliacion:
        cuenta[c["estado"]] += 1
    total = len(conciliacion)
    pct = (cuenta["conciliado"] * 100 / total) if total else 100
    r = [f"# Conciliación de pagos y CFDI: {fecha.isoformat()}", "",
         f"- Pedidos revisados: **{total}** · conciliados: **{cuenta['conciliado']}** ({pct:.0f} %)",
         f"- Con diferencia: **{cuenta['diferencia']}** · sin pago: **{cuenta['sin_pago']}** · "
         f"pago aún en plazo: **{cuenta['pendiente_pago']}**",
         f"- Pagos nuevos registrados: **{nuevos_pagos}** · pagos sin pedido: **{len(huerfanos)}**",
         f"- Solicitudes nuevas: **{sum(1 for n in nuevas if n['tipo'] == 'I')}** de CFDI y "
         f"**{sum(1 for n in nuevas if n['tipo'] == 'E')}** de nota de crédito",
         f"- Ventas facturables sin solicitud: **{len(pendientes)}**", ""]
    problemas = [c for c in conciliacion if c["estado"] in ("diferencia", "sin_pago")]
    if problemas:
        r += ["## Pedidos con diferencia o sin pago", "",
              "| Canal | Pedido | Esperado | Pagado | Diferencia | Estado |", "|---|---|---:|---:|---:|---|"]
        r += [f"| {c['canal']} | {c['id_pedido']} | {fmt(c['esperado'])} | {fmt(c['pagado'])} | "
              f"{fmt(c['diferencia'])} | {c['estado']} |" for c in problemas]
        r.append("")
    if correcciones:
        r += ["## Correcciones recibidas", "", "| Folio | Tipo | Pedido / pago / solicitud | Resultado |",
              "|---|---|---|---|"]
        r += [f"| {c['id_correccion']} | {c['tipo'].replace('_', ' ')} | "
              f"{' '.join(x for x in (c['canal'], c['id_pedido'], c['id_pago'], c['folio']) if x)} | "
              f"{c['resultado']}{': ' + c['detalle'] if c['detalle'] else ''} |" for c in correcciones]
        r.append("")
    if huerfanos:
        r += ["## Pagos sin pedido", "", "| Pago | Canal | Referencia | Monto |", "|---|---|---|---:|"]
        r += [f"| {h['id_pago']} | {h['canal']} | {h['id_pedido']} | {fmt(dinero(h['monto']))} |"
              for h in huerfanos]
        r.append("")
    if nuevas:
        r += ["## Solicitudes generadas hoy", "", "| Folio | Tipo | Canal | Pedido | Total | Archivo |",
              "|---|---|---|---|---:|---|"]
        r += [f"| {n['folio']} | {'CFDI ingreso' if n['tipo'] == 'I' else 'Nota de crédito'} | "
              f"{n['canal']} | {n['id_pedido']} | {fmt(dinero(n['total']))} | `{n['archivo']}` |"
              for n in nuevas]
        r.append("")
    if pendientes:
        r += ["## Ventas que pidieron factura y siguen pendientes", "",
              "| Canal | Pedido | Fecha | Motivo |", "|---|---|---|---|"]
        r += [f"| {p['canal']} | {p['id_pedido']} | {p['fecha'][:10]} | {p['motivo']} |" for p in pendientes]
        r.append("")
    return "\n".join(r) + "\n"


def main() -> int:
    r = ejecutar()
    print(f"Proceso 2 terminado. Pedidos: {len(r['conciliacion'])}, solicitudes nuevas: "
          f"{len(r['nuevas'])}, pendientes: {len(r['pendientes'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
