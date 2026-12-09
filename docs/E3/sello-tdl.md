# Solicitud del Sello TDL · Observatorio de clima para eventos al aire libre en Colima

**Solicitante:** Jaidy Ximena Álvarez Rocha (equipo de una persona) · **Repositorio:**
https://github.com/Ximenaar1/tdl-ximena · **Tablero:** https://clima-eventos-colima.streamlit.app/ ·
**Fecha de medición:** 6 de diciembre de 2026.

## Introducción
El Sello TDL certifica que un observatorio cumple seis umbrales mínimos de calidad. Esta solicitud presenta la
medición de cada umbral con su evidencia. **El observatorio cumple 5 de los 6 umbrales;** no cumple la disponibilidad
de la captura. Se presenta la solicitud de todos modos, declarando el incumplimiento y su plan de corrección, para que
la evaluadora decida con la información completa.

## Umbrales
| Umbral | Mínimo | Medido | Evidencia | ¿Cumple? |
|---|---|---|---|---|
| Disponibilidad de la captura en los últimos 14 días | ≥ 95 % | **83.3 %** (22 de 25 corridas exitosas; MTBF 90.2 h, MTTR 18.1 h, 3 fallas) | [calidad-iso.md](../E2/calidad-iso.md) (Fiabilidad), `calidad/bitacora_captura.csv`, `calidad/fiabilidad.py` | **No** |
| Completitud de Oro (ISO/IEC 25012) | ≥ 95 % | **100 %** (700 de 700 municipio-mes, ene-2021 a oct-2026) | [calidad-iso.md §2](../E2/calidad-iso.md) | Sí |
| Cobertura de pruebas | ≥ 60 % | **67 %** con 80 pruebas (corrida del flujo `seguridad`, 8-dic) | `docs/E1/seguridad/cobertura.txt` | Sí |
| Secretos expuestos | 0 | **0** en todo el historial (gitleaks) | `docs/E1/seguridad/README.md`, flujo `seguridad.yml` | Sí |
| Hallazgos críticos abiertos | 0 | **0** | [cierre-auditoria.md](cierre-auditoria.md) | Sí |
| Reproducibilidad (un tercero clona y obtiene lo mismo) | Sí | Pronóstico con resultados idénticos en dos corridas (`analisis` #3 y #4); experimento repetido el 6-dic con la misma combinación óptima; versiones exactas de las librerías numéricas; instrucciones en `README.md` | [pronostico.md](../E1/pronostico.md) §6, [experimento.md](../E2/experimento.md), `requirements.txt` | Sí |

## Sobre el umbral que no se cumple
- **Causa:** en esos 14 días solo 25 de 57 ventanas de 6 h tuvieron una captura (43.9 %), porque GitHub Actions se saltó horarios del cron; además, en tres
  corridas, una sola petición fallida del servicio externo volvió fallida toda la corrida; como la siguiente corrida
  llegaba horas después, el tiempo de reparación promedio fue de 18.1 h.
- **Acciones ya aplicadas:** (1) pase de reintento dentro de la misma corrida (H-02); (2) desde el 7-dic el flujo de
  captura se despierta cada hora y reintenta a la hora siguiente si GitHub se saltó un horario o la corrida falló,
  en lugar de esperar seis horas; (3) alerta automática por *issue* si pasan 24 h sin captura (H-01,
  [cierre-auditoria.md](cierre-auditoria.md)). Las tres atacan el MTTR (18.1 h), que es lo que más baja la disponibilidad.
- **Cómo se verificará:** volver a correr `python -m calidad.iso` después de 14 días de corridas con el reintento.
- **Lo que el proyecto no controla:** cuántos horarios del cron ejecuta GitHub en su plan gratuito.

## Solicitud
Solicito la evaluación del Sello TDL para este observatorio con la medición anterior. Reconozco que, con los umbrales
como están escritos, la disponibilidad impide otorgarlo en esta fecha; pido que se considere la evidencia de las otras
cinco condiciones y la corrección aplicada a la sexta.

**Jaidy Ximena Álvarez Rocha** · 8 de diciembre de 2026
