# Entrega E2 · Observatorio de clima para eventos al aire libre en Colima

Equipo: Jaidy Ximena Álvarez Rocha (equipo de una persona) · Etiqueta: `e2` · Tablero: [https://clima-eventos-colima.streamlit.app/](https://clima-eventos-colima.streamlit.app/)

La entrega vencía el 23-nov y se entrega tarde. La Mtra. Isis no tiene cuenta de GitHub; el repositorio es público y se revisa con el enlace.

## Resumen en tres líneas
Un experimento factorial 2³ sobre el propio procesador Bronce → Plata (3 réplicas, bloques y aleatorización) mostró que la combinación más rápida es Parquet + 1 hilo + lector `json` (0.566 s contra 1.605 s de la más lenta), confirmada con 5 corridas, y que usar 4 hilos hace al proceso **más lento**. La fuente especializada de OpenStreetMap quedó integrada al pipeline y al tablero, pero el extractor respetó el `robots.txt` del servidor y no consultó nada mientras no haya autorización; la ética de datos y el linaje quedaron documentados y medidos (100 % de las filas rastreables). La calidad se evaluó con ISO/IEC 25010:2023 e ISO/IEC 25012 con métricas medidas: los datos de Oro cumplen las 8 características evaluadas y el producto cumple 8 de 9; la fiabilidad (83.3 % en 14 días) no alcanza la meta.

## Ingeniería de Datos
| Criterio de la rúbrica | Evidencia | Nota del equipo |
|---|---|---|
| Fuente especializada integrada y visible, sin datos personales (45) | [extractores/osm.py](../../extractores/osm.py), [pipeline/geo.py](../../pipeline/geo.py), [geo.yml](../../.github/workflows/geo.yml), sección "¿Dónde hacer tu evento?" del tablero, [bitacora_geo.csv](../../calidad/bitacora_geo.csv) | Geoespacial (OpenStreetMap-Overpass): salones y jardines de eventos, centros de convenciones y comunitarios, parques y tiendas de fiestas por municipio; teléfonos y correos no pasan a Oro. **Sin datos todavía:** `robots.txt` prohíbe `/api/` y el extractor se detuvo (hallazgo H-03). Probado con respuestas simuladas en [tests/test_geo.py](../../tests/test_geo.py) |
| Ética de datos (30) | [docs/etica-datos.md](../etica-datos.md) | Por fuente: base legal, términos de servicio, `robots.txt`, licencia, privacidad, sesgos y mitigación; incluye la entrevista de E0 y los recursos del tablero |
| Linaje (15) | Columnas `archivo_bronce` y `captura_utc` de Plata, [diccionario_datos.md](../../data/oro/diccionario_datos.md), [calidad-iso.md §2](calidad-iso.md) (Trazabilidad) | 100 % de las filas con linaje; los 172 archivos de Bronce referidos existen. En OpenStreetMap, cada lugar guarda su archivo de Bronce y su hora de captura |

## Análisis Estadístico
| Criterio de la rúbrica | Evidencia | Nota del equipo |
|---|---|---|
| Factorial 2³ con aleatorización, réplicas y bloqueo (25) | [experimento.md §1](experimento.md), [experimento.py](../../laboratorio/experimento.py), [corridas_2k.csv](experimento/corridas_2k.csv) | Ruta ingeniería sobre la copia local de Bronce (742 archivos, nunca un sitio ajeno). Formato × hilos × lector; 3 réplicas = 24 corridas; réplica = bloque; orden aleatorio con semilla fija; cada corrida en un proceso nuevo |
| Dos factores con uno de 3 niveles y ANOVA con interacción (20) | [experimento.md §3](experimento.md) | Hilos (1, 2, 4) × formato: los dos factores son significativos (p < 0.001); la interacción no (p = 0.668) |
| 2⁴ completo contra 2⁴⁻¹ (20) | [experimento.md §4](experimento.md), [matriz_2a4.csv](experimento/matriz_2a4.csv), [matriz_2a4-1.csv](experimento/matriz_2a4-1.csv) | D = ABC, I = ABCD, resolución IV; 16 contra 8 corridas (50 % de ahorro); alias identificados |
| Efectos, interacciones, supuestos y confirmación (25) | [experimento.md §1–2](experimento.md), [interacciones_2k.png](experimento/interacciones_2k.png), [residuos_2k.png](experimento/residuos_2k.png), [confirmacion.csv](experimento/confirmacion.csv) | A (−0.146 s), B (+0.449 s), C (+0.443 s) y BC significativos (p < 0.001); bloque p = 0.53; Shapiro p = 0.86 y Levene p = 0.86. Confirmación: 5 de 5 corridas dentro del intervalo de predicción |

## Calidad en los Sistemas de Información
| Criterio de la rúbrica | Evidencia | Nota del equipo |
|---|---|---|
| ISO/IEC 25010 con métrica medida por característica (30) | [calidad-iso.md §1](calidad-iso.md), [calidad/iso.py](../../calidad/iso.py) | Edición 2023 (9 características, incluida protección). No cumple: fiabilidad (83.3 % en 14 días; solo 43.9 % de las ventanas de 6 h tuvieron una captura) |
| ISO/IEC 25012 sobre Oro (25) | [calidad-iso.md §2](calidad-iso.md) | Completitud 100 % (700/700 municipio-mes), exactitud contra NASA r = 0.907, consistencia 100 %, 0 duplicados, linaje 100 %, retraso de 7 días |
| Antecedentes normativos (10) | [normativa.md](normativa.md) | ISO/IEC 9126 → 14598 → SQuaRE (25000, 25010:2011 y 2023, 25012, 25023/25024) e ISO 9001 |
| Auditoría cruzada (25) | [auditoria.md](auditoria.md) | **Parcial:** autoauditoría con 11 hallazgos (0 críticos, 5 mayores, 6 menores). La auditoría con otro equipo no se realizó en la ventana del 19 al 23-nov `[COMPLETAR según la indicación de la Mtra. Isis]` |

## Relatoría de etapa
[docs/relatoria-E2.md](../relatoria-E2.md)

## Issues de la entrega anterior
`[COMPLETAR: revisar la pestaña Issues del repositorio y anotar si hay issues de los docentes sobre E1]`
