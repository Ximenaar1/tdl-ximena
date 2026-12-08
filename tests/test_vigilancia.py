"""Observabilidad: cuando toca capturar y cuando se abre una alerta (datos SIMULADOS)."""
import csv
from datetime import datetime, timedelta, timezone

from calidad import vigilancia as v

AHORA = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)


def _bitacora(tmp_path, filas):
    ruta = tmp_path / "bitacora.csv"
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["timestamp_utc", "run_id", "modo", "fuente", "municipio", "resultado", "http_status", "bytes",
                    "segundos", "mensaje"])
        for hace_h, run, res in filas:
            t = (AHORA - timedelta(hours=hace_h)).isoformat()
            w.writerow([t, run, "incremental", "x", "y", res, 200, 1, 1, ""])
    return v.corridas(ruta)


def test_no_captura_si_la_ultima_exitosa_es_reciente(tmp_path):
    lista = _bitacora(tmp_path, [(3, "a", "ok"), (3, "a", "ok")])
    assert v.toca_capturar(lista, AHORA)[0] is False


def test_captura_si_pasaron_6_horas(tmp_path):
    lista = _bitacora(tmp_path, [(6, "a", "ok")])
    assert v.toca_capturar(lista, AHORA)[0] is True


def test_reintenta_a_la_hora_si_la_ultima_fallo(tmp_path):
    lista = _bitacora(tmp_path, [(7, "a", "ok"), (1, "b", "ok"), (1, "b", "error")])
    assert v.toca_capturar(lista, AHORA)[0] is True


def test_un_reintento_exitoso_no_cuenta_como_falla(tmp_path):
    lista = _bitacora(tmp_path, [(1, "b", "reintento"), (1, "b", "ok")])
    assert lista[-1][1] is True and v.toca_capturar(lista, AHORA)[0] is False


def test_alerta_por_captura_vieja_y_datos_atrasados(tmp_path):
    lista = _bitacora(tmp_path, [(30, "a", "ok")])
    r = v.salud(lista, AHORA - timedelta(days=12), AHORA)
    assert r["alerta"] is True and len(r["problemas"]) == 2


def test_sin_alerta_cuando_todo_esta_al_dia(tmp_path):
    lista = _bitacora(tmp_path, [(2, "a", "ok")])
    assert v.salud(lista, AHORA - timedelta(days=7), AHORA)["alerta"] is False


def test_ultimo_dia_plata_se_lee_del_reporte(tmp_path):
    ruta = tmp_path / "reporte.md"
    ruta.write_text("# Reporte\nUltimo dia en Plata: 2026-11-29\n", encoding="utf-8")
    assert v.ultimo_dia_plata(ruta).date().isoformat() == "2026-11-29"
