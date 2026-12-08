---
title: "¿Cuándo y dónde llueve en Colima? Reporte para quien renta toldos y organiza eventos"
subtitle: "Observatorio de clima para eventos al aire libre en Colima · Diciembre de 2026"
---

**Para:** negocios de renta de mobiliario y toldos, y organizadores de eventos en el estado de Colima.
**De:** Jaidy Ximena Álvarez Rocha, Instituto Tecnológico de Colima.
**Con qué datos:** lluvia y temperatura diarias de enero de 2021 a octubre de 2026 en los 10 municipios (Open-Meteo,
comparado con NASA POWER), 700 meses-municipio revisados por una puerta de calidad.

## En una frase
**De noviembre a mayo casi no llueve en ningún municipio; de junio a octubre llueve la mayoría de los días, con julio,
agosto y septiembre como los meses más difíciles, octubre muy variable de un año a otro y la sierra como la zona con
más días de lluvia.**

## Hallazgo 1. Julio, agosto y septiembre son igual de difíciles; octubre cambia mucho de un año a otro
Días con lluvia (1 mm o más) en un mes típico, promedio de los 10 municipios, 2021–2026:

| Mes | Ene | Feb | Mar | Abr | May | Jun | Jul | Ago | Sep | Oct | Nov | Dic |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Días con lluvia | 1.8 | 0.7 | 0.4 | 0.3 | 2.5 | 17.0 | 21.1 | 22.7 | 23.3 | 17.1 | 4.1 | 2.6 |
| Lluvia del mes (mm) | 9 | 6 | 1 | 1 | 12 | 215 | 181 | 225 | 240 | 173 | 21 | 10 |

- De **julio a septiembre** llueve en promedio de 21 a 23 días de cada 30: un día cualquiera tiene alrededor de
  **7 a 8 probabilidades de 10** de tener lluvia. En **marzo y abril**, cerca de **1 en 100**.
- El promedio pone a septiembre apenas arriba de agosto (23.3 contra 22.7 días), pero **año por año el mes más
  lluvioso cambia** y con los datos de NASA el primero es agosto. Por eso no se puede decir que un solo mes sea "el
  peor":

| Año | Jun | Jul | Ago | Sep | Oct | Mes con más días de lluvia |
|---|---|---|---|---|---|---|
| 2021 | 21.3 | 22.2 | **27.4** | 25.2 | 16.4 | Agosto |
| 2022 | 18.9 | 22.4 | 24.2 | **26.0** | 15.2 | Septiembre |
| 2023 | 5.8 | 21.7 | **22.6** | 20.7 | 21.3 | Agosto (octubre: el mes con más mm) |
| 2024 | 10.0 | 20.6 | 22.0 | **25.2** | 11.3 | Septiembre |
| 2025 | 25.7 | 19.5 | 19.3 | 23.1 | 18.1 | Junio (septiembre, segundo) |
| 2026 | 20.2 | 20.3 | **20.5** | 19.8 | 20.4 | Empate de julio a octubre |

- En la entrevista, el proveedor señaló **agosto y octubre** como los meses más complicados. Los datos le dan la razón
  en agosto y explican lo de octubre: es el mes **más impredecible**, con años de 11 días de lluvia y años de 21
  (en 2023 y 2026 fue el mes con más milímetros).
- **Junio** también varía mucho: hay años en que la temporada arranca tarde (6 días en 2023) y años en que llega fuerte
  desde el inicio (26 días en 2025).

## Hallazgo 2. La sierra es la zona con más días de lluvia; la costa, la más calurosa de noche
![Figura 1. Días con lluvia por mes y zona. Fuente: data/oro/clima_municipio_mes.csv.](figuras/dias_lluvia_zona.png)

Días con lluvia en septiembre: **sierra 26.6** (Ixtlahuacán, Minatitlán), **valle 23.6** (Colima, Villa de Álvarez,
Comala, Coquimatlán, Cuauhtémoc) y **costa 20.8** (Manzanillo, Tecomán, Armería).

- El orden sierra > valle > costa se repitió **los seis años** con los datos de Open-Meteo. NASA POWER no distingue
  entre zonas porque su malla es más gruesa (un mismo cuadro cubre varios municipios).
- Lo que distingue a las zonas **no es cuánta lluvia cae en el mes** (la diferencia no es estadísticamente
  significativa) **sino en cuántos días llueve** (sí lo es, p = 0.002). Para un evento, eso es lo que importa: un
  aguacero de una tarde arruina el evento de ese día, no el del mes.
- La costa tiene las noches más calientes del estado (mínima de 22.4 °C contra 19.5 °C del valle): en un evento
  nocturno en la costa, el problema es el bochorno, no el frío.
- En el análisis de todas las variables juntas, las tres zonas son claramente distintas (MANOVA, p < 0.001).

## Hallazgo 3. Para planear por mes, la mejor guía es el promedio histórico; nadie adivina si el año será más lluvioso
Se probaron 10 formas de pronosticar la lluvia mensual del municipio de Colima, desde modelos estadísticos (SARIMA,
Holt-Winters) hasta las más simples, y cada una se evaluó en 13 periodos de prueba de un año. **Ninguna superó al
promedio histórico de cada mes** (error medio de 35 mm por mes); el mejor modelo estadístico, SARIMA, quedó
prácticamente empatado (35.3 mm).

- Para septiembre de 2027 el promedio histórico espera unos **324 mm**, con un rango probable de **7 a 642 mm**.
- *En sencillo:* con seis años de datos se sabe muy bien **qué temporada viene**, pero no si el próximo año será más o
  menos lluvioso que lo normal, y mucho menos si lloverá un día concreto.

## Qué tan seguros estamos (incertidumbre)
- **Seis años de datos** muestran el patrón de temporada con claridad, pero no bastan para hablar de tendencias de
  largo plazo ni de años extremos (huracanes).
- **Un punto por municipio:** cada municipio está representado por un punto cerca de su cabecera. Una colonia, un
  rancho en la sierra o un salón junto al mar pueden ser distintos.
- **Datos de reanálisis**, no de una estación en el lugar. Comparados con NASA siguen el mismo patrón de temporadas
  (correlación de 0.91), coinciden menos en si un mes fue más o menos lluvioso de lo normal (0.79) y Open-Meteo marca
  en promedio unos 19 mm más por mes.
- Los resultados de días con lluvia usan el umbral de **1 mm**; una llovizna menor no cuenta.

## Recomendaciones
1. **Precio y depósito por temporada.** Cobrar el toldo como extra opcional de noviembre a mayo y como parte del
   paquete de junio a octubre; de julio a septiembre, pedir confirmación de plan B al firmar.
2. **Inventario de toldos listo en junio** y **no confiarse en octubre:** la temporada puede arrancar fuerte desde
   junio y octubre puede ser tan lluvioso como agosto.
3. **En la sierra, toldo siempre de junio a octubre;** en la costa, además, ventiladores o sombra para eventos de noche.
4. **Planear con los meses, decidir con el pronóstico diario:** usar este reporte para calendario, precios e
   inventario; para un evento concreto, revisar el pronóstico de 7 días del tablero
   (https://clima-eventos-colima.streamlit.app/) y, ante huracanes o avisos, seguir al Servicio Meteorológico
   Nacional y a Protección Civil.

*Fuentes y método: `docs/E1/pronostico.md` (pronóstico), `docs/E3/multivariado.md` (zonas), `docs/E2/calidad-iso.md`
(calidad de los datos) y `data/oro/clima_municipio_mes.csv`, en https://github.com/Ximenaar1/tdl-ximena.*
