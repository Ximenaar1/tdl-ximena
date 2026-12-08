"""E3 · Plata se guarda en el formato pedido, nunca quedan dos versiones y se lee igual en cualquier formato."""
import pandas as pd
import pytest

from pipeline import ejecutar


def _plata():
    return pd.DataFrame({"fecha": ["2026-01-01", "2026-01-02"], "municipio": ["Colima", "Colima"],
                         "lluvia_mm": [0.0, 3.5]})


def test_csv_y_lectura(tmp_path):
    (tmp_path / "data" / "plata").mkdir(parents=True)
    ruta = ejecutar.guardar_plata(_plata(), tmp_path, "csv")
    assert ruta.name == "clima_diario.csv.gz"
    leida = ejecutar.leer_plata(tmp_path, columnas=["fecha", "lluvia_mm"])
    assert list(leida.columns) == ["fecha", "lluvia_mm"] and leida["lluvia_mm"].sum() == 3.5


def test_parquet_borra_el_csv_viejo(tmp_path):
    pytest.importorskip("pyarrow")
    (tmp_path / "data" / "plata").mkdir(parents=True)
    ejecutar.guardar_plata(_plata(), tmp_path, "csv")
    ruta = ejecutar.guardar_plata(_plata(), tmp_path, "parquet")
    assert ruta.name == "clima_diario.parquet"
    assert not (tmp_path / ejecutar.PLATA_CSV).exists()
    assert ejecutar.leer_plata(tmp_path)["lluvia_mm"].tolist() == [0.0, 3.5]
    # la fecha se lee igual que desde el CSV (texto), para no romper a quien la recorta con [:7]
    assert ejecutar.leer_plata(tmp_path)["fecha"].tolist() == ["2026-01-01", "2026-01-02"]


def test_sin_pyarrow_usa_csv(tmp_path, monkeypatch):
    monkeypatch.setattr(ejecutar, "hay_parquet", lambda: False)
    (tmp_path / "data" / "plata").mkdir(parents=True)
    assert ejecutar.guardar_plata(_plata(), tmp_path).name == "clima_diario.csv.gz"
