# Cierre de auditoría · Observatorio de clima para eventos al aire libre en Colima

## Introducción
Este documento da seguimiento a cada hallazgo de la auditoría de E2 ([auditoria.md](../E2/auditoria.md)): qué acción
se tomó, con qué evidencia se comprueba y en qué estado queda. Un hallazgo se considera **cerrado** solo cuando hay
evidencia verificable en el repositorio de que la causa se corrigió; si la acción ya se aplicó pero su efecto todavía
no puede medirse, queda **en verificación**.

**Fecha de corte:** 6 de diciembre de 2026.

## Seguimiento de hallazgos
| ID | Severidad | Acción tomada | Evidencia | Estado |
|---|---|---|---|---|
| H-01 | Mayor | La propuesta de E1 (AC-03: pasar el cron a cada 12 h) **no se aplicó**, porque reduce a la mitad las oportunidades de captura. En su lugar (7-dic): (1) el flujo `captura` se despierta **cada hora** y solo captura si la última corrida falló o si la última exitosa tiene más de 5.5 h, así que un horario omitido o una falla se recuperan en una hora y no en seis; (2) el flujo `vigilancia` abre un *issue* si pasan 24 h sin captura exitosa; (3) la métrica del cron se cambió a "ventanas de 6 h con al menos una captura", que no pasa de 100 % con los reintentos | `.github/workflows/captura.yml`, `.github/workflows/vigilancia.yml`, `calidad/vigilancia.py` · pruebas `tests/test_vigilancia.py` · `docs/E2/calidad-iso.md` (Fiabilidad) | **En verificación.** Al 6-dic la disponibilidad de 14 días es 83.3 % (meta 95 %); el efecto del cambio se medirá con 14 días de corridas nuevas |
| H-02 | Mayor | Pase de reintento dentro de la misma corrida: el primer intento fallido queda en la bitácora como `reintento` y se pide una vez más al final, después de 60 s; solo si vuelve a fallar cuenta como `error` | `extractores/captura.py` (`ejecutar`, `_pedir`) · pruebas `test_una_falla_pasajera_se_recupera_con_el_reintento` y `test_un_fallo_se_registra_y_no_detiene_la_captura` · `calidad/fiabilidad.py` excluye las filas `reintento` | **En verificación:** el código y sus pruebas están en el repositorio; el efecto sobre el MTTR se verá en las corridas siguientes |
| H-03 | Mayor | El extractor no consulta Overpass mientras su `robots.txt` lo prohíba; se redactó la solicitud de autorización al docente | `calidad/bitacora_geo.csv` · `docs/etica-datos.md` §2.3 | **Abierto:** sin autorización escrita a la fecha de entrega |
| H-04 | Mayor | Escape CSS `\3C integer\3E` en lugar de `<integer>` y prueba automática que impide volver a escribir `<` dentro del bloque de estilos | Commit `4493e76` · `tests/test_estilo.py::test_css_sin_signo_menor_que` · defecto 13 | **Cerrado** |
| H-05 | Menor | Grupo de concurrencia propio para `experimento`, `geo` y `optimizacion` | Commit `4493e76` · `.github/workflows/*.yml` (`concurrency.group`) · defecto 12 | **Cerrado** |
| H-06 | Menor | Fotos de las zonas como etiquetas `<img>` | Commit `4410ba1` · defecto 10 | **Cerrado** |
| H-07 | Menor | `importlib.reload` de los módulos propios del tablero en cada ejecución | Commit `b6fd406` · `tablero/app.py` · defecto 11 | **Cerrado** |
| H-08 | Menor | Pruebas nuevas: reintento de la captura, Plata en Parquet, las 7 reglas de la puerta de calidad con datos malos a propósito, modelos de referencia del pronóstico, vigilancia y generadores de reportes de calidad (de 51 a 80 pruebas) | `tests/` · `docs/E1/seguridad/cobertura.txt` (corrida `seguridad` del 8-dic) | **Cerrado:** la cobertura subió de 61 % a **67 %**. Al agregar el código de E2 y E3 sin pruebas había bajado a 54 % (corrida del 8-dic, 04:37); las pruebas nuevas lo corrigieron |
| H-09 | Menor | Se registraron como defectos 10 a 14 los problemas documentados después del 24-nov y se agregaron las horas del 30-nov al 8-dic, **estimadas después** a partir de los commits (unas 15 h); los minutos de corrección de esos defectos no se registraron | `calidad/defectos-ximena.csv` · `calidad/tiempo-ximena.csv` | **Aceptado:** se completó con estimaciones declaradas como tales; no se puede recuperar el registro en el momento |
| H-10 | Menor | No aplica: la estudiante no cursa la materia con la docente que asignó la auditoría cruzada; la autoauditoría queda como complemento | `docs/E2/auditoria.md` | **No aplica** |
| H-11 | Menor | Entrega de E2, E3 y E4 con el plazo adicional otorgado | Fechas de las etiquetas | **Aceptado:** no se puede corregir después del hecho |

## Resumen
| Estado | Críticos | Mayores | Menores |
|---|---|---|---|
| Cerrado | 0 | 1 (H-04) | 4 (H-05, H-06, H-07, H-08) |
| En verificación | 0 | 2 (H-01, H-02) | 0 |
| Abierto, aceptado o no aplica | 0 | 1 (H-03) | 3 (H-09, H-10, H-11) |

**Ningún hallazgo crítico abierto**, que es la condición de la rúbrica para cerrar la auditoría. El único mayor abierto
(H-03) depende de un factor externo al código: la autorización para la API de Overpass.

## Conclusión
La auditoría corrigió los defectos del tablero y de los flujos con evidencia y con pruebas que evitan que regresen. Lo
que sigue abierto se declara tal cual: la fiabilidad de la captura no llega a la meta y ese es el motivo principal por
el que el proyecto no cumple todos los umbrales del Sello TDL ([sello-tdl.md](sello-tdl.md)).
