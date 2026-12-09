# Ética de datos · Clima para eventos al aire libre en Colima

## Introducción
Este documento reúne, fuente por fuente, con qué permiso se usan los datos del observatorio, qué reglas de cada
sitio se respetan, qué riesgos de privacidad hay, qué sesgos tienen los datos y qué se hizo para reducirlos.
Retoma y actualiza el análisis de E0 (`docs/E0/propuesta.md`, sección 5.2) y agrega la fuente especializada de E2
y los recursos que usa el tablero. Fecha de esta versión: 30 de noviembre de 2026.

## Principios que sigue el proyecto
1. **Solo datos sin personas.** El observatorio trabaja con variables del clima por coordenada y con lugares
   (no con personas). Ningún archivo del repositorio contiene nombres, teléfonos, correos ni ubicaciones de personas.
2. **Respeto a las reglas de cada sitio.** Antes de cada consulta, el extractor (`extractores/base.py`) lee el
   `robots.txt` y lo guarda como evidencia (`docs/E0/evidencia/`). Si lo prohíbe, la consulta no se hace, salvo
   en las APIs que el docente de Ingeniería de Datos autorizó por escrito (ver 2.1).
3. **Uso moderado.** User-Agent con correo institucional y enlace al repositorio, pausa mínima entre consultas al
   mismo dominio, pocas consultas por corrida, reintentos con espera exponencial ante errores 429 o 5xx.
4. **Trazabilidad.** Cada respuesta se guarda tal como llegó en Bronce, con fuente, URL, fecha de captura, código
   HTTP y huella `sha256`; cada consulta queda en una bitácora (`calidad/bitacora_captura.csv`,
   `calidad/bitacora_geo.csv`). Nada falla en silencio.
5. **Crédito y licencia.** Se cita cada fuente en el tablero y en la documentación, como pide su licencia.

## 1. Base legal
- **Datos personales:** en México, el tratamiento de datos personales por particulares lo regula la Ley Federal de
  Protección de Datos Personales en Posesión de los Particulares. El observatorio no trata datos personales de
  ninguna fuente automática, así que esta ley solo aplica a la entrevista de E0 (ver sección 4).
- **Derechos sobre los datos y contenidos:** se usan solo datos y contenidos publicados con licencias que permiten
  el uso que se les da (CC BY 4.0, ODbL, licencia de Unsplash, datos de NASA de libre uso con cita).
- **Uso académico, no comercial:** el proyecto es una práctica escolar del TecNM Campus Colima. Si se ofreciera
  como servicio de pago, habría que revisar de nuevo las condiciones de Open-Meteo (ver 2.1).

## 2. Fuentes de datos

### 2.1 Open-Meteo (fuente principal)
| Aspecto | Detalle |
|---|---|
| Qué se usa | Histórico diario (`archive-api.open-meteo.com/v1/archive`) y pronóstico de 7 días (`api.open-meteo.com/v1/forecast`) para la coordenada de la cabecera de los 10 municipios |
| Términos de servicio | https://open-meteo.com/en/terms (consultados el 18-nov-2026): la API gratuita es para uso no comercial, con menos de 10,000 llamadas al día. El proyecto hace cerca de 20 consultas por corrida, 4 corridas al día |
| `robots.txt` | Las rutas de la API aparecen como no permitidas (evidencia: `docs/E0/evidencia/robots-*.txt`). Al ser una API REST documentada para acceso programático, el docente de Ingeniería de Datos **autorizó por escrito su uso el 12-nov-2026**, con User-Agent identificado y pausas. La excepción está en `APIS_DOCUMENTADAS` de `extractores/base.py` y se anota en la bitácora de cada consulta |
| Licencia | CC BY 4.0: se cita "Open-Meteo" en el tablero y en la documentación |
| Privacidad | Sin datos de personas |
| Sesgos | Es un modelo de reanálisis con malla de varios kilómetros, no una estación: suaviza la lluvia local y puede subestimar tormentas puntuales y la lluvia de la sierra. Se toma un solo punto por municipio (la cabecera), que no representa todo el territorio de municipios grandes como Manzanillo o Minatitlán |
| Mitigación | Comparación diaria contra NASA POWER (columnas `dif_lluvia_mm` y `dif_tmax_c` en Plata); el tablero explica que es un pronóstico con rango, no una certeza; atípicos marcados, no borrados |

### 2.2 NASA POWER (fuente de comparación)
| Aspecto | Detalle |
|---|---|
| Qué se usa | Datos diarios por punto (`power.larc.nasa.gov/api/temporal/daily/point`): temperatura, lluvia, viento y radiación |
| Términos y cita | https://power.larc.nasa.gov/docs/referencing/ (consultada el 18-nov-2026): se pide citar el proyecto POWER con versión y fecha de acceso |
| `robots.txt` | Igual que Open-Meteo: ruta no permitida para crawlers; incluida en la misma autorización escrita del 12-nov-2026 |
| Licencia | Datos públicos de la NASA, con la cita solicitada |
| Privacidad | Sin datos de personas |
| Sesgos | Malla todavía más gruesa (del orden de medio grado); valores −999 cuando aún no hay dato; usa modelos parecidos a los de Open-Meteo, así que las dos fuentes no son del todo independientes |
| Mitigación | Los −999 se convierten en vacío (nunca en cero); se usa solo para comparar, no como fuente principal |

### 2.3 OpenStreetMap vía Overpass (fuente especializada de E2)
| Aspecto | Detalle |
|---|---|
| Qué se usa | Lugares por municipio: salones y jardines de eventos, centros de convenciones y comunitarios, parques y jardines con nombre, tiendas de artículos para fiestas (`extractores/osm.py`) |
| Política de uso | La instancia pública de Overpass pide un uso moderado. El proyecto hace 10 consultas por semana (una por municipio), con 5 segundos entre consultas y User-Agent identificado (`.github/workflows/geo.yml`) |
| `robots.txt` | `overpass-api.de/robots.txt` contiene `Disallow: /api/` (evidencia: `docs/E0/evidencia/robots-overpass-api.de.txt`). En la primera corrida (30-nov-2026) **el extractor no hizo ninguna consulta** y registró el bloqueo en `calidad/bitacora_geo.csv`. Se redactó la solicitud al docente para extender la autorización del 12-nov a esta API; a la fecha de entrega no hay autorización escrita, por lo que el extractor sigue sin consultarla. **Mientras no haya autorización escrita, no se consulta** |
| Licencia | ODbL 1.0, © colaboradores de OpenStreetMap: el tablero muestra el crédito junto al mapa y en el pie de página |
| Privacidad | Solo lugares. Etiquetas de contacto (teléfono, correo, sitio web) **no pasan a Oro**: se guardan nombre, tipo, coordenadas e identificador OSM (`pipeline/geo.py`) |
| Sesgos | OpenStreetMap lo editan voluntarios: hay más lugares registrados en ciudades (Colima, Villa de Álvarez, Manzanillo) que en municipios rurales; muchos negocios pequeños no aparecen. Un conteo bajo no significa que no haya lugares |
| Mitigación | El tablero lo dice junto al mapa; los lugares sin coordenadas o fuera del estado se apartan en `data/cuarentena/cuarentena_geo.csv` con su motivo |

## 3. Recursos que usa el tablero
| Recurso | Uso | Licencia y cuidado |
|---|---|---|
| Fotos de Unsplash (7) | Fondos de la portada, del resultado y de las zonas | Licencia de Unsplash (uso gratuito, sin permiso previo). Se da crédito a cada autor en el pie y en `tablero/assets/CREDITOS.md`. Sin personas identificables |
| Google Fonts (Instrument Serif, Inter) | Tipografía | Licencia SIL Open Font License |
| Iconos e ilustraciones | Interfaz | Dibujos SVG hechos para el proyecto |

El tablero no pide datos al visitante y no guarda lo que elige (municipio y fecha).

## 4. La entrevista de E0 (único dato de una persona)
- El entrevistado, dueño de un negocio de renta de mobiliario y toldos en Coquimatlán, **autorizó por escrito** el
  uso de sus respuestas en este trabajo escolar.
- En el repositorio no hay su nombre, el del negocio, su teléfono ni capturas del chat: solo el perfil general y
  sus respuestas. Las capturas y el registro de la llamada los conserva la estudiante fuera del repositorio.
- Riesgo residual: en un municipio pequeño el perfil podría ayudar a identificar el negocio. Por eso no se
  agregan más detalles (años exactos, colonia, tamaño de flota).

## 5. Riesgos y sesgos del producto
| Riesgo | Efecto posible | Mitigación |
|---|---|---|
| Confiar de más en el pronóstico | El cliente no prepara toldo y llueve | Riesgo en tres niveles con su explicación, rango del 95 % y aviso de revisar el pronóstico de 7 días antes del evento |
| Pronóstico mensual débil en secas | Rango muy amplio en noviembre a mayo | El tablero lo dice; se recomienda el pronóstico diario para fechas concretas |
| Un punto por municipio | El clima de una localidad lejos de la cabecera puede ser distinto | Documentado aquí y en el diccionario de datos; mejora futura: más puntos por municipio |
| Uso comercial no previsto | Incumplir los términos de Open-Meteo | Revisar el plan comercial antes de cobrar por el servicio |
| Datos de OSM incompletos | Parecer que no hay salones en un municipio | Aviso junto al mapa |

## Conclusión
Las tres fuentes automáticas no contienen datos personales y se usan con su licencia y su crédito. El caso de
`robots.txt` se resolvió con una autorización escrita para Open-Meteo y NASA POWER; para OpenStreetMap el extractor
se detuvo solo y la consulta queda en espera de la misma autorización. Los sesgos principales (resolución espacial
de los modelos, un punto por municipio y cobertura desigual de OSM) están documentados y se le explican al cliente
en el tablero.
