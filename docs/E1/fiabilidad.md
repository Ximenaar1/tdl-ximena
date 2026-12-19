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
| Periodo completo | 2026-11-11 22:34 a 2026-12-19 22:19 | 67/77 (87.0 %) | 1950/2281 (85.5 %) | 4 | 200.7 h | 27.28 h | 88.03 % (no) |
| Desde la correccion (14-nov) | 2026-11-14 05:13 a 2026-12-19 22:19 | 67/71 (94.4 %) | 1950/1961 (99.4 %) | 4 | 200.7 h | 13.62 h | 93.64 % (no) |
| Ultimos 14 dias | 2026-12-06 07:27 a 2026-12-19 22:19 | 27/27 (100.0 %) | 810/810 (100.0 %) | 0 | no definido (0 fallas) | no definido (0 fallas) | 100.0 % (si) |
| Antes de la entrega E1 (hasta 13-nov 17:59) | 2026-11-11 22:34 a 2026-11-13 19:39 | 0/6 (0.0 %) | 0/320 (0.0 %) | 1 | 0.0 h | 45.08 h | 0.0 % (no) |

Episodios de falla en el periodo completo:
- 2026-11-11 22:34 -> 2026-11-14 05:24: 54.84 h
- 2026-11-25 08:29 -> 2026-11-25 21:40: 13.18 h
- 2026-11-28 07:45 -> 2026-11-28 19:59: 12.23 h
- 2026-12-02 02:18 -> 2026-12-03 07:11: 28.88 h

Programacion: el cron pide una corrida cada 6 h
(150 horarios desde la primera corrida incremental), pero GitHub ejecuto
73 corridas incrementales: GitHub Actions no garantiza las ejecuciones
programadas y omite o retrasa algunas cuando tiene alta demanda.
Desde la correccion: 66 corridas incrementales exitosas de
143 horarios del cron
(46.2 %).
Todas las corridas que GitHub si ejecuto desde entonces terminaron bien; las faltantes nunca se iniciaron.
