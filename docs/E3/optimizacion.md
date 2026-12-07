# E3 · Optimización medida: Plata en Parquet

Generado por `python -m laboratorio.optimizacion` el 2026-12-07T02:55:01+00:00
(GitHub Actions, Python 3.11.18).

## Qué se cambió y por qué
En el experimento factorial de E2 ([experimento.md](../E2/experimento.md)) la combinación más rápida fue
**Parquet + 1 hilo + lector `json`**. El pipeline ya leía Bronce con 1 hilo y `json`; faltaba el formato de salida.
Desde E3, `pipeline/ejecutar.py` guarda Plata como `data/plata/clima_diario.parquet` y el tablero la lee con
`leer_plata()`. Si `pyarrow` no está instalado, el pipeline vuelve a CSV comprimido sin fallar.

## Método
5 corridas por formato en orden aleatorio (semilla 20261206), cada una en un proceso nuevo y sobre una
copia temporal de Bronce; se descartó una corrida de calentamiento. Prueba *t* de Welch para comparar medias.

## Resultados (media ± desviación estándar)
| Métrica | Antes: CSV comprimido | Después: Parquet | Cambio | p (Welch) |
|---|---|---|---|---|
| Tiempo total del pipeline (s) | 2.413 ± 0.019 | 1.856 ± 0.025 | -23.1 % | 0.0000 |
| Escritura de Plata (s) | 0.591 ± 0.007 | 0.025 ± 0.001 | -95.7 % | 0.0000 |
| Lectura de Plata, como el tablero (s) | 0.046 ± 0.001 | 0.015 ± 0.001 | -68.5 % | 0.0000 |
| Memoria pico (MB) | 306.220 ± 0.955 | 333.180 ± 3.608 | +8.8 % | 0.0000 |
| Tamano del archivo de Plata (MB) | 0.865 ± 0.000 | 0.529 ± 0.000 | -38.8 % | — |

- **Errores:** 0 corridas fallidas de 10.
- **Resultados iguales:** Oro idéntico byte a byte en todas las corridas
  (10 corridas comparadas; huella SHA-256 de `clima_municipio_mes.csv` y `clima_zona_mes.csv`).

## Conclusión
El pipeline completo pasó de 2.413 s a 1.856 s (-23.1 %).
Con Parquet bajaron: tiempo total, escritura, lectura, tamano del archivo. Subieron: memoria. Un cambio con p >= 0.05 no se distingue del ruido de la maquina.
