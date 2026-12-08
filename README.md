# tdl-ximena · Observatorio de clima para eventos al aire libre en Colima

Proyecto Integrador Trusted Data Lab (Ingeniería de Datos, Análisis Estadístico, Calidad en SI).
Equipo: Jaidy Ximena Álvarez Rocha.

**Tablero público:** https://clima-eventos-colima.streamlit.app/ (código en `tablero/app.py`; local: `streamlit run tablero/app.py`)

**Qué observa:** lluvia, temperatura y viento en los 10 municipios de Colima, para que negocios de renta de
mobiliario y organizadores de eventos decidan con anticipación.

## Cómo se ejecuta

```bash
pip install -r requirements.txt
python -m extractores.verificar_robots          # evidencia de robots.txt
python -m extractores.captura --modo historico  # serie historica (primera vez)
python -m extractores.captura --modo incremental
python -m pipeline.verificar_bronce             # comprueba >= 36 meses por municipio
python -m pipeline.ejecutar                     # Bronce -> Plata (Parquet) -> Oro, con puerta de calidad
python -m calidad.iso                           # metricas ISO/IEC 25010 y 25012 (docs/E2/calidad-iso.md)
python -m pytest -q
```

La captura programada corre en GitHub Actions (`.github/workflows/captura.yml`): una captura cada 6 horas, con revisión cada hora para reintentar si GitHub se salta un horario o una corrida falla. El flujo `vigilancia.yml` abre un *issue* si los datos dejan de actualizarse.
Entregas en `docs/E0/` a `docs/E4/` (cada una con su `ENTREGA.md`) y relatorías en `docs/relatoria-E*.md`.
Registros de calidad en `calidad/`.

## Datos y licencia
Fuentes: Open-Meteo (CC BY 4.0), NASA POWER y OpenStreetMap (ODbL). El conjunto publicado (`data/oro/`) es de
licencia abierta **CC BY 4.0** ([data/LICENSE.md](data/LICENSE.md)); su hoja de datos está en
[docs/E3/datasheet.md](docs/E3/datasheet.md).
