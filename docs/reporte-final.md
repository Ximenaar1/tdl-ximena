---
title: "Reporte técnico final · Observatorio de clima para eventos al aire libre en Colima"
subtitle: "Proyecto Integrador Trusted Data Lab · Instituto Tecnológico de Colima (TecNM) · Diciembre de 2026"
---

**Autora:** Jaidy Ximena Álvarez Rocha (equipo de una persona) · **Docentes:** Ing. Armando Román Gallardo Heredia
(Ingeniería de Datos), Mtro. Mónico Joel Sánchez Velasco (Análisis Estadístico para Ciencia de Datos), Mtra. Isis
(Calidad en los Sistemas de Información) · **Repositorio:** https://github.com/Ximenaar1/tdl-ximena ·
**Tablero:** https://clima-eventos-colima.streamlit.app/

## Introducción
Este reporte describe el observatorio completo para que una persona que no participó en el proyecto pueda
**reproducirlo y operarlo**: qué hace, cómo está construido, cómo se instala y ejecuta, cómo se sabe que funciona y
qué hacer cuando algo falla. Los resultados de cada etapa se resumen aquí; el detalle está en los documentos que se
citan en cada sección.

**Pregunta del cliente:** ¿con qué anticipación y con qué margen de error se puede anticipar la lluvia y el calor que
afectarán un evento al aire libre en cada municipio de Colima? El cliente representativo es un proveedor de toldos,
mobiliario y brincolines de Coquimatlán, entrevistado en E0.

## 1. Arquitectura
```
 Open-Meteo (histórico y pronóstico)  NASA POWER        OpenStreetMap (Overpass)
            │                            │                    │ (bloqueado por robots.txt)
            └──────────── extractores/ (ExtractorEtico: robots.txt, pausas, reintentos, User-Agent) ──┘
                                         │
              BRONCE  data/bronce/<fuente>/fecha_captura=AAAA-MM-DD/*.json   (respuesta original + metadatos)
                                         │  pipeline/bronce_a_plata.py + puerta_calidad.py (7 reglas + pandera)
              PLATA   data/plata/clima_diario.parquet      ──►  data/cuarentena/cuarentena.csv (rechazos con motivo)
                                         │  pipeline/plata_a_oro.py
              ORO     data/oro/*.csv + diccionario_datos.md   (CC BY 4.0)
                                         │
        laboratorio/ (pronóstico, experimento, multivariado, optimización) ──► docs/E*/
                                         │
        tablero/ (Streamlit Community Cloud)  ◄── se actualiza solo con cada commit de GitHub Actions
```

| Carpeta | Contenido |
|---|---|
| `extractores/` | Captura ética: `base.py` (robots.txt, User-Agent con contacto, pausas y reintentos), `fuentes.py` (peticiones por fuente y modo), `captura.py` (Bronce + bitácora + pase de reintento), `osm.py` (fuente geoespacial), `municipios.py` (coordenadas y zonas) |
| `pipeline/` | Bronce → Plata → Oro, puerta de calidad, lugares geoespaciales, respaldo y verificación de Bronce |
| `laboratorio/` | `pronostico.py` (E1), `experimento.py` (E2), `multivariado.py` (E3), `optimizacion.py` (E3) |
| `calidad/` | Bitácoras (captura, geo, tiempo, defectos), `fiabilidad.py` (MTBF/MTTR) e `iso.py` (ISO 25010/25012) |
| `tablero/` | Aplicación Streamlit "Cielo vivo" (`app.py`, `datos.py`, `estilo.py`, `escenas.py`) |
| `tests/` | 75 pruebas con pytest (datos simulados, nunca peticiones reales) |
| `docs/` | Entregas E0–E4, relatorías, plan SQA, ética de datos y este reporte |

## 2. Instalación y ejecución local
Requisitos: Python 3.11, Git y conexión a internet solo para capturar.

```bash
git clone https://github.com/Ximenaar1/tdl-ximena.git
cd tdl-ximena
pip install -r requirements.txt               # versiones exactas en las librerías numéricas
python -m pytest -q                           # 75 pruebas; deben pasar todas
python -m pipeline.ejecutar                   # Bronce -> Plata -> Oro con la copia de Bronce del repositorio
streamlit run tablero/app.py                  # tablero en http://localhost:8501
```

Para capturar datos nuevos (respeta `robots.txt` y los términos de cada fuente):
```bash
export TDL_CONTACTO="correo@ejemplo.mx; https://github.com/usuario/repositorio"   # contacto en el User-Agent
python -m extractores.captura --modo incremental    # últimos 14 días consolidados + pronóstico de 7 días
python -m extractores.captura --modo historico      # solo la primera vez; no repite tramos ya guardados
```

Para regenerar los análisis: `python -m laboratorio.pronostico`, `python -m laboratorio.experimento todo`,
`python -m laboratorio.multivariado`, `python -m laboratorio.optimizacion` (requiere `pyarrow`),
`python -m calidad.fiabilidad` y `python -m calidad.iso`.

## 3. Operación automática (GitHub Actions)
| Flujo | Cuándo corre | Qué hace | Qué guarda |
|---|---|---|---|
| `captura` | Se despierta cada hora (`17 * * * *`) y captura solo si la última corrida falló o si la última exitosa tiene más de 5.5 h; a mano siempre captura | Captura incremental, pipeline completo, fiabilidad | `data/`, `calidad/`, `docs/E1/` |
| `vigilancia` | Cada 3 h y a mano | Revisa la frescura: abre un *issue* `alerta-datos` si no hay captura exitosa en 24 h o el último día confirmado tiene más de 10 días; lo cierra solo al normalizarse | Issues del repositorio |
| `ci` | Cada *push* y *pull request* | ruff, pruebas con cobertura, esquema pandera, gitleaks | — (falla si algo no pasa) |
| `analisis` | *Push* a `laboratorio/` o `data/oro` y a mano | Pronóstico y análisis multivariado | `docs/E1/`, `docs/E3/`, `data/oro/` |
| `seguridad` | Lunes 15:41 UTC, *push* y a mano | gitleaks del historial, pip-audit, cobertura | `docs/E1/seguridad/` |
| `geo` | Lunes 09:43 UTC y a mano | Lugares de OpenStreetMap (se detiene si `robots.txt` lo prohíbe) | `data/`, `calidad/bitacora_geo.csv` |
| `experimento` | *Push* al experimento y a mano | Factorial 2³ y ANOVA de dos vías | `docs/E2/experimento*` |
| `optimizacion` | *Push* a la optimización y a mano | Antes/después de Plata en Parquet | `docs/E3/optimizacion*` |

`captura` y `analisis` comparten un grupo de concurrencia; `experimento`, `geo` y `optimizacion` tienen el suyo. Todos
hacen `git pull --rebase` antes de guardar, para no perder commits cuando dos corren a la vez. Los permisos son los mínimos (`contents: write` solo en los que guardan resultados). No se
usan secretos propios: solo el `GITHUB_TOKEN` que GitHub da a cada corrida.

**Tablero:** Streamlit Community Cloud despliega la rama `main` con `tablero/app.py` como archivo principal. Cada
commit de los flujos actualiza los datos; el tablero los relee (caché de lectura).

## 4. Cómo se sabe que funciona (las tres puertas de calidad)
1. **Datos (Bronce → Plata):** 7 reglas (rangos físicos, fechas válidas, tmin ≤ tmax, unicidad, etc.) y un esquema
   pandera. Lo que falla va a `data/cuarentena/cuarentena.csv` con su motivo. Periodo actual: 0 rechazos.
2. **Código (cada *push*):** ruff sin errores, 75 pruebas con cobertura medida (61 %; el umbral del Sello TDL es 60 %),
   pipeline con esquema pandera sobre los datos reales y gitleaks (0 secretos).
3. **Estadística (antes de publicar):** estacionariedad y residuos del pronóstico; normalidad y homogeneidad en el
   ANOVA; normalidad multivariada y M de Box en el MANOVA. Si un supuesto falla, se usa un método que no dependa de él
   (por ejemplo, la traza de Pillai) y se declara la limitación.

## 5. Resultados por etapa
| Etapa | Resultado principal | Detalle |
|---|---|---|
| E0 | Propuesta, entrevista con un proveedor real (pagaría mínimo $199 al mes), plan de recopilación ético | `docs/E0/propuesta.md` |
| E1 | Pipeline automático con puerta de calidad; pronóstico de lluvia mensual del municipio de Colima: en E1 se eligió SARIMA(0,0,0)x(0,1,1,12) entre 8 candidatos (MAE 44.1 mm en 12 meses de prueba). **Revisión del 6-dic:** con dos modelos de referencia y validación en 13 cortes, gana la climatología (promedio histórico del mes, MAE 35.0 mm) empatada con SARIMA (35.3 mm); ningún modelo supera al promedio | `docs/E1/pronostico.md`, `docs/E1/ENTREGA.md` |
| E2 | Factorial 2³: Parquet + 1 hilo + `json` es lo más rápido (0.566 s); 4 hilos hacen el proceso más lento. ISO 25010: 8 de 9 características cumplen (falla fiabilidad). ISO 25012 sobre Oro: completitud 100 %, r = 0.907 contra NASA | `docs/E2/experimento.md`, `docs/E2/calidad-iso.md` |
| E3 | PCA: "Sol y sequedad" (51.9 %) y "Calor y bochorno" (23.6 %); MANOVA: las zonas difieren (Pillai 1.077, p < 0.001). Plata en Parquet medido antes/después; dataset CC BY 4.0 con hoja de datos; auditoría sin críticos abiertos; Sello TDL 5 de 6 umbrales | `docs/E3/ENTREGA.md` |
| E4 | Reporte de inteligencia (julio a septiembre igual de difíciles, octubre muy variable; la sierra, la zona con más días de lluvia), modelo de negocio y este reporte | `docs/E4/ENTREGA.md` |

## 6. Mantenimiento y solución de problemas
| Síntoma | Causa probable | Qué hacer |
|---|---|---|
| La captura falla con `ReadTimeout` o `Expecting value` | Servicio externo lento o respuesta vacía | El pase de reintento lo resuelve en la misma corrida; si persiste, revisar `calidad/bitacora_captura.csv` y correr `captura` a mano |
| Aparece un *issue* "Alerta: los datos del observatorio no se están actualizando" | No hubo captura exitosa en 24 h o los datos se atrasaron | Revisar la última corrida de `captura` en Actions y correrla a mano (*Run workflow*); el *issue* se cierra solo |
| El flujo falla al hacer *push* | Otro flujo guardó primero | Volver a correr; el `git pull --rebase` resuelve el choque |
| Registros en cuarentena | Dato fuera de rango o duplicado | Leer el motivo en `data/cuarentena/cuarentena.csv`; no se corrige a mano |
| El tablero se ve sin estilos | `<` dentro del bloque CSS (defecto 13) | La prueba `test_css_sin_signo_menor_que` lo detecta en CI |
| El tablero muestra un error después de un cambio | Módulos viejos en Streamlit Cloud | *Reboot app* en el panel de Streamlit; `app.py` ya recarga sus módulos |
| `geo` no trae lugares | `robots.txt` de Overpass prohíbe `/api/` | Es el comportamiento correcto; requiere autorización escrita |

**Respaldo:** `python -m pipeline.respaldo_bronce <carpeta>` copia Bronce con sus huellas SHA-256; Plata y Oro se
regeneran desde Bronce con `python -m pipeline.ejecutar`.

## 7. Limitaciones conocidas
- **Disponibilidad de la captura:** 83.3 % en los últimos 14 días (meta 95 %); depende del calendario de GitHub. Desde el 7-dic el flujo revisa cada hora para recuperarse más rápido; el efecto se podrá medir 14 días después.
- **Resolución:** un punto por municipio y datos de reanálisis, no de estaciones locales.
- **Pronóstico mensual con intervalos amplios** (por ejemplo, 7 a 642 mm en septiembre de 2027): sirve para planear
  la temporada, no para decidir un día.
- **Fuente geoespacial sin datos** mientras no exista autorización para la API de Overpass.
- **Proceso:** sin estimaciones ni revisión de pares (nivel 1 en MoProSoft y CMMI).

## Conclusión
El observatorio funciona de punta a punta sin intervención manual: captura con reglas éticas, valida, transforma,
analiza y publica, y cada número del tablero se puede rastrear hasta la respuesta original de la API. Lo que más falta
para operarlo como servicio es confiabilidad en la captura (un programador de tareas propio en lugar del cron gratuito)
y alertas en el momento cuando los datos dejan de llegar.

## Referencias
- Open-Meteo. *Historical Weather API* y *Weather Forecast API*. https://open-meteo.com/
- NASA Langley Research Center. *POWER Project*. https://power.larc.nasa.gov/
- ISO/IEC 25010:2023 *Product quality model* e ISO/IEC 25012:2008 *Data quality model*.
- IEEE Std 730-2014. *IEEE Standard for Software Quality Assurance Processes*.
- Gebru, T. et al. (2021). Datasheets for datasets. *Communications of the ACM, 64*(12), 86–92.
- Montgomery, D. C. (2017). *Design and Analysis of Experiments* (9.ª ed.). Wiley.
- Hyndman, R. J. y Athanasopoulos, G. (2021). *Forecasting: Principles and Practice* (3.ª ed.). OTexts.
