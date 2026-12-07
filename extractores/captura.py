"""Captura a la capa Bronce con bitacora. Uso: python -m extractores.captura --modo historico|incremental"""
import argparse
import csv
import hashlib
import json
import os
import time
from datetime import date, datetime, timezone
from pathlib import Path

from .base import ExtractorEtico
from .fuentes import peticiones

RAIZ = Path(__file__).resolve().parent.parent
CAMPOS_BITACORA = ["timestamp_utc", "run_id", "modo", "fuente", "municipio", "resultado",
                   "http_status", "bytes", "segundos", "mensaje"]


def _registrar(raiz, fila):
    ruta = Path(raiz) / "calidad" / "bitacora_captura.csv"
    ruta.parent.mkdir(parents=True, exist_ok=True)
    nuevo = not ruta.exists()
    with open(ruta, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS_BITACORA)
        if nuevo:
            w.writeheader()
        w.writerow(fila)


def guardar_bronce(raiz, p, respuesta, cuerpo_json, run_id, modo, ahora):
    """Guarda la respuesta tal como llego, dentro de un sobre con metadatos de captura (linaje)."""
    crudo = respuesta.content
    sobre = {
        "meta": {
            "fuente": p["fuente"], "municipio": p["municipio"], "url": p["url"], "modo": modo,
            "fecha_captura_utc": ahora.isoformat(), "http_status": respuesta.status_code,
            "sha256_respuesta": hashlib.sha256(crudo).hexdigest(), "run_id": run_id,
        },
        "respuesta": cuerpo_json,
    }
    carpeta = Path(raiz) / "data" / "bronce" / p["fuente"] / f"fecha_captura={ahora.date().isoformat()}"
    carpeta.mkdir(parents=True, exist_ok=True)
    nombre = f"{p['municipio']}_{p['inicio']}_{p['fin']}_{ahora.strftime('%H%M%S')}.json"
    ruta = carpeta / nombre
    ruta.write_text(json.dumps(sobre, ensure_ascii=False), encoding="utf-8")
    return ruta


def ya_capturado(raiz, p):
    """En modo historico, un tramo ya guardado en Bronce no se vuelve a pedir (captura idempotente)."""
    carpeta = Path(raiz) / "data" / "bronce" / p["fuente"]
    return any(carpeta.glob(f"fecha_captura=*/{p['municipio']}_{p['inicio']}_{p['fin']}_*.json"))


def _pedir(raiz, p, ext, run_id, modo, resultado_si_falla="error"):
    """Una peticion con su fila de bitacora. Devuelve True si termino bien."""
    t0 = time.time()
    ahora = datetime.now(timezone.utc)
    fila = dict(timestamp_utc=ahora.isoformat(timespec="seconds"), run_id=run_id, modo=modo,
                fuente=p["fuente"], municipio=p["municipio"])
    try:
        r = ext.get(p["url"])
        guardar_bronce(raiz, p, r, r.json(), run_id, modo, ahora)
        fila.update(resultado="ok", http_status=r.status_code, bytes=len(r.content),
                    mensaje=getattr(r, "nota_robots", ""))
        bien = True
    except Exception as e:  # se registra siempre: nada falla en silencio
        fila.update(resultado=resultado_si_falla, http_status="", bytes=0,
                    mensaje=str(e)[:200].replace("\n", " "))
        bien = False
    fila["segundos"] = round(time.time() - t0, 2)
    _registrar(raiz, fila)
    return bien


def ejecutar(modo, hoy=None, ext=None, raiz=RAIZ, pausa_reintento=60):
    """Devuelve el numero de peticiones fallidas DESPUES del reintento.

    E3 · cierre del hallazgo H-02: una peticion que falla (tiempo agotado, respuesta vacia del servicio) ya no vuelve
    fallida toda la corrida de inmediato. Su primer intento queda en la bitacora como "reintento" y, al final de la
    corrida y despues de una pausa, se pide una sola vez mas; solo si vuelve a fallar se registra "error".
    """
    hoy = hoy or date.today()
    ext = ext or ExtractorEtico()
    run_id = os.environ.get("GITHUB_RUN_ID", "local")
    pendientes, omitidas = [], 0
    for p in peticiones(modo, hoy):
        if modo == "historico" and ya_capturado(raiz, p):
            omitidas += 1
            continue
        if not _pedir(raiz, p, ext, run_id, modo, resultado_si_falla="reintento"):
            pendientes.append(p)
    if pendientes:
        print(f"Peticiones a reintentar: {len(pendientes)} (pausa de {pausa_reintento} s)")
        time.sleep(pausa_reintento)
    fallos = sum(not _pedir(raiz, p, ext, run_id, modo) for p in pendientes)
    if omitidas:
        print(f"Tramos historicos ya presentes en Bronce (omitidos): {omitidas}")
    return fallos


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--modo", choices=["historico", "incremental"], default="incremental")
    args = ap.parse_args()
    n = ejecutar(args.modo)
    print(f"Peticiones fallidas: {n}")
    raise SystemExit(1 if n else 0)
