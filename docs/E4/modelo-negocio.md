# Modelo de negocio · Observatorio de clima para eventos al aire libre en Colima

## Introducción
Este documento responde cuatro preguntas: quién pagaría por el observatorio, cuánto, por qué y cuánto cuesta
operarlo. El único dato de mercado medido es la entrevista de E0 con un proveedor de toldos y mobiliario de
Coquimatlán; todo lo demás se marca como **supuesto** para que se pueda validar después.

## 1. Quién paga
| Segmento | Qué problema tiene | Evidencia |
|---|---|---|
| **Rentadoras de toldos, mobiliario y brincolines** (cliente principal) | Instalan un día antes; si llueve o cambia el pronóstico pierden conformidad del cliente, dinero y logística | Entrevista de E0: usa Google y quiere algo "más preciso"; pagaría **mínimo $199 al mes** |
| Organizadores de bodas y salones de eventos | Elegir fecha y lugar; vender el plan B a sus clientes | Supuesto, no entrevistado |
| Ayuntamientos y escuelas (eventos cívicos y ferias) | Programar eventos públicos al aire libre | Supuesto, no entrevistado |

## 2. Qué se vende (propuesta de valor)
"Saber qué tan probable es la lluvia en tu municipio, para tu fecha, antes de comprometer toldos y personal."
- **Plan Básico** (tablero público, gratis): promedios por mes y zona, pronóstico de 7 días. Atrae usuarios.
- **Plan Proveedor** (suscripción): reporte mensual de temporada por municipio, alerta por WhatsApp o correo cuando
  el pronóstico de los próximos días cambia para las fechas que el negocio tiene apartadas, y un calendario de
  riesgo para cotizar.
- **Servicios por proyecto:** reporte para una boda o feria concreta; consultoría de calidad de datos (auditoría
  ISO/IEC 25012) para otros observatorios.

## 3. Cuánto cobrar
| Concepto | Precio | Base |
|---|---|---|
| Plan Proveedor | **$199 MXN al mes** (o $1,990 al año, dos meses gratis) | Disposición a pagar declarada por el cliente entrevistado |
| Reporte por evento | $150 a $300 MXN | Supuesto: menos que el costo de un toldo extra |
| Consultoría de calidad de datos | Por cotización | Supuesto |

Se empieza en el precio que el cliente dijo, no más alto, porque es el único dato real; subirlo exige más entrevistas.

## 4. Cuánto cuesta operarlo
| Rubro | Costo mensual actual | Al ofrecerlo como servicio |
|---|---|---|
| Captura y procesamiento (GitHub Actions, repositorio público) | $0 | $0 mientras el repositorio sea público |
| Tablero (Streamlit Community Cloud) | $0 | Supuesto: hosting de pago de bajo costo si se necesita más confiabilidad |
| Datos (Open-Meteo, NASA POWER) | $0 (uso no comercial) | **Open-Meteo pide un plan de pago para uso comercial:** hay que revisar su precio vigente antes de cobrar |
| Alertas por WhatsApp o correo | No existe | Supuesto: proveedor de mensajería con costo por mensaje |
| Dominio | No existe | Supuesto: costo anual bajo |
| Tiempo de operación (revisar corridas, responder clientes) | Tiempo de la autora | Supuesto: pocas horas a la semana |

**Punto de equilibrio:** pendiente de cotizar la licencia comercial de Open-Meteo, el hosting y la mensajería; no se calculó para no usar costos inventados.
La fórmula es: clientes necesarios = costo mensual total ÷ $199.

## 5. Riesgos
- **Disposición a pagar con una sola entrevista:** puede no representar al mercado. Siguiente paso: 5 entrevistas
  más con rentadoras de los otros municipios.
- **Competencia gratuita:** Google y las aplicaciones del clima. La diferencia del observatorio es estar hecho por
  municipio de Colima y para la decisión del negocio (toldo sí o no, temporada, precio), no el dato del clima en sí.
- **Confiabilidad:** la disponibilidad medida (83.3 %) no alcanza para vender alertas; antes de cobrar hay que pasar
  la captura a un servicio con horarios garantizados.
- **Licencia de datos:** usar Open-Meteo con fines comerciales exige su plan comercial.

## Conclusión
El modelo más realista es una **suscripción de $199 al mes para rentadoras**, con el tablero gratis como escaparate.
Operar el prototipo cuesta $0 hoy **porque es un uso escolar y no comercial**; venderlo implica tres costos nuevos: la licencia comercial de los datos, un
hosting confiable y la mensajería de alertas. Antes de invertir en ellos hay que validar el precio con más clientes.

## Referencias
- Entrevista con proveedor de mobiliario y toldos de Coquimatlán, 17, 18 y 24 de noviembre de 2026
  (`docs/E0/propuesta.md` §3).
- Open-Meteo. *Pricing* y *Terms*. https://open-meteo.com/en/pricing
