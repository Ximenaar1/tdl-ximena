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
| H-01 | Mayor | La propuesta de E1 (AC-03: pasar el cron a cada 12 h) **no se aplicó**, porque reduce a la mitad las oportunidades de captura y no evita que GitHub omita horarios. En su lugar se reduce el daño de cada corrida fallida con la acción de H-02 y se reportan las dos lecturas de disponibilidad | `docs/E2/calidad-iso.md` (Fiabilidad) · `calidad/fiabilidad.py` | **Abierto.** La disponibilidad de 14 días (83.3 %) no cumple la meta de 95 % |
| H-02 | Mayor | Pase de reintento dentro de la misma corrida: el primer intento fallido queda en la bitácora como `reintento` y se pide una vez más al final, después de 60 s; solo si vuelve a fallar cuenta como `error` | `extractores/captura.py` (`ejecutar`, `_pedir`) · pruebas `test_una_falla_pasajera_se_recupera_con_el_reintento` y `test_un_fallo_se_registra_y_no_detiene_la_captura` · `calidad/fiabilidad.py` excluye las filas `reintento` | **En verificación:** el código y sus pruebas están en el repositorio; el efecto sobre el MTTR se verá en las corridas siguientes |
| H-03 | Mayor | El extractor no consulta Overpass mientras su `robots.txt` lo prohíba; se redactó la solicitud de autorización al docente | `calidad/bitacora_geo.csv` · `docs/etica-datos.md` §2.3 | **Abierto** `[CONFIRMAR: respuesta del Ing. Román]` |
| H-04 | Mayor | Escape CSS `\3C integer\3E` en lugar de `<integer>` y prueba automática que impide volver a escribir `<` dentro del bloque de estilos | Commit `4493e76` · `tests/test_estilo.py::test_css_sin_signo_menor_que` · defecto 13 | **Cerrado** |
| H-05 | Menor | Grupo de concurrencia propio para `experimento`, `geo` y `optimizacion` | Commit `4493e76` · `.github/workflows/*.yml` (`concurrency.group`) · defecto 12 | **Cerrado** |
| H-06 | Menor | Fotos de las zonas como etiquetas `<img>` | Commit `4410ba1` · defecto 10 | **Cerrado** |
| H-07 | Menor | `importlib.reload` de los módulos propios del tablero en cada ejecución | Commit `b6fd406` · `tablero/app.py` · defecto 11 | **Cerrado** |
| H-08 | Menor | Pruebas nuevas para el pase de reintento y el guardado de Plata en Parquet | `tests/test_captura.py` · `tests/test_optimizacion.py` · `docs/E1/seguridad/cobertura.txt` (se regenera en el flujo `seguridad`) | **Abierto:** la cobertura sigue cerca del umbral de 60 %; `laboratorio/` tiene la menor cobertura |
| H-09 | Menor | Se registraron como defectos 10 a 14 los problemas documentados después del 24-nov; faltan sus minutos y las horas de trabajo | `calidad/defectos-ximena.csv` · `calidad/tiempo-ximena.csv` | **Abierto** `[COMPLETAR: horas y minutos reales de la estudiante]` |
| H-10 | Mayor | Autoauditoría documentada; auditoría con otro equipo pendiente de la indicación de la docente | `docs/E2/auditoria.md` | **Abierto** `[COMPLETAR según la indicación de la Mtra. Isis]` |
| H-11 | Menor | Entrega de E2, E3 y E4 con el plazo adicional otorgado | Fechas de las etiquetas | **Aceptado:** no se puede corregir después del hecho |

## Resumen
| Estado | Críticos | Mayores | Menores |
|---|---|---|---|
| Cerrado | 0 | 1 (H-04) | 3 (H-05, H-06, H-07) |
| En verificación | 0 | 1 (H-02) | 0 |
| Abierto o aceptado | 0 | 3 (H-01, H-03, H-10) | 3 (H-08, H-09, H-11) |

**Ningún hallazgo crítico abierto**, que es la condición de la rúbrica para cerrar la auditoría. Los mayores abiertos
dependen de factores externos al código (el calendario de GitHub, una autorización y una indicación docente).

## Conclusión
La auditoría corrigió los defectos del tablero y de los flujos con evidencia y con pruebas que evitan que regresen. Lo
que sigue abierto se declara tal cual: la fiabilidad de la captura no llega a la meta y ese es el motivo principal por
el que el proyecto no cumple todos los umbrales del Sello TDL ([sello-tdl.md](sello-tdl.md)).
