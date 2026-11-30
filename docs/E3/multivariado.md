# Mapa multivariado · perfiles climaticos de costa, valle y sierra

Generado por `python -m laboratorio.multivariado` a partir de `data/oro/clima_municipio_mes.csv`.
Unidad de analisis: municipio-mes (meses completos 2021-01 a 2026-10), 700 observaciones de 10 municipios; por zona: {'valle': 350, 'costa': 210, 'sierra': 140}.
Variables (7): lluvia total (mm), dias con lluvia, temp. maxima (C), temp. minima (C), viento maximo (km/h), radiacion (MJ/m2), evapotranspiracion (mm).

## 1. Matriz multivariada
Covarianzas en `docs/E3/covarianzas.csv` y correlaciones en `docs/E3/correlaciones.csv`.

![correlaciones](figuras/correlaciones.png)

## 2. Normalidad multivariada (Mardia y Q-Q de Mahalanobis)
- Asimetria de Mardia: b1 = 15.44, chi2 = 1800.8 (84 gl), p < 0.001.
- Curtosis de Mardia: b2 = 66.05 (esperada 63 si fuera normal), z = 3.60, p < 0.001.

![qq](figuras/qq_mahalanobis.png)

## 3. Analisis de componentes principales (estandarizado)
Se estandarizan las variables (z-score) porque estan en unidades distintas (mm, C, km/h, MJ/m2).
Varianza explicada por componente (%): [51.9, 23.6, 11.4, 6.0, 5.4, 1.4, 0.4]. Valores propios: [3.636, 1.65, 0.796, 0.417, 0.378, 0.096, 0.027].
Componentes con valor propio mayor que 1 (criterio de Kaiser): 2.

![sedimentacion](figuras/sedimentacion.png)

| Variable | PC1 | PC2 | PC3 |
|---|---|---|---|
| lluvia total (mm) | -0.39 | +0.38 | -0.40 |
| dias con lluvia | -0.40 | +0.40 | -0.34 |
| temp. maxima (C) | +0.31 | +0.44 | +0.43 |
| temp. minima (C) | -0.15 | +0.59 | +0.50 |
| viento maximo (km/h) | +0.43 | +0.05 | -0.07 |
| radiacion (MJ/m2) | +0.42 | +0.25 | -0.45 |
| evapotranspiracion (mm) | +0.46 | +0.29 | -0.28 |

Variables con mayor carga: PC1 = evapotranspiracion (mm) (+), viento maximo (km/h) (+), radiacion (MJ/m2) (+); PC2 = temp. minima (C) (+), temp. maxima (C) (+), dias con lluvia (+); PC3 = temp. minima (C) (+), radiacion (MJ/m2) (-), temp. maxima (C) (+).

![biplot](figuras/biplot.png)

Centro de cada zona en el mapa (PC1, PC2): {'costa': {'PC1': -0.09, 'PC2': 0.23}, 'sierra': {'PC1': -0.68, 'PC2': -0.34}, 'valle': {'PC1': 0.32, 'PC2': -0.0}}.
Centro por zona y temporada: {'costa / lluvias': {'PC1': -0.88, 'PC2': 1.43}, 'costa / secas': {'PC1': 0.51, 'PC2': -0.68}, 'sierra / lluvias': {'PC1': -2.35, 'PC2': 0.66}, 'sierra / secas': {'PC1': 0.58, 'PC2': -1.09}, 'valle / lluvias': {'PC1': -1.38, 'PC2': 0.67}, 'valle / secas': {'PC1': 1.6, 'PC2': -0.5}}.
Promedio por mes del ano (1 = enero): {1: {'PC1': -0.21, 'PC2': -1.77}, 2: {'PC1': 0.71, 'PC2': -1.33}, 3: {'PC1': 2.29, 'PC2': -0.48}, 4: {'PC1': 2.78, 'PC2': 0.22}, 5: {'PC1': 2.54, 'PC2': 0.93}, 6: {'PC1': -0.64, 'PC2': 1.09}, 7: {'PC1': -1.07, 'PC2': 1.22}, 8: {'PC1': -1.47, 'PC2': 1.24}, 9: {'PC1': -2.13, 'PC2': 0.82}, 10: {'PC1': -1.81, 'PC2': 0.11}, 11: {'PC1': -0.45, 'PC2': -0.86}, 12: {'PC1': -0.72, 'PC2': -1.6}}.

### Nombres de negocio de los componentes (lectura para el organizador de eventos)
- **PC1 · "Sol y sequedad"**: sube con evapotranspiracion, viento y radiacion, y baja con lluvia y dias de lluvia.
  Valores altos = meses secos, soleados y con mas viento (marzo a mayo); valores bajos = meses de lluvia (junio a octubre).
  Para un evento: PC1 alto pide sombra, hidratacion y amarrar lonas; PC1 bajo pide toldo y plan B por lluvia.
- **PC2 · "Calor y bochorno"**: sube con la temperatura minima y maxima y con los dias de lluvia.
  Valores altos = noches calientes y humedas (junio a agosto); valores bajos = meses frescos (diciembre a febrero).
- Lectura por zona: en temporada de lluvias la **sierra** queda mas abajo en PC1 (la mas lluviosa: mas riesgo de
  suspender), la **costa** queda mas arriba en PC2 (la mas calurosa por la noche) y el **valle** queda en medio pero es
  el mas seco y soleado en secas. La estacion (secas o lluvias) separa mas que la zona; la zona agrega una diferencia
  menor pero clara (MANOVA, seccion 4).

## 4. MANOVA: ¿difieren las zonas en el conjunto de variables?
| Estadistico | Valor | F aproximada | gl | p |
|---|---|---|---|---|
| Lambda de Wilks | 0.167 | 142.81 | 14, 1382 | < 0.001 |
| Traza de Pillai | 1.077 | 115.32 | 14, 1384 | < 0.001 |

**Por que MANOVA y no siete ANOVA:** las variables estan correlacionadas entre si (ver la matriz). Hacer siete ANOVA por separado
infla la probabilidad de un falso positivo (con 7 pruebas al 5 % es de casi 30 %) e ignora esas correlaciones; el MANOVA prueba
todas las variables a la vez. Las ANOVA de abajo son solo de seguimiento, con correccion de Bonferroni.

Supuestos: M de Box = 828.0, chi2 = 814.3 (56 gl), p < 0.001 (igualdad de covarianzas entre zonas).
La normalidad multivariada se reviso en la seccion 2. Si estos supuestos no se cumplen, se reporta la **traza de Pillai**,
que es la mas robusta. Limitacion: las observaciones de un mismo municipio en meses seguidos no son del todo independientes.

| Variable | Media costa | Media valle | Media sierra | F | p (Bonferroni) |
|---|---|---|---|---|---|
| lluvia total (mm) | 80.53 | 92.89 | 113.51 | 3.02 | 0.346 |
| dias con lluvia | 7.55 | 10.0 | 11.89 | 8.26 | 0.002 |
| temp. maxima (C) | 30.1 | 31.09 | 30.07 | 21.3 | < 0.001 |
| temp. minima (C) | 22.41 | 19.57 | 19.31 | 136.36 | < 0.001 |
| viento maximo (km/h) | 13.62 | 14.17 | 11.19 | 83.1 | < 0.001 |
| radiacion (MJ/m2) | 20.89 | 21.04 | 20.57 | 1.02 | 1.000 |
| evapotranspiracion (mm) | 132.8 | 139.61 | 130.03 | 8.99 | < 0.001 |
