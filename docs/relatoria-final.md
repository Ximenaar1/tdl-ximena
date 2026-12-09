# Relatoría final · Observatorio de clima para eventos al aire libre en Colima

**Equipo y periodo:** Jaidy Ximena Álvarez Rocha (equipo de una persona). Del 9 de noviembre al 6 de diciembre de 2026, etapas E0 a E4.

## 1. Qué nos propusimos
Construir un observatorio que respondiera una pregunta real de un negocio de Colima: **¿con qué anticipación y con qué margen de error se puede anticipar la lluvia que afectará un evento al aire libre en cada municipio?**, con datos capturados de forma ética, verificados por puertas de calidad y publicados en un tablero que un proveedor de toldos pueda entender.

## 2. La historia, etapa por etapa
| Etapa | Qué pasó | Resultado | Evidencia |
|---|---|---|---|
| **E0** · propuesta (11–24 nov) | Entrevista con un proveedor de toldos de Coquimatlán (por mensaje y por llamada); plan de recopilación; primeras capturas bloqueadas por mi propia regla de `robots.txt` y por un error en la cabecera User-Agent | Pregunta, cliente y fuentes definidos; pagaría mínimo $199 al mes | `docs/E0/propuesta.md`, defectos 1–7 |
| **E1** · datos y pronóstico (24 nov) | Pipeline Bronce → Plata → Oro con puerta de calidad; 8 modelos de pronóstico; fiabilidad, seguridad y plan SQA | SARIMA, MAE 44.1 mm; 0 registros en cuarentena; 0 secretos | `docs/E1/ENTREGA.md`, defectos 8–9 |
| **E2** · experimento y calidad (30 nov–6 dic) | Factorial 2³ sobre mi propio procesador; fuente de OpenStreetMap detenida por `robots.txt`; ISO 25010 y 25012 medidas | Parquet + 1 hilo + `json` gana; 4 hilos es más lento; 8 de 9 características ISO 25010 cumplen | `docs/E2/ENTREGA.md` |
| **E3** · mapa multivariado y sello (30 nov–6 dic) | PCA y MANOVA por zona; rediseño completo del tablero; Plata en Parquet; dataset con licencia; cierre de auditoría y procesos | 2 componentes explican 75.5 %; zonas distintas (Pillai 1.077); Sello: 5 de 6 umbrales | `docs/E3/ENTREGA.md`, defectos 10–14 |
| **E4** · reporte final (6 dic) | Reporte de inteligencia para el cliente, reporte técnico, modelo de negocio y guion del video. El Demo Day no se realizó | Julio a septiembre igual de difíciles y octubre muy variable; la sierra, la zona con más días de lluvia | `docs/E4/ENTREGA.md` |

**Horas de trabajo:** 9.4 h netas registradas en el momento (11 al 24-nov) y unas **15 h estimadas** después, a partir de los commits (30-nov a 8-dic: E2 4 h, E3 9 h, E4 y cierre 2 h). Total aproximado: **24 h**. Las horas posteriores al 24-nov no se registraron en el momento; esa falta se analiza en la retrospectiva PSP.

## 3. Qué decidimos y por qué (las decisiones que cambiaron el proyecto)
- **Respetar `robots.txt` aunque costara datos:** dos veces (E0 y E2) el sistema se detuvo solo. En E0 se pidió autorización al docente; en E2 se prefirió un mapa vacío a saltarse la regla.
- **Elegir modelos y combinaciones por medición, no por intuición:** el formato de Plata salió de un experimento con réplicas (y se midió: el pipeline pasó de 2.41 s a 1.86 s, -23 %). El pronóstico se eligió en E1 por su error en 12 meses de prueba; en la revisión final (6-dic) se comparó además contra dos modelos de referencia en 13 cortes y **ganó el promedio histórico del mes** (MAE 35.0 mm), empatado con SARIMA (35.3 mm). Se adoptó el promedio, como dice la regla de selección.
- **Rehacer el tablero desde la pregunta del cliente** ("¿va a llover en mi evento?") en lugar de mostrar gráficas técnicas: la primera versión era correcta pero difícil de entender.
- **Reportar los números desfavorables** (disponibilidad de 83.3 %, nivel 1 de procesos) junto a los favorables.

## 4. Qué salió mal y cómo lo corregimos
- **Todas las etapas se entregaron tarde.** La causa medible: nunca estimé el tiempo de una etapa (retrospectiva PSP).
- **La captura dependió del cron gratuito de GitHub,** que omitió más de la mitad de los horarios; se agregó un pase de reintento, pero la meta de 95 % no se alcanzó.
- **Cuatro defectos llegaron al tablero publicado** (10 a 13), todos por diferencias entre la computadora local y Streamlit Cloud; el último dejó el sitio sin diseño cuatro días. Se corrigieron y el más grave ya tiene una prueba automática.
- **No se realizaron la auditoría cruzada ni el Demo Day.**
- Las bitácoras de tiempo se dejaron de llenar después del 24-nov.

## 5. Qué aprendimos (reflexión por materia)
**Ingeniería de Datos.** Lo difícil no fue escribir el extractor sino hacerlo confiable y ético: que respete las reglas de cada sitio, que deje rastro de cada respuesta y que una falla de un servidor ajeno no tumbe todo. El linaje al 100 % fue lo que permitió auditar cualquier número del tablero hasta el JSON original.

**Análisis Estadístico.** Cada técnica respondió una pregunta distinta del cliente: el pronóstico dice qué temporada viene, el experimento qué configuración es más rápida y el MANOVA si las zonas realmente son distintas. La lección más fuerte llegó al final: con seis años de datos, ningún modelo de series de tiempo le ganó al promedio histórico de cada mes. Sin comparar contra un modelo de referencia lo habría presentado como un logro del SARIMA. También aprendí que cuando los supuestos fallan se elige el estadístico robusto (Pillai) y se dice.

**Calidad en los Sistemas de Información.** Medir el producto resultó mucho más fácil que medir mi propio proceso. El observatorio tiene métricas sólidas (ISO 25010/25012, fiabilidad, seguridad), pero mi proceso es de nivel 1 porque no estimé ni registré a tiempo. La lección más útil: convertir cada defecto que escapa en una prueba automática, para que no regrese.

## 6. Evidencias
Repositorio: https://github.com/Ximenaar1/tdl-ximena (etiquetas `e0` a `e4`) · Tablero: https://clima-eventos-colima.streamlit.app/ · Video: https://www.youtube.com/watch?v=aoUU5Qtlp-Y · Reporte técnico: `docs/reporte-final.pdf` · Reporte de inteligencia: `docs/E4/reporte-inteligencia.pdf` · Relatorías: `docs/relatoria-E1.md` a `docs/relatoria-E3.md`.

## Uso de IA generativa
Claude (Anthropic) se usó en todas las etapas para escribir código, redactar borradores, explicar resultados y revisar consistencia. Las decisiones de alcance, método, diseño y datos las tomé yo a partir de las opciones que me presentó, y todos los números salen de ejecutar el código del repositorio. La entrevista, las decisiones con los docentes y la operación del repositorio (commits, flujos y despliegue) las hice yo.
