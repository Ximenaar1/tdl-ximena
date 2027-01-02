# Reporte del pipeline Bronce -> Plata -> Oro

Generado automaticamente el 2027-01-02T16:58:06+00:00 por `python -m pipeline.ejecutar`.
Ultimo dia en Plata: 2026-12-26

## Lectura y duplicados
| Fuente | Registros leidos | Duplicados eliminados (se conserva la captura mas reciente) | Registros unicos |
|---|---|---|---|
| Open-Meteo (principal) | 32878 | 11018 | 21860 |
| NASA POWER (comparacion) | 31970 | 10050 | 21920 |

## Valores faltantes
Open-Meteo: 0 faltantes en las variables principales.
NASA POWER marca con -999 los dias que aun no procesa. En los archivos crudos hay 2430 dias con -999 en lluvia; al conservar solo la captura mas reciente de cada dia quedan 30 (las capturas posteriores ya traen el dato). Faltantes finales por variable: {'nasa_tmax_c': 30, 'nasa_tmin_c': 30, 'nasa_lluvia_mm': 30, 'nasa_viento_max_kmh': 30, 'nasa_radiacion_mj_m2': 60}.
De los dias de NASA de los ultimos 30 dias falta el 8.3 %; de los anteriores, el 0.0 %.
El faltante depende de la fecha (NASA publica con retraso), por lo que se clasifica como **MAR** (falta por una variable observada, la antiguedad).
Tratamiento: **no se rellena**; la serie principal (Open-Meteo) esta completa y NASA solo se usa para comparar.

## Integracion
Union por municipio y fecha (Open-Meteo manda). Registros integrados: 21860. Dias sin dato de NASA: 0.
Conflictos resueltos: nombres de variables distintos, fechas `AAAAMMDD` vs `AAAA-MM-DD`, viento de NASA en m/s convertido a km/h (x 3.6) y duplicados por capturas repetidas.

## Puerta de calidad
Aprobados: 21860 · En cuarentena: 0 · Motivos: ninguno
Esquema pandera de Plata: aprobado (100 %).

## Atipicos (marcados, no eliminados)
Z-score robusto por municipio y mes del ano, umbral 3.5: {'atipico_tmax_c': 210, 'atipico_tmin_c': 75, 'atipico_viento_max_kmh': 280, 'atipico_lluvia_mm': 49}

## Discretizacion de la lluvia diaria
{'sin lluvia': 15224, 'ligera': 4639, 'moderada': 1645, 'fuerte': 268, 'muy fuerte': 84}

## Reduccion
De 21860 registros diarios a 720 registros mensuales: reduccion del 96.7 %.
Se pierde la variacion dentro del mes (dias exactos e intensidad diaria); se conservan dias de lluvia y lluvia maxima diaria.

## Normalizacion (meses completos, municipio-mes)
| Columna | min-max: minimo a maximo | z-score: media y desviacion |
|---|---|---|
| lluvia_total_mm | 0.00 a 1.00 (mediana 0.036) | 0.00 y 1.00 (max 4.19) |
| tmax_media_c | 0.00 a 1.00 (mediana 0.487) | -0.00 y 1.00 (max 2.64) |

Interpretacion: con min-max, un solo mes extremo fija el maximo y la mayoria de los meses quedan apretados cerca de 0 (mediana de la lluvia 0.036); el z-score conserva la forma y deja ver que hay meses a mas de 4 desviaciones. Para comparar variables en PCA (E3) se usara z-score.

## Salidas
Plata: 21860 registros · Oro municipio-mes: 720 · Oro zona-mes: 216
