"""Cielo de Colima · tablero del observatorio de clima para eventos al aire libre.

Local:   streamlit run tablero/app.py
Publico: Streamlit Community Cloud (archivo principal: tablero/app.py). Lee los archivos del repositorio, que la
captura y el analisis de GitHub Actions actualizan solos.
Diseno "Cielo vivo" (tablero/DESIGN.md): la app cambia de color segun el clima de lo que se consulta.
Las cifras salen de tablero/datos.py; estilo.py y escenas.py solo dan la presentacion.
Atajos: ?vista=tablero abre el tablero completo; ?cielo=tormenta|nublado|despejado fuerza el cielo de la portada
(solo para demostrar las tres variantes en una presentacion).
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

st.set_page_config(page_title="Cielo de Colima · ¿Va a llover en tu evento?", page_icon=":material/partly_cloudy_day:",
                   layout="wide", initial_sidebar_state="collapsed")


# ---------- Lecturas (en cache: los archivos cambian cuando GitHub Actions actualiza el repositorio) ----------
@st.cache_data(ttl=900, show_spinner=False)
def leer():
    siete, captura = datos.pronostico_7_dias()
    pca = datos.cargar_pca()
    return {"siete": siete, "captura": captura, "oro": datos.cargar_oro(),
            "pron": datos.pronostico_para_tablero(datos.cargar_pronostico()),
            "hist": datos.cargar_historia("colima"), "pca": pca, "centros": datos.resumen_zonas(pca),
            "mv": datos.cargar_manova(), "ind": datos.indicadores_calidad(), "lugares": datos.cargar_lugares()}


d = leer()
siete, oro, pron, ind = d["siete"], d["oro"], d["pron"], d["ind"]
HOY = date.today()
ZONAS = ["costa", "valle", "sierra"]
NIVELES = ["bajo", "medio", "alto"]
ESCALA_RIESGO = alt.Scale(domain=NIVELES, range=[estilo.NIVEL[k] for k in NIVELES])
ESCALA_ZONA = alt.Scale(domain=ZONAS, range=[estilo.ZONA_COLOR[k] for k in ZONAS])
ICONO_MATERIAL = {"despejado": ":material/sunny:", "nublado": ":material/cloud:", "tormenta": ":material/thunderstorm:"}


def semana_futura(nombre):
    return [x for x in datos.semana_de(nombre, siete) if x["fecha"] >= str(HOY)]


hoy_colima = datos.hoy_en("Colima", siete, HOY)
CIELO_HOY = hoy_colima["cielo"] if hoy_colima else "despejado"
CIELO_PORTADA = st.query_params.get("cielo", CIELO_HOY)
if CIELO_PORTADA not in estilo.CIELOS:
    CIELO_PORTADA = CIELO_HOY
CIELO_UI = "nublado" if CIELO_HOY == "tormenta" else CIELO_HOY  # pantallas con formularios: siempre claras

# ---------- Navegacion entre pantallas ----------
estado = st.session_state
if "pantalla" not in estado:
    estado.pantalla = "tablero" if st.query_params.get("vista") == "tablero" else "portada"
    estado.municipio, estado.fecha = "Colima", HOY + timedelta(days=2)


def ir(pantalla, **valores):
    for k, v in valores.items():
        estado[k] = v
    estado.pantalla = pantalla


# ---------- Portada ----------
def pantalla_portada():
    hoy = {**hoy_colima, "cielo": CIELO_PORTADA} if hoy_colima else None
    with st.container(key="escena_portada"):
        components.html(escenas.portada(CIELO_PORTADA, hoy, semana_futura("Colima")), height=760)
    with st.container(key="cta"):
        st.button("Consultar mi evento  →", on_click=ir, args=("donde",))
    with st.container(key="cta2"):
        st.button("Ver el tablero completo", on_click=ir, args=("tablero",))


# ---------- 1. ¿Donde? ----------
def pantalla_donde():
    with st.container(key="volver_donde"):
        st.button("← Inicio", on_click=ir, args=("portada",))
    st.html(estilo.encabezado("¿Dónde será tu evento?", "Elige el municipio. En Colima no llueve igual en la costa, "
                              "el valle y la sierra.", chip="Paso 1 de 2", paso=1))
    perfil = datos.perfil_zonas(oro)
    for col, zona in zip(st.columns(3, gap="medium"), ZONAS):
        nombres = sorted(n for n, z in datos.ZONA.items() if z == zona)
        with col.container(key=f"zona_{zona}"):
            dato = (f"Unos <b>{perfil.loc[zona, 'dias_lluvia_temporada']:.0f} días con lluvia al mes</b> "
                    "de junio a octubre")
            st.html(estilo.cabecera_zona(zona, escenas.url_foto(zona, 900), f"{len(nombres)} municipios", dato))
            for nombre in nombres:
                st.button(nombre, key=f"mun_{datos.CLAVE[nombre]}", on_click=ir, args=("cuando",),
                          kwargs={"municipio": nombre}, use_container_width=True)


# ---------- 2. ¿Cuando? ----------
def pantalla_cuando():
    with st.container(key="volver_cuando"):
        st.button("← Cambiar municipio", on_click=ir, args=("donde",))
    st.html(estilo.encabezado("¿Cuándo es tu evento?", "Toca un día de esta semana o elige una fecha más adelante.",
                              chip=estado.municipio, paso=2))
    semana = semana_futura(estado.municipio)
    if semana:
        st.html('<div class="etiqueta-bloque">Esta semana · pronóstico</div>')
        for col, x in zip(st.columns(len(semana)), semana):
            col.button(f"{x['dia']} {x['num']}\n{x['mm']:.0f} mm · {x['tmax']:.0f}°", key=f"dia_{x['fecha']}",
                       icon=ICONO_MATERIAL[x["cielo"]], on_click=ir, args=("resultado",),
                       kwargs={"fecha": date.fromisoformat(x["fecha"])}, use_container_width=True)
    st.html('<div class="etiqueta-bloque">Más adelante · según lo que pasó en años anteriores</div>')
    rapidas = [("En 2 semanas", HOY + timedelta(days=14)), ("En 1 mes", HOY + timedelta(days=30)),
               ("En 3 meses", HOY + timedelta(days=91)), ("En 6 meses", HOY + timedelta(days=182))]
    for col, (texto, f) in zip(st.columns(len(rapidas)), rapidas):
        col.button(f"{texto} · {datos.fecha_corta(f)}", key=f"rapida_{texto}", on_click=ir, args=("resultado",),
                   kwargs={"fecha": f}, use_container_width=True)
    c1, c2 = st.columns([2, 1], vertical_alignment="bottom")
    exacta = c1.date_input("O elige la fecha exacta", value=max(estado.fecha, HOY), min_value=HOY, format="DD/MM/YYYY")
    with c2:
        st.button("Ver mi resultado", key="ver_resultado", on_click=ir, args=("resultado",), kwargs={"fecha": exacta},
                  use_container_width=True)


# ---------- 3. Resultado ----------
def _num(valor, formato="{:.0f}"):
    return "–" if valor is None else formato.format(valor)


def pantalla_resultado():
    f = datos.ficha_evento(estado.municipio, estado.fecha, siete, oro)
    base = ("Basado en el pronóstico de los próximos 7 días (Open-Meteo)." if f["fuente"] == "pronóstico" else
            "La fecha está a más de 7 días: basado en lo que pasó ese mes en años anteriores." if f["fuente"] else "")
    lugar = f"{estado.municipio} · {f['zona']} · {datos.fecha_corta(estado.fecha)} {estado.fecha.year}"
    with st.container(key=f"escena_resultado_{f['cielo']}"):
        components.html(escenas.resultado(f, lugar, base), height=620)
    prob = f["probabilidad"]
    pie_lluvia = (f"{datos.icono_lluvia(f['lluvia_mm'])[1].capitalize()} según el pronóstico" if f["fuente"] == "pronóstico"
                  else f"Promedio de los últimos {_num(f['anios'])} años")
    st.html(estilo.widgets([
        estilo.widget("gota", f["lluvia_etiqueta"], _num(f["lluvia_mm"]), "mm", pie_lluvia),
        estilo.widget("porcentaje", f"Días con lluvia en {f['mes']}", _num(None if prob is None else prob * 100), "%",
                      f"Llovió {_num(f['dias_lluvia'])} de cada {f['dias_mes']} días", barra=prob),
        estilo.widget("termometro", f["temp_etiqueta"], _num(f["tmax"]), "°C", "Temperatura máxima"),
        estilo.widget("viento", f["viento_etiqueta"], _num(f["viento"]), "km/h", "Viento máximo a 10 m"),
    ]))
    with st.container(key="sec_preparar"):
        st.html(estilo.titulo_seccion("toldo", "Para tu evento") + estilo.lista_preparar(f["preparar"]))
    semana = semana_futura(estado.municipio)
    if semana:
        with st.container(key="sec_semana_res"):
            st.html(estilo.titulo_seccion("calendario", f"Los próximos 7 días en {estado.municipio}")
                    + estilo.franja_semana(semana, seleccion=str(estado.fecha)))
    with st.container(key="acciones"):
        c1, c2, c3 = st.columns(3)
        c1.button("Probar otra fecha", key="acc_fecha", on_click=ir, args=("cuando",), use_container_width=True)
        c2.button("Otro municipio", key="acc_mun", on_click=ir, args=("donde",), use_container_width=True)
        c3.button("Ver tablero completo", key="ir_tablero", on_click=ir, args=("tablero",), use_container_width=True)
    st.html(estilo.pie(escenas.creditos_html()))


# ---------- 4. Tablero completo ----------
def pantalla_tablero():
    cielo = CIELO_UI
    with st.container(key="volver_tablero"):
        st.button("← Inicio", on_click=ir, args=("portada",))
    st.html(estilo.encabezado("Tablero del observatorio", "El clima de los 10 municipios de Colima: la semana, los "
                              "meses de más riesgo, las diferencias entre zonas y por qué confiar en los datos.",
                              chip="Cielo de Colima"))
    pico = pron.loc[pron["pronostico_mm"].idxmax()]
    disponibilidad = float(ind["disponibilidad_14_dias"])  # la misma cifra que los reportes de calidad
    disponibilidad_corr = float(ind["disponibilidad_desde_correccion"])
    kpis = [estilo.widget("calendario", "Mes más lluvioso", datos.mes_corto(pico["mes"]), "",
                          f"Unos {pico['pronostico_mm']:.0f} mm en Colima")]
    if hoy_colima:
        kpis.insert(0, estilo.widget("gota", "Hoy en Colima", f"{hoy_colima['mm']:.0f}", "mm",
                                     f"{estilo.CIELOS[hoy_colima['cielo']]['etiqueta']} · máxima de {hoy_colima['tmax']:.0f} °C"))
    kpis += [estilo.widget("escudo", "Captura disponible", f"{disponibilidad:.0f}", "%", "Desde la corrección del 14 de nov.",
                           barra=disponibilidad / 100),
             estilo.widget("capas", "Días revisados", f"{ind['registros_plata']:,}", "", "10 municipios desde 2021")]
    st.html(estilo.widgets(kpis[:4], clase="kpis"))

    # --- Esta semana ---
    with st.container(key="sec_semana"):
        st.html(estilo.titulo_seccion("calendario", "Esta semana", "Lluvia esperada cada día. Los <b>mm</b> son la altura "
                                      "del agua que se juntaría en una cubeta."))
        if siete.empty:
            st.info("Todavía no hay pronóstico de 7 días capturado.")
        else:
            nombres = sorted(datos.CLAVE)
            municipio = st.selectbox("Municipio", nombres, index=nombres.index(estado.municipio), key="mun_tablero")
            st.html(estilo.franja_semana(semana_futura(municipio)))
            with st.expander("Ver los 10 municipios"):
                tabla = siete.assign(dia=siete["fecha"].map(datos.fecha_corta))
                orden = [datos.fecha_corta(x) for x in sorted(siete["fecha"].unique())]
                tabla = tabla.pivot(index="municipio", columns="dia", values="lluvia_mm")[orden]
                st.dataframe(tabla, use_container_width=True,
                             column_config={c: st.column_config.NumberColumn(c, format="%.0f mm") for c in orden})
            captura = d["captura"]
            st.caption(f"Pronóstico de Open-Meteo actualizado el {datos.fecha_corta(captura[:10])} a las "
                       f"{captura[11:16]} (hora UTC).")

    # --- Meses ---
    with st.container(key="sec_meses"):
        st.html(estilo.titulo_seccion(
            "barras", "¿Qué meses llueve más?",
            f"Lluvia esperada en cada uno de los próximos 12 meses en el municipio de Colima. El mes más lluvioso será "
            f"<b>{datos.nombre_mes(pico['mes'])}</b>, con unos <b>{pico['pronostico_mm']:.0f} mm</b>. "
            "Pasa el cursor sobre una barra para ver el rango probable."))
        graf = pron[["Mes", "riesgo", "pronostico_mm", "minimo_95_mm", "maximo_95_mm"]].copy()
        graf["rango"] = graf["minimo_95_mm"].round(0).astype(int).astype(str) + " a " + \
            graf["maximo_95_mm"].round(0).astype(int).astype(str) + " mm"
        eje_y = alt.Scale(domain=[0, float(graf["pronostico_mm"].max()) * 1.25], nice=False)
        foco = alt.selection_point(on="mouseover", clear="mouseout", fields=["Mes"], empty=False)
        base = alt.Chart(graf).encode(x=alt.X("Mes:N", sort=list(graf["Mes"]), title=None,
                                              axis=alt.Axis(labelAngle=0, labelOverlap=False)))
        tooltip = [alt.Tooltip("Mes:N", title="Mes"),
                   alt.Tooltip("pronostico_mm:Q", title="Lluvia esperada (mm)", format=".0f"),
                   alt.Tooltip("rango:N", title="Rango probable (95 %)"),
                   alt.Tooltip("riesgo:N", title="Riesgo para tu evento")]
        barras = base.mark_bar(cornerRadiusTopLeft=8, cornerRadiusTopRight=8).encode(
            y=alt.Y("pronostico_mm:Q", scale=eje_y, title="lluvia en el mes (mm)"),
            color=alt.Color("riesgo:N", scale=ESCALA_RIESGO, title="Riesgo para tu evento"),
            opacity=alt.condition(foco, alt.value(1), alt.value(0.85)), tooltip=tooltip).add_params(foco)
        rango = base.mark_rule(strokeWidth=2, color=estilo.CIELOS[cielo]["texto"], clip=True).encode(
            y=alt.Y("minimo_95_mm:Q", scale=eje_y), y2="maximo_95_mm:Q",
            opacity=alt.condition(foco, alt.value(0.6), alt.value(0)))
        etiquetas = base.mark_text(dy=-10, fontSize=12, fontWeight=600, color=estilo.CIELOS[cielo]["texto"]).encode(
            y=alt.Y("pronostico_mm:Q", scale=eje_y), text=alt.Text("pronostico_mm:Q", format=".0f"))
        st.altair_chart(estilo.tema_grafica(barras + rango + etiquetas, cielo, alto=340), use_container_width=True)
        st.caption("Riesgo bajo: menos de 30 mm en el mes · medio: 30 a 99 mm · alto: 100 mm o más. En los meses secos "
                   "puede caer alguna lluvia aislada: para una fecha concreta, revisa la semana.")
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
            pasada = alt.Chart(hist).mark_bar(color="#3C8EE6", cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
                x=alt.X("Mes:N", sort=list(hist["Mes"]), title=None),
                y=alt.Y("lluvia_total_mm:Q", title="lluvia en el mes (mm)"),
                tooltip=[alt.Tooltip("Mes:N", title="Mes"), alt.Tooltip("lluvia_total_mm:Q", title="Lluvia (mm)", format=".0f")])
            st.altair_chart(estilo.tema_grafica(pasada, cielo, alto=260), use_container_width=True)

    # --- Zonas ---
    with st.container(key="sec_zonas"):
        st.html(estilo.titulo_seccion("mapa", "Costa, valle y sierra", "No llueve igual en todo Colima. Esto distingue a "
                                      "cada zona, con datos de 2021 a la fecha."))
        perfil = datos.perfil_zonas(oro)
        dl = perfil["dias_lluvia_temporada"]
        mun = {z: ", ".join(sorted(n for n, zz in datos.ZONA.items() if zz == z)) for z in ZONAS}
        zonas = [
            {"zona": "costa", "municipios": mun["costa"], "datos": [
                ("noche", f"<b>Noches más calientes</b>: unos {perfil.loc['costa', 'noche_c']:.0f} °C, contra "
                          f"{perfil.loc['valle', 'noche_c']:.0f} °C en el valle."),
                ("gota", f"<b>Menos días de lluvia</b>: unos {dl['costa']:.0f} al mes en temporada de lluvias.")]},
            {"zona": "valle", "municipios": mun["valle"], "datos": [
                ("termometro", f"<b>Días más calientes</b>: unos {perfil.loc['valle', 'dia_c']:.0f} °C de máxima."),
                ("viento", f"<b>Más viento</b> ({perfil.loc['valle', 'viento_kmh']:.0f} km/h): amarra lonas y toldos."),
                ("gota", f"Unos {dl['valle']:.0f} días con lluvia al mes en temporada de lluvias.")]},
            {"zona": "sierra", "municipios": mun["sierra"], "datos": [
                ("gota", f"Es donde <b>más llueve</b>: unos <b>{dl['sierra']:.0f} días con lluvia al mes</b> en "
                         "temporada de lluvias."),
                ("viento", f"Menos viento: {perfil.loc['sierra', 'viento_kmh']:.0f} km/h en promedio.")]},
        ]
        st.html(estilo.tarjetas_zonas(zonas, {z: escenas.url_foto(z, 900) for z in ZONAS}))
        st.html('<p class="bajada" style="margin-top:22px">Días con lluvia en un mes normal, por zona. De junio a octubre '
                "llueve casi a diario en la sierra; de diciembre a mayo casi no llueve en ninguna zona.</p>")
        lineas = alt.Chart(datos.lluvia_por_mes_zona(oro)).mark_line(
            point=alt.OverlayMarkDef(size=60, filled=True), strokeWidth=3, interpolate="monotone").encode(
            x=alt.X("Mes:N", sort=datos.MESES_CORTOS, title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("dias_lluvia:Q", title="días con lluvia en el mes"),
            color=alt.Color("zona:N", scale=ESCALA_ZONA, title="Zona"),
            tooltip=[alt.Tooltip("zona:N", title="Zona"), alt.Tooltip("Mes:N", title="Mes"),
                     alt.Tooltip("dias_lluvia:Q", title="Días con lluvia", format=".1f")])
        st.altair_chart(estilo.tema_grafica(lineas, cielo, alto=300), use_container_width=True)

    # --- Lugares (OpenStreetMap, E2) ---
    with st.container(key="sec_lugares"):
        st.html(estilo.titulo_seccion("ubicacion", "¿Dónde hacer tu evento?", "Salones y jardines de eventos, centros de "
                                      "convenciones y comunitarios, parques y tiendas de artículos para fiestas "
                                      "registrados en OpenStreetMap."))
        lugares = d["lugares"]
        if lugares.empty:
            st.info("Todavía no hay captura de OpenStreetMap: está en espera de autorización para usar su API.")
        else:
            categorias = sorted(lugares["categoria"].unique())
            c1, c2 = st.columns([1, 2])
            mun_mapa = c1.selectbox("Municipio", ["Todos"] + sorted(lugares["municipio_nombre"].unique()), key="mun_mapa")
            elegidas = c2.multiselect("Tipo de lugar", categorias, default=categorias, key="cat_mapa")
            vista = lugares[lugares["categoria"].isin(elegidas)]
            if mun_mapa != "Todos":
                vista = vista[vista["municipio_nombre"] == mun_mapa]
            colores = dict(zip(categorias, ["#1E88E5", "#E08A00", "#1F9D62", "#7C4DDB", "#E5484D", "#3C8EE6"]))
            st.map(vista.assign(color=vista["categoria"].map(colores)), latitude="lat", longitude="lon", color="color",
                   size=60, use_container_width=True)
            st.html(estilo.leyenda([(f"{c} ({int((vista['categoria'] == c).sum())})", colores[c]) for c in elegidas]))
            st.caption("Datos © colaboradores de OpenStreetMap (ODbL). Solo lugares, sin datos de personas.")

    # --- Analisis estadistico (para los profesores) ---
    with st.container(key="sec_estadistica"):
        st.html(estilo.titulo_seccion("lupa", "Análisis estadístico", "PCA y MANOVA por zona (detalle en "
                                      "docs/E3/multivariado.md)."))
        with st.expander("Ver el mapa de componentes principales"):
            mv = d["mv"]
            st.write("Resumimos 7 variables del clima de cada mes (lluvia, días de lluvia, temperaturas, viento, sol y "
                     "evaporación) en dos ejes. **Sol y sequedad** (horizontal): a la derecha, meses secos, soleados y con "
                     "viento; a la izquierda, meses de lluvia. **Calor y bochorno** (vertical): arriba, noches calientes y "
                     "húmedas; abajo, meses frescos.")
            puntos = alt.Chart(d["pca"]).mark_circle(size=20, opacity=0.35).encode(
                x=alt.X("PC1:Q", title=f"Sol y sequedad (PC1, {mv['pca_explicada'][0]} %)"),
                y=alt.Y("PC2:Q", title=f"Calor y bochorno (PC2, {mv['pca_explicada'][1]} %)"),
                color=alt.Color("zona:N", scale=ESCALA_ZONA, title="Zona"),
                tooltip=[alt.Tooltip("nombre:N", title="Municipio"), alt.Tooltip("mes:N", title="Mes"),
                         alt.Tooltip("zona:N", title="Zona")])
            centro = alt.Chart(d["centros"]).mark_point(size=140, filled=True, stroke="#FFFFFF", strokeWidth=1.5).encode(
                x="PC1:Q", y="PC2:Q", color=alt.Color("zona:N", scale=ESCALA_ZONA),
                shape=alt.Shape("temporada:N", title="Temporada"),
                tooltip=[alt.Tooltip("nombre:N", title="Municipio"), alt.Tooltip("temporada:N", title="Temporada"),
                         "PC1", "PC2"])
            st.altair_chart(estilo.tema_grafica(puntos + centro, cielo, alto=420), use_container_width=True)
            st.caption("Cada punto chico es un municipio en un mes; los puntos grandes son el promedio de cada municipio "
                       "en secas y en lluvias.")
            p_pillai = mv["manova"]["p_pillai"]
            p_txt = "< 0.001" if p_pillai < 0.001 else f"= {p_pillai:.3f}"
            st.markdown(f"La prueba MANOVA (traza de Pillai = {mv['manova']['pillai']:.2f}, p {p_txt}) indica que costa, "
                        "valle y sierra tienen perfiles de clima diferentes considerando las 7 variables juntas.")

    # --- Confianza ---
    with st.container(key="sec_confianza"):
        st.html(estilo.titulo_seccion("escudo", "¿Por qué confiar en estos datos?", "La página no inventa nada: descarga "
                                      "el clima de fuentes públicas, lo revisa y aparta lo que no tiene sentido."))
        st.html(estilo.widgets([
            estilo.widget("escudo", "Tiempo funcionando (14 días)", f"{disponibilidad:.0f}", "%",
                          f"Meta: 95 %. Desde la corrección del 14-nov: {disponibilidad_corr:.0f} %. Se descarga cada "
                          "6 horas y reintenta si falla.",
                          barra=disponibilidad / 100),
            estilo.widget("lupa", "Datos con errores", f"{ind['registros_cuarentena']}", "",
                          "Lo que no tiene sentido (una noche más caliente que el día) se aparta y no se usa."),
            estilo.widget("calendario", "Datos confirmados hasta", datos.fecha_corta(ind["ultimo_dia_con_dato"]).split(" ", 1)[1], "",
                          "La fuente tarda unos días en confirmar; el pronóstico de la semana sí es de hoy."),
            estilo.widget("capas", "Fuentes comparadas", "2", "", "Open-Meteo y NASA POWER, cotejadas día por día."),
        ]).replace('class="widgets"', 'class="widgets" style="margin-top:14px"'))
    st.html(estilo.pie(escenas.creditos_html()))


# Estilos al nivel principal de la pagina (dentro de un contenedor, Streamlit puede no aplicarlos a toda la app)
CIELO_DE = {"portada": CIELO_PORTADA, "donde": CIELO_UI, "cuando": CIELO_UI, "tablero": CIELO_UI}
if estado.pantalla == "resultado":
    CIELO_DE["resultado"] = datos.ficha_evento(estado.municipio, estado.fecha, siete, oro)["cielo"]
st.html(estilo.css(CIELO_DE[estado.pantalla]))
if estado.pantalla != "portada":
    with st.container(key="fondo"):
        components.html(escenas.fondo(CIELO_DE[estado.pantalla]), height=0)

with st.container(key=f"pantalla_{estado.pantalla}"):
    {"portada": pantalla_portada, "donde": pantalla_donde, "cuando": pantalla_cuando,
     "resultado": pantalla_resultado, "tablero": pantalla_tablero}[estado.pantalla]()
