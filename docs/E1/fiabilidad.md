# Fiabilidad y disponibilidad de la captura (E1 · Calidad)

Generado por `python -m calidad.fiabilidad` a partir de `calidad/bitacora_captura.csv` (una fila por peticion).
Horas en UTC. Meta (objetivo 1 de E0): disponibilidad >= 95 %.

## Definiciones
- **Corrida exitosa:** todas sus peticiones terminaron "ok".
- **Falla:** paso de funcionando a fallando; varias corridas fallidas seguidas cuentan como una sola falla.
- **Reparacion:** termina con la siguiente corrida exitosa.
  Tiempo caido = de la primera corrida fallida a esa reparacion.
- **MTBF** = horas funcionando / fallas · **MTTR** = horas caido / fallas · **A** = MTBF / (MTBF + MTTR).
  Cuando no hay fallas, MTBF y MTTR no estan definidos; la disponibilidad es 100 % del tiempo observado.

## Resultados
| Periodo | Ventana (UTC) | Corridas exitosas | Peticiones ok | Fallas | MTBF | MTTR | Disponibilidad (cumple meta) |
|---|---|---|---|---|---|---|---|
| Periodo completo | 2026-11-11 22:34 a 2026-12-05 07:41 | 39/49 (79.6 %) | 1110/1441 (77.0 %) | 4 | 113.0 h | 27.28 h | 80.55 % (no) |
| Desde la correccion (14-nov) | 2026-11-14 05:13 a 2026-12-05 07:41 | 39/43 (90.7 %) | 1110/1121 (99.0 %) | 4 | 113.0 h | 13.62 h | 89.25 % (no) |
| Ultimos 14 dias | 2026-11-21 19:12 a 2026-12-05 07:41 | 22/25 (88.0 %) | 670/680 (98.5 %) | 3 | 90.1 h | 18.09 h | 83.27 % (no) |
| Antes de la entrega E1 (hasta 13-nov 17:59) | 2026-11-11 22:34 a 2026-11-13 19:39 | 0/6 (0.0 %) | 0/320 (0.0 %) | 1 | 0.0 h | 45.08 h | 0.0 % (no) |

Episodios de falla en el periodo completo:
- 2026-11-11 22:34 -> 2026-11-14 05:24: 54.84 h
- 2026-11-25 08:29 -> 2026-11-25 21:40: 13.18 h
- 2026-11-28 07:45 -> 2026-11-28 19:59: 12.23 h
- 2026-12-02 02:18 -> 2026-12-03 07:11: 28.88 h

Programacion: el cron pide una corrida cada 6 h
(92 horarios desde la primera corrida incremental), pero GitHub ejecuto
45 corridas incrementales: GitHub Actions no garantiza las ejecuciones
programadas y omite o retrasa algunas cuando tiene alta demanda.
Desde la correccion: 38 corridas incrementales exitosas de
85 horarios del cron
(44.7 %).
Todas las corridas que GitHub si ejecuto desde entonces terminaron bien; las faltantes nunca se iniciaron.
