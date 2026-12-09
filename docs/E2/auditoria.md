# Auditoría de calidad · Observatorio de clima para eventos al aire libre en Colima

## Introducción
La rúbrica de E2 pide una auditoría cruzada entre equipos (del 19 al 23 de noviembre): un equipo audita a otro y es
auditado por un tercero. Este equipo es de una sola persona y esa ventana pasó sin que se realizara el intercambio.
Por eso este documento tiene dos partes:

1. **Auditoría de este proyecto**, hecha como autoauditoría con la misma estructura que pide la rúbrica: hallazgos por
   severidad, con evidencia verificable en el repositorio y recomendación.
2. **Auditoría a otro equipo y auditoría externa a este proyecto:** no aplica. La estudiante no cursa Calidad en los Sistemas de Información con la Mtra. Isis; la auditoría cruzada fue un requisito solo para la parte del grupo que lleva esa materia con ella. La autoauditoría se entrega como complemento.

La limitación se declara aquí y en la relatoría: una autoauditoría no sustituye la mirada de un tercero.

**Severidad:** *crítico* = impide el uso o pone en riesgo datos o seguridad; *mayor* = incumple un requisito o una
meta de calidad; *menor* = afecta la calidad sin incumplir un requisito.
**Fecha de corte:** 6 de diciembre de 2026, commit `5e475ea`.

## 1. Alcance y método
- **Alcance:** captura (`extractores/`), pipeline y puerta de calidad (`pipeline/`), análisis (`laboratorio/`),
  tablero (`tablero/`), flujos de GitHub Actions y documentación de E0 a E2.
- **Criterios:** requerimientos verificables (`docs/E1/requerimientos.md`), plan SQA (`docs/plan-sqa.md`), objetivos
  de calidad de E0 (`calidad/objetivos.md`), métricas ISO/IEC 25010 y 25012 (`docs/E2/calidad-iso.md`) y la rúbrica.
- **Método:** inspección del código y de la documentación, revisión de las bitácoras (`calidad/bitacora_captura.csv`,
  `calidad/bitacora_geo.csv`, `calidad/defectos-ximena.csv`), del historial de commits y de las corridas de Actions, y
  ejecución de `python -m pytest`, `ruff check .` y `python -m calidad.iso`.

## 2. Hallazgos
| ID | Severidad | Hallazgo | Evidencia | Recomendación |
|---|---|---|---|---|
| H-01 | Mayor | La disponibilidad de la captura en los últimos 14 días es 83.3 %, por debajo de la meta de 95 % (objetivo 1 de E0 y umbral del Sello TDL). solo 25 de 57 ventanas de 6 h tuvieron una captura (43.9 %), porque GitHub se saltó horarios del cron | `docs/E2/calidad-iso.md` (Fiabilidad) · `calidad/bitacora_captura.csv` · acción AC-03 del plan SQA | Reprogramar el cron en horarios fijos fuera del minuto 0 y medir de nuevo; reportar la disponibilidad con sus dos lecturas (sobre corridas ejecutadas y sobre horarios del cron) |
| H-02 | Mayor | Una sola petición que falla vuelve fallida toda la corrida, y como la siguiente corrida tarda horas, el tiempo de reparación es largo (MTTR de 18.1 h en 14 días). Las tres fallas del periodo fueron del servicio externo: dos `ReadTimeout` del pronóstico de Open-Meteo (25 y 28-nov) y 8 respuestas vacías del histórico (2-dic) | Corridas `45576596811`, `46122571204` y `46793970541` en `calidad/bitacora_captura.csv` | Al terminar la corrida, repetir una sola vez las peticiones fallidas después de una pausa; como las consultas incrementales repiten los últimos 14 días, no se pierden datos |
| H-03 | Mayor | La fuente especializada (OpenStreetMap vía Overpass) está programada pero sin datos: su `robots.txt` prohíbe `/api/`, el extractor se detuvo y no hizo ninguna consulta. El mapa del tablero muestra "en espera de autorización" | `calidad/bitacora_geo.csv` · `docs/E0/evidencia/robots-overpass-api.de.txt` · `docs/etica-datos.md` §2.3 | Obtener la autorización escrita del docente (solicitud redactada el 30-nov; sin autorización a la fecha de entrega) o cambiar a una fuente geoespacial permitida; no saltarse el `robots.txt` |
| H-04 | Mayor | Del 2 al 6 de diciembre el tablero publicado se vio sin su diseño: el filtro de seguridad de `st.html` (DOMPurify) eliminaba todo el bloque de estilos porque contenía el signo `<` | Commits `9ad5842` (rediseño) y `4493e76` (corrección) · prueba `test_css_sin_signo_menor_que` | Mantener la prueba en CI; revisar el tablero publicado después de cada cambio visual |
| H-05 | Menor | El 30-nov el flujo `experimento` fue cancelado por GitHub porque compartía el grupo de concurrencia con la captura | Corrida `experimento #1` · commit `4493e76` | Cada flujo con su propio grupo (aplicado) |
| H-06 | Menor | Las fotos de las zonas no se mostraban: `st.html` elimina las imágenes de fondo puestas con `url()` en el atributo `style` | Commit `4410ba1` | Usar etiquetas `<img>` (aplicado) |
| H-07 | Menor | Después de un *push*, Streamlit Cloud mezclaba módulos viejos y nuevos del tablero (`TypeError` en la pantalla "¿Dónde?") | Commit `b6fd406` | Recargar los módulos propios en cada ejecución (aplicado) |
| H-08 | Menor | La cobertura de pruebas es 61 %, apenas sobre el umbral de 60 %; `laboratorio/pronostico.py` (23 %), `laboratorio/multivariado.py` (43 %) y `laboratorio/experimento.py` (49 %) tienen poca cobertura | `docs/E1/seguridad/cobertura.txt` | Agregar pruebas con datos simulados a las funciones de cálculo de `laboratorio/` |
| H-09 | Menor | Las bitácoras PSP de tiempo y defectos no tienen registros posteriores al 24-nov | `calidad/tiempo-ximena.csv` · `calidad/defectos-ximena.csv` | Completarlas con los datos reales de la estudiante antes de la retrospectiva PSP de E3 |
| H-10 | Menor | No se realizó la auditoría cruzada entre equipos (ventana del 19 al 23-nov) | Este documento | No aplica a la estudiante: no cursa la materia con la docente que la asignó; la autoauditoría queda como complemento |
| H-11 | Menor | E0, E1 y E2 se entregaron después de la fecha límite | Fechas de las etiquetas `e0` y `e1` y de este commit | Planear con el calendario de la rúbrica y registrar horas para estimar mejor |

**Resumen:** 0 críticos, 4 mayores (H-01, H-02, H-03, H-04) y 7 menores.

## 3. Lo que funciona bien (para no auditar solo lo negativo)
- Datos de Oro completos, sin duplicados y con linaje al 100 % (`docs/E2/calidad-iso.md` §2).
- 0 registros en cuarentena en el periodo actual y atípicos marcados sin borrarse.
- 0 secretos en el historial y 0 vulnerabilidades conocidas en las dependencias.
- El extractor respetó el `robots.txt` de OpenStreetMap sin intervención: la política ética funciona en un caso real.
- El experimento de E2 se volvió a ejecutar el 6-dic con 742 archivos (antes 590) y llegó a las mismas conclusiones.

## 4. Auditoría a otro equipo
**No aplica** (ver la introducción): la estudiante no cursa la materia con la docente que asignó la auditoría cruzada.

## Conclusión
No hay hallazgos críticos. Los hallazgos mayores se concentran en la fiabilidad de la captura (H-01 y H-02), en la
fuente especializada que espera autorización (H-03). El seguimiento de cada hallazgo, con su
acción, evidencia y estado, está en `docs/E3/cierre-auditoria.md`.
