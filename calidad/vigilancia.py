"""Observabilidad de la captura (cierre de H-01 y tendencia de E3). Solo usa la biblioteca estandar de Python.

1. `toca`: el flujo `captura` ahora se despierta CADA HORA, pero solo captura si hace falta:
   - si la ultima corrida fallo (se reintenta a la hora siguiente, no seis horas despues), o
   - si la ultima corrida exitosa empezo hace mas de 5.5 horas (cadencia normal de 6 horas).
   Asi, cuando GitHub se salta un horario o una corrida falla, la captura se recupera en una hora sin descargar
   24 veces al dia ni llenar el repositorio de archivos repetidos.
2. `salud`: revisa la frescura de los datos. Si la ultima corrida exitosa tiene mas de 24 horas, o el ultimo dia
   confirmado de Plata tiene mas de 10 dias (Open-Meteo confirma con unos 5 a 7 dias de retraso), hay alerta;
   el flujo `vigilancia` abre un issue y lo cierra solo cuando todo vuelve a la normalidad.

Uso: python -m calidad.vigilancia toca | salud      (escribe la salida en $GITHUB_OUTPUT si existe)
"""
import csv
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BITACORA = RAIZ / "calidad" / "bitacora_captura.csv"
REPORTE_PIPELINE = RAIZ / "docs" / "E1" / "reporte_pipeline.md"
CADENCIA = timedelta(hours=5, minutes=30)
MAX_SIN_CAPTURA = timedelta(hours=24)
MAX_RETRASO_DATOS = timedelta(days=10)


def corridas(ruta=BITACORA):
    """Lista de corridas [(inicio, exitosa)] ordenada por tiempo. Igual que calidad/fiabilidad.py: una corrida es
    exitosa si todas sus peticiones terminaron en "ok"; los primeros intentos marcados "reintento" no cuentan."""
    por_corrida = {}
    with open(ruta, encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            if fila["resultado"] == "reintento":
                continue
            t = datetime.fromisoformat(fila["timestamp_utc"])
            if t.tzinfo is None:
                t = t.replace(tzinfo=timezone.utc)
            inicio, ok = por_corrida.get(fila["run_id"], (t, True))
            por_corrida[fila["run_id"]] = (min(inicio, t), ok and fila["resultado"] == "ok")
    return sorted(por_corrida.values())


def toca_capturar(lista, ahora):
    """(capturar, motivo)."""
    if not lista:
        return True, "no hay corridas en la bitacora"
    if not lista[-1][1]:
        return True, "la ultima corrida fallo: se reintenta"
    ultima_ok = lista[-1][0]
    if ahora - ultima_ok >= CADENCIA:
        return True, f"la ultima corrida exitosa fue hace {_horas(ahora - ultima_ok)} h"
    return False, f"la ultima corrida exitosa fue hace {_horas(ahora - ultima_ok)} h (menos de 5.5 h)"


def ultimo_dia_plata(ruta=REPORTE_PIPELINE):
    """Ultimo dia confirmado en Plata, leido del reporte que escribe el pipeline (evita instalar pandas)."""
    if not Path(ruta).exists():
        return None
    for linea in Path(ruta).read_text(encoding="utf-8").splitlines():
        if linea.startswith("Ultimo dia en Plata:"):
            return datetime.fromisoformat(linea.split(":", 1)[1].strip()[:10]).replace(tzinfo=timezone.utc)
    return None


def salud(lista, ultimo_dia, ahora):
    """Devuelve {'alerta': bool, 'problemas': [...], ...} con la frescura de la captura y de los datos."""
    exitosas = [t for t, ok in lista if ok]
    problemas = []
    sin_captura = ahora - exitosas[-1] if exitosas else None
    if sin_captura is None or sin_captura > MAX_SIN_CAPTURA:
        horas = "nunca" if sin_captura is None else f"hace {_horas(sin_captura)} h"
        problemas.append(f"La ultima captura exitosa fue {horas} (limite: 24 h).")
    retraso = ahora - ultimo_dia if ultimo_dia else None
    if retraso is not None and retraso > MAX_RETRASO_DATOS:
        problemas.append(f"El ultimo dia confirmado en Plata es {ultimo_dia.date()}, hace {retraso.days} dias "
                         "(limite: 10 dias).")
    return {"alerta": bool(problemas), "problemas": problemas,
            "ultima_captura_exitosa": exitosas[-1].isoformat() if exitosas else None,
            "ultimo_dia_plata": ultimo_dia.date().isoformat() if ultimo_dia else None,
            "revisado": ahora.isoformat(timespec="seconds")}


def _horas(delta):
    return round(delta.total_seconds() / 3600, 1)


def _salida(**valores):
    ruta = os.environ.get("GITHUB_OUTPUT")
    if ruta:
        with open(ruta, "a", encoding="utf-8") as f:
            for k, v in valores.items():
                f.write(f"{k}={v}\n")


def main(argv=None):
    accion = (argv or sys.argv[1:] or ["salud"])[0]
    ahora = datetime.now(timezone.utc)
    lista = corridas()
    if accion == "toca":
        capturar, motivo = toca_capturar(lista, ahora)
        print(f"Capturar: {'si' if capturar else 'no'} ({motivo})")
        _salida(capturar=str(capturar).lower())
    else:
        r = salud(lista, ultimo_dia_plata(), ahora)
        print(json.dumps(r, indent=2, ensure_ascii=False))
        cuerpo = "\n".join(f"- {p}" for p in r["problemas"]) or "Sin problemas."
        Path(os.environ.get("RUNNER_TEMP", "/tmp"), "alerta.md").write_text(
            f"{cuerpo}\n\nRevisado: {r['revisado']} · ultima captura exitosa: {r['ultima_captura_exitosa']} · "
            f"ultimo dia en Plata: {r['ultimo_dia_plata']}\n\nAbierto automaticamente por el flujo `vigilancia`; se "
            "cierra solo cuando los datos vuelven a estar al dia.\n", encoding="utf-8")
        _salida(alerta=str(r["alerta"]).lower())


if __name__ == "__main__":
    main()
