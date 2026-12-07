"""Calcula el ROI y la recuperación de 8-cierre.md.

Uso: python herramientas/roi.py
"""
from comun import TARIFA, leer

COSTO_HORA_MANUAL = 154.39  # Jooble, consultado el 1 dic 2026 (ver 3-cronograma.md)
OPERACION_MENSUAL = 0  # 3-cronograma.md sección 5
HORAS_MANUALES_MES = {
    "Almacén: actualizar existencias del otro canal, 1 h al día": 30,
    "Contador: conciliar pagos y armar datos de facturas, 1.5 h por día hábil": 33,
    "Dueño: reporte de ganancia, 3 h por semana": 13,
}


def main():
    bac = sum(p["te"] for p in leer() if p["base"]) * TARIFA
    inversion = bac * 1.10 + OPERACION_MENSUAL * 12
    horas = sum(HORAS_MANUALES_MES.values())
    ahorro_mes = horas * COSTO_HORA_MANUAL
    ahorro_anio = ahorro_mes * 12
    print(f"Horas manuales que desaparecen: {horas} h/mes")
    print(f"Ahorro mensual: ${ahorro_mes:,.2f}")
    print(f"Ahorro primer año: ${ahorro_anio:,.2f}")
    print(f"Inversión (construcción + reserva + operación): ${inversion:,.2f}")
    print(f"ROI primer año: {(ahorro_anio - inversion) / inversion * 100:.1f} %")
    print(f"Recuperación: {inversion / ahorro_mes:.1f} meses")


if __name__ == "__main__":
    main()
