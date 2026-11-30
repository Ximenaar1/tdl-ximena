# Experimento factorial · procesador Bronce → Plata

Generado por `python -m laboratorio.experimento todo` en GitHub Actions (2026-11-30T23:15:36 UTC).
Entorno: Python 3.11.18, pandas 3.1.1, pyarrow 26.0.1, 4 CPU.
Carga de trabajo: los **590 archivos JSON** de Bronce (Open-Meteo histórico y NASA POWER, 4.54 MB)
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
| parquet | 1 | json | 0.688 | 0.006 |
| csv | 1 | json | 0.900 | 0.008 |
| parquet | 1 | pandas | 1.201 | 0.020 |
| parquet | 4 | json | 1.291 | 0.013 |
| csv | 1 | pandas | 1.432 | 0.004 |
| csv | 4 | json | 1.546 | 0.018 |
| parquet | 4 | pandas | 2.065 | 0.028 |
| csv | 4 | pandas | 2.294 | 0.048 |

### Efectos y ANOVA (tiempo en segundos, con bloques)
| termino | efecto | SS | gl | F | p_txt |
|---|---|---|---|---|---|
| A formato | -0.2317 | 0.32209 | 1 | 735.76 | < 0.001 |
| B hilos | +0.7436 | 3.31803 | 1 | 7579.38 | < 0.001 |
| C lector | +0.6412 | 2.46649 | 1 | 5634.20 | < 0.001 |
| AB | -0.0103 | 0.00063 | 1 | 1.44 | 0.250 |
| AC | +0.0018 | 0.00002 | 1 | 0.04 | 0.838 |
| BC | +0.1192 | 0.08520 | 1 | 194.63 | < 0.001 |
| ABC | +0.0109 | 0.00072 | 1 | 1.64 | 0.222 |
| bloque |  | 0.00208 | 2 | 2.38 | 0.129 |
| error |  | 0.00613 | 14 |  |  |

El **efecto** es cuánto cambia el tiempo medio al pasar el factor de su nivel bajo al alto.

![interacciones](experimento/interacciones_2k.png)

### Supuestos (residuos del modelo)
- Normalidad, Shapiro-Wilk: W = 0.958, p = 0.392.
- Varianzas iguales entre tratamientos, Levene: W = 0.61, p = 0.740.
- Los tiempos de cómputo suelen crecer en proporción; como comprobación se repitió el ANOVA con log(tiempo):

| termino | efecto | F | p_txt |
|---|---|---|---|
| A | -0.1824 | 1326.38 | < 0.001 |
| B | +0.5458 | 11869.60 | < 0.001 |
| C | +0.4710 | 8839.15 | < 0.001 |
| AB | +0.0399 | 63.30 | < 0.001 |
| AC | +0.0420 | 70.20 | < 0.001 |
| BC | -0.0393 | 61.43 | < 0.001 |
| ABC | -0.0046 | 0.84 | 0.374 |
| bloque |  | 1.69 | 0.221 |
| error |  |  |  |

![residuos](experimento/residuos_2k.png)

## 2. Combinación óptima y corrida de confirmación
Mejor tratamiento (menor tiempo medio): **formato parquet, 1 hilo(s), lector json**,
media 0.688 s. Intervalo de predicción del 95 % para una corrida nueva:
0.658 a 0.718 s.
Se hicieron 5 corridas de confirmación: media 0.685 s;
**5 de 5** quedaron dentro del intervalo. Datos: `docs/E2/experimento/confirmacion.csv`.

Los tres factores tuvieron efecto significativo (p < 0.05).

## 3. Diseño de dos factores con un factor de 3 niveles
Hilos (1, 2, 4) × formato (CSV, Parquet), lector `json`, 3 réplicas = 18 corridas en orden aleatorio.

| fuente | SS | gl | MS | F | p_txt |
|---|---|---|---|---|---|
| hilos | 1.13835 | 2 | 0.56918 | 1644.68 | < 0.001 |
| formato | 0.20871 | 1 | 0.20871 | 603.10 | < 0.001 |
| hilos x formato | 0.00376 | 2 | 0.00188 | 5.44 | 0.021 |
| error | 0.00415 | 12 | 0.00035 |  |  |

Tiempo medio por celda (s):

formato    csv  parquet
hilos                  
1        0.908    0.686
2        1.290    1.043
4        1.497    1.320

Supuestos: Shapiro-Wilk p = 0.475; Levene p = 0.567.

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
