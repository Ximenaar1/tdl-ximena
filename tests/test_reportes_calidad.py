"""Los generadores de reportes de calidad corren de punta a punta (escriben en una carpeta temporal, nunca en docs/).
Agregadas el 8-dic-2026 porque la cobertura bajo a 54 % con el codigo nuevo de E2 y E3 sin pruebas."""
import json

import numpy as np
import pandas as pd

from calidad import fiabilidad, iso
from extractores import verificar_robots
from laboratorio import optimizacion


def test_contraste_wcag():
    assert iso.contraste("#000000", "#FFFFFF") == 21.0
    assert iso.contraste("#FFFFFF", "#FFFFFF") == 1.0


def test_iso_completo_con_datos_reales(tmp_path, monkeypatch):
    """Mide ISO 25010 y 25012 con los datos del repositorio; el pipeline y ruff se simulan para que sea rapido."""
    monkeypatch.setattr(iso, "SALIDA", tmp_path)
    monkeypatch.setattr(iso, "medir_pipeline", lambda raiz=None, repeticiones=3: {
        "repeticiones": 1, "tiempo_medio_s": 1.5, "memoria_pico_mb": 100.0})
    monkeypatch.setattr(iso, "_ruff", lambda raiz: (0, 0))
    iso.main()
    datos = json.loads((tmp_path / "calidad-iso.json").read_text(encoding="utf-8"))
    assert datos["iso25012"]["unicidad"]["cumple"] is True
    assert datos["iso25012"]["completitud"]["porcentaje_meses_completos"] >= 95
    texto = (tmp_path / "calidad-iso.md").read_text(encoding="utf-8")
    assert "ISO/IEC 25010" in texto and "Fiabilidad" in texto


def test_fiabilidad_reporte_completo(tmp_path, monkeypatch):
    monkeypatch.setattr(fiabilidad, "SALIDA", tmp_path)
    fiabilidad.main()
    r = json.loads((tmp_path / "fiabilidad.json").read_text(encoding="utf-8"))
    v = r["ventanas_6h_ultimos_14_dias"]
    assert 0 <= v["ventanas_con_corrida"] <= v["ventanas_esperadas"]
    assert 0 <= r["ultimos_14_dias"]["disponibilidad"] <= 100
    assert "MTBF" in (tmp_path / "fiabilidad.md").read_text(encoding="utf-8")


def test_reporte_de_optimizacion(tmp_path, monkeypatch):
    monkeypatch.setattr(optimizacion, "SALIDA", tmp_path)
    rng = np.random.default_rng(1)
    filas = [{"formato": f, "tiempo_total_s": b + rng.normal(0, 0.02), "escritura_plata_s": 0.3 if f == "csv" else 0.1,
              "lectura_plata_s": 0.08 + rng.normal(0, 0.005), "memoria_mb": 300 + rng.normal(0, 1),
              "tamano_mb": 0.8 if f == "csv" else 0.5, "oro": {"a": "x"}}
             for f, b in [("csv", 2.4), ("parquet", 1.9)] * 5]
    optimizacion.escribir(pd.DataFrame(filas))
    texto = (tmp_path / "optimizacion.md").read_text(encoding="utf-8")
    assert "idéntico byte a byte" in texto and "Con Parquet bajaron" in texto


class _Respuesta:
    status_code = 200
    text = "User-agent: *\nDisallow: /api/\n"


def test_verificar_robots_guarda_evidencia_sin_internet(tmp_path, monkeypatch):
    monkeypatch.setattr(verificar_robots, "DESTINO", tmp_path)
    monkeypatch.setattr(verificar_robots.requests, "get", lambda *a, **k: _Respuesta())
    verificar_robots.main()
    resumen = (tmp_path / "resumen-robots.txt").read_text(encoding="utf-8")
    assert "permitida" in resumen and len(list(tmp_path.glob("robots-*.txt"))) == 4
