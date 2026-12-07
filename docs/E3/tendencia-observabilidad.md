# Tendencia: observabilidad de datos

## Introducción
La observabilidad de datos es la capacidad de saber, en todo momento y sin revisar a mano, si los datos que alimentan
un sistema están sanos. Viene de la observabilidad de software (métricas, registros y trazas de una aplicación) y la
aplica a los datos: en vez de preguntar "¿está arriba el servidor?", pregunta "¿llegaron los datos de hoy, tienen la
forma esperada y de dónde salieron?".

## Los cinco pilares y cómo se ven en este observatorio
Moses, Gavish y Vorwerck (2022) organizan la observabilidad de datos en cinco pilares:

| Pilar | Pregunta que responde | Qué tiene este proyecto | Qué le falta |
|---|---|---|---|
| **Frescura** | ¿Los datos están al día? | Actualidad medida con ISO 25012 (último día y retraso); el tablero muestra la fecha y hora de la última captura del pronóstico | Una alerta automática si pasan más de 24 h sin captura |
| **Distribución** | ¿Los valores son razonables? | Puerta de calidad con rangos físicos y atípicos por z-score robusto | Comparar la distribución de cada captura contra la histórica |
| **Volumen** | ¿Llegó la cantidad esperada? | Bitácora de captura con peticiones, bytes y resultado por corrida | Alerta si una corrida trae menos filas de lo normal |
| **Esquema** | ¿Cambió la estructura? | Esquema pandera en cada corrida; lo que no cumple va a cuarentena | — |
| **Linaje** | ¿De dónde salió cada dato? | `archivo_bronce` y `captura_utc` en cada fila; 100 % rastreable | Un diagrama de linaje navegable |

## Por qué importa para el cliente
Un organizador de eventos no ve el pipeline; ve una recomendación. Si la captura se detiene tres días y nadie lo
nota, el tablero sigue mostrando una respuesta segura con datos viejos. La observabilidad convierte "confía en mí" en
"esto es lo que sé y desde cuándo", que es justo la pregunta del cliente: ¿por qué debería confiar en tu sistema?
En este proyecto ya ocurrió: la disponibilidad de 14 días bajó a 83.3 % (hallazgo H-01) y se detectó porque la
bitácora existía, pero se detectó al auditar, no en el momento.

## Cómo se adoptaría aquí (siguiente paso)
1. Un paso al final de `captura.yml` que falle y avise (por *issue* automático) si la frescura supera 24 h o si el
   volumen de la corrida es menor al esperado.
2. Publicar en el tablero un indicador de salud de los datos (verde, amarillo o rojo) con la fecha de la última
   captura exitosa.
3. Herramientas existentes para un proyecto más grande: Great Expectations o Soda (pruebas de datos), OpenLineage
   (linaje) y plataformas comerciales como Monte Carlo.

## Conclusión
El observatorio ya cubre los cinco pilares de forma básica porque las puertas de calidad y la bitácora se diseñaron
desde E0; lo que le falta para ser "observable" es pasar de medir después a **avisar en el momento**.

## Referencias
- Moses, B., Gavish, L. y Vorwerck, M. (2022). *Data Quality Fundamentals: A Practitioner's Guide to Building
  Trustworthy Data Pipelines*. O'Reilly Media.
- OpenLineage. *An open framework for data lineage collection and analysis*. https://openlineage.io/
