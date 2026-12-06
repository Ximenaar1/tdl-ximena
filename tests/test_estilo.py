"""Pruebas de la presentacion "Cielo vivo": el HTML usa las cifras que recibe de datos.py y no trae emojis."""
import re

from tablero import datos, escenas, estilo

EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")


def test_cada_cielo_tiene_sus_colores_en_el_css():
    for cielo, t in estilo.CIELOS.items():
        css = estilo.css(cielo)
        assert t["c1"] in css and t["base"] in css and "__" not in css


def test_cielo_segun_la_lluvia():
    assert [datos.cielo_de_mm(x) for x in (0, 5, 40)] == ["despejado", "nublado", "tormenta"]


def test_ficha_y_escena_de_resultado_usan_las_cifras_de_datos():
    siete, _ = datos.pronostico_7_dias()
    f = datos.ficha_evento("Minatitlán", "2027-08-15", siete, datos.cargar_oro())
    assert f["nivel"] == "alto" and f["decision"] == "Lluvia probable en tu evento" and f["cielo"] == "tormenta"
    html = escenas.resultado(f, "Minatitlán · sierra · dom 15 ago 2027", "base")
    assert "Lluvia probable en tu evento" in html and "28 de cada 31" in html and '"rayos": true' in html
    assert escenas.FOTOS["sierra"]["id"] in html and not EMOJI.search(html)


def test_widgets_y_franja_muestran_lo_que_reciben():
    w = estilo.widget("gota", "Lluvia", "35", "mm", "pie", barra=0.88)
    assert "--meta:35" in w and "<small>mm</small>" in w and "width:88%" in w
    franja = estilo.franja_semana([{"fecha": "2026-12-02", "dia": "mié", "num": "2 dic", "mm": 12.0, "tmax": 29.0,
                                    "cielo": "tormenta"}], seleccion="2026-12-02")
    assert "12 mm" in franja and "29°" in franja and 'class="d sel"' in franja


def test_solo_fotos_de_colima_y_sin_emojis():
    assert set(escenas.FOTOS) == {"portada", "costa", "valle", "sierra"}
    hoy = {"fecha": "2026-12-02", "dia": "mié", "num": "2 dic", "mm": 0.0, "tmax": 30.0, "viento": 10.0,
           "cielo": "despejado"}
    html = escenas.portada("despejado", hoy, [hoy])
    assert escenas.FOTOS["portada"]["id"] in html and 'data-meta="30"' in html
    assert not EMOJI.search(html + estilo.pie(escenas.creditos_html()) + estilo.encabezado("T", "x", "c", 1))
    assert "Unsplash License" in escenas.creditos_html()


def test_fondo_animado_llueve_solo_si_no_esta_despejado():
    assert '"gotas"' not in escenas.fondo("despejado")
    assert '"gotas": 170' in escenas.fondo("nublado") and '"rayos": true' in escenas.fondo("tormenta")
    dia = {"fecha": "2026-12-02", "dia": "mié", "num": "2 dic", "mm": 12.0, "tmax": 29.0}
    assert 'class="gotas"' in estilo.franja_semana([{**dia, "cielo": "tormenta"}])
    assert 'class="gotas"' not in estilo.franja_semana([{**dia, "mm": 0.0, "cielo": "despejado"}])
    assert 'class="contar" style="--meta:338"' in estilo.widget("gota", "Lluvia", "338", "mm")


def test_css_sin_signo_menor_que():
    """st.html borra todo el bloque de estilos si su texto contiene "<" (proteccion de DOMPurify)."""
    for cielo in estilo.CIELOS:
        css = estilo.css(cielo)
        assert "<" not in css[len("<style>"):-len("</style>")]
