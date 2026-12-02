# Sistema de diseño · Cielo de Colima

## Introducción
Guía del diseño del tablero del observatorio. Sirve para que cualquier cambio futuro mantenga la misma identidad y
para documentar las decisiones de presentación (calidad de software: consistencia y usabilidad).

## Concepto: "el cielo es la interfaz"
Inspirado en cómo funcionan las apps del clima modernas, sin copiar ninguna: la app entera cambia de color según el
clima de lo que se consulta. El usuario objetivo es el dueño de una rentadora de mobiliario o un organizador de
eventos, así que la información va primero como **decisión** ("Lleva toldo") y después como detalle.

## Tres cielos (tokens en `estilo.CIELOS`)
| Cielo | Cuándo se usa | Cielo de fondo | Base de página | Tarjetas | Acento |
|---|---|---|---|---|---|
| Despejado | Riesgo bajo o día sin lluvia (< 1 mm) | Azul #1663C7 → #8DC2F2 | #EEF4FB | Blancas, texto #0B1D33 | Ámbar sol #F29D0C |
| Nublado | Riesgo medio o llovizna (1 a 9 mm) | Gris azulado #44597A → #A9B8CC | #EDF1F6 | Blancas | Ámbar #E58E1A |
| Tormenta | Riesgo alto o lluvia de 10 mm o más | Azul noche #060B1A → #1A2847 | #0D1630 | Azul translúcido, texto claro | Coral #FF7B6B |

- **Portada:** usa el cielo real de hoy en Colima (pronóstico de 7 días). Para una demostración se puede forzar con
  `?cielo=despejado`, `?cielo=nublado` o `?cielo=tormenta` en la dirección.
- **Pantallas con formularios** (¿dónde?, ¿cuándo?, tablero): siempre claras (despejado o nublado) para que se lean en
  proyector.
- **Resultado:** el cielo del riesgo del evento.

## Tipografía
- Títulos y cifras: **Inter Tight** 600-700, con letra apretada (−0.02 a −0.04 em).
- Texto: **Inter** 400-600. Cifras con `tabular-nums` para que no "bailen".
- Escala: título de pantalla 2.3-3.8 rem; decisión del resultado 52-128 px; valor de tarjeta 2.2-3.1 rem.

## Componentes
- **Encabezado sobre el cielo:** chip, título y bajada en blanco, con indicador de pasos.
- **Tarjeta de zona:** foto de Colima, nombre de la zona, un dato real (días con lluvia) y municipios como filas.
- **Día de la semana:** botón-tarjeta con icono del clima, fecha, mm y máxima.
- **Widget:** etiqueta con icono, cifra grande con unidad, pie explicativo y barra opcional.
- **Qué preparar:** lista de recomendaciones con reglas explícitas en `datos.que_preparar` (toldo según el riesgo;
  viento ≥ 25 km/h → amarrar lonas; máxima ≥ 32 °C → sombra e hidratación; costa → ventilación).
- **Sección del tablero:** tarjeta con título, bajada, gráfica con tema propio y desplegables para el detalle técnico.

## Iconos e imágenes
- Iconos lineales (interfaz) e iconos del clima a color: SVG propios en `estilo.py`.
- Fotos: solo paisajes de Colima (volcán, valle, costa y sierra), con crédito en el pie y en `assets/CREDITOS.md`.
  Los cielos (sol, nubes, lluvia y relámpagos) se dibujan con código, no con fotos de otros lugares.

## Movimiento
Entrada suave de cada pantalla, palabras del título que aparecen una por una, cifras que suben al cargar y clima
animado en `<canvas>`. Todo se desactiva con `prefers-reduced-motion`.

## Accesibilidad y proyector
- Texto oscuro sobre tarjetas blancas (contraste alto); texto blanco solo sobre el cielo, con velo oscuro en fotos.
- Botones de al menos 46 px de alto; cifras grandes para leerse a distancia.
- En pantallas de 1400 px o más, la base de la letra sube a 17 px.

## Límites de Streamlit (decisiones conscientes)
- Cada clic recarga la pantalla: la transición se simula con una animación de entrada.
- La portada y el resultado son escenas en iframe (ahí sí corre JavaScript); los botones van encima, fuera del iframe.
- La barra superior de Streamlit Cloud no se puede quitar.
