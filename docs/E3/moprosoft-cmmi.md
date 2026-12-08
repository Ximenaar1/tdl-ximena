# Autoevaluación de procesos: MoProSoft y CMMI

## Introducción
Las normas de producto (ISO/IEC 25010 y 25012, evaluadas en E2) dicen qué tan bueno es el software y sus datos. Los
modelos de procesos responden otra pregunta: **qué tan ordenada y repetible es la forma de trabajar** que produjo ese
software. Este documento evalúa el proceso del proyecto contra MoProSoft (la norma mexicana para pequeñas
organizaciones de software) y contra CMMI, señala el nivel alcanzado y las brechas, y compara los modelos principales.

**Contexto que limita la evaluación:** es un equipo de una persona en un proyecto escolar de cuatro semanas. Varios
procesos de los modelos (gestión de negocio, de recursos humanos, de proveedores) no aplican o aplican de forma mínima;
se indica en cada caso. Es una **autoevaluación**, no una evaluación formal hecha por un evaluador acreditado.

## 1. MoProSoft (NMX-I-059-NYCE)
MoProSoft organiza los procesos en tres categorías (Alta Dirección, Gerencia y Operación) y mide cada proceso en
niveles de capacidad del 1 (realizado) al 5 (optimizado), con base en ISO/IEC 15504.

| Categoría y proceso | Qué hay en el proyecto | Evidencia | Nivel | Brecha principal |
|---|---|---|---|---|
| **Operación · Desarrollo y Mantenimiento de Software (DMS)** | Requerimientos verificables, diseño por capas, construcción, pruebas automáticas, integración continua y documentación | `docs/E1/requerimientos.md`, `tests/`, `.github/workflows/ci.yml`, `pipeline/` | **1, con prácticas de 2** | No hay revisiones de pares ni un plan de pruebas por escrito; la verificación depende de pruebas automáticas |
| **Operación · Administración de Proyectos Específicos (APE)** | Plan por etapas (E0–E4) dado por la rúbrica, seguimiento con relatorías y lista de tareas | `docs/relatoria-E*.md`, `docs/E*/ENTREGA.md` | **1** | No hubo estimación de tiempo ni seguimiento contra un plan propio; las etapas se entregaron tarde |
| **Gerencia · Gestión de Procesos** | Plan SQA con acciones correctivas AC-01 a AC-05 y puertas de calidad | `docs/plan-sqa.md` | **1** | El proceso se definió para este proyecto; no hay mejora medida entre proyectos |
| **Gerencia · Gestión de Proyectos** | Un solo proyecto | — | No aplica | — |
| **Gerencia · Gestión de Recursos** (humanos, infraestructura, conocimiento) | Infraestructura gratuita (GitHub, Streamlit Cloud) documentada; conocimiento en el repositorio | `README.md`, `requirements.txt` | **1** (parcial) | Sin plan de capacitación ni inventario formal |
| **Alta Dirección · Gestión de Negocio** | Modelo de negocio inicial en E4 | `docs/E4/modelo-negocio.md` | No aplica (no hay organización) | — |

**Nivel global estimado: 1 (proceso realizado).** Los productos de trabajo de DMS existen y se pueden revisar, pero el
proceso no se planea ni se controla contra metas propias, que es lo que pide el nivel 2 (gestionado).

## 2. CMMI
CMMI (versiones 2.0 y 3.0, CMMI Institute/ISACA) mide la madurez de una organización en niveles del 1 (inicial) al 5
(en optimización) a partir de áreas de práctica.

| Área de práctica (nivel 2 salvo que se indique) | Cumplimiento | Evidencia | Brecha |
|---|---|---|---|
| Gestión de la configuración (CM) | **Alto** | Git con etiquetas por entrega, ramas para el rediseño, versiones exactas de librerías | — |
| Desarrollo y gestión de requerimientos (RDM) | Medio | 11 RF y 9 RNF con su prueba | Sin trazabilidad formal de cambios a los requerimientos |
| Aseguramiento de la calidad del proceso (PQA) | Medio | Plan SQA, auditoría de E2 y su cierre | La aseguró la misma persona que desarrolló (sin independencia) |
| Verificación y validación (VV, nivel 3) | Medio | 80 pruebas, CI, entrevista con un proveedor real | Validación con el cliente solo en E0 |
| Medición y desempeño (MPM) | Medio | Fiabilidad, ISO 25010/25012 y optimización medidas con código | Las metas de calidad se miden; las del proceso (tiempo, productividad) no |
| Planeación (PLAN) y Estimación (EST) | **Bajo** | Calendario de la rúbrica | Nunca se estimó el tamaño ni las horas de una etapa |
| Monitoreo y control (MC) | Bajo | Relatorías al final de cada etapa | El seguimiento fue posterior, no durante la etapa |
| Revisiones entre pares (PR, nivel 3) | **No hay** | — | Equipo de una persona; la auditoría cruzada no se realizó |
| Análisis causal y resolución (CAR, nivel 5) | Parcial | Defectos con causa raíz y prueba que evita que regresen (defecto 13) | No se analizan tendencias de defectos |

**Nivel de madurez estimado: 1 (inicial).** Hay prácticas aisladas de nivel 2 y 3 (CM, VV, MPM), pero el nivel 2 exige
cumplir todas sus áreas, y PLAN, EST y MC no se cumplen.

## 3. Brechas prioritarias y cómo cerrarlas
1. **Estimar antes de trabajar:** registrar una estimación de horas por etapa al inicio y compararla al cierre (PSP
   PROBE). Cierra la brecha de EST y APE.
2. **Seguimiento durante la etapa:** revisar a mitad de cada etapa el avance contra lo estimado. Cierra MC.
3. **Revisión independiente:** realizar la auditoría cruzada o una revisión de código por otra persona antes de cada
   entrega. Cierra PR y la independencia de PQA.

## 4. Tabla comparativa de modelos
| Aspecto | ISO 9001:2015 | MoProSoft (NMX-I-059-NYCE) | SPICE (ISO/IEC 33000) | CMMI (2.0 / 3.0) | PSP / TSP |
|---|---|---|---|---|---|
| Origen | ISO, internacional | México (Secretaría de Economía, NYCE) | ISO/IEC, internacional; sucesor de ISO/IEC 15504 | CMMI Institute (ISACA), EE. UU.; antes SEI | SEI, Carnegie Mellon (Watts Humphrey) |
| Qué evalúa | Sistema de gestión de la calidad de cualquier organización | Procesos de pequeñas y medianas empresas de software | Capacidad de cada proceso, con un marco de medición genérico | Madurez de la organización por áreas de práctica | Disciplina del ingeniero (PSP) y del equipo (TSP) |
| Escala | Conforme / no conforme (certificación) | Capacidad de proceso, niveles 1 a 5 | Capacidad 0 a 5 por proceso | Madurez 1 a 5 (y capacidad por área) | Sin niveles: métricas personales (tiempo, tamaño, defectos) |
| Tamaño ideal | Cualquiera | Pequeña y mediana | Cualquiera | Mediana y grande | Individuo y equipos pequeños |
| Costo de adopción | Medio (auditoría de certificación) | Bajo; pensado para PyMEs mexicanas | Medio a alto | Alto (evaluación SCAMPI/benchmark) | Bajo (capacitación y registros) |
| Aplicación en este proyecto | Enfoque a procesos y mejora continua del plan SQA | Autoevaluación de esta sección | Su marco de capacidad es la base de MoProSoft | Autoevaluación de esta sección | Bitácoras de tiempo y defectos desde E0 |

## Conclusión
El proyecto tiene buenas prácticas técnicas (configuración, pruebas, medición del producto), pero su proceso es de
nivel 1 en ambos modelos porque nunca se planeó ni se estimó contra metas propias. Es un resultado esperable en un
proyecto individual corto, y las tres brechas prioritarias son baratas de cerrar: estimar, dar seguimiento a mitad de
etapa y pedir una revisión independiente.

## Referencias
- NYCE. (2016). *NMX-I-059-2-NYCE-2016. Tecnologías de la información – Software – Modelos de procesos y evaluación
  para desarrollo y mantenimiento de software – Parte 2: Requisitos de procesos (MoProSoft)* (cancela a la
  NMX-I-059/02-NYCE-2011). Catálogo Mexicano de Normas, Secretaría de Economía.
- Oktaba, H. et al. (2005). *Modelo de Procesos para la Industria de Software MoProSoft, versión 1.3*. Secretaría de
  Economía / UNAM.
- CMMI Institute. (2023). *CMMI Model V3.0*. ISACA.
- ISO/IEC. (2015). *ISO/IEC 33001:2015 Information technology – Process assessment – Concepts and terminology*.
- ISO. (2015). *ISO 9001:2015 Quality management systems – Requirements*.
- Humphrey, W. S. (2005). *PSP: A Self-Improvement Process for Software Engineers*. Addison-Wesley.
