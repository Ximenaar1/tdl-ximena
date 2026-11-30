"""Tablero del observatorio · Clima para eventos al aire libre en Colima.

Local:   streamlit run tablero/app.py
Publico: Streamlit Community Cloud (archivo principal: tablero/app.py). Lee los archivos del repositorio, que la
captura y el analisis de GitHub Actions actualizan solos.
"""
import sys
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from tablero import datos  # noqa: E402

st.set_page_config(page_title="Clima para eventos · Colima", layout="wide")
st.title("Clima para eventos al aire libre en Colima")
st.caption("Observatorio Trusted Data Lab · datos de Open-Meteo (CC BY 4.0) y NASA LaRC POWER · "
           "proyecto académico del TecNM Campus Colima")

# ---------- 1. Proximos 7 dias ----------
st.header("Próximos 7 días por municipio")
siete, captura = datos.pronostico_7_dias()
if siete.empty:
    st.info("Todavía no hay pronóstico de 7 días capturado.")
else:
    st.caption(f"Pronóstico de Open-Meteo capturado el {captura[:16].replace('T', ' ')} UTC.")
    tabla = siete.pivot(index="municipio", columns="fecha", values="lluvia_mm").round(1)
    st.write("Lluvia esperada (mm por día). Un día con 1 mm o más se considera día con lluvia.")
    st.dataframe(tabla.style.background_gradient(cmap="Blues", vmin=0, vmax=30).format("{:.1f}"),
                 use_container_width=True)
    fuertes = siete[siete["lluvia_mm"] >= 30]
    if not fuertes.empty:
        dias = ", ".join(sorted(fuertes["fecha"].unique()))
        st.warning(f"Lluvia fuerte esperada (30 mm o más en un día) el {dias} en {fuertes['municipio'].nunique()} "
                   "municipio(s). Para eventos al aire libre en esas fechas conviene confirmar toldos y un plan B.")

# ---------- 2. Pronostico mensual (E1) ----------
st.header("Pronóstico de lluvia mensual · municipio de Colima")
pron = datos.cargar_pronostico()
hist = datos.cargar_historia("colima")
hist = hist[hist["mes_completo"]].tail(36)

for frase in datos.frases_cliente(pron):
    st.markdown(f"- {frase}")

real = pd.DataFrame({"mes": pd.to_datetime(hist["mes"]), "mm": hist["lluvia_total_mm"], "serie": "observado"})
futuro = pron.assign(mes=pd.to_datetime(pron["mes"]))
banda = alt.Chart(futuro).mark_area(opacity=0.25).encode(
    x=alt.X("mes:T", title="mes"), y=alt.Y("minimo_95_mm:Q", title="lluvia mensual (mm)"), y2="maximo_95_mm:Q")
linea_futuro = alt.Chart(futuro).mark_line(point=True).encode(
    x="mes:T", y="pronostico_mm:Q",
    tooltip=[alt.Tooltip("mes:T", format="%Y-%m"), "pronostico_mm", "minimo_95_mm", "maximo_95_mm"])
linea_real = alt.Chart(real).mark_line(color="black").encode(x="mes:T", y="mm:Q",
                                                              tooltip=[alt.Tooltip("mes:T", format="%Y-%m"), "mm"])
st.altair_chart(banda + linea_futuro + linea_real, use_container_width=True)
st.caption(f"Negro: lluvia observada. Línea con puntos: pronóstico; banda: intervalo de predicción del 95 %. "
           f"Modelo: {pron['modelo'].iloc[0]}, elegido por el menor error medio (MAE) en los 12 meses de prueba. "
           "En la temporada seca el intervalo es muy amplio: el pronóstico sirve sobre todo para planear la "
           "temporada de lluvias.")
with st.expander("Ver tabla del pronóstico"):
    st.dataframe(pron[["mes", "pronostico_mm", "minimo_95_mm", "maximo_95_mm"]], use_container_width=True)

# ---------- 3. Perfiles climaticos por zona (E3) ----------
st.header("¿Qué tan distinto es el clima de costa, valle y sierra?")
pca = datos.cargar_pca()
mv = datos.cargar_manova()
centros = datos.resumen_zonas(pca)
st.write("Resumimos 7 variables del clima de cada mes (lluvia, días de lluvia, temperaturas, viento, sol y "
         "evaporación) en dos ejes. **Sol y sequedad** (horizontal): a la derecha, meses secos, soleados y con "
         "viento; a la izquierda, meses de lluvia. **Calor y bochorno** (vertical): arriba, noches calientes y "
         "húmedas; abajo, meses frescos.")
colores = alt.Scale(domain=["costa", "valle", "sierra"], range=["#1f77b4", "#2ca02c", "#d62728"])
puntos = alt.Chart(pca).mark_circle(size=18, opacity=0.25).encode(
    x=alt.X("PC1:Q", title=f"Sol y sequedad (PC1, {mv['pca_explicada'][0]} %)"),
    y=alt.Y("PC2:Q", title=f"Calor y bochorno (PC2, {mv['pca_explicada'][1]} %)"),
    color=alt.Color("zona:N", scale=colores), tooltip=["nombre", "mes", "zona"])
centro = alt.Chart(centros).mark_point(size=120, filled=True, stroke="black").encode(
    x="PC1:Q", y="PC2:Q", color=alt.Color("zona:N", scale=colores),
    shape=alt.Shape("temporada:N", title="temporada"), tooltip=["nombre", "zona", "temporada", "PC1", "PC2"])
st.altair_chart(puntos + centro, use_container_width=True)
st.caption("Cada punto chico es un municipio en un mes; los puntos grandes son el promedio de cada municipio en "
           "secas y en lluvias. En lluvias la sierra queda más a la izquierda (la más lluviosa) y la costa más "
           "arriba (noches más calientes).")
p_pillai = mv["manova"]["p_pillai"]
st.markdown(f"- **¿Las zonas son realmente distintas?** Sí: la prueba MANOVA (traza de Pillai = "
            f"{mv['manova']['pillai']:.2f}, p {'< 0.001' if p_pillai < 0.001 else f'= {p_pillai:.3f}'}) indica "
            "que costa, valle y sierra tienen perfiles de clima diferentes considerando las 7 variables juntas.")
st.markdown("- **Qué cambia más:** la temperatura mínima (la costa tiene noches unos 3 °C más calientes), el viento "
            "(menor en la sierra) y los días con lluvia (más en la sierra). La lluvia total del mes no difiere "
            "tanto entre zonas como el número de días con lluvia.")
st.caption("Detalle del análisis: docs/E3/multivariado.md")

# ---------- 4. Por que confiar en estos datos ----------
st.header("¿Por qué confiar en estos datos?")
ind = datos.indicadores_calidad()
c1, c2, c3 = st.columns(3)
c1.metric("Disponibilidad de la captura", f"{ind['disponibilidad_desde_correccion']} %",
          help="Desde la corrección del 14-nov-2026 (ver docs/E1/fiabilidad.md)")
c2.metric("Registros rechazados por la puerta de calidad", ind["registros_cuarentena"],
          help="Se guardan en data/cuarentena con su motivo; nunca se borran en silencio")
c3.metric("Último día con dato consolidado", ind["ultimo_dia_con_dato"])
st.caption(f"{ind['registros_plata']:,} días-municipio validados en la capa Plata. Código y evidencia: "
           "github.com/Ximenaar1/tdl-ximena")
