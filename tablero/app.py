"""Tablero del observatorio · Clima para eventos al aire libre en Colima.

Local:   streamlit run tablero/app.py
Publico: Streamlit Community Cloud (archivo principal: tablero/app.py). Lee los archivos del repositorio, que la
captura y el analisis de GitHub Actions actualizan solos.
Las cifras salen de tablero/datos.py; tablero/estilo.py solo da la presentacion.
"""
import importlib
import sys
from datetime import date, timedelta
from pathlib import Path

import altair as alt
import streamlit as st
import streamlit.components.v1 as components

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from tablero import datos, escenas, estilo  # noqa: E402

# Streamlit Cloud vuelve a correr app.py en cada cambio pero conserva los modulos ya importados:
# se recargan para que un git push no deje mezcladas versiones viejas y nuevas.
for _modulo in (datos, estilo, escenas):
    importlib.reload(_modulo)

st.set_page_config(page_title="¿Va a llover en tu evento? · Colima", page_icon=":material/rainy:", layout="wide",
                   initial_sidebar_state="collapsed")
st.html(estilo.css() + estilo.css_pantallas())


# ---------- Lecturas (en cache: los archivos cambian cuando GitHub Actions actualiza el repositorio) ----------
@st.cache_data(ttl=900, show_spinner=False)
def leer():
    siete, captura = datos.pronostico_7_dias()
    pca = datos.cargar_pca()
    return {"siete": siete, "captura": captura, "oro": datos.cargar_oro(),
            "pron": datos.pronostico_para_tablero(datos.cargar_pronostico()),
            "hist": datos.cargar_historia("colima"), "pca": pca, "centros": datos.resumen_zonas(pca),
            "mv": datos.cargar_manova(), "ind": datos.indicadores_calidad()}


d = leer()
siete, oro, pron, ind = d["siete"], d["oro"], d["pron"], d["ind"]
NIVELES, ZONAS = ["bajo", "medio", "alto"], ["costa", "valle", "sierra"]
ESCALA_RIESGO = alt.Scale(domain=NIVELES, range=[estilo.COLOR[k] for k in NIVELES])
ESCALA_ZONA = alt.Scale(domain=ZONAS, range=[estilo.COLOR[k] for k in ZONAS])

# ---------- Navegacion entre pantallas ----------
PANTALLAS = ["portada", "donde", "cuando", "resultado", "tablero"]
estado = st.session_state
if "pantalla" not in estado:
    estado.pantalla = "tablero" if st.query_params.get("vista") == "tablero" else "portada"
    estado.municipio, estado.fecha = "Colima", date.today() + timedelta(days=2)


def ir(pantalla, **valores):
    for k, v in valores.items():
        estado[k] = v
    estado.pantalla = pantalla


def pantalla_portada():
    with st.container(key="escena_portada"):
        components.html(escenas.portada(), height=760)
    with st.container(key="cta"):
        st.button("Descúbrelo", on_click=ir, args=("donde",))
    with st.container(key="saltar"):
        st.button("Ver el tablero completo", on_click=ir, args=("tablero",))


FRASE_ZONA = {"sierra": "La zona donde más llueve en temporada de lluvias.",
              "valle": "Días más calientes y con más viento.",
              "costa": "Noches más calientes y menos días de lluvia."}


def pantalla_donde():
    st.html(estilo.encabezado_paso(1, 2, "¿Dónde será tu evento?", "Elige el municipio. Cada zona de Colima tiene "
                                   "su propio clima."))
    for zona in ZONAS[::-1]:  # sierra, valle, costa
        nombres = [n for n, z in datos.ZONA.items() if z == zona]
        st.html(estilo.grupo_zona(zona, f"{len(nombres)} municipios", escenas.url_foto(zona, 1400),
                                  FRASE_ZONA[zona]))
        columnas = st.columns(min(len(nombres), 5))
        for i, nombre in enumerate(sorted(nombres)):
            columnas[i % len(columnas)].button(nombre, key=f"mun_{datos.CLAVE[nombre]}", on_click=ir,
                                               args=("cuando",), kwargs={"municipio": nombre},
                                               use_container_width=True)
    with st.container(key="volver_donde"):
        st.button("← Volver al inicio", on_click=ir, args=("portada",))


def pantalla_cuando():
    st.html(estilo.encabezado_paso(2, 2, f"¿Cuándo es tu evento en {estado.municipio}?",
                                   "Elige una opción rápida o una fecha exacta."))
    hoy = date.today()
    sabado = hoy + timedelta(days=(5 - hoy.weekday()) % 7 or 7)
    rapidas = [("Mañana", hoy + timedelta(days=1)), ("Este sábado", sabado),
               ("En 2 semanas", hoy + timedelta(days=14)), ("En 1 mes", hoy + timedelta(days=30)),
               ("En 3 meses", hoy + timedelta(days=91))]
    columnas = st.columns(len(rapidas))
    for col, (texto, f) in zip(columnas, rapidas):
        col.button(f"{texto} · {datos.fecha_corta(f)}", key=f"cuando_{texto}", on_click=ir,
                   args=("resultado",), kwargs={"fecha": f}, use_container_width=True)
    st.write("")
    c1, c2 = st.columns([2, 1], vertical_alignment="bottom")
    exacta = c1.date_input("O elige la fecha exacta", value=estado.fecha, min_value=hoy, format="DD/MM/YYYY")
    with c2:
        st.button("Ver mi resultado", key="ver_resultado", on_click=ir, args=("resultado",),
                  kwargs={"fecha": exacta}, use_container_width=True)
    with st.container(key="volver_cuando"):
        st.button("← Cambiar municipio", on_click=ir, args=("donde",))


def pantalla_resultado():
    r = datos.consultar_evento(estado.municipio, estado.fecha, siete, oro)
    base = ("Basado en el pronóstico de los próximos 7 días (Open-Meteo)." if r["fuente"] == "pronóstico" else
            "La fecha está a más de 7 días: basado en lo que pasó ese mes en años anteriores." if r["fuente"] else "")
    lugar = f"{estado.municipio} · {datos.fecha_corta(estado.fecha)} {estado.fecha.year}"
    with st.container(key=f"escena_resultado_{r['nivel']}"):
        components.html(escenas.resultado(r["nivel"], estilo.sin_emoji(r["detalle"]), lugar, base), height=760)
    with st.container(key="acciones"):
        c1, c2, c3 = st.columns(3)
        c1.button("Probar otra fecha", key="volver_fecha", on_click=ir, args=("cuando",), use_container_width=True)
        c2.button("Otro municipio", key="volver_mun", on_click=ir, args=("donde",), use_container_width=True)
        c3.button("Ver tablero completo", key="ver_tablero", on_click=ir, args=("tablero",),
                  use_container_width=True)
    semana = siete[siete["municipio"] == estado.municipio].sort_values("fecha") if not siete.empty else siete
    if len(semana):
        st.html(estilo.titulo_seccion("calendario", f"Los próximos 7 días en {estado.municipio}"))
        tarjetas = [{"nombre": datos.fecha_corta(f).split(" ", 1)[0], "fecha": datos.fecha_corta(f).split(" ", 1)[1],
                     "mm": float(mm), "tmax": float(t)}
                    for f, mm, t in zip(semana["fecha"], semana["lluvia_mm"], semana["tmax_c"])]
        st.html(estilo.tarjetas_semana(tarjetas) + estilo.leyenda_lluvia())


def pantalla_tablero():
    with st.container(key="volver_tablero"):
        st.button("← Inicio", on_click=ir, args=("portada",))
    # ---------- 1. Encabezado y buscador ----------
    st.html(estilo.hero("¿Va a llover en tu evento?",
                        "El clima de los 10 municipios de Colima, pensado para quien renta toldos y mobiliario u "
                        "organiza eventos al aire libre: lluvia de la semana, meses de más riesgo y diferencias entre "
                        "costa, valle y sierra."))

    with st.container(key="buscador"):
        c1, c2 = st.columns(2)
        nombres = sorted(datos.CLAVE)
        municipio = c1.selectbox("Municipio del evento", nombres, index=nombres.index(estado.municipio))
        fecha = c2.date_input("Fecha del evento", value=max(estado.fecha, date.today()), min_value=date.today(),
                              format="DD/MM/YYYY")
        r = datos.consultar_evento(municipio, fecha, siete, oro)
        nota = ("La fecha está a más de 7 días: la respuesta se basa en lo que pasó ese mes en años anteriores."
                if r["fuente"] == "historia" else "Respuesta basada en el pronóstico de los próximos 7 días.")
        st.html(estilo.tarjeta_resultado(r["nivel"], r["titulo"], r["detalle"], nota if r["fuente"] else ""))

    # ---------- 2. Esta semana ----------
    with st.container(key="sec_semana"):
        st.html(estilo.titulo_seccion("calendario", f"Esta semana en {municipio}",
                                      "Lluvia esperada cada día. Los <b>mm</b> son la altura del agua que se juntaría en "
                                      "una cubeta ese día."))
        if siete.empty:
            st.info("Todavía no hay pronóstico de 7 días capturado.")
        else:
            fuertes = siete[siete["lluvia_mm"] >= 30]
            if fuertes.empty:
                st.html(estilo.aviso(datos.resumen_semana(siete), tipo="calma"))
            else:
                dias_f = ", ".join(datos.fecha_corta(f) for f in sorted(fuertes["fecha"].unique()))
                st.html(estilo.aviso(f"<b>Lluvia fuerte esperada</b> (30 mm o más en un día) el {dias_f} en "
                                     f"{fuertes['municipio'].nunique()} municipio(s). Confirma toldos y un plan B."))
            semana = siete[siete["municipio"] == municipio].sort_values("fecha")
            tarjetas = [{"nombre": datos.fecha_corta(f).split(" ", 1)[0], "fecha": datos.fecha_corta(f).split(" ", 1)[1],
                         "mm": float(mm), "tmax": float(t)}
                        for f, mm, t in zip(semana["fecha"], semana["lluvia_mm"], semana["tmax_c"])]
            st.html(estilo.tarjetas_semana(tarjetas) + estilo.leyenda_lluvia())
            with st.expander("Ver los 10 municipios"):
                tabla = siete.assign(dia=siete["fecha"].map(datos.fecha_corta))
                orden = [datos.fecha_corta(f) for f in sorted(siete["fecha"].unique())]
                tabla = tabla.pivot(index="municipio", columns="dia", values="lluvia_mm")[orden]
                st.dataframe(tabla, use_container_width=True,
                             column_config={c: st.column_config.NumberColumn(c, format="%.0f mm") for c in orden})
            captura = d["captura"]
            st.caption(f"Pronóstico de Open-Meteo actualizado el {datos.fecha_corta(captura[:10])} a las "
                       f"{captura[11:16]} (hora UTC).")

    # ---------- 3. ¿Que meses llueve mas? ----------
    with st.container(key="sec_meses"):
        pico = pron.loc[pron["pronostico_mm"].idxmax()]
        st.html(estilo.titulo_seccion(
            "barras", "¿Qué meses llueve más?",
            f"Lluvia esperada en cada uno de los próximos 12 meses en el municipio de Colima. El mes más lluvioso será "
            f"<b>{datos.nombre_mes(pico['mes'])}</b>, con unos <b>{pico['pronostico_mm']:.0f} mm</b>. "
            "Pasa el cursor sobre una barra para ver el rango probable."))
        graf = pron[["Mes", "riesgo", "pronostico_mm", "minimo_95_mm", "maximo_95_mm"]].copy()
        graf["rango"] = graf["minimo_95_mm"].round(0).astype(int).astype(str) + " a " + \
            graf["maximo_95_mm"].round(0).astype(int).astype(str) + " mm"
        orden_meses = list(graf["Mes"])
        tope = float(graf["pronostico_mm"].max()) * 1.25
        eje_y = alt.Scale(domain=[0, tope], nice=False)
        foco = alt.selection_point(on="mouseover", clear="mouseout", fields=["Mes"], empty=False)
        base = alt.Chart(graf).encode(x=alt.X("Mes:N", sort=orden_meses, title=None,
                                              axis=alt.Axis(labelAngle=0, labelOverlap=False)))
        tooltip = [alt.Tooltip("Mes:N", title="Mes"),
                   alt.Tooltip("pronostico_mm:Q", title="Lluvia esperada (mm)", format=".0f"),
                   alt.Tooltip("rango:N", title="Rango probable (95 %)"),
                   alt.Tooltip("riesgo:N", title="Riesgo para tu evento")]
        barras = base.mark_bar(cornerRadiusTopLeft=7, cornerRadiusTopRight=7).encode(
            y=alt.Y("pronostico_mm:Q", scale=eje_y, title="lluvia en el mes (mm)"),
            color=alt.Color("riesgo:N", scale=ESCALA_RIESGO, title="Riesgo para tu evento"),
            opacity=alt.condition(foco, alt.value(1), alt.value(0.82)), tooltip=tooltip).add_params(foco)
        rango = base.mark_rule(strokeWidth=2, color="#FFFFFF", clip=True).encode(
            y=alt.Y("minimo_95_mm:Q", scale=eje_y), y2="maximo_95_mm:Q",
            opacity=alt.condition(foco, alt.value(0.75), alt.value(0)))
        etiquetas = base.mark_text(dy=-9, fontSize=11, color=estilo.COLOR["texto"]).encode(
            y=alt.Y("pronostico_mm:Q", scale=eje_y), text=alt.Text("pronostico_mm:Q", format=".0f"))
        st.altair_chart(estilo.tema_grafica(barras + rango + etiquetas, alto=340), use_container_width=True)
        st.caption("Riesgo bajo: menos de 30 mm en el mes · medio: 30 a 99 mm · alto: 100 mm o más. En los meses secos "
                   "puede caer alguna lluvia aislada: para una fecha concreta, revisa la sección de esta semana.")
        with st.expander("Ver la tabla y cómo se calculó"):
            st.dataframe(pron[["Mes", "riesgo", "Lluvia esperada (mm)", "Lo menos que podría llover (mm)",
                               "Lo más que podría llover (mm)"]].rename(columns={"riesgo": "Riesgo para tu evento"}),
                         hide_index=True, use_container_width=True)
            st.write("\"Lo menos\" y \"lo más\" forman el rango donde cae la lluvia real 95 de cada 100 veces. "
                     f"El pronóstico lo hace el modelo {pron['modelo'].iloc[0]}, que fue el que menos se equivocó entre 4 "
                     "modelos probados con los últimos 12 meses reales.")
            hist = d["hist"]
            hist = hist[hist["mes_completo"]].tail(36).assign(Mes=lambda x: x["mes"].map(datos.mes_corto))
            st.write("Lluvia que ya cayó en Colima en los últimos 3 años:")
            pasada = alt.Chart(hist).mark_bar(color=estilo.COLOR["lluvia"], opacity=0.75, cornerRadiusTopLeft=4,
                                              cornerRadiusTopRight=4).encode(
                x=alt.X("Mes:N", sort=list(hist["Mes"]), title=None),
                y=alt.Y("lluvia_total_mm:Q", title="lluvia en el mes (mm)"),
                tooltip=[alt.Tooltip("Mes:N", title="Mes"),
                         alt.Tooltip("lluvia_total_mm:Q", title="Lluvia (mm)", format=".0f")])
            st.altair_chart(estilo.tema_grafica(pasada, alto=260), use_container_width=True)

    # ---------- 4. Costa, valle y sierra ----------
    with st.container(key="sec_zonas"):
        st.html(estilo.titulo_seccion("mapa", "Costa, valle y sierra",
                                      "No llueve igual en todo Colima. Esto es lo que distingue a cada zona, con datos "
                                      "de 2021 a la fecha."))
        perfil = datos.perfil_zonas(oro)
        dl = perfil["dias_lluvia_temporada"]
        municipios_zona = {z: ", ".join(n for n, zz in datos.ZONA.items() if zz == z) for z in ("costa", "valle", "sierra")}
        zonas = [
            {"zona": "sierra", "municipios": municipios_zona["sierra"], "datos": [
                ("lluvia", f"Es donde <b>más llueve</b>: unos <b>{dl['sierra']:.0f} días con lluvia al mes</b> en "
                           "temporada de lluvias."),
                ("viento", f"Menos viento: {perfil.loc['sierra', 'viento_kmh']:.0f} km/h en promedio.")]},
            {"zona": "valle", "municipios": municipios_zona["valle"], "datos": [
                ("termometro", f"<b>Días más calientes</b>: unos {perfil.loc['valle', 'dia_c']:.0f} °C de máxima."),
                ("viento", f"<b>Más viento</b> ({perfil.loc['valle', 'viento_kmh']:.0f} km/h): amarra bien lonas y "
                           "toldos."),
                ("lluvia", f"Unos {dl['valle']:.0f} días con lluvia al mes en temporada de lluvias.")]},
            {"zona": "costa", "municipios": municipios_zona["costa"], "datos": [
                ("termometro", f"<b>Noches más calientes</b>: unos {perfil.loc['costa', 'noche_c']:.0f} °C, contra "
                               f"{perfil.loc['valle', 'noche_c']:.0f} °C en el valle. Piensa en ventilación y bebidas."),
                ("lluvia", f"<b>Menos días de lluvia</b>: unos {dl['costa']:.0f} al mes en temporada de lluvias.")]},
        ]
        st.html(estilo.tarjetas_zonas(zonas, {z: escenas.url_foto(z, 900) for z in ZONAS}))
        mz = datos.lluvia_por_mes_zona(oro)
        st.html('<p class="bajada" style="margin-top:28px">Días con lluvia en un mes normal, por zona. De junio a octubre '
                "llueve casi a diario en la sierra; de diciembre a mayo casi no llueve en ninguna zona.</p>")
        lineas = alt.Chart(mz).mark_line(point=alt.OverlayMarkDef(size=55, filled=True), strokeWidth=2.6,
                                         interpolate="monotone").encode(
            x=alt.X("Mes:N", sort=datos.MESES_CORTOS, title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("dias_lluvia:Q", title="días con lluvia en el mes"),
            color=alt.Color("zona:N", scale=ESCALA_ZONA, title="Zona"),
            tooltip=[alt.Tooltip("zona:N", title="Zona"), alt.Tooltip("Mes:N", title="Mes"),
                     alt.Tooltip("dias_lluvia:Q", title="Días con lluvia", format=".1f")])
        st.altair_chart(estilo.tema_grafica(lineas, alto=300), use_container_width=True)

    # ---------- 4b. Lugares para eventos (OpenStreetMap, E2) ----------
    with st.container(key="sec_lugares"):
        st.html(estilo.titulo_seccion("ubicacion", "¿Dónde hacer tu evento?",
                                      "Salones y jardines de eventos, centros de convenciones y comunitarios, parques "
                                      "y tiendas de artículos para fiestas registrados en OpenStreetMap."))
        lugares = datos.cargar_lugares()
        if lugares.empty:
            st.info("Todavía no hay captura de OpenStreetMap. Se descarga sola una vez por semana.")
        else:
            categorias = sorted(lugares["categoria"].unique())
            c1, c2 = st.columns([1, 2])
            mun_mapa = c1.selectbox("Municipio", ["Todos"] + sorted(lugares["municipio_nombre"].unique()),
                                    key="mun_mapa")
            elegidas = c2.multiselect("Tipo de lugar", categorias, default=categorias, key="cat_mapa")
            vista = lugares[lugares["categoria"].isin(elegidas)]
            if mun_mapa != "Todos":
                vista = vista[vista["municipio_nombre"] == mun_mapa]
            colores = {c: col for c, col in zip(categorias, ["#5AA9FF", "#F5B544", "#4FD1A1", "#C792EA", "#FF6B5E",
                                                             "#9CCBFF"])}
            st.map(vista.assign(color=vista["categoria"].map(colores)), latitude="lat", longitude="lon",
                   color="color", size=60, use_container_width=True)
            st.html('<div class="leyenda">' + "".join(
                f'<span><i style="display:inline-block;width:10px;height:10px;border-radius:50%;background:'
                f'{colores[c]}"></i> {c} ({int((vista["categoria"] == c).sum())})</span>' for c in elegidas) + "</div>")
            with st.expander(f"Ver la lista ({len(vista)} lugares)"):
                st.dataframe(vista[["nombre", "categoria", "municipio_nombre", "zona"]].rename(
                    columns={"nombre": "Lugar", "categoria": "Tipo", "municipio_nombre": "Municipio", "zona": "Zona"}),
                    hide_index=True, use_container_width=True)
            st.caption(f"Datos © colaboradores de OpenStreetMap (licencia ODbL), consultados el "
                       f"{datos.fecha_corta(str(lugares['captura_utc'].max())[:10])}. Solo lugares, sin datos de "
                       "personas. OpenStreetMap lo editan voluntarios: puede faltar algún lugar.")

    # ---------- 5. Analisis estadistico (para los profesores) ----------
    with st.container(key="sec_estadistica"):
        with st.expander("Análisis estadístico: PCA y MANOVA por zona"):
            mv = d["mv"]
            st.write("Resumimos 7 variables del clima de cada mes (lluvia, días de lluvia, temperaturas, viento, sol y "
                     "evaporación) en dos ejes. **Sol y sequedad** (horizontal): a la derecha, meses secos, soleados y con "
                     "viento; a la izquierda, meses de lluvia. **Calor y bochorno** (vertical): arriba, noches calientes y "
                     "húmedas; abajo, meses frescos.")
            puntos = alt.Chart(d["pca"]).mark_circle(size=18, opacity=0.3).encode(
                x=alt.X("PC1:Q", title=f"Sol y sequedad (PC1, {mv['pca_explicada'][0]} %)"),
                y=alt.Y("PC2:Q", title=f"Calor y bochorno (PC2, {mv['pca_explicada'][1]} %)"),
                color=alt.Color("zona:N", scale=ESCALA_ZONA, title="Zona"),
                tooltip=[alt.Tooltip("nombre:N", title="Municipio"), alt.Tooltip("mes:N", title="Mes"),
                         alt.Tooltip("zona:N", title="Zona")])
            centro = alt.Chart(d["centros"]).mark_point(size=130, filled=True, stroke="#070B16", strokeWidth=1.5).encode(
                x="PC1:Q", y="PC2:Q", color=alt.Color("zona:N", scale=ESCALA_ZONA),
                shape=alt.Shape("temporada:N", title="Temporada"),
                tooltip=[alt.Tooltip("nombre:N", title="Municipio"), alt.Tooltip("temporada:N", title="Temporada"),
                         "PC1", "PC2"])
            st.altair_chart(estilo.tema_grafica(puntos + centro, alto=420), use_container_width=True)
            st.caption("Cada punto chico es un municipio en un mes; los puntos grandes son el promedio de cada municipio "
                       "en secas y en lluvias.")
            p_pillai = mv["manova"]["p_pillai"]
            st.markdown(f"La prueba MANOVA (traza de Pillai = {mv['manova']['pillai']:.2f}, "
                        f"p {'< 0.001' if p_pillai < 0.001 else f'= {p_pillai:.3f}'}) indica que costa, valle y sierra "
                        "tienen perfiles de clima diferentes considerando las 7 variables juntas. "
                        "Detalle: docs/E3/multivariado.md")

    # ---------- 6. ¿Por que confiar en estos datos? ----------
    with st.container(key="sec_confianza"):
        st.html(estilo.titulo_seccion("escudo", "¿Por qué confiar en estos datos?",
                                      "La página no inventa nada: descarga el clima de fuentes públicas, lo revisa y "
                                      "aparta lo que no tiene sentido."))
        disponibilidad = float(ind["disponibilidad_desde_correccion"])
        st.html(estilo.indicadores([
            {"icono": "base", "valor": int(round(disponibilidad)), "sufijo": " %",
             "texto": f"de las descargas automáticas salieron bien ({disponibilidad:.2f} %). El clima se descarga solo "
                      "cada 6 horas; si una descarga falla, se vuelve a intentar."},
            {"icono": "lupa", "valor": int(ind["registros_cuarentena"]), "sufijo": "",
             "texto": "datos con errores apartados. Cada dato se revisa antes de mostrarse: si algo no tiene sentido "
                      "(por ejemplo, una noche más caliente que el día), se aparta y no se usa."},
            {"icono": "calendario", "valor": datos.fecha_corta(ind["ultimo_dia_con_dato"]),
             "texto": "último día con datos ya confirmados. La fuente tarda unos días en confirmar el clima; el "
                      f"pronóstico de la semana sí es de hoy. <b>{ind['registros_plata']:,}</b> días revisados en 10 "
                      "municipios desde 2021."},
        ]))


    # ---------- 7. Pie ----------
    st.html(estilo.pie(escenas.creditos_html()))


with st.container(key=f"pantalla_{estado.pantalla}"):
    {"portada": pantalla_portada, "donde": pantalla_donde, "cuando": pantalla_cuando,
     "resultado": pantalla_resultado, "tablero": pantalla_tablero}[estado.pantalla]()
