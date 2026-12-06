# Experimento factorial · procesador Bronce → Plata

Generado por `python -m laboratorio.experimento todo` en GitHub Actions (2026-12-06T08:17:04 UTC).
Entorno: Python 3.11.18, pandas 3.1.1, pyarrow 26.0.1, 4 CPU.
Carga de trabajo: los **742 archivos JSON** de Bronce (Open-Meteo histórico y NASA POWER, 4.89 MB)
de la copia local del repositorio. **No se hizo ninguna petición a sitios externos.**

## 1. Diseño 2³ con réplicas, aleatorización y bloques
| Factor | Nivel bajo (−) | Nivel alto (+) |
|---|---|---|
| A · formato de salida | CSV | Parquet |
| B · hilos de lectura | 1 | 4 |
| C · lector de JSON | `json.load` | `pandas.read_json` |

Respuestas: **tiempo** (s), **tasa de error** (archivos que fallan / total) y **memoria** (no se usa en el ANOVA).
3 réplicas por tratamiento = 24 corridas. Cada réplica es un **bloque** (controla cambios de la máquina
a lo largo del tiempo) y dentro del bloque el orden es aleatorio (semilla 20261130). Cada corrida se ejecuta en un
proceso nuevo; se descartó una corrida de calentamiento. Datos: `docs/E2/experimento/corridas_2k.csv`.

**Tasa de error:** 0 archivos fallaron en todas las corridas, así que la tasa de error fue 0 % en
todos los tratamientos y no se puede analizar con ANOVA (no varía). Se reporta como resultado.

### Tiempo medio por tratamiento
| formato | hilos | lector | media_s | desv_s |
|---|---|---|---|---|
| parquet | 1 | json | 0.566 | 0.011 |
| csv | 1 | json | 0.709 | 0.011 |
| parquet | 1 | pandas | 0.947 | 0.004 |
| parquet | 4 | json | 0.953 | 0.005 |
| csv | 1 | pandas | 1.090 | 0.002 |
| csv | 4 | json | 1.097 | 0.007 |
| parquet | 4 | pandas | 1.453 | 0.010 |
| csv | 4 | pandas | 1.605 | 0.011 |

### Efectos y ANOVA (tiempo en segundos, con bloques)
| termino | efecto | SS | gl | F | p_txt |
|---|---|---|---|---|---|
| A formato | -0.1456 | 0.12724 | 1 | 1687.70 | < 0.001 |
| B hilos | +0.4490 | 1.20941 | 1 | 16041.65 | < 0.001 |
| C lector | +0.4426 | 1.17552 | 1 | 15592.08 | < 0.001 |
| AB | -0.0023 | 0.00003 | 1 | 0.44 | 0.519 |
| AC | -0.0020 | 0.00002 | 1 | 0.32 | 0.580 |
| BC | +0.0616 | 0.02274 | 1 | 301.61 | < 0.001 |
| ABC | -0.0015 | 0.00001 | 1 | 0.18 | 0.677 |
| bloque |  | 0.00010 | 2 | 0.66 | 0.532 |
| error |  | 0.00106 | 14 |  |  |

El **efecto** es cuánto cambia el tiempo medio al pasar el factor de su nivel bajo al alto.

![interacciones](experimento/interacciones_2k.png)

### Supuestos (residuos del modelo)
- Normalidad, Shapiro-Wilk: W = 0.978, p = 0.860.
- Varianzas iguales entre tratamientos, Levene: W = 0.44, p = 0.860.
- Los tiempos de cómputo suelen crecer en proporción; como comprobación se repitió el ANOVA con log(tiempo):

| termino | efecto | F | p_txt |
|---|---|---|---|
| A | -0.1517 | 1247.74 | < 0.001 |
| B | +0.4432 | 10650.62 | < 0.001 |
| C | +0.4370 | 10354.61 | < 0.001 |
| AB | +0.0315 | 53.86 | < 0.001 |
| AC | +0.0314 | 53.47 | < 0.001 |
| BC | -0.0356 | 68.76 | < 0.001 |
| ABC | -0.0104 | 5.85 | 0.030 |
| bloque |  | 0.35 | 0.711 |
| error |  |  |  |

![residuos](experimento/residuos_2k.png)

## 2. Combinación óptima y corrida de confirmación
Mejor tratamiento (menor tiempo medio): **formato parquet, 1 hilo(s), lector json**,
media 0.566 s. Intervalo de predicción del 95 % para una corrida nueva:
0.512 a 0.619 s.
Se hicieron 5 corridas de confirmación: media 0.562 s;
**5 de 5** quedaron dentro del intervalo. Datos: `docs/E2/experimento/confirmacion.csv`.

Los tres factores tuvieron efecto significativo (p < 0.05).

## 3. Diseño de dos factores con un factor de 3 niveles
Hilos (1, 2, 4) × formato (CSV, Parquet), lector `json`, 3 réplicas = 18 corridas en orden aleatorio.

| fuente | SS | gl | MS | F | p_txt |
|---|---|---|---|---|---|
| hilos | 0.48353 | 2 | 0.24176 | 656.40 | < 0.001 |
| formato | 0.09940 | 1 | 0.09940 | 269.87 | < 0.001 |
| hilos x formato | 0.00031 | 2 | 0.00015 | 0.42 | 0.668 |
| error | 0.00442 | 12 | 0.00037 |  |  |

Tiempo medio por celda (s):

formato    csv  parquet
hilos                  
1        0.701    0.563
2        0.921    0.764
4        1.109    0.958

Supuestos: Shapiro-Wilk p = 0.098; Levene p = 0.962.

![dos vias](experimento/interaccion_dos_vias.png)

## 4. 2⁴ completo contra 2⁴⁻¹ fraccionado
Cuarto factor propuesto: **D · compresión de la salida** (sin compresión / con compresión).
- 2⁴ completo: **16 corridas** por réplica (`docs/E2/experimento/matriz_2a4.csv`).
- 2⁴⁻¹ con generador **D = ABC**: **8 corridas** por réplica (`docs/E2/experimento/matriz_2a4-1.csv`),
  relación definidora **I = ABCD**, resolución IV. **Ahorro: 50 % de las corridas.**
- Alias: A = BCD; B = ACD; C = ABD; D = ABC; AB = CD; AC = BD; AD = BC. Los efectos principales solo se confunden con interacciones de tres factores
  (que casi nunca importan), pero las interacciones de dos factores se confunden entre sí por pares.

Matriz 2⁴⁻¹:

| corrida | A | B | C | D |
|---|---|---|---|---|
| 1 | -1 | -1 | -1 | -1 |
| 2 | 1 | -1 | -1 | 1 |
| 3 | -1 | 1 | -1 | 1 |
| 4 | 1 | 1 | -1 | -1 |
| 5 | -1 | -1 | 1 | 1 |
| 6 | 1 | -1 | 1 | -1 |
| 7 | -1 | 1 | 1 | -1 |
| 8 | 1 | 1 | 1 | 1 |
