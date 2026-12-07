"""Pruebas de la preparacion de la serie y de las metricas de error del pronostico."""
import math

import numpy as np
import pandas as pd

from laboratorio import pronostico as p
from laboratorio import pronostico as pr


def test_serie_mensual_completa_y_division():
    y = p.preparar_serie()["lluvia_total_mm"]
    assert len(y) >= 36
    assert str(y.index.freqstr).startswith("MS")
    entrenamiento, prueba = p.dividir(y)
    assert len(prueba) == p.MESES_PRUEBA and entrenamiento.index[-1] < prueba.index[0]


def test_metricas_excluyen_meses_sin_lluvia_del_mape():
    m = p.metricas([0.0, 100.0, 200.0], [10.0, 110.0, 180.0])
    assert m["MAE"] == 40 / 3
    assert math.isclose(m["RMSE"], math.sqrt((100 + 100 + 400) / 3))
    assert math.isclose(m["MAPE"], (10 / 100 + 20 / 200) / 2 * 100)


def test_huella_reproducibilidad_es_estable():
    h1, h2 = p.huella_reproducibilidad(), p.huella_reproducibilidad()
    assert h1["sha256_datos"] == h2["sha256_datos"] and len(h1["sha256_datos"]) == 64
    assert "statsmodels" in h1["versiones"]


def test_ingenuo_estacional_repite_el_mismo_mes_del_ano_anterior():
    y = pd.Series(np.arange(36, dtype=float))
    res, pred = pr.ingenuo_estacional(y, 12)
    assert pred["mean"].tolist() == list(range(24, 36))
    assert (pred["superior"] > pred["mean"]).all() and (pred["inferior"] < pred["mean"]).all()
    assert len(res.resid) == 24


def test_climatologia_promedia_cada_mes():
    y = pd.Series([10.0 * (i % 12) + (i // 12) for i in range(36)])  # mes m vale 10*m + ano
    _, pred = pr.climatologia(y, 12)
    assert pred["mean"].round(6).tolist() == [10.0 * m + 1 for m in range(12)]


def test_validacion_rodante_con_baselines():
    idx = pd.date_range("2021-01-01", periods=48, freq="MS")
    y = pd.Series([100.0 if i % 12 in (6, 7, 8) else 0.0 for i in range(48)], index=idx)
    cand = [(m, "mm") for m in pr.REFERENCIAS]
    mae = pr.validacion_rodante(y, cand, {"mm": None}, cortes=5, h=12)
    assert all(len(v) == 5 for v in mae.values())
    assert all(abs(x) < 1e-9 for v in mae.values() for x in v)  # serie perfectamente estacional: error 0
