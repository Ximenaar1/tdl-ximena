# Antecedentes normativos · de ISO 9126 a SQuaRE e ISO 9001

## Introducción
Este cuadro resume de dónde vienen las normas con las que se evalúa la calidad del observatorio y para qué se usa
cada una en el proyecto. La idea central: la calidad del **producto** (el software y los datos) se evalúa con la
familia **ISO/IEC 25000 (SQuaRE)**, que sustituyó a ISO/IEC 9126; la calidad del **proceso y de la organización**
se evalúa con **ISO 9001**. En E3 se completa con los modelos de madurez de proceso (MoProSoft, CMMI, SPICE y PSP).

## Cuadro de antecedentes
| Norma | Año | Qué regula | Qué cambió respecto a la anterior | Uso en el observatorio |
|---|---|---|---|---|
| ISO/IEC 9126 (partes 1 a 4) | 1991; revisión 2001-2004 | Modelo de calidad del producto de software: 6 características (funcionalidad, fiabilidad, usabilidad, eficiencia, mantenibilidad, portabilidad), métricas internas, externas y de calidad en uso | Primera norma internacional con un modelo de calidad del producto | Antecedente; ya no se usa |
| ISO/IEC 14598 | 1998-2001 | Proceso para evaluar productos de software | Separó el *cómo evaluar* del *qué evaluar* (9126) | Antecedente; su contenido pasó a la división 2504n |
| ISO/IEC 25000 (SQuaRE) | 2005, actualizada en 2014 | Marco y guía de la familia *Systems and software Quality Requirements and Evaluation* | Unifica 9126 y 14598 en cinco divisiones: gestión (2500n), modelo (2501n), medición (2502n), requisitos (2503n) y evaluación (2504n) | Marco general de la evaluación |
| ISO/IEC 25010 | 2011; segunda edición 2023 | Modelo de calidad del producto | 2011: 8 características (se agregan seguridad y compatibilidad a las de 9126). 2023: 9 características; se agrega **protección** (*safety*), *usabilidad* pasa a **capacidad de interacción** y *portabilidad* a **flexibilidad**; el modelo de calidad en uso se mueve a ISO/IEC 25019 | Evaluación del producto en `docs/E2/calidad-iso.md` §1 |
| ISO/IEC 25012 | 2008 | Modelo de calidad de los **datos**: 15 características inherentes y dependientes del sistema (exactitud, completitud, consistencia, credibilidad, actualidad, accesibilidad, conformidad, confidencialidad, eficiencia, precisión, trazabilidad, comprensibilidad, disponibilidad, portabilidad, recuperabilidad) | Primera norma de la familia dedicada a los datos y no al software | Evaluación de la capa Oro en `docs/E2/calidad-iso.md` §2 |
| ISO/IEC 25023 y 25024 | 2016 y 2015 | Medición de la calidad del producto (25023) y de los datos (25024) | Sustituyen las métricas de 9126-2/3/4 | Guía para elegir cada métrica medida |
| ISO 9001 | 1987; versiones 1994, 2000, 2008 y 2015 | Sistema de gestión de la calidad de una organización (cualquier sector) | 2000: enfoque a procesos. 2015: pensamiento basado en riesgos, contexto de la organización y menos requisitos documentales | Inspira el ciclo planear-hacer-verificar-actuar del plan SQA (`docs/plan-sqa.md`): objetivos medibles, registro de defectos y acciones correctivas |

## Relación entre las normas en este proyecto
- **Producto:** ISO/IEC 25010 dice *qué* características revisar; ISO/IEC 25023 sugiere *cómo* medirlas; el resultado
  está en `docs/E2/calidad-iso.md`.
- **Datos:** ISO/IEC 25012 define las características de los datos de Oro; ISO/IEC 25024 sugiere sus medidas.
- **Proceso:** ISO 9001 aporta la gestión por procesos y la mejora continua; en el proyecto se aplica con el plan SQA
  (IEEE 730), las bitácoras PSP y la auditoría (`docs/E2/auditoria.md`).

## Conclusión
El proyecto usa la versión vigente de cada norma: ISO/IEC 25010:2023 para el producto, ISO/IEC 25012 para los datos e
ISO 9001:2015 como referencia de gestión. ISO/IEC 9126 solo se cita como antecedente.

## Referencias
- ISO/IEC 25010:2023, *Systems and software engineering — SQuaRE — Product quality model*. ISO, 2023.
- ISO/IEC 25012:2008, *Software engineering — SQuaRE — Data quality model*. ISO, 2008.
- ISO/IEC 25000:2014, *Systems and software engineering — SQuaRE — Guide to SQuaRE*. ISO, 2014.
- ISO 9001:2015, *Quality management systems — Requirements*. ISO, 2015.
- ISO/IEC 9126-1:2001, *Software engineering — Product quality — Part 1: Quality model*. ISO, 2001 (sustituida).
