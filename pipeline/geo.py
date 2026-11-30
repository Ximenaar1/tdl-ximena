"""E2 · Bronce (OpenStreetMap) -> Oro: lugares para eventos por municipio, con linaje.

- Toma la captura mas reciente de cada municipio.
- Coordenadas: las del nodo o el centro ("center") de la via o relacion.
- Puerta de calidad: sin coordenadas o fuera del recuadro del estado de Colima -> se descarta y se cuenta.
- Solo se guardan datos de lugares (nombre, categoria, coordenadas, id OSM). Telefonos, correos y otras etiquetas
  de contacto NO pasan a Oro.
Salida: data/oro/lugares_eventos.csv y data/oro/lugares_por_municipio.csv
"""
import json
from pathlib import Path

import pandas as pd

from extractores.municipios import MUNICIPIOS
from extractores.osm import CATEGORIAS, FUENTE

RAIZ = Path(__file__).resolve().parent.parent
RECUADRO_COLIMA = {"lat": (18.6, 19.6), "lon": (-104.75, -103.45)}
ZONA = {m["clave"]: m["zona"] for m in MUNICIPIOS}
NOMBRE = {m["clave"]: m["nombre"] for m in MUNICIPIOS}


def _categoria(tags):
    for (k, v), nombre in CATEGORIAS.items():
        if tags.get(k) == v:
            return nombre
    return None


def leer_bronce(raiz=RAIZ):
    """Ultima captura de cada municipio -> una fila por lugar."""
    archivos = sorted((Path(raiz) / "data" / "bronce" / FUENTE).rglob("*.json"))
    ultimo = {}
    for ruta in archivos:
        sobre = json.loads(ruta.read_text(encoding="utf-8"))
        clave = sobre["meta"]["municipio"]
        if clave not in ultimo or sobre["meta"]["fecha_captura_utc"] > ultimo[clave][0]["meta"]["fecha_captura_utc"]:
            ultimo[clave] = (sobre, ruta)
    filas = []
    for clave, (sobre, ruta) in ultimo.items():
        for e in sobre["respuesta"].get("elements", []):
            tags = e.get("tags", {})
            centro = e.get("center", {})
            filas.append({
                "osm_id": f"{e.get('type')}/{e.get('id')}", "nombre": tags.get("name"),
                "categoria": _categoria(tags), "lat": e.get("lat", centro.get("lat")),
                "lon": e.get("lon", centro.get("lon")), "municipio": clave,
                "archivo_bronce": str(ruta.relative_to(raiz)), "captura_utc": sobre["meta"]["fecha_captura_utc"]})
    return pd.DataFrame(filas, columns=["osm_id", "nombre", "categoria", "lat", "lon", "municipio",
                                        "archivo_bronce", "captura_utc"])


def a_oro(df):
    """Devuelve (lugares, descartados). Descarta sin coordenadas, fuera de Colima o sin categoria; quita duplicados."""
    df = df.copy()
    sin_coord = df["lat"].isna() | df["lon"].isna()
    fuera = ~sin_coord & ~(df["lat"].between(*RECUADRO_COLIMA["lat"]) & df["lon"].between(*RECUADRO_COLIMA["lon"]))
    sin_cat = df["categoria"].isna()
    motivo = pd.Series("", index=df.index)
    motivo[sin_coord] += "sin coordenadas; "
    motivo[fuera] += "fuera del estado de Colima; "
    motivo[sin_cat] += "sin categoria; "
    descartados = df[motivo != ""].assign(motivo=motivo[motivo != ""].str.rstrip("; "))
    lugares = df[motivo == ""].drop_duplicates("osm_id").copy()
    lugares["nombre"] = lugares["nombre"].fillna("(sin nombre en OSM)")
    lugares.insert(6, "zona", lugares["municipio"].map(ZONA))
    lugares.insert(6, "municipio_nombre", lugares["municipio"].map(NOMBRE))
    return lugares.sort_values(["municipio", "categoria", "nombre"]).reset_index(drop=True), descartados


def resumen(lugares):
    t = lugares.pivot_table(index=["municipio", "municipio_nombre", "zona"], columns="categoria", values="osm_id",
                            aggfunc="count", fill_value=0)
    t["total"] = t.sum(axis=1)
    return t.reset_index()


def correr(raiz=RAIZ):
    raiz = Path(raiz)
    lugares, descartados = a_oro(leer_bronce(raiz))
    oro = raiz / "data" / "oro"
    oro.mkdir(parents=True, exist_ok=True)
    lugares.to_csv(oro / "lugares_eventos.csv", index=False)
    if len(lugares):
        resumen(lugares).to_csv(oro / "lugares_por_municipio.csv", index=False)
    if len(descartados):
        (raiz / "data" / "cuarentena").mkdir(parents=True, exist_ok=True)
        descartados.to_csv(raiz / "data" / "cuarentena" / "cuarentena_geo.csv", index=False)
    print(f"Lugares en Oro: {len(lugares)} · descartados por la puerta: {len(descartados)}")
    return {"lugares": len(lugares), "descartados": len(descartados)}


if __name__ == "__main__":
    correr()
