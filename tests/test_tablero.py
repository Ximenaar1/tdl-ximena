"""Pruebas de los datos del tablero (sin Streamlit)."""
import pandas as pd

from tablero import datos


def test_nombre_mes():
    assert datos.nombre_mes("2027-09") == "septiembre de 2027"


def test_frases_cliente_usan_el_pico_y_las_temporadas():
    pron = pd.DataFrame({"mes": ["2026-11", "2026-12", "2027-08", "2027-09"],
                         "pronostico_mm": [20.0, 10.0, 230.0, 275.0],
                         "minimo_95_mm": [0.0, 0.0, 50.0, 97.0], "maximo_95_mm": [200.0, 190.0, 400.0, 453.0]})
    frases = datos.frases_cliente(pron)
    assert "septiembre de 2027" in frases[0] and "275 mm" in frases[0] and "97 a 453" in frases[0]
    assert "agosto de 2027 a septiembre de 2027" in frases[1]
    assert "noviembre de 2026 a diciembre de 2026" in frases[2]


def test_datos_reales_del_tablero_se_leen():
    assert len(datos.cargar_pronostico()) == 12
    siete, captura = datos.pronostico_7_dias()
    assert captura is not None and siete["municipio"].nunique() == 10
    ind = datos.indicadores_calidad()
    assert ind["registros_cuarentena"] >= 0 and ind["registros_plata"] > 0


def test_textos_sencillos():
    assert datos.fecha_corta("2026-11-30") == "lun 30 nov"
    assert datos.mes_corto("2027-09") == "sep 2027"
    assert datos.icono_lluvia(0)[1] == "sin lluvia" and datos.icono_lluvia(35)[1] == "lluvia fuerte"
    assert [datos.riesgo_mes(x) for x in (5, 50, 250)] == ["bajo", "medio", "alto"]


def test_consulta_de_evento_usa_pronostico_o_historia():
    siete = pd.DataFrame({"municipio": ["Colima"], "fecha": ["2026-12-02"], "lluvia_mm": [12.0]})
    oro = datos.cargar_oro()
    cerca = datos.consultar_evento("Colima", "2026-12-02", siete, oro)
    assert cerca["fuente"] == "pronóstico" and cerca["nivel"] == "alto"
    lejos = datos.consultar_evento("Minatitlán", "2027-08-15", siete, oro)
    assert lejos["fuente"] == "historia" and lejos["nivel"] == "alto"
    assert datos.consultar_evento("Colima", "2027-03-15", siete, oro)["nivel"] == "bajo"
    assert set(datos.perfil_zonas(oro).index) == {"costa", "valle", "sierra"}
