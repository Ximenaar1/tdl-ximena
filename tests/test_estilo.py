"""Pruebas de la presentacion: el HTML usa las cifras que recibe y no trae emojis."""
import re

from tablero import datos, estilo

EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")


def test_iconos_por_cantidad_de_lluvia():
    assert [estilo.icono_de_lluvia(x) for x in (0, 5, 15, 40)] == ["sol", "llovizna", "lluvia", "tormenta"]
    assert estilo.icono_de_lluvia(float("nan")) == "sol"


def test_tarjeta_resultado_usa_la_frase_de_datos_sin_emoji():
    siete, _ = datos.pronostico_7_dias()
    r = datos.consultar_evento("Minatitlán", "2027-08-15", siete, datos.cargar_oro())
    html = estilo.tarjeta_resultado(r["nivel"], r["titulo"], r["detalle"])
    assert "Riesgo de lluvia alto" in html and "28 de cada 31" in html
    assert not EMOJI.search(html)


def test_semana_e_indicadores_muestran_las_cifras_recibidas():
    html = estilo.tarjetas_semana([{"nombre": "lun", "fecha": "30 nov", "mm": 35.0, "tmax": 29.0}])
    assert "35 <small>mm</small>" in html and "29 °C" in html and "width:88%" in html
    ind = estilo.indicadores([{"icono": "base", "valor": 93, "sufijo": " %", "texto": "x"}])
    assert "--meta:93" in ind
    assert not EMOJI.search(estilo.hero("¿Va a llover en tu evento?", "texto") + estilo.pie("c"))


def test_escenas_usan_foto_y_texto_recibido():
    from tablero import escenas

    html = escenas.resultado("alto", "Reserva toldo.", "Minatitlán · ago 2027", "base")
    assert escenas.FOTOS["alto"]["id"] in html and "Reserva toldo." in html and '"rayos": true' in html
    assert "Riesgo de lluvia <em>alto</em>" in html
    assert escenas.FOTOS["portada"]["id"] in escenas.portada()
    assert "Unsplash License" in escenas.creditos_html()
