# Relatoría E3 · Observatorio de clima para eventos al aire libre en Colima

**Equipo y periodo:** Jaidy Ximena Álvarez Rocha (equipo de una persona). Periodo de la etapa: 30 de noviembre al 6 de diciembre de 2026. La parte de Estadística se entregó el 30-nov (etiqueta `e3`); el resto, con el plazo adicional.

## 1. Qué nos propusimos
Resumir el clima de los 10 municipios en un mapa de pocas dimensiones y probar si costa, valle y sierra son distintas; aplicar la mejor combinación del experimento de E2 al pipeline y medir el cambio; publicar los datos con licencia abierta y su hoja de datos; y cerrar la parte de calidad: auditoría, evaluación de procesos, retrospectiva PSP, una tendencia y la solicitud del Sello TDL.

## 2. Qué hicimos (cronología; responsable en todo: Ximena)
| Fecha | Actividad | Evidencia | Horas |
|---|---|---|---|
| 30-nov | PCA, MANOVA por zona, normalidad multivariada y mapa en el tablero | commit `a5d488d` · `docs/E3/multivariado.md` | 1.0 (estimado) |
| 30-nov y 2-dic | Rediseño del tablero ("Cielo vivo"): pantallas por evento, clima animado y fotos de Colima | commits `483fc06` a `b6fd406`, `9ad5842`, `61e3fc1` | 5.0 (estimado) |
| 6-dic | Corrección del bloque de estilos del tablero (defecto 13) | commit `4493e76` | 1.0 (estimado) |
| 6-dic | Plata en Parquet con medición antes/después, pase de reintento de la captura, licencia y hoja de datos | `laboratorio/optimizacion.py`, `extractores/captura.py`, `docs/E3/datasheet.md` | 1.0 (estimado) |
| 6-dic | Cierre de auditoría, MoProSoft y CMMI, retrospectiva PSP, tendencia y Sello TDL | `docs/E3/*.md` | 1.0 (estimado) |
| | **Total de la etapa** | Horas estimadas después a partir de los commits; no se registraron en el momento | **9.0** |

## 3. Qué decidimos y por qué
- **Siete variables para el PCA,** las que el organizador entiende (lluvia, días con lluvia, temperaturas, viento, radiación y evapotranspiración), estandarizadas porque están en unidades distintas. Se quedaron 2 componentes por el criterio de Kaiser.
- **Reportar la traza de Pillai,** porque Mardia y la M de Box rechazaron los supuestos y Pillai es la más robusta.
- **Optimizar el formato de Plata y no los hilos ni el lector,** porque el pipeline ya usaba la combinación ganadora en esos dos factores (1 hilo y `json`); lo único pendiente era guardar en Parquet. Se dejó una salida de respaldo a CSV para que nada falle si falta `pyarrow`.
- **Medir la optimización en GitHub Actions** y no en la computadora local, porque ahí corre el pipeline de verdad y ahí está instalado `pyarrow`.
- **Reintentar dentro de la corrida** en lugar de capturar más seguido, porque ataca la causa medida (una petición fallida tumbaba toda la corrida) sin cargar más a los servidores ajenos.
- **CC BY 4.0 para el dataset,** la misma licencia de la fuente principal; los lugares de OpenStreetMap quedan en ODbL porque su licencia lo exige.
- **Observabilidad de datos como tendencia,** porque es la que más se parece a lo que ya hace el observatorio (bitácora, puerta de calidad, linaje).

## 4. Qué salió mal y cómo lo corregimos
- **Fotos de zonas sin mostrarse y error de módulos viejos en Streamlit Cloud** (30-nov, defectos 10 y 11): corregidos el mismo día.
- **Tablero sin diseño del 2 al 6-dic** (defecto 13): el filtro de seguridad de `st.html` borraba el bloque de estilos; se corrigió y se agregó una prueba.
- **Las bitácoras PSP se dejaron de llenar después del 24-nov:** los defectos 10 a 14 se reconstruyeron de los commits y faltan sus minutos y las horas de la etapa.
- **La disponibilidad no llegó a 95 %** y el Sello TDL no puede otorgarse en esta fecha.
- La auditoría cruzada sigue pendiente de la indicación de la docente.

## 5. Qué aprendimos
**Ingeniería de Datos.** Un experimento solo sirve si se aplica: el factorial de E2 dio una respuesta y en E3 se volvió un cambio real en el código, medido otra vez en el entorno de producción y con una verificación de que los resultados de Oro no cambian.

**Análisis Estadístico.** Cuando los supuestos fallan no se tira el análisis: se elige el estadístico que resiste la falla (Pillai) y se declara la limitación. Además, dos componentes bastaron para explicar el 75.5 % de la variación de siete variables.

**Calidad.** Medir el producto no es medir el proceso: el observatorio tiene buenas métricas de producto, pero en MoProSoft y CMMI queda en nivel 1 porque nunca estimé. La retrospectiva PSP lo confirma: sin estimación no hay con qué comparar.

## 6. Evidencias
Estadística: `docs/E3/multivariado.md` · Ingeniería: `docs/E3/optimizacion.md`, `docs/E3/datasheet.md`, `data/LICENSE.md` · Calidad: `docs/E3/cierre-auditoria.md`, `docs/E3/moprosoft-cmmi.md`, `docs/E3/retrospectiva-psp.md`, `docs/E3/tendencia-observabilidad.md`, `docs/E3/sello-tdl.md` · Ficha: `docs/E3/ENTREGA.md`.

## Uso de IA generativa
Claude (Anthropic): código del análisis multivariado, de la optimización, del reintento y del tablero; borradores de los documentos de calidad y explicación de los resultados. Las decisiones (variables, formato, licencia, tendencia, diseño del tablero) las tomé yo con las opciones que me presentó. Los números salen de ejecutar el código del repositorio.
