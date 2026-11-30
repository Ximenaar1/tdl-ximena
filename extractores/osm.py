"""E2 · Fuente especializada geoespacial: lugares para eventos en OpenStreetMap (API Overpass).

Que se pide: por cada municipio de Colima, los lugares que sirven para un evento o que el cliente necesita ubicar
(salones y jardines de eventos, centros de convenciones y comunitarios, parques y jardines con nombre, tiendas de
articulos para fiestas). Solo lugares, nunca personas: se guardan nombre, categoria, coordenadas e identificador OSM.

Etica (detalle en docs/etica-datos.md):
- Licencia de los datos: ODbL 1.0 (c) colaboradores de OpenStreetMap; se da el credito en el tablero.
- Politica de uso de Overpass: pocas consultas, con User-Agent identificado. Aqui: 10 consultas por semana,
  con la pausa del ExtractorEtico y sin reintentos agresivos.
- robots.txt: se revisa y se respeta con el mismo ExtractorEtico. Si lo prohibe, la consulta NO se hace y queda
  registrada en la bitacora (este dominio no esta en la excepcion autorizada de APIS_DOCUMENTADAS).

Uso: python -m extractores.osm   (en el flujo .github/workflows/geo.yml, una vez por semana)
"""
import csv
import hashlib
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

from .base import ExtractorEtico
from .municipios import MUNICIPIOS

RAIZ = Path(__file__).resolve().parent.parent
OVERPASS = "https://overpass-api.de/api/interpreter"
FUENTE = "osm_overpass"
CAMPOS_BITACORA = ["timestamp_utc", "run_id", "fuente", "municipio", "resultado", "http_status", "bytes",
                   "segundos", "elementos", "mensaje"]

# etiqueta OSM -> categoria para el cliente
CATEGORIAS = {
    ("amenity", "events_venue"): "salón o jardín de eventos",
    ("amenity", "conference_centre"): "centro de convenciones",
    ("amenity", "community_centre"): "centro comunitario",
    ("leisure", "park"): "parque",
    ("leisure", "garden"): "jardín",
    ("shop", "party"): "artículos para fiestas",
}


def consulta(nombre_municipio):
    """Consulta Overpass QL limitada al municipio (relacion administrativa nivel 6 dentro del estado de Colima)."""
    filtros = "\n".join(
        f'  nwr["{k}"="{v}"]{"[name]" if k == "leisure" else ""}(area.m);' for k, v in CATEGORIAS)
    return (f'[out:json][timeout:90];\narea["ISO3166-2"="MX-COL"]->.estado;\n'
            f'rel(area.estado)["boundary"="administrative"]["admin_level"="6"]["name"="{nombre_municipio}"];\n'
            f"map_to_area->.m;\n(\n{filtros}\n);\nout center tags;")


def url_consulta(nombre_municipio):
    return f"{OVERPASS}?data={quote(consulta(nombre_municipio))}"


def _registrar(raiz, fila):
    ruta = Path(raiz) / "calidad" / "bitacora_geo.csv"
    ruta.parent.mkdir(parents=True, exist_ok=True)
    nuevo = not ruta.exists()
    with open(ruta, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS_BITACORA)
        if nuevo:
            w.writeheader()
        w.writerow(fila)


def capturar(ext=None, raiz=RAIZ):
    """Una consulta por municipio; guarda cada respuesta en Bronce dentro de un sobre con metadatos (linaje)."""
    ext = ext or ExtractorEtico(pausa=5)
    run_id = os.environ.get("GITHUB_RUN_ID", "local")
    fallos = 0
    for m in MUNICIPIOS:
        ahora = datetime.now(timezone.utc)
        t0 = time.time()
        url = url_consulta(m["nombre"])
        fila = {"timestamp_utc": ahora.isoformat(timespec="seconds"), "run_id": run_id, "fuente": FUENTE,
                "municipio": m["clave"]}
        try:
            r = ext.get(url)
            cuerpo = r.json()
            sobre = {"meta": {"fuente": FUENTE, "municipio": m["clave"], "url": OVERPASS,
                              "consulta": consulta(m["nombre"]), "fecha_captura_utc": ahora.isoformat(),
                              "http_status": r.status_code, "sha256_respuesta": hashlib.sha256(r.content).hexdigest(),
                              "run_id": run_id, "licencia": "ODbL 1.0 (c) colaboradores de OpenStreetMap"},
                     "respuesta": cuerpo}
            carpeta = Path(raiz) / "data" / "bronce" / FUENTE / f"fecha_captura={ahora.date().isoformat()}"
            carpeta.mkdir(parents=True, exist_ok=True)
            (carpeta / f"{m['clave']}_{ahora.strftime('%H%M%S')}.json").write_text(
                json.dumps(sobre, ensure_ascii=False), encoding="utf-8")
            fila.update(resultado="ok", http_status=r.status_code, bytes=len(r.content),
                        elementos=len(cuerpo.get("elements", [])), mensaje=getattr(r, "nota_robots", ""))
        except Exception as e:  # se registra siempre: nada falla en silencio
            fallos += 1
            fila.update(resultado="error", http_status="", bytes=0, elementos=0,
                        mensaje=str(e)[:200].replace("\n", " "))
        fila["segundos"] = round(time.time() - t0, 2)
        _registrar(raiz, fila)
    return fallos


if __name__ == "__main__":
    n = capturar()
    print(f"Consultas fallidas: {n} de {len(MUNICIPIOS)}")
