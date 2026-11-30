# Entrega E3 · estado al 30-nov-2026

## Lo que incluye esta etiqueta (`e3`)
**Estadística (Mónico) · mapa multivariado**
- Matriz de 7 variables por municipio-mes (700 observaciones, 10 municipios): `docs/E3/covarianzas.csv`, `docs/E3/correlaciones.csv`.
- Normalidad multivariada: prueba de Mardia y Q-Q de distancias de Mahalanobis.
- PCA estandarizado: sedimentación, varianza explicada, cargas, biplot y nombres de negocio de los componentes
  ("Sol y sequedad" y "Calor y bochorno").
- MANOVA por zona (costa, valle, sierra): lambda de Wilks y traza de Pillai, M de Box, por qué no varias ANOVA y ANOVA de seguimiento con Bonferroni.
- Todo en `docs/E3/multivariado.md`; se genera con `python -m laboratorio.multivariado` y GitHub Actions lo vuelve a correr al cambiar el laboratorio.

**Aplicación web**: nueva sección "¿Qué tan distinto es el clima de costa, valle y sierra?" con el mapa PC1/PC2 y la lectura para el organizador de eventos
(https://clima-eventos-colima.streamlit.app/).

**Pruebas**: `tests/test_multivariado.py` (PCA, MANOVA, Mardia, M de Box y lectura del tablero).

## Pendiente (se entrega después, con retraso)
- Ingeniería de datos: optimización antes/después, dataset publicado con su hoja de datos (datasheet).
- Calidad: cierre de auditoría, MoProSoft/CMMI, retrospectiva PSP, Sello TDL.
- Relatoría E3 y bitácoras de tiempo y defectos (se llenan con datos reales al final).
- E2 completa (experimento factorial, ANOVA de dos factores, ISO 25010/25012).
