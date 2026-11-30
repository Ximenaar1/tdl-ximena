"""Tablero del observatorio · Clima para eventos al aire libre en Colima.

Local:   streamlit run tablero/app.py
Publico: Streamlit Community Cloud (archivo principal: tablero/app.py). Lee los archivos del repositorio, que la
captura y el analisis de GitHub Actions actualizan solos.
"""
import sys
from datetime import date, timedelta
from pathlib import Path

import altair as alt
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from tablero import datos  # noqa: E402

st.set_page_config(page_title="Clima para eventos · Colima", page_icon="⛅", layout="wide")
st.title("⛅ ¿Va a llover en tu evento?")
st.write("Clima para eventos al aire libre en los 10 municipios de Colima: lluvia de esta semana, meses de más "
         "riesgo y diferencias entre costa, valle y sierra.")

siete, captura = datos.pronostico_7_dias()
oro = datos.cargar_oro()
COLOR_RIESGO = alt.Scale(domain=["bajo", "medio", "alto"], range=["#2e7d32", "#f9a825", "#c62828"])
COLOR_ZONA = alt.Scale(domain=["costa", "valle", "sierra"], range=["#1f77b4", "#2ca02c", "#d62728"])

# ---------- 0. Pregunta principal ----------
st.header("📍 ¿Dónde y cuándo es tu evento?")
c1, c2 = st.columns(2)
municipio = c1.selectbox("Municipio", sorted(datos.CLAVE), index=sorted(datos.CLAVE).index("Colima"))
fecha = c2.date_input("Fecha del evento", value=date.today() + timedelta(days=2), min_value=date.today(),
                      format="DD/MM/YYYY")
r = datos.consultar_evento(municipio, fecha, siete, oro)
aviso = {"bajo": st.success, "medio": st.warning, "alto": st.error}.get(r["nivel"], st.info)
aviso(f"**{r['titulo']}**\n\n{r['detalle']}")
if r["fuente"] == "historia":
    st.caption("La fecha está a más de 7 días: la respuesta se basa en lo que pasó ese mes en años anteriores.")

# ---------- 1. Proximos 7 dias ----------
st.header("🗓️ Esta semana")
if siete.empty:
    st.info("Todavía no hay pronóstico de 7 días capturado.")
else:
    st.subheader(datos.resumen_semana(siete))
    st.dataframe(datos.tabla_semaforo(siete), use_container_width=True)
    st.caption("☀️ sin lluvia · 🌦️ lluvia ligera (1 a 9 mm) · 🌧️ moderada (10 a 29 mm) · ⛈️ fuerte (30 mm o más). "
               "Los mm son la altura del agua que se juntaría en una cubeta ese día. "
               f"Pronóstico de Open-Meteo actualizado el {datos.fecha_corta(captura[:10])} a las {captura[11:16]} "
               "(hora UTC).")

# ---------- 2. Pronostico mensual (E1) ----------
st.header("📅 ¿Qué meses llueve más? · municipio de Colima")
pron = datos.pronostico_para_tablero(datos.cargar_pronostico())
pico = pron.loc[pron["pronostico_mm"].idxmax()]
st.write(f"Lluvia esperada en **cada uno de los próximos 12 meses**. El mes más lluvioso será "
         f"**{datos.nombre_mes(pico['mes'])}** (unos {pico['pronostico_mm']:.0f} mm).")
orden_meses = list(pron["Mes"])
barras = alt.Chart(pron).mark_bar().encode(
    x=alt.X("Mes:N", sort=orden_meses, title=None, axis=alt.Axis(labelAngle=0)),
    y=alt.Y("Lluvia esperada (mm):Q", title="lluvia en el mes (mm)"),
    color=alt.Color("riesgo:N", scale=COLOR_RIESGO, title="riesgo para tu evento"),
    tooltip=["Mes", "Lluvia esperada (mm)", "Lo menos que podría llover (mm)", "Lo más que podría llover (mm)"])
st.altair_chart(barras, use_container_width=True)
st.caption("🟢 bajo: menos de 30 mm en el mes · 🟡 medio: 30 a 99 mm · 🔴 alto: 100 mm o más. "
           "En los meses secos puede caer alguna lluvia aislada: para una fecha concreta, revisa \"Esta semana\".")
with st.expander("Ver la tabla y cómo se calculó"):
    st.dataframe(pron[["Mes", "Riesgo para tu evento", "Lluvia esperada (mm)", "Lo menos que podría llover (mm)",
                       "Lo más que podría llover (mm)"]], hide_index=True, use_container_width=True)
    st.write("\"Lo menos\" y \"lo más\" forman el rango donde cae la lluvia real 95 de cada 100 veces. "
             f"El pronóstico lo hace el modelo {pron['modelo'].iloc[0]}, que fue el que menos se equivocó entre 4 "
             "modelos probados con los últimos 12 meses reales.")
    hist = datos.cargar_historia("colima")
    hist = hist[hist["mes_completo"]].tail(36).assign(Mes=lambda d: d["mes"].map(datos.mes_corto))
    st.write("Lluvia que **ya cayó** en Colima en los últimos 3 años:")
    st.altair_chart(alt.Chart(hist).mark_bar(color="#607d8b").encode(
        x=alt.X("Mes:N", sort=list(hist["Mes"]), title=None),
        y=alt.Y("lluvia_total_mm:Q", title="lluvia en el mes (mm)"),
        tooltip=["Mes", "lluvia_total_mm"]), use_container_width=True)

# ---------- 3. Costa, valle y sierra (E3) ----------
st.header("🗺️ Costa, valle y sierra: ¿dónde llueve más?")
perfil = datos.perfil_zonas(oro)
dl = perfil["dias_lluvia_temporada"]
zonas_txt = {
    "sierra": f"Es donde **más llueve**: en temporada de lluvias, unos **{dl['sierra']:.0f} días con lluvia al mes**. "
              f"Menos viento ({perfil.loc['sierra', 'viento_kmh']:.0f} km/h).",
    "costa": f"**Noches más calientes** (unos {perfil.loc['costa', 'noche_c']:.0f} °C, contra "
             f"{perfil.loc['valle', 'noche_c']:.0f} °C en el valle) y **menos días de lluvia** "
             f"({dl['costa']:.0f} al mes en lluvias). Piensa en ventilación y bebidas.",
    "valle": f"**Días más calientes** (unos {perfil.loc['valle', 'dia_c']:.0f} °C de máxima) y **más viento** "
             f"({perfil.loc['valle', 'viento_kmh']:.0f} km/h): amarra bien lonas y toldos. En lluvias, unos "
             f"{dl['valle']:.0f} días con lluvia al mes.",
}
municipios_zona = {z: ", ".join(n for n, zz in datos.ZONA.items() if zz == z) for z in datos.ICONO_ZONA}
for col, zona in zip(st.columns(3), ["sierra", "valle", "costa"]):
    with col.container(border=True):
        st.markdown(f"### {datos.ICONO_ZONA[zona]} {zona.capitalize()}")
        st.caption(municipios_zona[zona])
        st.markdown(zonas_txt[zona])
mz = datos.lluvia_por_mes_zona(oro)
st.write("Días con lluvia en un mes normal, por zona:")
st.altair_chart(alt.Chart(mz).mark_line(point=True).encode(
    x=alt.X("Mes:N", sort=datos.MESES_CORTOS, title=None, axis=alt.Axis(labelAngle=0)),
    y=alt.Y("dias_lluvia:Q", title="días con lluvia en el mes"),
    color=alt.Color("zona:N", scale=COLOR_ZONA), tooltip=["zona", "Mes", "dias_lluvia"]), use_container_width=True)
st.caption("Promedio de 2021 a la fecha. De junio a octubre llueve casi a diario en la sierra; de diciembre a mayo "
           "casi no llueve en ninguna zona.")

with st.expander("Ver análisis estadístico (PCA y MANOVA)"):
    pca = datos.cargar_pca()
    mv = datos.cargar_manova()
    centros = datos.resumen_zonas(pca)
    st.write("Resumimos 7 variables del clima de cada mes (lluvia, días de lluvia, temperaturas, viento, sol y "
             "evaporación) en dos ejes. **Sol y sequedad** (horizontal): a la derecha, meses secos, soleados y con "
             "viento; a la izquierda, meses de lluvia. **Calor y bochorno** (vertical): arriba, noches calientes y "
             "húmedas; abajo, meses frescos.")
    puntos = alt.Chart(pca).mark_circle(size=18, opacity=0.25).encode(
        x=alt.X("PC1:Q", title=f"Sol y sequedad (PC1, {mv['pca_explicada'][0]} %)"),
        y=alt.Y("PC2:Q", title=f"Calor y bochorno (PC2, {mv['pca_explicada'][1]} %)"),
        color=alt.Color("zona:N", scale=COLOR_ZONA), tooltip=["nombre", "mes", "zona"])
    centro = alt.Chart(centros).mark_point(size=120, filled=True, stroke="black").encode(
        x="PC1:Q", y="PC2:Q", color=alt.Color("zona:N", scale=COLOR_ZONA),
        shape=alt.Shape("temporada:N", title="temporada"), tooltip=["nombre", "zona", "temporada", "PC1", "PC2"])
    st.altair_chart(puntos + centro, use_container_width=True)
    st.caption("Cada punto chico es un municipio en un mes; los puntos grandes son el promedio de cada municipio en "
               "secas y en lluvias.")
    p_pillai = mv["manova"]["p_pillai"]
    st.markdown(f"La prueba MANOVA (traza de Pillai = {mv['manova']['pillai']:.2f}, "
                f"p {'< 0.001' if p_pillai < 0.001 else f'= {p_pillai:.3f}'}) indica que costa, valle y sierra "
                "tienen perfiles de clima diferentes considerando las 7 variables juntas. "
                "Detalle: docs/E3/multivariado.md")

# ---------- 4. Por que confiar en estos datos ----------
st.header("✅ ¿Por qué confiar en estos datos?")
ind = datos.indicadores_calidad()
c1, c2, c3 = st.columns(3)
with c1.container(border=True):
    st.markdown(f"### {ind['disponibilidad_desde_correccion']:.0f} de cada 100")
    st.write("veces el clima se descargó bien. Se descarga solo cada 6 horas; si falla, se vuelve a intentar.")
with c2.container(border=True):
    st.markdown(f"### {ind['registros_cuarentena']} datos con errores")
    st.write("Cada dato se revisa antes de mostrarse. Si algo no tiene sentido (por ejemplo, una noche más "
             "caliente que el día), se aparta y no se usa.")
with c3.container(border=True):
    st.markdown(f"### Hasta el {datos.fecha_corta(ind['ultimo_dia_con_dato'])}")
    st.write("datos ya confirmados. La fuente tarda unos días en confirmar el clima de cada día; el pronóstico de "
             "la semana sí es de hoy.")
st.caption(f"{ind['registros_plata']:,} días revisados en 10 municipios desde 2021. Datos de Open-Meteo (CC BY 4.0) "
           "y NASA LaRC POWER · proyecto académico del TecNM Campus Colima · código y evidencia: "
           "github.com/Ximenaar1/tdl-ximena")
