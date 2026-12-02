# Tablero · ¿Va a llover en tu evento?

Página pública del observatorio: https://clima-eventos-colima.streamlit.app/

- `app.py`: arma la experiencia por pantallas (portada animada → ¿dónde? → ¿cuándo? → resultado → tablero completo). Con `?vista=tablero` en la dirección se abre directo el tablero completo.
- `datos.py`: lee los datos que GitHub Actions actualiza y calcula todas las cifras que se muestran.
- `estilo.py`: solo presentación (colores, letras, iconos SVG, ilustraciones y CSS). No calcula cifras.
- `escenas.py`: portada y resultado a pantalla completa (foto de Colima + cielo animado en canvas).
- `DESIGN.md`: sistema de diseño "Cielo vivo" (colores por clima, letras, componentes y reglas).
- `assets/CREDITOS.md`: autor, enlace y licencia de cada foto.
- `../.streamlit/config.toml`: tema oscuro de Streamlit.

## Correrlo en tu computadora
```
pip install -r requirements.txt
streamlit run tablero/app.py
```

## Probar el rediseño sin tocar la página pública
1. El rediseño vive en la rama `rediseno-tablero`.
2. En https://share.streamlit.io elegir **Create app** → repositorio `Ximenaar1/tdl-ximena`, rama
   `rediseno-tablero`, archivo `tablero/app.py`, y una dirección distinta (por ejemplo `clima-colima-rediseno`).
3. Revisar la app de prueba en computadora y celular.

## Pasarlo a la página pública
```
git checkout main
git pull
git merge rediseno-tablero
git push
```
La página pública se actualiza sola en unos minutos. Después se puede borrar la app de prueba en share.streamlit.io.
