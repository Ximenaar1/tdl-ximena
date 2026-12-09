# Relatoría E2 · Observatorio de clima para eventos al aire libre en Colima

**Equipo y periodo:** Jaidy Ximena Álvarez Rocha (equipo de una persona; roles de Data Engineer y Data Statistician). Periodo de la etapa: 30 de noviembre al 6 de diciembre de 2026. La fecha de entrega era el 23-nov; se entrega tarde.

## 1. Qué nos propusimos
Medir con un experimento qué combinación hace más rápido el procesador Bronce → Plata; integrar una fuente especializada geoespacial sin datos personales; documentar la ética de cada fuente y el linaje de cada registro; y evaluar la calidad del producto y de los datos con ISO/IEC 25010 e ISO/IEC 25012, con una auditoría de hallazgos.

## 2. Qué hicimos (cronología; responsable en todo: Ximena)
| Fecha | Actividad | Evidencia | Horas |
|---|---|---|---|
| 30-nov, tarde | Experimento factorial 2³, ANOVA de dos vías y matrices 2⁴ / 2⁴⁻¹; primera corrida cancelada por GitHub y repetida a mano | commits `12ba4b2`, `f17f67f` · corrida `experimento #2` | 1.0 (estimado) |
| 30-nov, tarde | Fuente especializada de OpenStreetMap (captura, pipeline, mapa y pruebas); primera corrida bloqueada por `robots.txt` | commits `464088f`, `40e8e15` · `calidad/bitacora_geo.csv` | 1.0 (estimado) |
| 30-nov y 6-dic | Ética de datos y grupos de concurrencia propios para los flujos | commit `4493e76` | 0.5 (estimado) |
| 6-dic | Evaluación ISO/IEC 25010 y 25012 medida, cuadro normativo, autoauditoría, ficha y relatoría | este commit | 1.5 (estimado) |
| | **Total de la etapa** | Horas estimadas después a partir de los commits; no se registraron en el momento | **4.0** |

## 3. Qué decidimos y por qué
- **Ruta ingeniería para el experimento,** sobre la copia local de Bronce: el experimento es reproducible y nunca carga de peticiones a un sitio ajeno. Descartado: la ruta negocio, porque no había un cliente disponible para varias corridas.
- **Cada réplica como bloque y cada corrida en un proceso nuevo,** para que la memoria y los cambios de la máquina no se mezclen con los factores. El bloque no fue significativo (p = 0.53).
- **Hilos 1/2/4 × formato** para el diseño de dos factores, porque reusa el mismo código y responde una duda real: si conviene leer en paralelo.
- **OpenStreetMap como fuente especializada,** porque no pide registro y es de licencia abierta (ODbL). Descartado: DENUE, porque necesitaba un token. Cuando su `robots.txt` prohibió la API, **el extractor no la consultó**: se prefirió quedarse sin datos a saltarse la regla.
- **ISO/IEC 25010 en su edición 2023** (con protección, capacidad de interacción y flexibilidad), porque es la vigente.
- **Autoauditoría** declarada como tal, porque la auditoría cruzada no se hizo en su ventana.

## 4. Qué salió mal y cómo lo corregimos
- **La primera corrida del experimento fue cancelada** (30-nov): compartía el grupo de concurrencia con la captura y otro flujo en espera la sacó de la fila. Se corrió a mano y después cada flujo recibió su propio grupo (H-05).
- **OpenStreetMap bloqueado por `robots.txt`** (30-nov): sin datos en el mapa; a la fecha de entrega no hay autorización escrita para la API de Overpass (H-03).
- **El tablero publicado se vio sin diseño del 2 al 6-dic:** el filtro de seguridad de `st.html` eliminaba todo el bloque de estilos porque contenía el signo `<`. Se corrigió y se agregó una prueba que lo detecta (H-04).
- **La disponibilidad de los últimos 14 días bajó a 83.3 %:** solo 25 de 57 ventanas de 6 h tuvieron una captura, porque GitHub se saltó horarios del cron, y tres corridas tuvieron una petición fallida del servicio externo (H-01 y H-02).
- La entrega salió tarde: E2 vencía el 23-nov.

## 5. Qué aprendimos
**Ingeniería de Datos.** Respetar el `robots.txt` no es solo una regla en la documentación: cuando un servidor lo prohíbe, el sistema tiene que detenerse solo y dejar constancia. Fue mejor un mapa vacío con evidencia que un mapa lleno sin permiso.

**Análisis Estadístico.** La intuición puede fallar: leer con 4 hilos parecía más rápido y resultó 0.449 s más lento en promedio, por el candado interno de Python (GIL) en tareas de cálculo. El experimento se repitió el 6-dic con 742 archivos (antes 590) y llegó a la misma combinación óptima, lo que muestra que la conclusión es reproducible.

**Calidad.** Una métrica sin definición cambia según quién la mida: la misma captura tiene 83.3 % de disponibilidad en 14 días y 90.0 % desde la corrección del 14-nov. Por eso cada métrica de ISO 25010 y 25012 quedó escrita en código (`calidad/iso.py`) con su meta.

## 6. Evidencias
Experimento: `docs/E2/experimento.md` · Fuente especializada: `extractores/osm.py`, `pipeline/geo.py`, `calidad/bitacora_geo.csv` · Ética: `docs/etica-datos.md` · Calidad: `docs/E2/calidad-iso.md`, `docs/E2/normativa.md`, `docs/E2/auditoria.md` · Ficha: `docs/E2/ENTREGA.md`.

## Uso de IA generativa
Claude (Anthropic): código del experimento, de la fuente de OpenStreetMap y de la medición ISO; redacción de borradores de los documentos y explicación de los resultados. Las decisiones de método (ruta del experimento, factores, fuente especializada) las tomé yo con las opciones que me presentó. Todos los números salen de ejecutar el código del repositorio.
