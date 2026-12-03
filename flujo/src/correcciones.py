"""Correcciones: arreglar datos ya cargados sin tocar los archivos de estado a mano.

Lo usa el proceso 2. Se sube un CSV a `flujo/entrada/correcciones/` con una
fila por corrección y la columna `tipo`:

| tipo                 | Columnas que usa                                      | Qué hace |
|----------------------|-------------------------------------------------------|----------|
| `datos_fiscales`     | canal, id_pedido, rfc, razon_social, cp_fiscal,       | Corrige los datos fiscales de un pedido y lo marca |
|                      | regimen_fiscal, uso_cfdi, email (opcional)            | como "requiere factura". Sirve también para crear la |
|                      |                                                       | factura de un pedido que no la pidió al comprar. |
| `reasignar_pago`     | id_pago, id_pedido, canal (opcional)                  | Asigna un pago al pedido correcto. |
| `descartar_pago`     | id_pago, motivo                                       | Saca un pago de la conciliación (no era del negocio, |
|                      |                                                       | se reembolsó, depósito duplicado). |
| `aceptar_diferencia` | canal, id_pedido, motivo                              | Da por conciliado un pedido con diferencia o sin pago |
|                      |                                                       | (cobrado por fuera, redondeo del canal, etc.). |
| `cancelar_solicitud` | folio, motivo                                         | Cancela una solicitud de CFDI de ingreso. La nueva |
|                      |                                                       | sale cuando llega una fila datos_fiscales después. |

Cada fila queda en `estado/correcciones.csv` con su resultado (aplicada o
rechazada y por qué). Las filas se aplican en orden, así que en un mismo
archivo se puede cancelar una solicitud y luego corregir los datos fiscales.
Nada se borra: los pagos descartados y las solicitudes canceladas se quedan
con su marca para la auditoría.
"""
from __future__ import annotations

import json
import shutil

from comun import ENTRADA, SALIDA, ahora, iso, leer_csv, sha256

COL_CORRECCIONES = ["id_correccion", "fecha", "archivo", "tipo", "canal", "id_pedido", "id_pago",
                    "folio", "rfc", "razon_social", "cp_fiscal", "regimen_fiscal", "uso_cfdi",
                    "email", "motivo", "resultado", "detalle"]
FISCALES = ["rfc", "razon_social", "cp_fiscal", "regimen_fiscal", "uso_cfdi", "email"]
TIPOS = {"datos_fiscales", "facturar", "reasignar_pago", "descartar_pago", "aceptar_diferencia",
         "cancelar_solicitud"}


def _limpia(f: dict) -> dict:
    r = {k: (f.get(k) or "").strip() for k in COL_CORRECCIONES}
    r["tipo"] = r["tipo"].lower().replace(" ", "_")
    if r["tipo"] == "facturar":
        r["tipo"] = "datos_fiscales"
    r["canal"] = r["canal"].lower()
    r["rfc"] = r["rfc"].upper()
    r["razon_social"] = r["razon_social"].upper()
    r["uso_cfdi"] = r["uso_cfdi"].upper()
    return r


def aplicar(c: dict, pedidos, pagos, cfdis, correcciones, validar_fiscales) -> str:
    """Aplica una corrección. Devuelve "" si se aplicó o el motivo del rechazo."""
    tipo = c["tipo"]
    if tipo not in TIPOS:
        return f"tipo desconocido '{tipo}'"
    claves = {(p["canal"], p["id_pedido"]) for p in pedidos}
    pago = next((p for p in pagos if p["id_pago"] == c["id_pago"]), None)

    if tipo in ("datos_fiscales", "aceptar_diferencia"):
        if not c["canal"]:
            canales = [p["canal"] for p in pedidos if p["id_pedido"] == c["id_pedido"]]
            c["canal"] = canales[0] if len(canales) == 1 else ""
        if (c["canal"], c["id_pedido"]) not in claves:
            return f"no existe el pedido {c['canal']} {c['id_pedido']}".replace("  ", " ")

    if tipo == "datos_fiscales":
        errores = validar_fiscales(c)
        if errores:
            return "datos fiscales: " + ", ".join(errores)
        activa = next((x for x in cfdis if x["tipo"] == "I" and x.get("estado") != "cancelada"
                       and (x["canal"], x["id_pedido"]) == (c["canal"], c["id_pedido"])), None)
        if activa:
            return (f"el pedido ya tiene la solicitud {activa['folio']}; "
                    "cancélala primero con cancelar_solicitud")
        return ""

    if tipo == "aceptar_diferencia":
        if not c["motivo"]:
            return "falta el motivo"
        return ""

    if tipo == "reasignar_pago":
        if not pago:
            return f"no existe el pago {c['id_pago']}"
        if not c["id_pedido"]:
            return "falta id_pedido"
        destino = [p for p in pedidos if p["id_pedido"] == c["id_pedido"]
                   and (not c["canal"] or p["canal"] == c["canal"])]
        if not destino:
            return f"no existe el pedido {c['id_pedido']}"
        c["canal"] = destino[0]["canal"]
        pago["nota"] = f"reasignado de {pago['id_pedido']} ({c['id_correccion']})"
        pago["id_pedido"], pago["canal"] = c["id_pedido"], c["canal"]
        pago["estado"] = ""
        return ""

    if tipo == "descartar_pago":
        if not pago:
            return f"no existe el pago {c['id_pago']}"
        if not c["motivo"]:
            return "falta el motivo"
        pago["estado"] = "descartado"
        pago["nota"] = f"{c['motivo']} ({c['id_correccion']})"
        return ""

    if tipo == "cancelar_solicitud":
        sol = next((x for x in cfdis if x["folio"] == c["folio"]), None)
        if not sol:
            return f"no existe la solicitud {c['folio']}"
        if sol["tipo"] != "I":
            return "solo se cancelan solicitudes de CFDI de ingreso"
        if sol.get("estado") == "cancelada":
            return "la solicitud ya estaba cancelada"
        if not c["motivo"]:
            return "falta el motivo"
        sol["estado"] = "cancelada"
        c["canal"], c["id_pedido"] = sol["canal"], sol["id_pedido"]
        ruta = SALIDA.parent / sol["archivo"]
        if ruta.exists():
            doc = json.loads(ruta.read_text(encoding="utf-8"))
            doc["estado"] = "cancelada"
            doc["motivo_cancelacion"] = c["motivo"]
            ruta.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return ""
    return "sin acción"


def registrar(correcciones, registro, pedidos, pagos, cfdis, validar_fiscales, corrida) -> list[dict]:
    """Lee entrada/correcciones/, aplica cada fila y mueve el archivo. Devuelve las filas nuevas."""
    carpeta = ENTRADA / "correcciones"
    nuevas = []
    if not carpeta.exists():
        return nuevas
    huellas = {f["sha256"] for f in registro}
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
                if not filas or "tipo" not in filas[0]:
                    raise ValueError("falta la columna tipo")
                ok = 0
                for f in filas:
                    c = _limpia(f)
                    c["id_correccion"] = f"COR-{len(correcciones) + 1:04d}"
                    c["fecha"], c["archivo"] = corrida, ruta.name
                    motivo = aplicar(c, pedidos, pagos, cfdis, correcciones, validar_fiscales)
                    c["resultado"] = "rechazada" if motivo else "aplicada"
                    c["detalle"] = motivo
                    ok += not motivo
                    correcciones.append(c)
                    nuevas.append(c)
                resultado, detalle = "procesado", f"{ok} de {len(filas)} correcciones aplicadas"
        except Exception as e:
            resultado, detalle, destino = "rechazado", str(e), "rechazados"
        registro.append({"archivo": f"correcciones/{ruta.name}", "sha256": huella,
                         "tipo": "correcciones", "procesado_en": corrida, "resultado": resultado,
                         "detalle": detalle})
        d = ENTRADA / destino / "correcciones"
        d.mkdir(parents=True, exist_ok=True)
        final = d / ruta.name
        if final.exists():
            final = d / f"{ruta.stem}-{ahora().strftime('%Y%m%d%H%M%S')}{ruta.suffix}"
        shutil.move(str(ruta), str(final))
        huellas.add(huella)
    return nuevas


def pedidos_corregidos(pedidos: list[dict], correcciones: list[dict]) -> list[dict]:
    """Copia de los pedidos con los últimos datos fiscales aplicados (marcados como facturables)."""
    ultimos, ultima_accion = {}, {}
    for c in correcciones:
        if c["resultado"] != "aplicada":
            continue
        clave = (c["canal"], c["id_pedido"])
        if c["tipo"] == "datos_fiscales":
            ultimos[clave] = c
            ultima_accion[clave] = "datos"
        elif c["tipo"] == "cancelar_solicitud":
            ultima_accion[clave] = "cancelada"
    salida = []
    for p in pedidos:
        clave = (p["canal"], p["id_pedido"])
        c = ultimos.get(clave)
        if c:
            p = {**p, **{k: c[k] for k in FISCALES if c[k] or k != "email"}, "requiere_factura": "si"}
        if ultima_accion.get(clave) == "cancelada":
            # la factura se canceló y aún no llegan los datos para la nueva: no se regenera sola
            p = {**p, "_espera_datos": True}
        salida.append(p)
    return salida


def diferencias_aceptadas(correcciones: list[dict]) -> dict:
    return {(c["canal"], c["id_pedido"]): c for c in correcciones
            if c["tipo"] == "aceptar_diferencia" and c["resultado"] == "aplicada"}
