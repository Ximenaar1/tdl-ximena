# Retrospectiva PSP · E0 a E3

## Introducción
El Proceso Personal de Software (PSP) pide registrar el tiempo y los defectos propios para medir, con datos, qué tan
bien se planea y qué tan bien se detectan los errores. Esta retrospectiva analiza las bitácoras
`calidad/tiempo-ximena.csv` y `calidad/defectos-ximena.csv` de E0 a E3. Los números salen de esos archivos tal como
están al 6 de diciembre de 2026; lo que no se registró se dice explícitamente y no se estima.

## 1. Qué tan completos están los datos
| Registro | Periodo con datos | Qué falta |
|---|---|---|
| Tiempo | 11 al 24-nov: 8 sesiones, **562 minutos netos (9.4 h)**, registradas en el momento | Del 30-nov al 8-dic no se registró en el momento; se agregaron 6 sesiones **estimadas después** a partir de los commits (**15 h**, marcadas "ESTIMADO" en la bitácora). Total aproximado: 24.4 h |
| Defectos | 14 defectos, del 11-nov al 6-dic | Los minutos de corrección de los defectos 3 y 10 a 14 no se registraron y no se estimaron |

Los defectos 10 a 14 se agregaron en E3 a partir de commits y hallazgos documentados (ver
[cierre-auditoria.md](cierre-auditoria.md)); por eso sus minutos están vacíos y no se inventaron. Esta falta de
registro es en sí misma el primer hallazgo de la retrospectiva.

**Aclaración sobre el origen de los defectos:** en todo el proyecto el código se escribió con ayuda de un asistente
de IA (Claude), como se declara en cada relatoría; yo decidí qué construir, revisé, detecté los defectos y verifiqué
las correcciones. Los defectos 1 a 9 los registré en su momento (E0 y E1); los 10 a 14 se reconstruyeron después a
partir de los commits. Por eso, en la sección 3, las cifras se dan para los dos grupos por separado.

## 2. Exactitud de las estimaciones
**No se puede calcular:** en ninguna etapa se registró una estimación de horas o de tamaño antes de empezar, así que
no hay contra qué comparar el tiempo real. Es la brecha principal del proceso, coincide con la brecha de Estimación
de CMMI ([moprosoft-cmmi.md](moprosoft-cmmi.md)) y explica en parte que E0, E1 y E2 se entregaran tarde: sin una
estimación no hubo una alerta temprana de que el trabajo no cabía en el tiempo disponible.

## 3. Defectos por fase
| Fase en que se introdujo ↓ / se eliminó → | Construcción | Ejecución (ya publicado) | Total |
|---|---|---|---|
| Diseño | 2 | 0 | 2 |
| Construcción | 7 | 4 | 11 |
| Ejecución (servicio externo) | 0 | 1 | 1 |
| **Total** | **9** | **5** | **14** |

| Tipo PSP | Defectos |
|---|---|
| Entorno | 6 (2 del User-Agent; 4, 6 y 7 de Git; 3 del servicio externo; 11 de Streamlit Cloud) |
| Función | 3 (robots.txt, Holt-Winters no reproducible, serie incremental) |
| Interfaz | 2 (fotos de zonas y bloque CSS) |
| Documentación, sistema y sintaxis | 1 cada uno |

**Lectura:**
- De los 13 defectos del proyecto que no vienen de un servicio externo (todos menos el 3), **9 se eliminaron durante
  la construcción y 4 llegaron al tablero o a los flujos ya publicados** (defectos 10 a 13).
- **Defectos registrados en el momento (1, 2 y 4 a 9):** 8 defectos, los 8 eliminados en construcción; ninguno
  escapó a producción. **Defectos reconstruidos después (10 a 14):** 5, de los cuales 4 escaparon. Los defectos que
  escaparon coinciden con el periodo en que dejé de registrar tiempo y defectos.
- Los 4 que escaparon son del mismo tipo: **comportamientos de la plataforma** (Streamlit Cloud y GitHub Actions) que
  no aparecen al probar en la computadora local. El defecto 13 estuvo publicado cuatro días (2 al 6-dic).
- El tiempo de corrección registrado suma **114 minutos en 8 defectos** (promedio 14.3 min); el más caro fue el
  bloqueo por `robots.txt` (45 min, junto con el defecto 2).

## 4. Rendimiento de las revisiones
PSP define el rendimiento (*yield*) como el porcentaje de defectos que se eliminan antes de las pruebas. **No hubo
revisiones de diseño ni de código registradas como fase**, así que el rendimiento formal no se puede medir. Como
aproximación: el **69 %** de los defectos del proyecto (9 de 13) se eliminó antes de publicar y el **31 %** (4 de 13)
se encontró ya en producción; en el periodo con registro en el momento (defectos 1 a 9), el 100 % (8 de 8) se eliminó antes de publicar. Los defectos 8 y 9 se detectaron al revisar el trabajo (al repetir el pronóstico y al redactar los
requerimientos), lo que muestra que revisar sí encuentra defectos aunque no se haya registrado como fase.

## 5. Qué cambiaría (plan de mejora personal)
1. **Estimar cada etapa** antes de empezar (horas y número de archivos o funciones) y comparar al cerrar.
2. **Registrar el tiempo al momento,** no al final: una línea al empezar y otra al terminar cada sesión.
3. **Revisión de publicación:** después de cada cambio visual, abrir el tablero publicado y revisar una lista corta
   (estilos, fotos, cada pantalla) antes de dar el trabajo por terminado. Habría atrapado los defectos 10, 11 y 13.
4. **Convertir cada defecto escapado en una prueba automática,** como se hizo con el defecto 13
   (`test_css_sin_signo_menor_que`).

## Conclusión
Las bitácoras muestran un proceso que corrige rápido pero que no planea: los defectos se registraron con su causa y
la mayoría se eliminó antes de publicar, pero sin estimaciones no se puede medir la exactitud de la planeación y el
registro de tiempo se interrumpió después del 24-nov. La mejora con más impacto es la más barata: estimar y registrar
en el momento.

## Referencias
- Humphrey, W. S. (2005). *PSP: A Self-Improvement Process for Software Engineers*. Addison-Wesley.
- Software Engineering Institute. (2009). *The Personal Software Process (PSP) Body of Knowledge, Version 2.0*
  (CMU/SEI-2009-SR-018). Carnegie Mellon University.
