"""Pruebas del experimento de E2 con tiempos SIMULADOS (no se corre el experimento real)."""
import numpy as np
import pytest

from laboratorio import experimento as ex


def _simulado(d, semilla=0):
    rng = np.random.default_rng(semilla)
    t = 1.0 + 0.30 * (d["lector"] == "pandas") - 0.10 * (d["formato"] == "parquet") + 0.05 * (d["bloque"] - 2)
    return d.assign(tiempo_s=t + rng.normal(0, 0.01, len(d)))


def test_diseno_2k_balanceado_y_aleatorio():
    d = ex.diseno_2k()
    assert len(d) == 24 and d.groupby(list(ex.FACTORES)).size().eq(3).all()
    assert d.groupby("bloque").size().eq(8).all()
    assert d.equals(ex.diseno_2k())  # misma semilla, mismo orden


def test_efectos_recupera_los_efectos_simulados():
    tabla = ex.efectos_2k(_simulado(ex.diseno_2k())).set_index("termino")
    assert tabla.loc["C", "efecto"] == pytest.approx(0.30, abs=0.02)
    assert tabla.loc["A", "efecto"] == pytest.approx(-0.10, abs=0.02)
    assert tabla.loc["C", "p"] < 0.001 and tabla.loc["B", "p"] > 0.01
    assert tabla.loc["bloque", "p"] < 0.001


def test_anova_dos_vias_suma_de_cuadrados():
    d = ex.diseno_dos_vias().assign(bloque=2)
    d = _simulado(d.assign(lector=np.where(d["hilos"] == 4, "pandas", "json")))
    av = ex.anova_dos_vias(d)
    total = ((d["tiempo_s"] - d["tiempo_s"].mean()) ** 2).sum()
    assert av["SS"].sum() == pytest.approx(total)
    assert av.set_index("fuente").loc["hilos", "p"] < 0.001


def test_fraccion_y_alias():
    m, relacion, alias = ex.fraccion_2k_1()
    assert len(m) == 8 and len(ex.matriz_2k(4)) == 16
    assert (m["D"] == m["A"] * m["B"] * m["C"]).all() and relacion == "I = ABCD"
    assert "AB = CD" in alias and "D = ABC" in alias


def test_procesar_lee_toda_la_copia_local(tmp_path):
    rutas = ex.rutas_bronce()[:20]
    a = ex.procesar(rutas, "csv", 1, "json", tmp_path / "a")
    b = ex.procesar(rutas, "csv", 4, "pandas", tmp_path / "b")
    assert a["errores"] == b["errores"] == 0 and a["filas"] == b["filas"] > 0
