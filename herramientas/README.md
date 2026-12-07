# Herramientas de cálculo

Scripts en Python (solo biblioteca estándar) que reproducen los números de las misiones a partir de **un solo archivo**, `paquetes.csv`. Si cambia una estimación o se cierra un paquete, se edita el CSV y se vuelven a correr.

| Archivo | Qué hace | Dónde se usa |
|---|---|---|
| `paquetes.csv` | Los 21 paquetes de la EDT: O, M, P, dependencias, fin planeado, fecha en que se terminó, horas reales y su issue | todas |
| `pert.py` | Esperada, ES/EF/LS/LF, holgura, ruta crítica, BAC y reserva | `3-cronograma.md` |
| `valor_ganado.py` | VP, VG, CR, SPI, CPI y EAC por revisión, y la reserva restante | `6-control.md` |
| `roi.py` | Ahorro mensual, ROI del primer año y meses de recuperación | `8-cierre.md` |

```bash
python herramientas/pert.py
python herramientas/valor_ganado.py              # cortes de las revisiones
python herramientas/valor_ganado.py 2026-12-05   # cualquier otra fecha
python herramientas/roi.py
```

**Reglas del CSV**
- `linea_base = no` marca un paquete agregado por un cambio aprobado (4.4, cambio CI-01): no suma al BAC y se descuenta de la reserva.
- `terminado` es el día en que se cerró el issue. Un paquete cuenta en el VG de un corte si se terminó **antes** de ese día (regla 0/100).
- `horas_reales` se llena al cerrar el issue. Mientras falte alguna, el CPI sale en blanco.
