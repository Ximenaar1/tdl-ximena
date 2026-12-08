# Evaluación de calidad · ISO/IEC 25010 e ISO/IEC 25012

## Introducción
Este documento evalúa la calidad del observatorio con dos normas de la familia ISO/IEC 25000 (SQuaRE). La
**ISO/IEC 25010** (edición 2023, que agrega *protección* y renombra *usabilidad* como *capacidad de interacción* y
*portabilidad* como *flexibilidad*) se aplica al producto de software (captura, pipeline, análisis y tablero) y la **ISO/IEC 25012**
a los datos de la capa Oro (`data/oro/clima_municipio_mes.csv`) y a su origen en Plata. Cada característica tiene
una métrica **medida** con los archivos del repositorio, su meta y si se cumple. Las cifras salen de ejecutar
`python -m calidad.iso` el 2026-12-06 y quedan en `docs/E2/calidad-iso.json`.

## 1. ISO/IEC 25010 · calidad del producto
| Característica | Métrica medida | Meta | ¿Cumple? | Evidencia |
|---|---|---|---|---|
| Adecuación funcional | 19 de 20 requerimientos verificables se cumplen (95.0 %) | ≥ 90 % | Sí | `docs/E1/requerimientos.md` |
| Eficiencia de desempeño | Pipeline completo Bronce → Oro: 1.47 s (media de 3), memoria pico 109.2 MB; lectura de Bronce con la mejor combinación del experimento: 0.562 s | < 60 s y < 1 GB | Sí | `calidad/iso.py · docs/E2/experimento.md` |
| Compatibilidad | 4 formatos abiertos (CSV, JSON, Parquet, Markdown); corre igual en GitHub Actions, Streamlit Cloud y Windows; 5 flujos comparten el repositorio sin perder commits | 100 % formatos abiertos | Sí | `.github/workflows/` |
| Capacidad de interacción | 3 clics hasta el resultado (municipio → fecha → resultado; contados a mano en la página, no medidos con usuarios); contraste del texto principal 16.97:1 y del texto secundario 6.74:1 | ≤ 3 clics, ≥ 4.5:1 (WCAG AA) | Sí | `tablero/DESIGN.md` |
| Fiabilidad | Disponibilidad de los últimos 14 días: 83.29 % (22 de 25 corridas exitosas; MTBF 90.2 h, MTTR 18.09 h). Ventanas de 6 h con al menos una captura: 25 de 57 (43.9 %) | ≥ 95 % | **No** | `calidad/bitacora_captura.csv · calidad/fiabilidad.py` |
| Seguridad | gitleaks: 0 secretos; pip-audit: 0 vulnerabilidades (corrida 46587791635, 2026-12-01T06:06:40Z) | 0 y 0 | Sí | `docs/E1/seguridad/README.md` |
| Mantenibilidad | Cobertura de pruebas 61 % (51 pruebas en CI); errores de ruff: 0; funciones con complejidad > 10: 0 | ≥ 60 %, 0 errores | Sí | `docs/E1/seguridad/cobertura.txt` |
| Protección (safety, nueva en la edición 2023) | El tablero nunca da una cifra sin su incertidumbre: rango del 95 % en el pronóstico mensual, aviso cuando la respuesta se basa en años anteriores y recomendación de revisar el pronóstico de 7 días antes del evento | Incertidumbre visible en el 100 % de las respuestas | Sí | `tablero/datos.py (consultar_evento)` |
| Flexibilidad (antes portabilidad) | 12 dependencias declaradas (5 con versión exacta, las que producen resultados numéricos); instalación con un comando | 100 % declaradas | Sí | `requirements.txt` |

## 2. ISO/IEC 25012 · calidad de los datos de Oro
| Característica | Métrica medida | Meta | ¿Cumple? |
|---|---|---|---|
| Completitud | 700 de 700 municipio-mes completos (100.0 %), 2021-01 a 2026-10; celdas no vacías en las 7 variables: 100.0 % | ≥ 95 % | Sí |
| Exactitud | Contra NASA POWER: correlación de la lluvia mensual r = 0.907 (700 meses; diferencia media 32.2 mm). Sin el ciclo de temporadas r = 0.794; Open-Meteo marca en promedio 18.9 mm más por mes que NASA. Temperatura máxima diaria con diferencia media de 1.87 °C (21590 días) | r ≥ 0.8 y ≤ 2 °C | Sí |
| Consistencia | 100.0 % de los registros pasan las 7 reglas (0 en cuarentena de 21590); 100.0 % de Oro cumple tmin ≤ tmax, días con lluvia ≤ días con dato y lluvia máxima diaria ≤ total del mes | ≥ 99 % | Sí |
| Credibilidad | Fuentes públicas citadas y contrastadas; 541 días con algún atípico marcado (2.51 %), conservados y visibles | Fuentes reconocidas | Sí |
| Actualidad | Último día consolidado: 2026-11-29; retraso de 7 días al 2026-12-06 | ≤ 10 días | Sí |
| Unicidad | Duplicados: 0 en Plata (municipio-día) y 0 en Oro (municipio-mes) | 0 | Sí |
| Trazabilidad | 100.0 % de las filas con archivo de Bronce y hora de captura; 172 de 172 archivos referidos existen | 100 % | Sí |
| Conformidad | CSV UTF-8, fechas ISO 8601, unidades del SI, diccionario de datos y esquema pandera | Estándares abiertos | Sí |

## 3. Lectura de los resultados
- Características que no alcanzan su meta en ISO/IEC 25010: Fiabilidad.
- Características que no alcanzan su meta en ISO/IEC 25012: ninguna.
- **Fiabilidad** es el punto débil conocido: cuando la captura corre, casi siempre termina bien, pero GitHub no ejecuta
  todos los horarios programados del cron. La métrica se reporta con las dos lecturas para no quedarse solo con la
  favorable (ver la auditoría, hallazgo H-01).
- La **exactitud** se mide como concordancia con una segunda fuente, no contra una estación en tierra: ambas fuentes
  son modelos, así que una concordancia alta indica coherencia, no verdad absoluta (ver `docs/etica-datos.md`).

## Conclusión
El producto cumple la mayoría de las características medidas. Los datos de Oro son completos, únicos, trazables y
coherentes. Los puntos por mejorar quedan registrados como hallazgos en `docs/E2/auditoria.md` con su acción
correctiva.
