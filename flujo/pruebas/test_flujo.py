"""Pruebas de aceptación de los tres procesos encadenados.

Cada prueba copia la configuración a una carpeta temporal, deja archivos de
entrada y corre los procesos igual que en GitHub Actions (como subprocesos).
Los valores esperados se calcularon a mano; ver `8-cierre.md`.

Ejecutar desde la raíz del repo:  python -m unittest discover -s flujo/pruebas -v
"""
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

FLUJO = Path(__file__).resolve().parents[1]
SRC = FLUJO / "src"


def leer(ruta):
    with open(ruta, encoding="utf-8") as f:
        return list(csv.DictReader(f))


class Base(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        shutil.copytree(FLUJO / "config", self.dir / "config")
        for c in ("tienda", "marketplace", "pagos", "devoluciones", "ajustes", "correcciones"):
            (self.dir / "entrada" / c).mkdir(parents=True)

    def tearDown(self):
        shutil.rmtree(self.dir)

    def lote(self, nombre):
        shutil.copytree(FLUJO / "datos-prueba" / nombre, self.dir / "entrada", dirs_exist_ok=True)

    def archivo(self, carpeta, nombre, texto):
        (self.dir / "entrada" / carpeta / nombre).write_text(texto, encoding="utf-8")

    def correr(self, ahora, *procesos, **extra):
        env = {**os.environ, "FLUJO_RAIZ": str(self.dir), "FLUJO_AHORA": ahora,
               "FLUJO_SIN_ISSUES": "1", **extra}
        env.pop("GITHUB_TOKEN", None)
        for p in procesos or ("proceso1_inventario", "proceso2_pagos_cfdi", "proceso3_rentabilidad"):
            r = subprocess.run([sys.executable, str(SRC / f"{p}.py")], env=env, cwd=SRC,
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def inventario(self):
        return {f["sku"]: f for f in leer(self.dir / "estado" / "inventario.csv")}

    def conciliacion(self):
        return {f["id_pedido"]: f for f in leer(self.dir / "estado" / "conciliacion.csv")}

    def rentabilidad(self):
        return {(f["canal"], f["sku"]): f
                for f in leer(self.dir / "salida" / "reportes" / "rentabilidad" / "rentabilidad.csv")}


class Proceso1Inventario(Base):
    def test_descuenta_ventas_de_los_dos_canales(self):
        self.lote("lote-1")
        self.correr("2026-12-01T12:00:00", "proceso1_inventario")
        inv = self.inventario()
        self.assertEqual(inv["AUD-001"]["existencia"], "37")   # 40 - 2 tienda - 1 marketplace
        self.assertEqual(inv["FUN-005"]["existencia"], "76")   # fila duplicada no cuenta dos veces
        self.assertEqual(inv["SOP-010"]["estado"], "stock_bajo")
        market = {f["sku"]: f for f in leer(self.dir / "salida" / "canales" / "existencias_marketplace.csv")}
        self.assertEqual(market["AUD-001"]["existencia_publicada"], "37")

    def test_rechaza_sku_inexistente_y_archivo_mal_formado(self):
        self.lote("lote-1")
        self.archivo("marketplace", "roto.csv", "columna_x,columna_y\n1,2\n")
        self.correr("2026-12-01T12:00:00", "proceso1_inventario")
        rechazos = leer(self.dir / "estado" / "rechazos.csv")
        motivos = " ".join(r["motivo"] for r in rechazos)
        self.assertIn("XYZ-999", motivos)
        self.assertIn("faltan columnas", motivos)
        self.assertTrue((self.dir / "entrada" / "rechazados" / "marketplace" / "roto.csv").exists())

    def test_es_idempotente(self):
        self.lote("lote-1")
        self.correr("2026-12-01T12:00:00", "proceso1_inventario")
        antes = (self.dir / "estado" / "movimientos.csv").read_text()
        # El mismo archivo vuelve a llegar con otro nombre: no debe descontar otra vez.
        shutil.copy(self.dir / "entrada" / "procesados" / "marketplace" / "ventas_2026-11-30.csv",
                    self.dir / "entrada" / "marketplace" / "reenvio.csv")
        self.correr("2026-12-01T12:30:00", "proceso1_inventario")
        self.assertEqual(antes, (self.dir / "estado" / "movimientos.csv").read_text())

    def test_colchon_solo_en_alta_rotacion_y_alerta_de_sobreventa(self):
        filas = ["id_orden,fecha_venta,sku,cantidad,precio_unitario"]
        for i in range(25):  # 25 piezas en 7 días > 3 por día
            filas.append(f"R-{i},2026-11-{24 + i % 7} 10:00,CAR-003,1,249")
        filas.append("R-99,2026-11-30 11:00,LAM-007,12,649")  # solo hay 10
        self.archivo("marketplace", "rotacion.csv", "\n".join(filas) + "\n")
        self.correr("2026-12-01T12:00:00", "proceso1_inventario")
        inv = self.inventario()
        self.assertEqual(inv["CAR-003"]["alta_rotacion"], "si")
        self.assertEqual(inv["CAR-003"]["publicado_tienda"], "35")
        self.assertEqual(inv["CAR-003"]["publicado_marketplace"], "33")  # colchón de 2
        self.assertEqual(inv["MOU-009"]["publicado_marketplace"], "30")  # sin colchón
        self.assertEqual(inv["LAM-007"]["publicado_tienda"], "0")
        self.assertEqual(inv["LAM-007"]["estado"], "agotado")
        avisos = leer(self.dir / "salida" / "avisos" / "bitacora_almacen.csv")
        self.assertTrue(any(a["tipo"] == "sobreventa" and "LAM-007" in a["titulo"] for a in avisos))

    def test_devolucion_mayor_a_lo_vendido_se_rechaza(self):
        self.lote("lote-1")
        self.archivo("devoluciones", "d.csv",
                     "canal,id_pedido,sku,cantidad,fecha\ntienda,T-1001,AUD-001,3,2026-12-01 18:00\n")
        self.correr("2026-12-01T19:00:00", "proceso1_inventario")
        self.assertEqual(self.inventario()["AUD-001"]["existencia"], "37")
        self.assertIn("más piezas", (self.dir / "estado" / "rechazos.csv").read_text())


class Proceso2PagosCfdi(Base):
    def test_concilia_con_comision_de_cada_canal(self):
        self.lote("lote-1")
        self.correr("2026-12-01T12:00:00", "proceso1_inventario", "proceso2_pagos_cfdi")
        c = self.conciliacion()
        self.assertEqual(c["T-1001"]["esperado"], "1508.26")  # 1564 - (1465*3.6% + 3)
        self.assertEqual(c["T-1001"]["estado"], "conciliado")
        self.assertEqual(c["M-5001"]["esperado"], "949.95")   # 1147 - (1147*15% + 25)
        self.assertEqual(c["M-5001"]["estado"], "conciliado")
        self.assertEqual(c["T-1002"]["estado"], "diferencia")
        self.assertEqual(c["M-5002"]["estado"], "pendiente_pago")

    def test_solicitud_cfdi_solo_con_datos_validos(self):
        self.lote("lote-1")
        self.correr("2026-12-01T12:00:00", "proceso1_inventario", "proceso2_pagos_cfdi")
        cfdi = {f["id_pedido"]: f for f in leer(self.dir / "estado" / "cfdi.csv")}
        self.assertEqual(set(cfdi), {"T-1001", "M-5001"})
        doc = json.loads((self.dir / "salida" / "cfdi" / "solicitudes" / "SOL-I-000001.json").read_text())
        self.assertEqual(doc["total"], "1564.00")
        self.assertEqual(doc["receptor"]["rfc"], "GOML850312H47")
        pend = leer(self.dir / "estado" / "cfdi_pendientes.csv")
        self.assertEqual([p["id_pedido"] for p in pend], ["T-1003"])
        self.assertIn("RFC", pend[0]["motivo"])

    def test_nota_de_credito_por_devolucion_parcial_ya_facturada(self):
        self.lote("lote-1")
        self.correr("2026-12-01T12:00:00")
        self.lote("lote-2")
        self.correr("2026-12-02T20:00:00")
        nc = [f for f in leer(self.dir / "estado" / "cfdi.csv") if f["tipo"] == "E"]
        self.assertEqual({(n["id_pedido"], n["total"]) for n in nc},
                         {("T-1001", "599.00"), ("M-5001", "249.00")})
        # correr otra vez no duplica notas de crédito
        self.correr("2026-12-03T07:00:00")
        self.assertEqual(len([f for f in leer(self.dir / "estado" / "cfdi.csv") if f["tipo"] == "E"]), 2)

    def test_devolucion_antes_de_facturar_sale_neta(self):
        self.lote("lote-1")
        self.archivo("devoluciones", "d.csv",
                     "canal,id_pedido,sku,cantidad,fecha\ntienda,T-1001,CAB-004,1,2026-11-30 18:00\n")
        self.correr("2026-12-01T12:00:00", "proceso1_inventario", "proceso2_pagos_cfdi")
        doc = json.loads((self.dir / "salida" / "cfdi" / "solicitudes" / "SOL-I-000001.json").read_text())
        cab = next(c for c in doc["conceptos"] if c["no_identificacion"] == "CAB-004")
        self.assertEqual(cab["cantidad"], 2)
        self.assertEqual(doc["total"], "1475.00")  # 1564 - 89
        # en la siguiente corrida no sale una nota de crédito por lo que ya se descontó
        self.correr("2026-12-02T07:00:00", "proceso1_inventario", "proceso2_pagos_cfdi")
        self.assertFalse([f for f in leer(self.dir / "estado" / "cfdi.csv") if f["tipo"] == "E"])

    def test_cierre_de_mes_avisa_al_contador(self):
        self.lote("lote-1")
        self.correr("2026-11-30T23:00:00", "proceso1_inventario", "proceso2_pagos_cfdi")
        avisos = leer(self.dir / "salida" / "avisos" / "bitacora_contador.csv")
        self.assertTrue(any(a["tipo"] == "cierre-mes" for a in avisos))


class Proceso3Rentabilidad(Base):
    def test_muestra_calculada_a_mano(self):
        self.lote("lote-1")
        self.correr("2026-12-01T12:00:00")
        self.lote("lote-2")
        self.correr("2026-12-02T20:00:00")
        r = self.rentabilidad()
        car = r[("marketplace", "CAR-003")]
        # Vendidas 2 x 249, devuelta 1 (marketplace reembolsa la parte porcentual de la comisión)
        self.assertEqual((car["unidades"], car["devueltas"]), ("2", "1"))
        self.assertEqual(car["ingreso"], "214.66")     # 249 / 1.16
        self.assertEqual(car["comision"], "48.20")     # 74.70 + 25*498/1147 - 37.35
        self.assertEqual(car["envio_neto"], "-30.39")  # -70 * 498/1147
        self.assertEqual(car["costo"], "95.00")
        self.assertEqual(car["ganancia"], "41.06")
        aud = r[("tienda", "AUD-001")]
        # La tienda no reembolsa comisión: se queda en 45.58
        self.assertEqual((aud["ingreso"], aud["comision"], aud["costo"], aud["ganancia"]),
                         ("516.38", "45.58", "210.00", "261.08"))

    def test_marca_productos_no_rentables_en_marketplace(self):
        self.archivo("marketplace", "v.csv",
                     "id_orden,fecha_venta,sku,cantidad,precio_unitario,envio_cobrado,costo_envio\n"
                     "X-1,2026-12-01 10:00,CAB-004,1,49,0,80\n")
        self.correr("2026-12-01T12:00:00")
        texto = (self.dir / "salida" / "reportes" / "rentabilidad" / "2026-W49.md").read_text()
        seccion = texto.split("dejan de ser rentables")[1].split("## Detalle")[0]
        self.assertIn("CAB-004", seccion)


class CambioTercerCanal(Base):
    """Solicitud de cambio más probable: vender en un tercer canal solo con configuración."""

    def test_tercer_canal_solo_con_configuracion(self):
        with open(self.dir / "config" / "canales.csv", "a", encoding="utf-8") as f:
            f.write("marketplace2,Segundo marketplace,0.12,15.00,si,si,10,si\n")
        (self.dir / "entrada" / "marketplace2").mkdir()
        self.archivo("marketplace2", "v.csv",
                     "id_orden,fecha_venta,sku,cantidad,precio_unitario,envio_cobrado,costo_envio\n"
                     "Z-1,2026-12-01 10:00,AUD-001,2,600,0,50\n")
        self.archivo("pagos", "p.csv", "id_pago,canal,id_pedido,monto\nL2-1,marketplace2,Z-1,1041.00\n")
        self.correr("2026-12-01T12:00:00")
        inv = self.inventario()
        self.assertEqual(inv["AUD-001"]["existencia"], "38")
        self.assertEqual(inv["AUD-001"]["publicado_marketplace2"], "38")
        self.assertTrue((self.dir / "salida" / "canales" / "existencias_marketplace2.csv").exists())
        c = self.conciliacion()["Z-1"]
        self.assertEqual(c["esperado"], "1041.00")   # 1200 - (1200*12% + 15)
        self.assertEqual(c["estado"], "conciliado")
        self.assertIn(("marketplace2", "AUD-001"), self.rentabilidad())


if __name__ == "__main__":
    unittest.main()


class Correcciones(Base):
    """Arreglar desde un archivo lo que el flujo dejó pendiente (sin editar el estado a mano)."""

    def preparar(self):
        self.lote("lote-1")
        self.correr("2026-12-01T12:00:00", "proceso1_inventario", "proceso2_pagos_cfdi")

    def test_reasigna_y_descarta_pagos_y_acepta_diferencia(self):
        self.preparar()
        self.assertEqual(self.conciliacion()["T-1002"]["estado"], "diferencia")
        self.archivo("correcciones", "c.csv",
                     "tipo,canal,id_pedido,id_pago,motivo\n"
                     "aceptar_diferencia,tienda,T-1002,,Redondeo de la pasarela\n"
                     "descartar_pago,,,PAS-0099,Depósito de otro negocio\n"
                     "reasignar_pago,,T-9999,PAS-0001,\n")  # pedido inexistente: se rechaza
        out = self.correr("2026-12-01T13:00:00", "proceso2_pagos_cfdi")
        con = self.conciliacion()
        self.assertEqual(con["T-1002"]["estado"], "conciliado")
        self.assertIn("Redondeo", con["T-1002"]["nota"])
        pagos = {p["id_pago"]: p for p in leer(self.dir / "estado" / "pagos.csv")}
        self.assertEqual(pagos["PAS-0099"]["estado"], "descartado")
        self.assertEqual(pagos["PAS-0001"]["id_pedido"], "T-1001")  # el rechazo no tocó nada
        corr = leer(self.dir / "estado" / "correcciones.csv")
        self.assertEqual([c["resultado"] for c in corr], ["aplicada", "aplicada", "rechazada"])
        self.assertIn("no existe el pedido", corr[2]["detalle"])
        reporte = (self.dir / "salida" / "reportes" / "conciliacion" / "2026-12-01.md").read_text()
        self.assertNotIn("PAS-0099", reporte.split("## Correcciones recibidas")[0])
        self.assertIn("Correcciones recibidas", reporte)

    def test_corrige_rfc_y_crea_la_factura_pendiente(self):
        self.preparar()
        self.archivo("correcciones", "c.csv",
                     "tipo,canal,id_pedido,rfc,razon_social,cp_fiscal,regimen_fiscal,uso_cfdi\n"
                     "datos_fiscales,tienda,T-1003,TOLA900101AB1,Ana Torres Leon,64000,605,G03\n")
        self.correr("2026-12-01T13:00:00", "proceso2_pagos_cfdi")
        self.assertEqual(leer(self.dir / "estado" / "cfdi_pendientes.csv"), [])
        cfdi = {f["id_pedido"]: f for f in leer(self.dir / "estado" / "cfdi.csv")}
        doc = json.loads((self.dir / cfdi["T-1003"]["archivo"]).read_text())
        self.assertEqual(doc["receptor"]["rfc"], "TOLA900101AB1")
        self.assertEqual(doc["receptor"]["nombre"], "ANA TORRES LEON")

    def test_factura_de_un_pedido_que_no_la_pidio(self):
        self.preparar()
        self.archivo("correcciones", "c.csv",
                     "tipo,id_pedido,rfc,razon_social,cp_fiscal,regimen_fiscal,uso_cfdi,motivo\n"
                     "facturar,T-1002,RUPE800202XY3,Pedro Ruiz,03100,612,G03,\n"
                     "facturar,M-5002,ROPE800202XY3,Pedro Rojas,03100,612,G03,\n"
                     "facturar,M-5003,MAL,Sin RFC,1,999,X,\n"
                     "aceptar_diferencia,T-1002,,,,,,Redondeo de la pasarela\n")
        self.correr("2026-12-01T13:00:00", "proceso2_pagos_cfdi")
        cfdi = {f["id_pedido"]: f for f in leer(self.dir / "estado" / "cfdi.csv")}
        self.assertIn("T-1002", cfdi)        # no la pidió al comprar; ya conciliado, sale su solicitud
        self.assertNotIn("M-5002", cfdi)     # válida, pero espera a que llegue el pago
        self.assertNotIn("M-5003", cfdi)
        pend = {p["id_pedido"]: p["motivo"] for p in leer(self.dir / "estado" / "cfdi_pendientes.csv")}
        self.assertEqual(pend["M-5002"], "pago aún en plazo")
        corr = leer(self.dir / "estado" / "correcciones.csv")
        self.assertEqual(corr[1]["canal"], "marketplace")   # el canal se deduce del pedido
        self.assertEqual([c["resultado"] for c in corr], ["aplicada", "aplicada", "rechazada", "aplicada"])

    def test_cancela_y_vuelve_a_generar_con_otro_rfc(self):
        self.preparar()
        self.archivo("correcciones", "c.csv",
                     "tipo,canal,id_pedido,folio,rfc,razon_social,cp_fiscal,regimen_fiscal,uso_cfdi,motivo\n"
                     "datos_fiscales,tienda,T-1001,,XAXX010101000,Publico en general,06600,616,S01,\n"
                     "cancelar_solicitud,,,SOL-I-000001,,,,,,RFC equivocado\n"
                     "datos_fiscales,tienda,T-1001,,XAXX010101000,Publico en general,06600,616,S01,\n")
        self.correr("2026-12-01T13:00:00", "proceso2_pagos_cfdi")
        corr = leer(self.dir / "estado" / "correcciones.csv")
        self.assertEqual([c["resultado"] for c in corr], ["rechazada", "aplicada", "aplicada"])
        self.assertIn("cancélala primero", corr[0]["detalle"])
        filas = [f for f in leer(self.dir / "estado" / "cfdi.csv") if f["id_pedido"] == "T-1001"]
        self.assertEqual([(f["estado"], f["folio_relacionado"]) for f in filas],
                         [("cancelada", ""), ("", "SOL-I-000001")])
        nueva = json.loads((self.dir / filas[1]["archivo"]).read_text())
        self.assertEqual(nueva["receptor"]["rfc"], "XAXX010101000")
        self.assertEqual(nueva["cfdi_relacionado"]["tipo_relacion"], "04")
        vieja = json.loads((self.dir / filas[0]["archivo"]).read_text())
        self.assertEqual(vieja["estado"], "cancelada")

    def test_cancelar_sola_espera_los_datos_nuevos(self):
        self.preparar()
        self.archivo("correcciones", "c.csv", "tipo,folio,motivo\ncancelar_solicitud,SOL-I-000002,Otro RFC\n")
        self.correr("2026-12-01T13:00:00", "proceso2_pagos_cfdi")
        activas = [f for f in leer(self.dir / "estado" / "cfdi.csv")
                   if f["id_pedido"] == "M-5001" and f["estado"] != "cancelada"]
        self.assertEqual(activas, [])
        pend = {p["id_pedido"]: p["motivo"] for p in leer(self.dir / "estado" / "cfdi_pendientes.csv")}
        self.assertIn("factura cancelada", pend["M-5001"])
        self.archivo("correcciones", "d.csv",
                     "tipo,canal,id_pedido,rfc,razon_social,cp_fiscal,regimen_fiscal,uso_cfdi\n"
                     "datos_fiscales,marketplace,M-5001,XAXX010101000,Publico en general,06600,616,S01\n")
        self.correr("2026-12-01T14:00:00", "proceso2_pagos_cfdi")
        nueva = [f for f in leer(self.dir / "estado" / "cfdi.csv")
                 if f["id_pedido"] == "M-5001" and f["estado"] != "cancelada"]
        self.assertEqual(nueva[0]["folio_relacionado"], "SOL-I-000002")
