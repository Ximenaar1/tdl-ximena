# Hoja de datos (datasheet) · Clima mensual por municipio de Colima, 2021–2026

## Introducción
Esta hoja de datos sigue el formato de *Datasheets for Datasets* (Gebru et al., 2021): explica por qué existe el
conjunto de datos, qué contiene, cómo se recolectó y procesó, y para qué sí y para qué no conviene usarlo. Va dirigida
a cualquier persona que quiera reutilizar los datos sin haber participado en el proyecto.

- **Nombre:** Clima mensual por municipio de Colima (capa Oro del Observatorio de clima para eventos al aire libre).
- **Autora:** Jaidy Ximena Álvarez Rocha, Instituto Tecnológico de Colima (TecNM), proyecto integrador Trusted Data Lab.
- **Dónde está publicado:** carpeta [`data/oro/`](../../data/oro/) del repositorio público
  <https://github.com/Ximenaar1/tdl-ximena>; la versión fija de esta entrega es la etiqueta `e3`
  `[OPCIONAL: DOI de Zenodo si se publica ahí]`.
- **Licencia:** [CC BY 4.0](../../data/LICENSE.md) para los datos de clima; los lugares de OpenStreetMap, si llegan a
  capturarse, quedan bajo ODbL 1.0 (ver la sección 7).
- **Cómo citarlo:** Álvarez Rocha, J. X. (2026). *Clima mensual por municipio de Colima, 2021–2026* [conjunto de datos].
  Instituto Tecnológico de Colima. https://github.com/Ximenaar1/tdl-ximena (datos de Open-Meteo y NASA POWER).

## 1. Motivación
- **Para qué se creó:** para que quien organiza un evento al aire libre en Colima (bodas, fiestas, renta de toldos y
  mobiliario) sepa qué tan probable es la lluvia según el municipio y el mes, y planee con datos y no de memoria.
- **Qué problema resuelve:** los datos de clima existen, pero en formatos técnicos (APIs, rejillas, JSON) y sin
  resumen por municipio. Este conjunto los deja en tablas mensuales listas para usar.
- **Quién lo financió:** nadie; es un proyecto escolar. Las fuentes son gratuitas.

## 2. Composición
| Archivo | Una fila es | Filas | Periodo |
|---|---|---|---|
| `clima_municipio_mes.csv` | un municipio en un mes | 710 (700 meses completos) | ene-2021 a nov-2026 (nov-2026 incompleto) |
| `clima_zona_mes.csv` | una zona (costa, valle, sierra) en un mes | 213 | mismo periodo |
| `pronostico_lluvia_colima.csv` | un mes pronosticado para el municipio de Colima | 12 | 12 meses siguientes |
| `pca_municipio_mes.csv`, `pca_municipios.csv` | coordenadas del análisis de componentes principales (E3) | 700 y 10 | ene-2021 a oct-2026 |
| `lugares_eventos.csv` | un lugar para eventos de OpenStreetMap | 0 (en espera de autorización) | — |
| `diccionario_datos.md` | — | — | descripción de cada columna con su unidad |

- **Unidades de análisis:** los 10 municipios del estado de Colima, agrupados por el proyecto en tres zonas: costa
  (Armería, Manzanillo, Tecomán), valle (Colima, Comala, Coquimatlán, Cuauhtémoc, Villa de Álvarez) y sierra
  (Ixtlahuacán, Minatitlán).
- **Variables:** lluvia total, días con lluvia, lluvia del día más lluvioso, temperaturas máxima, mínima y media,
  viento máximo, radiación solar, evapotranspiración, lluvia según NASA (para comparar), días con dato, días atípicos,
  mes completo y temporada. El detalle está en el [diccionario de datos](../../data/oro/diccionario_datos.md).
- **Datos diarios:** la capa Plata (`data/plata/`, 21,590 días) también está en el repositorio, pero el producto
  publicado es la capa Oro.
- **Datos personales:** ninguno. Cada fila describe un lugar y un periodo, nunca a una persona. En los lugares de
  OpenStreetMap se descartan teléfonos y correos antes de llegar a Oro.
- **Faltantes:** Open-Meteo no tiene faltantes en el periodo. NASA POWER tiene días sin dato (sobre todo los más
  recientes, que NASA publica con retraso); esos meses dejan vacía la columna `nasa_lluvia_total_mm` y no se rellenan.
- **Valores atípicos:** se marcan (`dias_atipicos_lluvia`) pero **no se borran**, porque una tormenta fuerte es un
  dato real que al organizador le interesa.

## 3. Proceso de recolección
- **Fuentes:** Open-Meteo Historical Weather API (fuente principal; reanálisis meteorológico) y NASA POWER (comparación).
  Ambas se consultan por coordenadas: un punto por municipio, cerca de su cabecera municipal
  (`extractores/municipios.py`). **El valor de un municipio es el de ese punto, no un promedio de todo su territorio.**
- **Cómo:** un robot de GitHub Actions (`captura.yml`) consulta las APIs de forma programada, cada 6 horas como
  máximo, con pausas entre peticiones, reintentos y un agente de usuario que identifica el proyecto. Cada respuesta se
  guarda sin cambios en Bronce (`data/bronce/`) junto con su fecha de captura.
- **Periodo de recolección:** histórico desde enero de 2021; capturas automáticas desde noviembre de 2026.
- **Ética y permisos:** se revisaron los términos de servicio y el `robots.txt` de cada fuente
  ([etica-datos.md](../etica-datos.md)). Ninguna fuente pide registro ni contiene personas.

## 4. Preprocesamiento y limpieza
Todo el proceso está en código (`pipeline/`) y se repite en cada captura:
1. **Bronce → Plata:** se unen las dos fuentes por municipio y fecha, se convierten unidades (viento de m/s a km/h),
   el valor -999 de NASA se vuelve vacío y se eliminan duplicados conservando la captura más reciente.
2. **Puerta de calidad:** 7 reglas (rangos físicos, fechas, tmin ≤ tmax, etc.) y un esquema pandera. Lo que falla va
   a cuarentena con su motivo (`data/cuarentena/`); en el periodo actual hubo 0 registros rechazados.
3. **Atípicos:** z-score robusto por municipio y mes; se marcan sin borrarse.
4. **Plata → Oro:** agregación mensual por municipio y por zona, con la marca de mes completo.
5. **Linaje:** cada día de Plata guarda `archivo_bronce` y `captura_utc`; el 100 % de las filas tiene linaje y los
   archivos citados existen ([calidad-iso.md](../E2/calidad-iso.md)).

**Calidad medida (ISO/IEC 25012, 6-dic-2026):** completitud 100 % (700 de 700 municipio-mes), 0 duplicados,
consistencia 100 %, correlación de la lluvia mensual con NASA r = 0.907 (diferencia media 32.2 mm) y error medio de
la temperatura máxima contra NASA 1.87 °C.

## 5. Usos recomendados
- Comparar qué meses y qué municipios suelen ser más lluviosos para planear eventos, rutas o inventario de toldos.
- Enseñar análisis de series de tiempo, ANOVA, PCA o MANOVA con datos reales y pequeños.
- Reproducir los resultados del proyecto (pronóstico, mapa multivariado, experimento).

## 6. Usos no recomendados
- **Decidir sobre un día concreto:** son promedios mensuales; para una fecha se debe consultar un pronóstico diario.
- **Alertas de seguridad o protección civil:** no es un dato oficial; para huracanes, inundaciones o actividad del
  Volcán de Colima se deben seguir los avisos del Servicio Meteorológico Nacional y de Protección Civil.
- **Medir el clima exacto de una colonia o un rancho:** cada municipio está representado por un solo punto y el dato es
  de reanálisis, no de una estación en ese lugar; la sierra y las zonas altas son las menos representadas.
- **Seguros, contratos o peritajes:** no tiene validación oficial ni garantía.
- **Estudiar cambio climático:** seis años no bastan para hablar de tendencias de largo plazo.

## 7. Distribución y licencia
- Los datos de clima se publican con **Creative Commons Atribución 4.0 (CC BY 4.0)**, la misma licencia de los datos de
  Open-Meteo; NASA POWER pide solo citar la fuente. Quien los reutilice debe citar este conjunto **y** a Open-Meteo y
  NASA POWER.
- `lugares_eventos.csv` viene de OpenStreetMap y, por la cláusula de "compartir igual" de la **ODbL 1.0**, queda bajo
  esa misma licencia con el crédito "© colaboradores de OpenStreetMap".
- El código del repositorio no forma parte de esta licencia de datos.

## 8. Mantenimiento
- **Quién lo mantiene:** la autora, mientras dure el proyecto escolar (diciembre de 2026). Después, los datos quedan
  congelados en la última captura; no hay compromiso de actualización.
- **Cómo se actualiza:** cada captura vuelve a generar Plata y Oro; el historial de cambios es el de Git.
- **Limitaciones conocidas:** la captura automática dependió de los horarios de GitHub Actions y no siempre corrió
  (disponibilidad de 83.3 % en los últimos 14 días, [auditoria.md](../E2/auditoria.md)); el mes en curso aparece
  incompleto (`mes_completo = False`).
- **Errores:** se reportan como *issue* en el repositorio.

## Conclusión
El conjunto es pequeño, abierto y trazable hasta la respuesta original de cada API, lo que lo hace confiable para
planear por mes y para aprender; sus límites principales son la resolución de un punto por municipio y que no
sustituye a un pronóstico diario ni a un aviso oficial.

## Referencias
- Gebru, T., Morgenstern, J., Vecchione, B., Wortman Vaughan, J., Wallach, H., Daumé III, H. y Crawford, K. (2021).
  Datasheets for datasets. *Communications of the ACM, 64*(12), 86–92. https://doi.org/10.1145/3458723
- Open-Meteo. *Historical Weather API*. https://open-meteo.com/en/docs/historical-weather-api
- NASA Langley Research Center. *POWER Project*. https://power.larc.nasa.gov/
- Creative Commons. *Atribución 4.0 Internacional*. https://creativecommons.org/licenses/by/4.0/deed.es
- Open Data Commons. *Open Database License (ODbL) v1.0*. https://opendatacommons.org/licenses/odbl/1-0/
