"""Pruebas del analisis multivariado de E3 (PCA, MANOVA, Mardia, M de Box) con datos simulados."""
import numpy as np
import pytest

from laboratorio import multivariado as mv
from tablero import datos


def _grupos(desplazamiento, n=60, semilla=0):
    rng = np.random.default_rng(semilla)
    X = rng.normal(size=(3 * n, 3))
    grupos = np.repeat(["a", "b", "c"], n)
    X[grupos == "b"] += desplazamiento
    return X, grupos


def test_pca_explica_toda_la_varianza_y_es_reproducible():
    X, _ = _grupos(0)
    X[:, 1] = X[:, 0] * 2 + 0.1 * X[:, 1]  # dos variables casi iguales -> PC1 grande
    r1, r2 = mv.pca(X), mv.pca(X)
    assert r1["explicada"].sum() == pytest.approx(1.0)
    assert r1["explicada"][0] > 0.6
    assert np.allclose(r1["cargas"], r2["cargas"])


def test_manova_detecta_diferencia_y_no_la_inventa():
    X, g = _grupos(1.5)
    assert mv.manova(X, g)["p_pillai"] < 0.001
    X, g = _grupos(0.0, semilla=3)
    r = mv.manova(X, g)
    assert r["p_pillai"] > 0.01 and 0 < r["wilks"] <= 1


def test_mardia_y_box_m_con_datos_normales():
    X, g = _grupos(0.0, n=200, semilla=1)
    assert mv.mardia(X)["p_asimetria"] > 0.01
    assert mv.box_m(X, g)["p"] > 0.01


def test_tablero_lee_resultados_e3():
    pca = datos.cargar_pca()
    assert set(pca["zona"]) == {"costa", "valle", "sierra"}
    assert len(datos.resumen_zonas(pca)) == 20  # 10 municipios x 2 temporadas
    assert "manova" in datos.cargar_manova()
