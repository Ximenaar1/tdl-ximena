"""Pruebas de la fuente geoespacial (OpenStreetMap) con respuestas SIMULADAS (sin red)."""
import json

import pandas as pd

from extractores import osm
from pipeline import geo


class _Resp:
    def __init__(self, cuerpo):
        self.status_code = 200
        self.content = json.dumps(cuerpo).encode()
        self._cuerpo = cuerpo
        self.nota_robots = ""

    def json(self):
        return self._cuerpo


class _ExtFalso:
    def __init__(self):
        self.urls = []

    def get(self, url):
        self.urls.append(url)
        return _Resp({"elements": [
            {"type": "node", "id": 1, "lat": 19.32, "lon": -103.76,
             "tags": {"amenity": "events_venue", "name": "Jardín X", "phone": "312 000 0000"}},
            {"type": "way", "id": 2, "center": {"lat": 19.30, "lon": -103.75},
             "tags": {"leisure": "park", "name": "P"}},
            {"type": "node", "id": 3, "lat": 21.0, "lon": -103.7, "tags": {"amenity": "events_venue"}},
            {"type": "node", "id": 4, "tags": {"shop": "party"}},
        ]})


def test_consulta_limitada_al_municipio_y_al_estado():
    q = osm.consulta("Comala")
    assert '"ISO3166-2"="MX-COL"' in q and '["name"="Comala"]' in q and "out center tags" in q


def test_captura_guarda_sobre_con_linaje_y_bitacora(tmp_path):
    ext = _ExtFalso()
    assert osm.capturar(ext=ext, raiz=tmp_path) == 0
    assert len(ext.urls) == 10
    archivos = list((tmp_path / "data" / "bronce" / "osm_overpass").rglob("*.json"))
    assert len(archivos) == 10
    meta = json.loads(archivos[0].read_text(encoding="utf-8"))["meta"]
    assert meta["licencia"].startswith("ODbL") and meta["fecha_captura_utc"]
    bitacora = pd.read_csv(tmp_path / "calidad" / "bitacora_geo.csv")
    assert (bitacora["resultado"] == "ok").all() and (bitacora["elementos"] == 4).all()


def test_oro_descarta_fuera_de_colima_y_no_guarda_contacto(tmp_path):
    osm.capturar(ext=_ExtFalso(), raiz=tmp_path)
    r = geo.correr(tmp_path)
    lugares = pd.read_csv(tmp_path / "data" / "oro" / "lugares_eventos.csv")
    # la respuesta simulada es la misma en los 10 municipios: 2 lugares unicos; 2 descartados por municipio
    assert r["lugares"] == 2 and r["descartados"] == 20
    assert "phone" not in lugares.columns and lugares["archivo_bronce"].str.startswith("data/bronce/").all()
    assert set(lugares["categoria"]) == {"salón o jardín de eventos", "parque"}
    desc = pd.read_csv(tmp_path / "data" / "cuarentena" / "cuarentena_geo.csv")
    assert desc["motivo"].str.contains("fuera del estado").any()
    assert desc["motivo"].str.contains("sin coordenadas").any()
