# Entrega E3 · Observatorio de clima para eventos al aire libre en Colima

Equipo: Jaidy Ximena Álvarez Rocha (equipo de una persona) · Etiquetas: `e3` (parte de Estadística, 30-nov) y `e3-final` (entrega completa) · Tablero: [https://clima-eventos-colima.streamlit.app/](https://clima-eventos-colima.streamlit.app/)

La entrega vencía el 30-nov. La parte de Estadística se etiquetó ese día; Ingeniería de Datos y Calidad se entregan con el plazo adicional.

## Resumen en tres líneas
El clima de los 10 municipios se resume en dos componentes con nombre de negocio, "Sol y sequedad" y "Calor y bochorno" (75.5 % de la varianza), y el MANOVA confirma que costa, valle y sierra difieren en el conjunto de variables (Pillai = 1.077, p < 0.001). Plata se guarda ahora en Parquet, la combinación ganadora del experimento de E2: el pipeline bajó 23 % su tiempo (a cambio de 8.8 % más memoria), y la capa Oro se publica con licencia CC BY 4.0 y su hoja de datos. La auditoría queda sin hallazgos críticos abiertos, el proceso se autoevalúa en nivel 1 de MoProSoft y CMMI, y la solicitud del Sello TDL declara que se cumplen 5 de 6 umbrales (falla la disponibilidad: 83.3 %).

## Ingeniería de Datos
| Criterio de la rúbrica | Evidencia | Nota del equipo |
|---|---|---|
| Optimización medida antes/después: tiempo, memoria y errores (50) | [optimizacion.md](optimizacion.md), [laboratorio/optimizacion.py](../../laboratorio/optimizacion.py), [optimizacion.yml](../../.github/workflows/optimizacion.yml), [pipeline/ejecutar.py](../../pipeline/ejecutar.py) (`guardar_plata`, `leer_plata`) | Plata en Parquet (ganador del factorial de E2). 5 corridas por formato en orden aleatorio, cada una en un proceso nuevo; se mide tiempo total, escritura, lectura, memoria pico, tamaño, corridas fallidas y que Oro salga idéntico. Además, el pase de reintento de la captura (H-02) reduce las corridas fallidas. **Resultado:** tiempo total 2.41 → 1.86 s (-23 %), escritura de Plata -96 %, lectura del tablero -69 %, archivo -39 %; la memoria pico **subió** 8.8 % (306 → 333 MB); 0 corridas fallidas y Oro idéntico byte a byte (p < 0.001 en las métricas de tiempo) |
| Dataset publicado con licencia abierta y datasheet (40) | [datasheet.md](datasheet.md), [data/LICENSE.md](../../data/LICENSE.md), [data/oro/](../../data/oro/) | CC BY 4.0 (igual que Open-Meteo); los lugares de OpenStreetMap, ODbL. Publicado en el repositorio público con versión fija en la etiqueta |

## Análisis Estadístico
| Criterio de la rúbrica | Evidencia | Nota del equipo |
|---|---|---|
| Matriz multivariada y normalidad multivariada (15) | [multivariado.md §1–2](multivariado.md), [covarianzas.csv](covarianzas.csv), [correlaciones.csv](correlaciones.csv) | 7 variables × 700 municipio-mes. Mardia rechaza la normalidad (p < 0.001), por eso se reporta Pillai |
| PCA estandarizado con nombres de negocio (35) | [multivariado.md §3](multivariado.md), [figuras/](figuras/) | PC1 51.9 % "Sol y sequedad", PC2 23.6 % "Calor y bochorno"; Kaiser: 2 componentes |
| MANOVA con supuestos (25) | [multivariado.md §4](multivariado.md) | Wilks 0.167 y Pillai 1.077 (p < 0.001); M de Box p < 0.001; ANOVA de seguimiento con Bonferroni |
| Mapa de los 2 componentes en el tablero (15) | [Tablero](https://clima-eventos-colima.streamlit.app/), [tablero/app.py](../../tablero/app.py) | Lectura para el organizador: PC1 alto pide sombra y amarrar lonas; PC1 bajo pide toldo y plan B |

## Calidad en los Sistemas de Información
| Criterio de la rúbrica | Evidencia | Nota del equipo |
|---|---|---|
| Cierre de auditoría, sin críticos abiertos (30) | [cierre-auditoria.md](cierre-auditoria.md) | 0 críticos; 5 cerrados, 2 en verificación (H-01 y H-02), 1 mayor abierto por falta de autorización externa (H-03) y 3 menores aceptados o que no aplican |
| MoProSoft y CMMI con nivel, brechas y tabla comparativa (25) | [moprosoft-cmmi.md](moprosoft-cmmi.md) | Nivel 1 en ambos; brechas: estimación, seguimiento y revisión independiente |
| Retrospectiva PSP con datos reales (25) | [retrospectiva-psp.md](retrospectiva-psp.md), [tiempo-ximena.csv](../../calidad/tiempo-ximena.csv), [defectos-ximena.csv](../../calidad/defectos-ximena.csv) | 14 defectos; 9 de 13 propios eliminados antes de publicar. Sin estimaciones registradas: la exactitud no se puede medir |
| Tendencia (10) | [tendencia-observabilidad.md](tendencia-observabilidad.md) | Observabilidad de datos: los cinco pilares aplicados al observatorio |
| Solicitud del Sello TDL | [sello-tdl.md](sello-tdl.md) | 5 de 6 umbrales; no cumple la disponibilidad |

## Relatoría de etapa
[docs/relatoria-E3.md](../relatoria-E3.md)

## Issues de la entrega anterior
No hubo issues de los docentes sobre E2 (pestaña Issues del repositorio sin issues abiertos ni cerrados al 8-dic-2026).
