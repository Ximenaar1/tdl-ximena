"""Lectura de datos para el tablero (funciones puras de pandas, se prueban sin Streamlit)."""
import json
from pathlib import Path

import pandas as pd

from extractores.municipios import MUNICIPIOS

RAIZ = Path(__file__).resolve().parent.parent
NOMBRE = {m["clave"]: m["nombre"] for m in MUNICIPIOS}
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
         "noviembre", "diciembre"]
UMBRAL_LLUVIA_EVENTO_MM = 1.0  # un dia "con lluvia" (criterio OMM, el mismo que en el pipeline)


def nombre_mes(periodo):
    """'2027-09' -> 'septiembre de 2027'."""
    anio, mes = str(periodo).split("-")
    return f"{MESES[int(mes) - 1]} de {anio}"


def cargar_pronostico(raiz=RAIZ):
    return pd.read_csv(Path(raiz) / "data" / "oro" / "pronostico_lluvia_colima.csv")


def cargar_historia(municipio="colima", raiz=RAIZ):
    oro = pd.read_csv(Path(raiz) / "data" / "oro" / "clima_municipio_mes.csv")
    return oro[oro["municipio"] == municipio].reset_index(drop=True)


def frases_cliente(pron):
    """Frases para el cliente a partir del pronostico mensual (temporada de lluvias y temporada seca)."""
    pico = pron.loc[pron["pronostico_mm"].idxmax()]
    lluvioso = pron[pron["pronostico_mm"] >= 100]
    seco = pron[pron["pronostico_mm"] < 100]
    frases = [
        f"El mes más lluvioso del pronóstico es {nombre_mes(pico['mes'])}: se esperan alrededor de "
        f"{pico['pronostico_mm']:.0f} mm en el municipio de Colima (rango probable de {pico['minimo_95_mm']:.0f} a "
        f"{pico['maximo_95_mm']:.0f} mm). Conviene reservar toldos y personal con anticipación para esa temporada."
    ]
    if len(lluvioso):
        frases.append(
            f"De {nombre_mes(lluvioso['mes'].iloc[0])} a {nombre_mes(lluvioso['mes'].iloc[-1])} se esperan más de "
            f"100 mm al mes: es la temporada de mayor riesgo para eventos al aire libre.")
    if len(seco):
        frases.append(
            f"En los meses secos ({nombre_mes(seco['mes'].iloc[0])} a {nombre_mes(seco['mes'].iloc[-1])}) se espera "
            f"poca lluvia (hasta {seco['pronostico_mm'].max():.0f} mm al mes), pero el rango es amplio y no descarta "
            f"lluvias aisladas: para una fecha concreta, revise el pronóstico de 7 días.")
    return frases


def pronostico_7_dias(raiz=RAIZ):
    """Ultimo pronostico de 7 dias de Open-Meteo guardado en Bronce, una fila por municipio y dia."""
    carpetas = sorted((Path(raiz) / "data" / "bronce" / "openmeteo_forecast").glob("fecha_captura=*"))
    if not carpetas:
        return pd.DataFrame(), None
    filas, captura = [], None
    for ruta in sorted(carpetas[-1].glob("*.json")):
        sobre = json.loads(ruta.read_text(encoding="utf-8"))
        diario = sobre["respuesta"].get("daily", {})
        captura = max(captura or "", sobre["meta"]["fecha_captura_utc"])
        for i, dia in enumerate(diario.get("time", [])):
            filas.append({"municipio": NOMBRE.get(sobre["meta"]["municipio"], sobre["meta"]["municipio"]),
                          "fecha": dia,
                          "lluvia_mm": diario["precipitation_sum"][i],
                          "tmax_c": diario["temperature_2m_max"][i],
                          "viento_max_kmh": diario["wind_speed_10m_max"][i]})
    df = pd.DataFrame(filas)
    if not df.empty:
        df = df.drop_duplicates(subset=["municipio", "fecha"], keep="last")
    return df, captura


def indicadores_calidad(raiz=RAIZ):
    """Numeros de confianza para el cliente: disponibilidad, cuarentena y ultimo dato."""
    raiz = Path(raiz)
    fiab = json.loads((raiz / "docs" / "E1" / "fiabilidad.json").read_text(encoding="utf-8"))
    cuarentena = pd.read_csv(raiz / "data" / "cuarentena" / "cuarentena.csv")
    plata = pd.read_csv(raiz / "data" / "plata" / "clima_diario.csv.gz", usecols=["fecha"])
    return {
        "disponibilidad_desde_correccion": fiab["desde_correccion"]["disponibilidad"],
        "ultima_corrida_utc": fiab["desde_correccion"]["hasta"],
        "registros_cuarentena": len(cuarentena),
        "registros_plata": len(plata),
        "ultimo_dia_con_dato": str(plata["fecha"].max())[:10],
    }


NOMBRE_PC = {"PC1": "Sol y sequedad", "PC2": "Calor y bochorno"}


def cargar_pca(raiz=RAIZ):
    """Puntajes PC1/PC2 por municipio-mes (E3), con el nombre del municipio."""
    pca = pd.read_csv(Path(raiz) / "data" / "oro" / "pca_municipio_mes.csv")
    pca["nombre"] = pca["municipio"].map(NOMBRE).fillna(pca["municipio"])
    return pca


def resumen_zonas(pca):
    """Centro de cada municipio por temporada en el mapa PC1/PC2."""
    return pca.groupby(["nombre", "zona", "temporada"], as_index=False)[["PC1", "PC2"]].mean().round(2)


def cargar_manova(raiz=RAIZ):
    ruta = Path(raiz) / "docs" / "E3" / "multivariado.json"
    return json.loads(ruta.read_text(encoding="utf-8"))


# ---------------- Textos sencillos para el usuario (rediseno del tablero) ----------------

DIAS_CORTOS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
MESES_CORTOS = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
ZONA = {m["nombre"]: m["zona"] for m in MUNICIPIOS}
CLAVE = {m["nombre"]: m["clave"] for m in MUNICIPIOS}
ICONO_ZONA = {"costa": "🏖️", "valle": "🌄", "sierra": "🏔️"}
SEMAFORO = {"bajo": "🟢", "medio": "🟡", "alto": "🔴"}


def fecha_corta(fecha):
    """'2026-11-30' -> 'lun 30 nov'."""
    f = pd.Timestamp(fecha)
    return f"{DIAS_CORTOS[f.dayofweek]} {f.day} {MESES_CORTOS[f.month - 1]}"


def mes_corto(periodo):
    """'2027-09' -> 'sep 2027'."""
    anio, mes = str(periodo).split("-")
    return f"{MESES_CORTOS[int(mes) - 1]} {anio}"


def icono_lluvia(mm):
    """Categoria de lluvia diaria (mismos cortes que el pipeline) con icono."""
    if pd.isna(mm) or mm < 1:
        return "☀️", "sin lluvia"
    if mm < 10:
        return "🌦️", "lluvia ligera"
    if mm < 30:
        return "🌧️", "lluvia moderada"
    return "⛈️", "lluvia fuerte"


def tabla_semaforo(siete):
    """Tabla municipio x dia con icono y mm, columnas con fecha en espanol."""
    t = siete.copy()
    t["celda"] = t["lluvia_mm"].map(lambda mm: f"{icono_lluvia(mm)[0]} {mm:.0f} mm")
    t["dia"] = t["fecha"].map(fecha_corta)
    orden = [fecha_corta(f) for f in sorted(t["fecha"].unique())]
    return t.pivot(index="municipio", columns="dia", values="celda")[orden]


def resumen_semana(siete):
    """Una frase con lo mas importante de los proximos 7 dias."""
    lluvia = siete[siete["lluvia_mm"] >= UMBRAL_LLUVIA_EVENTO_MM]
    if lluvia.empty:
        return "Esta semana no se espera lluvia en ningún municipio. Buen momento para eventos al aire libre."
    peor = lluvia.loc[lluvia["lluvia_mm"].idxmax()]
    dias = ", ".join(fecha_corta(f) for f in sorted(lluvia["fecha"].unique()))
    return (f"Se espera lluvia en {lluvia['municipio'].nunique()} municipio(s) estos días: {dias}. "
            f"Lo más fuerte: {peor['lluvia_mm']:.0f} mm en {peor['municipio']} el {fecha_corta(peor['fecha'])}.")


def riesgo_mes(mm):
    """Riesgo de lluvia de un mes completo para un evento al aire libre."""
    if mm < 30:
        return "bajo"
    if mm < 100:
        return "medio"
    return "alto"


def pronostico_para_tablero(pron):
    """Pronostico mensual con nombres en espanol y riesgo."""
    t = pron.copy()
    t["Mes"] = t["mes"].map(mes_corto)
    t["riesgo"] = t["pronostico_mm"].map(riesgo_mes)
    t["Riesgo para tu evento"] = t["riesgo"].map(lambda r: f"{SEMAFORO[r]} {r}")
    t["Lluvia esperada (mm)"] = t["pronostico_mm"].round(0).astype(int)
    t["Lo menos que podría llover (mm)"] = t["minimo_95_mm"].round(0).astype(int)
    t["Lo más que podría llover (mm)"] = t["maximo_95_mm"].round(0).astype(int)
    return t


def historia_mes(oro, municipio, mes_num):
    """Como fue historicamente un mes del ano en un municipio (clave): dias de lluvia y lluvia del mes."""
    h = oro[(oro["municipio"] == municipio) & oro["mes_completo"]]
    h = h[pd.PeriodIndex(h["mes"], freq="M").month == mes_num]
    if h.empty:
        return None
    dias_mes = pd.PeriodIndex(h["mes"], freq="M").days_in_month
    return {"anios": len(h), "dias_lluvia": float(h["dias_lluvia"].mean()),
            "probabilidad": float((h["dias_lluvia"] / dias_mes).mean()),
            "lluvia_mm": float(h["lluvia_total_mm"].mean())}


def consultar_evento(nombre_municipio, fecha, siete, oro):
    """Respuesta en una frase para '¿donde y cuando es tu evento?'.
    Si la fecha esta en los proximos 7 dias usa el pronostico diario; si no, lo que paso en anos anteriores."""
    fecha = pd.Timestamp(fecha)
    dia = siete[(siete["municipio"] == nombre_municipio) & (pd.to_datetime(siete["fecha"]) == fecha)] \
        if not siete.empty else siete
    if len(dia):
        mm = float(dia["lluvia_mm"].iloc[0])
        icono, texto = icono_lluvia(mm)
        nivel = "bajo" if mm < 1 else "medio" if mm < 10 else "alto"
        return {"nivel": nivel, "fuente": "pronóstico",
                "titulo": f"{SEMAFORO[nivel]} Riesgo de lluvia {nivel}",
                "detalle": f"{icono} Para el {fecha_corta(fecha)} en {nombre_municipio} el pronóstico dice "
                           f"{texto} ({mm:.0f} mm)."}
    h = historia_mes(oro, CLAVE[nombre_municipio], fecha.month)
    if h is None:
        return {"nivel": None, "fuente": None, "titulo": "Sin datos", "detalle": "Todavía no hay datos de ese mes."}
    p = h["probabilidad"]
    cantidad = "casi nada de lluvia" if h["lluvia_mm"] < 1 else f"unos {h['lluvia_mm']:.0f} mm"
    nivel = "bajo" if p < 0.10 else "medio" if p < 0.35 else "alto"
    consejo = {"bajo": "Normalmente no hace falta toldo.",
               "medio": "Conviene tener un toldo o un plan B a la mano.",
               "alto": "Reserva toldo y plan B desde ahora."}[nivel]
    return {"nivel": nivel, "fuente": "historia",
            "titulo": f"{SEMAFORO[nivel]} Riesgo de lluvia {nivel}",
            "detalle": f"En {MESES[fecha.month - 1]}, en {nombre_municipio} llovió en promedio "
                       f"{h['dias_lluvia']:.0f} de cada {fecha.days_in_month} días en los últimos {h['anios']} años "
                       f"({cantidad} en el mes). {consejo} "
                       "Una semana antes del evento revisa el pronóstico de 7 días."}


def perfil_zonas(oro):
    """Datos sencillos por zona para las tarjetas: dias de lluvia al mes en lluvias, noche y sol en secas."""
    o = oro[oro["mes_completo"]]
    lluvias, secas = o[o["temporada"] == "lluvias"], o[o["temporada"] == "secas"]
    return pd.DataFrame({
        "dias_lluvia_temporada": lluvias.groupby("zona")["dias_lluvia"].mean(),
        "noche_c": o.groupby("zona")["tmin_media_c"].mean(),
        "dia_c": o.groupby("zona")["tmax_media_c"].mean(),
        "viento_kmh": o.groupby("zona")["viento_max_medio_kmh"].mean(),
        "radiacion_secas": secas.groupby("zona")["radiacion_media_mj_m2"].mean(),
    }).round(1)


def lluvia_por_mes_zona(oro):
    """Promedio de dias con lluvia por mes del ano en cada zona."""
    o = oro[oro["mes_completo"]].copy()
    o["mes_num"] = pd.PeriodIndex(o["mes"], freq="M").month
    t = o.groupby(["zona", "mes_num"], as_index=False)["dias_lluvia"].mean().round(1)
    t["Mes"] = t["mes_num"].map(lambda m: MESES_CORTOS[m - 1])
    return t


def cargar_oro(raiz=RAIZ):
    return pd.read_csv(Path(raiz) / "data" / "oro" / "clima_municipio_mes.csv")


def cargar_lugares(raiz=RAIZ):
    """Lugares para eventos de OpenStreetMap (E2). Vacio si todavia no hay captura."""
    ruta = Path(raiz) / "data" / "oro" / "lugares_eventos.csv"
    if not ruta.exists():
        return pd.DataFrame(columns=["osm_id", "nombre", "categoria", "lat", "lon", "municipio", "municipio_nombre",
                                     "zona", "archivo_bronce", "captura_utc"])
    return pd.read_csv(ruta)
