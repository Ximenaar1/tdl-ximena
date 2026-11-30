"""Estilo visual del tablero: paleta, tipografia, iconos SVG, ilustraciones y piezas de HTML.

Concepto "cielo de Colima": fondo azul noche, acentos de clima (azul lluvia, ambar sol, coral alerta).
Aqui solo hay presentacion: ninguna cifra se calcula en este modulo; todas llegan desde tablero/datos.py.
Iconos e ilustraciones: dibujos SVG lineales propios del proyecto (sin imagenes de terceros).
"""
import base64
from html import escape
from pathlib import Path

ASSETS = Path(__file__).resolve().parent / "assets"

COLOR = {
    "fondo": "#070B16", "superficie": "#0E1526", "borde": "rgba(255,255,255,0.08)",
    "texto": "#E8ECF5", "suave": "#8C97AD", "lluvia": "#5AA9FF", "sol": "#F5B544", "alerta": "#FF6B5E",
    "bajo": "#4FD1A1", "medio": "#F5B544", "alto": "#FF6B5E",
    "costa": "#5AA9FF", "valle": "#4FD1A1", "sierra": "#C792EA",
}
COLOR_NIVEL = {"bajo": COLOR["bajo"], "medio": COLOR["medio"], "alto": COLOR["alto"], None: COLOR["suave"]}

# ---------------- Iconos SVG lineales (24x24, trazo = color del texto) ----------------
_NUBE = '<path d="M7 18h10.5a4 4 0 0 0 .6-7.95A6 6 0 0 0 6.3 8.6 4.7 4.7 0 0 0 7 18z"/>'
_NUBE_ALTA = '<path d="M7 14h10.5a3.6 3.6 0 0 0 .5-7.15A5.4 5.4 0 0 0 6.4 5.6 4.2 4.2 0 0 0 7 14z"/>'
ICONOS = {
    "sol": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2'
           'M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    "llovizna": _NUBE_ALTA + '<path d="M8 18v.01M12 19v.01M16 18v.01M10 21v.01M14 21v.01"/>',
    "lluvia": _NUBE_ALTA + '<path d="M8 17l-1 4M12 17l-1 4M16 17l-1 4"/>',
    "tormenta": _NUBE_ALTA + '<path d="M13 15l-3 4h4l-3 4"/>',
    "nube": _NUBE,
    "ubicacion": '<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    "calendario": '<rect x="3.5" y="5" width="17" height="15.5" rx="2.5"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
    "barras": '<path d="M4 20V10M10 20V4M16 20v-7M21 20H3"/>',
    "mapa": '<path d="M9 4 3.5 6v14L9 18l6 2 5.5-2V4L15 6 9 4zM9 4v14M15 6v14"/>',
    "escudo": '<path d="M12 3 5 6v5.5c0 4.4 3 8 7 9.5 4-1.5 7-5.1 7-9.5V6l-7-3z"/><path d="m9 12 2 2 4-4"/>',
    "alerta": '<path d="M12 4 2.8 19.5h18.4L12 4z"/><path d="M12 10v4M12 17v.01"/>',
    "olas": '<path d="M2 9c2 0 2-1.5 4-1.5S8 9 10 9s2-1.5 4-1.5S16 9 18 9s2-1.5 4-1.5M2 14c2 0 2-1.5 4-1.5S8 14 10'
            ' 14s2-1.5 4-1.5 2 1.5 4 1.5 2-1.5 4-1.5M2 19c2 0 2-1.5 4-1.5S8 19 10 19s2-1.5 4-1.5 2 1.5 4 1.5 2-1.5 '
            '4-1.5"/>',
    "valle": '<path d="M2 19c3-5 6-7 10-7s7 2 10 7M2 19h20"/><path d="M12 12V8m0 0-2.5 2M12 8l2.5 2"/>',
    "montana": '<path d="M2 20 9 7l4 7 2.5-4L22 20H2z"/><path d="m7.3 10 1.7 1.5L10.7 10"/>',
    "base": '<ellipse cx="12" cy="5.5" rx="7.5" ry="2.5"/><path d="M4.5 5.5v13c0 1.4 3.4 2.5 7.5 2.5s7.5-1.1 '
            '7.5-2.5v-13M4.5 12c0 1.4 3.4 2.5 7.5 2.5s7.5-1.1 7.5-2.5"/>',
    "lupa": '<circle cx="11" cy="11" r="6.5"/><path d="m20 20-4.2-4.2"/>',
    "termometro": '<path d="M14 14.8V5a2 2 0 0 0-4 0v9.8a4 4 0 1 0 4 0z"/>',
    "viento": '<path d="M3 8h11a3 3 0 1 0-3-3M3 12h16a3 3 0 1 1-3 3M3 16h7"/>',
}


def icono(nombre, tam=22, color="currentColor", grosor=1.7):
    return (f'<svg class="ico" width="{tam}" height="{tam}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            f'stroke-width="{grosor}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'{ICONOS[nombre]}</svg>')


def icono_de_lluvia(mm):
    """Icono segun los mismos cortes de datos.icono_lluvia (1, 10 y 30 mm)."""
    if mm != mm or mm < 1:  # NaN o sin lluvia
        return "sol"
    if mm < 10:
        return "llovizna"
    if mm < 30:
        return "lluvia"
    return "tormenta"


# ---------------- Ilustraciones (SVG propios) ----------------
VOLCAN = """<svg class="paisaje" viewBox="0 0 1440 420" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
<defs><linearGradient id="m1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1B2A4A"/>
<stop offset="1" stop-color="#0B1222"/></linearGradient>
<linearGradient id="m2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#111C33"/>
<stop offset="1" stop-color="#070B16"/></linearGradient></defs>
<path d="M0 300 L160 250 L300 280 L420 230 L520 260 L600 240 L700 120 L745 95 L770 100 L800 92 L840 120 L905 150
L960 130 L1010 70 L1035 58 L1060 66 L1120 140 L1220 210 L1330 240 L1440 220 L1440 420 L0 420Z" fill="url(#m1)"/>
<path d="M0 360 L120 330 L260 350 L380 310 L520 345 L640 320 L780 350 L900 315 L1040 345 L1180 320 L1300 350
L1440 330 L1440 420 L0 420Z" fill="url(#m2)"/>
<g class="fumarola"><circle cx="785" cy="70" r="16" fill="#C9D3E6" fill-opacity=".10"/>
<circle cx="800" cy="48" r="22" fill="#C9D3E6" fill-opacity=".07"/><circle cx="822" cy="22" r="28" fill="#C9D3E6"
fill-opacity=".05"/></g></svg>"""

ESCENA_ZONA = {
    "costa": """<svg viewBox="0 0 400 160" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
<circle cx="300" cy="70" r="34" fill="#F5B544" opacity=".35"/>
<path d="M0 105 Q50 95 100 105 T200 105 T300 105 T400 105 V160 H0Z" fill="#1E4E8C" opacity=".55"/>
<path d="M0 120 Q50 110 100 120 T200 120 T300 120 T400 120 V160 H0Z" fill="#163A6B" opacity=".8"/>
<path d="M0 138 Q50 130 100 138 T200 138 T300 138 T400 138 V160 H0Z" fill="#0E2647"/></svg>""",
    "valle": """<svg viewBox="0 0 400 160" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
<circle cx="90" cy="60" r="26" fill="#F5B544" opacity=".3"/>
<path d="M0 110 Q100 70 200 100 T400 90 V160 H0Z" fill="#1F5A4A" opacity=".6"/>
<path d="M0 130 Q120 100 230 125 T400 118 V160 H0Z" fill="#164338"/>
<path d="M0 148 Q150 130 400 145 V160 H0Z" fill="#0D2A24"/></svg>""",
    "sierra": """<svg viewBox="0 0 400 160" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
<g stroke="#5AA9FF" stroke-width="1.4" opacity=".45" class="gotas"><path d="M60 20l-6 18M120 10l-6 18M200 24l-6 18
M280 8l-6 18M350 22l-6 18M90 50l-6 18M240 46l-6 18M320 52l-6 18"/></g>
<path d="M0 160 L70 80 L120 115 L190 50 L260 120 L320 75 L400 140 V160Z" fill="#3B2B5C" opacity=".75"/>
<path d="M0 160 L90 110 L160 135 L240 95 L330 140 L400 120 V160Z" fill="#251B3D"/></svg>""",
}


def foto_base64(nombre):
    """Si existe tablero/assets/<nombre>.webp (foto con licencia libre), la devuelve lista para CSS."""
    ruta = ASSETS / f"{nombre}.webp"
    if not ruta.exists():
        return None
    return "data:image/webp;base64," + base64.b64encode(ruta.read_bytes()).decode()


# ---------------- CSS global ----------------
CSS = """
@import url('https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter:wght@400;500;600&display=swap');
:root{--fondo:#070B16;--superficie:#0E1526;--borde:rgba(255,255,255,.08);--texto:#E8ECF5;--suave:#8C97AD;
--lluvia:#5AA9FF;--sol:#F5B544;--alerta:#FF6B5E;--bajo:#4FD1A1;--medio:#F5B544;--alto:#FF6B5E;
--display:'Instrument Serif',Georgia,serif;--cuerpo:'Inter',system-ui,sans-serif;--radio:20px}
html,body,[class*="css"],.stApp{font-family:var(--cuerpo);color:var(--texto)}
.stApp{background:radial-gradient(1200px 600px at 70% -10%,#13254A 0%,transparent 60%),var(--fondo)}
#MainMenu,footer,header[data-testid="stHeader"],[data-testid="stToolbar"],[data-testid="stDecoration"]{display:none!important}
.block-container,[data-testid="stMainBlockContainer"],[data-testid="stAppViewBlockContainer"]{padding-top:0!important;max-width:1180px}
[data-testid="stAppViewContainer"]>section,[data-testid="stMain"]{padding-top:0!important}
.paso h2,.titulo-seccion h2,.zona h3,.grupo-zona,.resultado .nivel,.dia .mm,.indicador .cifra,.hero h1{font-family:'Instrument Serif',Georgia,serif!important;font-weight:400!important}
h1,h2,h3{font-family:var(--display)!important;letter-spacing:-.01em;font-weight:400!important}
.ico{vertical-align:-4px;flex:none}
/* ----- hero ----- */
.stApp{overflow-x:hidden}
.hero{position:relative;overflow:hidden;border-radius:0 0 32px 32px;width:100vw;margin-left:calc(50% - 50vw);padding:96px 0 150px;
 min-height:440px;background:linear-gradient(180deg,#0B1830 0%,#0F2346 55%,#152B52 100%)}
.hero.foto::before{content:"";position:absolute;inset:-4%;background:var(--foto) center/cover;
 animation:kenburns 28s ease-in-out infinite alternate;opacity:.55}
.hero::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(7,11,22,.15),rgba(7,11,22,.85))}
.hero .paisaje{position:absolute;left:0;right:0;bottom:0;width:100%;height:62%;z-index:1}
.hero .nubes{position:absolute;inset:0;z-index:1;background:
 radial-gradient(260px 70px at 20% 30%,rgba(200,215,240,.10),transparent 70%),
 radial-gradient(340px 80px at 75% 22%,rgba(200,215,240,.08),transparent 70%);animation:nubes 60s linear infinite alternate}
.hero .gotas-cielo{position:absolute;inset:0;z-index:1;opacity:.18;background-image:
 repeating-linear-gradient(105deg,transparent 0 22px,rgba(150,190,255,.55) 22px 23px,transparent 23px 60px);
 background-size:240px 240px;animation:llover 1.8s linear infinite;mask-image:linear-gradient(180deg,#000,transparent 75%)}
.hero .contenido{position:relative;z-index:3;max-width:1180px;margin:0 auto;padding:0 2.2rem}
.hero .contenido>*{max-width:760px}
.etiqueta{display:inline-flex;gap:8px;align-items:center;font-size:.78rem;letter-spacing:.12em;text-transform:uppercase;
 color:var(--suave);border:1px solid var(--borde);border-radius:999px;padding:6px 14px;background:rgba(255,255,255,.03)}
.hero h1{font-size:clamp(2.4rem,6vw,4.6rem);line-height:1.02;margin:18px 0 14px;color:#fff}
.hero p{font-size:clamp(1rem,1.6vw,1.2rem);color:#C5CEDF;max-width:620px}
@keyframes kenburns{from{transform:scale(1) translate(0,0)}to{transform:scale(1.12) translate(-2%,-1%)}}
@keyframes nubes{from{transform:translateX(-3%)}to{transform:translateX(3%)}}
@keyframes llover{from{background-position:0 0}to{background-position:-60px 240px}}
.fumarola{filter:blur(7px)}.fumarola circle{animation:humo 9s ease-in-out infinite alternate}
@keyframes humo{from{transform:translateY(0)}to{transform:translateY(-8px)}}
/* ----- buscador y resultado (vidrio) ----- */
.st-key-buscador{position:relative;z-index:5;margin-top:-110px;background:rgba(14,21,38,.72);backdrop-filter:blur(18px);
 -webkit-backdrop-filter:blur(18px);border:1px solid var(--borde);border-radius:var(--radio);padding:22px 24px 8px;
 box-shadow:0 30px 80px rgba(0,0,0,.45)}
.resultado{display:flex;gap:18px;align-items:flex-start;border-radius:16px;padding:18px 20px;margin:4px 0 14px;
 background:linear-gradient(135deg,color-mix(in srgb,var(--nivel) 18%,transparent),rgba(255,255,255,.02));
 border:1px solid color-mix(in srgb,var(--nivel) 45%,transparent)}
.resultado .nivel{font-family:var(--display);font-size:1.6rem;color:var(--nivel);line-height:1.1}
.resultado .frase{color:#D5DCEA;margin-top:6px;line-height:1.5}
.resultado .nota{color:var(--suave);font-size:.85rem;margin-top:8px}
.punto{width:14px;height:14px;border-radius:50%;background:var(--nivel);box-shadow:0 0 0 6px color-mix(in srgb,var(--nivel) 22%,transparent);
 margin-top:8px;flex:none;animation:latido 2.4s ease-in-out infinite}
@keyframes latido{50%{box-shadow:0 0 0 11px color-mix(in srgb,var(--nivel) 8%,transparent)}}
/* ----- secciones ----- */
.titulo-seccion{display:flex;gap:12px;align-items:center;margin:72px 0 6px}
.titulo-seccion .ico{color:var(--lluvia)}
.titulo-seccion h2{margin:0!important;padding:0!important;font-size:clamp(1.6rem,3vw,2.2rem)}
.bajada{color:var(--suave);margin:0 0 22px;max-width:720px;line-height:1.55}
.bajada b{color:var(--texto);font-weight:600}
[class*="st-key-sec_"]{animation:aparecer .8s ease-out both}
@supports (animation-timeline: view()){[class*="st-key-sec_"]{animation:aparecer linear both;animation-timeline:view();
 animation-range:entry 0% cover 22%}}
@keyframes aparecer{from{opacity:0;transform:translateY(28px)}to{opacity:1;transform:none}}
/* ----- semana ----- */
.semana{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:10px}
.dia{background:var(--superficie);border:1px solid var(--borde);border-radius:16px;padding:14px 12px;text-align:center;
 transition:transform .25s,border-color .25s}
.dia:hover{transform:translateY(-3px);border-color:rgba(90,169,255,.35)}
.dia .nombre{font-size:.78rem;text-transform:uppercase;letter-spacing:.1em;color:var(--suave)}
.dia .fecha{font-weight:600;margin:2px 0 10px}
.dia .ico{color:var(--sol)} .dia.moja .ico{color:var(--lluvia)}
.dia .mm{font-family:var(--display);font-size:1.35rem;margin-top:8px}
.dia .mm small{font-family:var(--cuerpo);font-size:.75rem;color:var(--suave)}
.barra{height:5px;border-radius:9px;background:rgba(255,255,255,.07);margin-top:10px;overflow:hidden}
.barra span{display:block;height:100%;border-radius:9px;background:linear-gradient(90deg,var(--lluvia),#9CCBFF)}
.dia .temp{color:var(--suave);font-size:.8rem;margin-top:8px}
.aviso{display:flex;gap:12px;align-items:center;border-radius:14px;padding:14px 18px;margin:0 0 14px;
 background:color-mix(in srgb,var(--alerta) 14%,transparent);border:1px solid color-mix(in srgb,var(--alerta) 45%,transparent)}
.aviso .ico{color:var(--alerta)}
.calma{display:flex;gap:12px;align-items:center;color:#CFE9DE;margin:0 0 14px}
.calma .ico{color:var(--bajo)}
.leyenda{display:flex;flex-wrap:wrap;gap:18px;color:var(--suave);font-size:.85rem;margin-top:12px}
.leyenda span{display:inline-flex;gap:6px;align-items:center}
/* ----- zonas ----- */
.zonas{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.zona{position:relative;overflow:hidden;border-radius:var(--radio);border:1px solid var(--borde);background:var(--superficie);
 min-height:300px;display:flex;flex-direction:column}
.zona .escena{height:180px;position:relative;overflow:hidden;background:linear-gradient(180deg,#101B33,#0E1526)}
.zona .escena.foto{transition:transform 1.2s cubic-bezier(.2,.7,.2,1)}
.zona:hover .escena.foto{transform:scale(1.06)}
.zona .escena.foto::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 40%,var(--superficie))}
.zona .escena svg{position:absolute;inset:0;width:100%;height:100%}
.zona .escena.foto img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}
.zona .cuerpo{padding:18px 20px 22px}
.zona h3{display:flex;gap:10px;align-items:center;margin:0 0 4px!important;font-size:2rem}
.zona .municipios{color:var(--suave);font-size:.82rem;margin-bottom:12px}
.zona .dato{display:flex;gap:10px;align-items:baseline;margin:8px 0;color:#D5DCEA;line-height:1.45}
.zona .dato .ico{color:var(--suave)}
.gotas path{animation:caer 2.2s linear infinite}
@keyframes caer{from{transform:translateY(-10px);opacity:0}30%{opacity:1}to{transform:translateY(40px);opacity:0}}
/* ----- confianza ----- */
@property --n{syntax:'<integer>';initial-value:0;inherits:false}
.indicadores{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.indicador{border:1px solid var(--borde);border-radius:var(--radio);padding:24px;background:
 linear-gradient(180deg,rgba(255,255,255,.035),rgba(255,255,255,.01))}
.indicador .ico{color:var(--lluvia)}
.indicador .cifra{font-family:var(--display);font-size:clamp(2.4rem,5vw,3.4rem);line-height:1;margin:14px 0 8px;color:#fff}
.contador{animation:contar 1.8s cubic-bezier(.2,.7,.2,1) forwards;counter-reset:n var(--n)}
.contador::before{content:counter(n)}
@keyframes contar{from{--n:0}to{--n:var(--meta)}}
.indicador p{color:var(--suave);margin:0;line-height:1.5}
.indicador b{color:var(--texto)}
/* ----- pie ----- */
.pie{margin:90px 0 30px;padding-top:28px;border-top:1px solid var(--borde);display:grid;
 grid-template-columns:2fr 1fr 1fr;gap:28px;color:var(--suave);font-size:.88rem;line-height:1.6}
.pie h4{font-family:var(--cuerpo);color:var(--texto);font-size:.8rem;letter-spacing:.12em;text-transform:uppercase;margin:0 0 8px}
.pie a{color:var(--lluvia);text-decoration:none}
/* ----- widgets de Streamlit ----- */
[data-testid="stExpander"]{border:1px solid var(--borde)!important;border-radius:16px!important;background:var(--superficie)}
[data-testid="stExpander"] summary{font-weight:500}
[data-baseweb="select"]>div,[data-testid="stDateInput"] input{border-radius:12px!important}
/* ----- celular ----- */
@media (max-width:760px){
 .hero{padding:64px 0 130px;min-height:400px}
 .hero .contenido{padding:0 1.2rem}
 .st-key-buscador{margin-top:-100px;padding:16px 14px 4px}
 .semana{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;padding-bottom:6px}
 .dia{min-width:104px;scroll-snap-align:start}
 .zonas,.indicadores,.pie{grid-template-columns:1fr}
 .titulo-seccion{margin-top:52px}
}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}
 .contador{--n:var(--meta)}}
"""


def css():
    return f"<style>{CSS}</style>"


# ---------------- Piezas de HTML ----------------

def hero(titulo, texto):
    foto = foto_base64("hero")
    clase, var = ("hero foto", f' style="--foto:url({foto})"') if foto else ("hero", "")
    return (f'<section class="{clase}"{var}><div class="nubes"></div><div class="gotas-cielo"></div>{VOLCAN}'
            f'<div class="contenido"><span class="etiqueta">{icono("ubicacion", 15)} Observatorio del clima · '
            f'Colima, México</span><h1>{escape(titulo)}</h1><p>{escape(texto)}</p></div></section>')


def titulo_seccion(icono_nombre, titulo, bajada_html=""):
    bajada = f'<p class="bajada">{bajada_html}</p>' if bajada_html else ""
    return f'<div class="titulo-seccion">{icono(icono_nombre, 28)}<h2>{escape(titulo)}</h2></div>{bajada}'


def tarjeta_resultado(nivel, titulo, frase, nota=""):
    color = COLOR_NIVEL.get(nivel, COLOR["suave"])
    texto_nivel = titulo.split(" ", 1)[1] if titulo[:1] in "🟢🟡🔴" else titulo  # quita el emoji de datos.py
    nota_html = f'<div class="nota">{escape(nota)}</div>' if nota else ""
    return (f'<div class="resultado" style="--nivel:{color}"><div class="punto"></div><div>'
            f'<div class="nivel">{escape(texto_nivel)}</div><div class="frase">{escape(frase)}</div>{nota_html}'
            '</div></div>')


def tarjetas_semana(dias):
    """dias: lista de dicts con nombre, fecha, mm, tmax (todo calculado en datos.py)."""
    celdas = []
    for d in dias:
        nombre_icono = icono_de_lluvia(d["mm"])
        ancho = min(d["mm"] / 40, 1) * 100 if d["mm"] == d["mm"] else 0
        moja = " moja" if nombre_icono != "sol" else ""
        celdas.append(
            f'<div class="dia{moja}"><div class="nombre">{escape(d["nombre"])}</div>'
            f'<div class="fecha">{escape(d["fecha"])}</div>{icono(nombre_icono, 34, grosor=1.5)}'
            f'<div class="mm">{d["mm"]:.0f} <small>mm</small></div>'
            f'<div class="barra"><span style="width:{ancho:.0f}%"></span></div>'
            f'<div class="temp">{icono("termometro", 13)} {d["tmax"]:.0f} °C</div></div>')
    return f'<div class="semana">{"".join(celdas)}</div>'


def leyenda_lluvia():
    partes = [("sol", "sin lluvia"), ("llovizna", "ligera · 1 a 9 mm"), ("lluvia", "moderada · 10 a 29 mm"),
              ("tormenta", "fuerte · 30 mm o más")]
    return '<div class="leyenda">' + "".join(f"<span>{icono(i, 16)} {t}</span>" for i, t in partes) + "</div>"


def aviso(texto, tipo="alerta"):
    if tipo == "alerta":
        return f'<div class="aviso">{icono("alerta", 22)}<div>{texto}</div></div>'
    return f'<div class="calma">{icono("sol", 22)}<div>{texto}</div></div>'


ICONO_ZONA = {"costa": "olas", "valle": "valle", "sierra": "montana"}


def tarjetas_zonas(zonas, fotos=None):
    """zonas: lista de dicts con zona, municipios y datos [(icono, html)] ya redactados con cifras de datos.py.
    fotos: {zona: url} opcional."""
    tarjetas = []
    for z in zonas:
        foto = (fotos or {}).get(z["zona"]) or foto_base64(z["zona"])
        escena = (f'<div class="escena foto"><img src="{foto}" alt="Paisaje de la zona {z["zona"]}" loading="lazy"></div>' if foto
                  else f'<div class="escena">{ESCENA_ZONA[z["zona"]]}</div>')
        datos_html = "".join(f'<div class="dato">{icono(i, 17)}<div>{t}</div></div>' for i, t in z["datos"])
        tarjetas.append(
            f'<div class="zona">{escena}<div class="cuerpo"><h3 style="color:{COLOR[z["zona"]]}">'
            f'{icono(ICONO_ZONA[z["zona"]], 24)}{z["zona"].capitalize()}</h3>'
            f'<div class="municipios">{escape(z["municipios"])}</div>{datos_html}</div></div>')
    return f'<div class="zonas">{"".join(tarjetas)}</div>'


def indicadores(items):
    """items: lista de dicts con icono, valor (int para animar o texto), sufijo y texto."""
    bloques = []
    for it in items:
        if isinstance(it["valor"], int):
            cifra = (f'<span class="contador" style="--meta:{it["valor"]}"></span>'
                     f'{escape(it.get("sufijo", ""))}')
        else:
            cifra = escape(str(it["valor"]))
        bloques.append(f'<div class="indicador">{icono(it["icono"], 26)}<div class="cifra">{cifra}</div>'
                       f'<p>{it["texto"]}</p></div>')
    return f'<div class="indicadores">{"".join(bloques)}</div>'


def pie(creditos_html):
    return (
        '<footer class="pie"><div><h4>Clima para eventos al aire libre en Colima</h4>'
        "Proyecto académico del TecNM Campus Colima (Trusted Data Lab). Los datos se descargan y revisan solos "
        'cada 6 horas. Código y evidencia: <a href="https://github.com/Ximenaar1/tdl-ximena" target="_blank">'
        "github.com/Ximenaar1/tdl-ximena</a></div>"
        '<div><h4>Fuentes de datos</h4><a href="https://open-meteo.com/" target="_blank">Open-Meteo</a> '
        "(CC BY 4.0)<br>NASA LaRC POWER Project<br>Lugares: © colaboradores de OpenStreetMap (ODbL)</div>"
        f"<div><h4>Créditos de imágenes</h4>{creditos_html}</div></footer>")


def creditos_imagenes():
    """Creditos: ilustraciones propias y, si hay fotos en assets/, el texto de assets/CREDITOS.md."""
    fotos = sorted(p.stem for p in ASSETS.glob("*.webp")) if ASSETS.exists() else []
    texto = "Ilustraciones e iconos SVG hechos para este proyecto."
    if fotos:
        texto += f" Fotos ({', '.join(fotos)}): autor, fuente y licencia en tablero/assets/CREDITOS.md."
    return texto


# ---------------- Tema de las graficas (Altair) ----------------

def tema_grafica(chart, alto=320):
    return (chart.properties(height=alto, background="transparent")
            .configure(font="Inter")
            .configure_view(stroke=None)
            .configure_axis(labelColor=COLOR["suave"], titleColor=COLOR["suave"], gridColor="rgba(255,255,255,0.06)",
                            domainColor="rgba(255,255,255,0.12)", tickColor="rgba(255,255,255,0.12)",
                            labelFontSize=12, titleFontSize=12, titleFontWeight=500, labelPadding=8)
            .configure_legend(labelColor=COLOR["texto"], titleColor=COLOR["suave"], orient="top",
                              labelFontSize=12, titleFontSize=12, symbolType="circle")
            .configure_text(font="Inter"))


# =====================================================================================================
# Experiencia por pantallas: portada animada -> donde -> cuando -> resultado -> tablero completo
# =====================================================================================================
import random  # noqa: E402
import re  # noqa: E402

CSS_PANTALLAS = """
/* ----- transicion entre pantallas ----- */
[class*="st-key-pantalla_"]{animation:entrar .7s cubic-bezier(.2,.7,.2,1) both}
@keyframes entrar{from{opacity:0;transform:translateY(24px) scale(.985);filter:blur(6px)}to{opacity:1;transform:none;filter:none}}
/* ----- cielo animado (portada y resultado) ----- */
.cielo{position:relative;overflow:hidden;width:100vw;margin-left:calc(50% - 50vw);min-height:100vh;
 background:radial-gradient(900px 500px at 50% 0%,#1A3263 0%,transparent 70%),linear-gradient(180deg,#0A1428 0%,#0C1A36 50%,#070B16 100%)}
.cielo.sol{background:radial-gradient(700px 520px at 50% 18%,rgba(245,181,68,.35) 0%,transparent 65%),
 linear-gradient(180deg,#1B2C55 0%,#24386A 45%,#0B1328 100%)}
.cielo.nublado{background:radial-gradient(900px 500px at 50% 10%,#2A3B60 0%,transparent 70%),linear-gradient(180deg,#141F38 0%,#18264A 50%,#070B16 100%)}
.cielo .paisaje{position:absolute;left:0;right:0;bottom:0;width:100%;height:46%;z-index:2;animation:respirar 14s ease-in-out infinite alternate}
@keyframes respirar{from{transform:scale(1)}to{transform:scale(1.04)}}
.nube-a{position:absolute;z-index:1;border-radius:50%;filter:blur(28px);background:rgba(190,205,235,.13);animation:flotar linear infinite}
@keyframes flotar{from{transform:translateX(-30vw)}to{transform:translateX(130vw)}}
.lluvia-capa{position:absolute;inset:0;z-index:3;pointer-events:none}
.lluvia-capa i{position:absolute;top:-12%;width:1.4px;border-radius:2px;
 background:linear-gradient(180deg,transparent,rgba(170,205,255,.85));animation:gota linear infinite}
@keyframes gota{to{transform:translate3d(-40px,125vh,0)}}
.rayo{position:absolute;inset:0;z-index:2;background:radial-gradient(800px 400px at 65% 20%,rgba(210,225,255,.55),transparent 70%);
 opacity:0;animation:relampago 7s infinite}
@keyframes relampago{0%,88%,100%{opacity:0}89%{opacity:.9}90%{opacity:.1}91.5%{opacity:.7}93%{opacity:0}}
.astro{position:absolute;z-index:1;left:80%;top:9vh;width:200px;height:200px;margin-left:-100px;border-radius:50%;
 background:radial-gradient(circle,#FFE2A3 0%,#F5B544 55%,rgba(245,181,68,0) 72%);filter:drop-shadow(0 0 60px rgba(245,181,68,.6))}
.rayos-sol{position:absolute;z-index:1;left:80%;top:9vh;width:520px;height:520px;margin:-160px 0 0 -260px;border-radius:50%;
 background:repeating-conic-gradient(rgba(255,214,140,.16) 0 6deg,transparent 6deg 18deg);
 mask-image:radial-gradient(circle,#000 30%,transparent 70%);animation:girar 40s linear infinite}
@keyframes girar{to{transform:rotate(360deg)}}
/* ----- escenas en iframe a pantalla completa ----- */
[class*="st-key-escena_"]{width:100vw;margin-left:calc(50% - 50vw)}
[class*="st-key-escena_"] iframe{width:100vw!important;height:100vh!important;min-height:620px;display:block;border:0}
[class*="st-key-escena_"] [data-testid="stElementContainer"],[class*="st-key-escena_"] .element-container{width:100%!important}
/* ----- portada ----- */
.portada .centro{position:relative;z-index:4;min-height:78vh;display:flex;flex-direction:column;align-items:center;
 justify-content:center;text-align:center;padding:0 1.2rem}
.portada h1{font-size:clamp(3rem,9vw,7.2rem);line-height:.98;margin:18px 0 18px;color:#fff;text-shadow:0 10px 60px rgba(0,0,0,.45)}
.portada h1 .p{display:inline-block;opacity:0;transform:translateY(40px);filter:blur(10px);animation:palabra .9s cubic-bezier(.2,.7,.2,1) forwards}
@keyframes palabra{to{opacity:1;transform:none;filter:none}}
.portada .sub{font-size:clamp(1.05rem,2vw,1.3rem);color:#C9D3E6;max-width:640px;opacity:0;animation:palabra 1s 1.5s forwards}
.portada .etiqueta{opacity:0;animation:palabra .8s .1s forwards}
.desliza{position:relative;z-index:4;text-align:center;color:var(--suave);font-size:.8rem;letter-spacing:.14em;text-transform:uppercase;
 opacity:0;animation:palabra 1s 2.6s forwards}
/* ----- botones ----- */
.st-key-cta{position:relative;z-index:6;margin-top:-27vh;display:flex;justify-content:center;opacity:0;animation:palabra .9s 1.9s forwards}
.st-key-cta button{font-family:var(--cuerpo)!important;font-size:1.15rem!important;font-weight:600!important;padding:.95rem 2.6rem!important;
 border-radius:999px!important;border:0!important;color:#07101F!important;background:linear-gradient(135deg,#9CCBFF,#5AA9FF)!important;
 box-shadow:0 0 0 0 rgba(90,169,255,.6),0 18px 50px rgba(90,169,255,.35)!important;animation:pulso 2.4s ease-out infinite;
 transition:transform .2s!important}
.st-key-cta button:hover{transform:translateY(-2px) scale(1.03)}
@keyframes pulso{0%{box-shadow:0 0 0 0 rgba(90,169,255,.55),0 18px 50px rgba(90,169,255,.35)}
 70%{box-shadow:0 0 0 22px rgba(90,169,255,0),0 18px 50px rgba(90,169,255,.35)}100%{box-shadow:0 0 0 0 rgba(90,169,255,0),0 18px 50px rgba(90,169,255,.35)}}
.st-key-saltar{position:relative;z-index:6;display:flex;justify-content:center;opacity:0;animation:palabra .9s 2.2s forwards}
.st-key-saltar button,[class*="st-key-volver"] button{background:transparent!important;border:1px solid var(--borde)!important;
 color:var(--suave)!important;border-radius:999px!important}
/* ----- pasos ----- */
.paso{padding:56px 0 10px;text-align:center}
.paso .contador-paso{color:var(--lluvia);font-size:.8rem;letter-spacing:.16em;text-transform:uppercase}
.paso h2{font-size:clamp(2.2rem,5vw,3.6rem)!important;margin:10px 0 8px!important}
.paso p{color:var(--suave);margin:0 auto;max-width:560px}
.progreso{height:3px;max-width:320px;margin:18px auto 0;border-radius:9px;background:rgba(255,255,255,.08);overflow:hidden}
.progreso span{display:block;height:100%;background:linear-gradient(90deg,var(--lluvia),#9CCBFF);animation:llenar .9s ease-out both}
@keyframes llenar{from{width:0}}
.banner-zona{position:relative;overflow:hidden;height:170px;border-radius:22px;margin:34px 0 12px;border:1px solid var(--borde);background:var(--superficie)}
.banner-zona img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transform:scale(1.04);animation:kbz 20s ease-in-out infinite alternate}
@keyframes kbz{to{transform:scale(1.14) translateX(-2%)}}
.banner-zona::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(7,11,22,.88) 0%,rgba(7,11,22,.45) 55%,rgba(7,11,22,.1) 100%)}
.banner-texto{position:absolute;z-index:2;left:26px;bottom:20px;right:26px}
.banner-texto p{color:#D5DCEA;margin:4px 0 0;max-width:520px}
.grupo-zona{display:flex;gap:10px;align-items:center;font-family:var(--display);font-size:2.2rem;line-height:1}
.grupo-zona span{font-family:var(--cuerpo);font-size:.85rem;color:#C5CEDF}
[class*="st-key-mun_"] button,[class*="st-key-cuando_"] button{width:100%;min-height:84px;border-radius:18px!important;
 background:var(--superficie)!important;border:1px solid var(--borde)!important;color:var(--texto)!important;font-size:1.05rem!important;
 font-weight:500!important;transition:transform .2s,border-color .2s,background .2s!important}
[class*="st-key-mun_"] button:hover,[class*="st-key-cuando_"] button:hover{transform:translateY(-3px);border-color:var(--lluvia)!important;
 background:linear-gradient(180deg,rgba(90,169,255,.14),rgba(90,169,255,.04))!important}
.st-key-ver_resultado button,.st-key-ver_tablero button{border-radius:999px!important;border:0!important;font-weight:600!important;
 color:#07101F!important;background:linear-gradient(135deg,#9CCBFF,#5AA9FF)!important;min-height:52px}
/* ----- resultado ----- */
.resultado-grande .centro{position:relative;z-index:4;min-height:64vh;display:flex;flex-direction:column;align-items:center;
 justify-content:center;text-align:center;padding:40px 1.2rem 0}
.resultado-grande .lugar{color:#D5DCEA;font-size:1.05rem;opacity:0;animation:palabra .8s .1s forwards}
.resultado-grande .veredicto{font-family:var(--display);font-size:clamp(2.6rem,8vw,6rem);line-height:1;margin:14px 0;color:var(--nivel);
 text-shadow:0 0 50px color-mix(in srgb,var(--nivel) 45%,transparent);opacity:0;animation:palabra 1s .35s forwards}
.resultado-grande .explica{max-width:680px;color:#E2E8F3;font-size:clamp(1rem,2vw,1.2rem);line-height:1.55;opacity:0;animation:palabra 1s .9s forwards}
.resultado-grande .base{color:var(--suave);font-size:.85rem;margin-top:14px;opacity:0;animation:palabra 1s 1.3s forwards}
.st-key-acciones{position:relative;z-index:6;margin-top:-17vh;max-width:760px;margin-left:auto;margin-right:auto;opacity:0;animation:palabra .9s 1.6s forwards}
.st-key-acciones button{background:rgba(8,13,26,.55)!important;backdrop-filter:blur(12px);border:1px solid rgba(255,255,255,.18)!important;border-radius:999px!important;color:#fff!important;min-height:48px}
@media (max-width:760px){.st-key-cta{margin-top:-24vh}.st-key-acciones{margin-top:-20vh}.rayos-sol{width:340px;height:340px;margin:-100px 0 0 -170px;left:78%}
 .astro{width:120px;height:120px;margin-left:-60px;left:78%;top:6vh}}
@media (prefers-reduced-motion:reduce){.portada h1 .p,.portada .sub,.portada .etiqueta,.desliza,.st-key-cta,.st-key-saltar,.st-key-acciones,
 .resultado-grande .lugar,.resultado-grande .veredicto,.resultado-grande .explica,.resultado-grande .base{opacity:1!important;transform:none!important;filter:none!important}
 .lluvia-capa,.rayo{display:none}}
"""


def css_pantallas():
    return f"<style>{CSS_PANTALLAS}</style>"


def _lluvia(n, semilla=7, rapida=False):
    rnd = random.Random(semilla)
    gotas = []
    for _ in range(n):
        dur = rnd.uniform(0.55, 0.95) if rapida else rnd.uniform(0.9, 1.6)
        gotas.append(f'<i style="left:{rnd.uniform(-5, 105):.1f}%;height:{rnd.uniform(40, 90):.0f}px;'
                     f'animation-duration:{dur:.2f}s;animation-delay:-{rnd.uniform(0, 2):.2f}s;'
                     f'opacity:{rnd.uniform(.25, .8):.2f}"></i>')
    return f'<div class="lluvia-capa">{"".join(gotas)}</div>'


def _nubes(n, semilla=3, opacas=False):
    rnd = random.Random(semilla)
    capas = []
    for _ in range(n):
        ancho = rnd.uniform(260, 520)
        alfa = rnd.uniform(.12, .22) if opacas else rnd.uniform(.06, .14)
        capas.append(f'<div class="nube-a" style="top:{rnd.uniform(2, 40):.0f}%;width:{ancho:.0f}px;'
                     f'height:{ancho * .32:.0f}px;background:rgba(190,205,235,{alfa:.2f});'
                     f'animation-duration:{rnd.uniform(45, 90):.0f}s;animation-delay:-{rnd.uniform(0, 80):.0f}s"></div>')
    return "".join(capas)


def escena(tipo):
    """Fondo animado: 'tormenta' (portada y riesgo alto), 'nublado' (medio) o 'sol' (bajo)."""
    if tipo == "sol":
        return '<div class="rayos-sol"></div><div class="astro"></div>' + _nubes(3) + VOLCAN
    if tipo == "nublado":
        return _nubes(7, opacas=True) + _lluvia(35, semilla=11) + VOLCAN
    return _nubes(6, opacas=True) + '<div class="rayo"></div>' + _lluvia(110, rapida=True) + VOLCAN


def portada():
    palabras = ["¿Va", "a", "llover", "en", "tu", "evento?"]
    titulo = " ".join(f'<span class="p" style="animation-delay:{0.25 + i * 0.16:.2f}s">{p}</span>'
                      for i, p in enumerate(palabras))
    return (f'<section class="cielo portada">{escena("tormenta")}<div class="centro">'
            f'<span class="etiqueta">{icono("ubicacion", 15)} Colima, México · 10 municipios</span>'
            f'<h1>{titulo}</h1><p class="sub">Dinos dónde y cuándo. Te decimos el riesgo de lluvia y qué preparar: '
            'toldo, plan B o nada.</p></div><div class="desliza">Datos reales de Open-Meteo y NASA, revisados cada '
            '6 horas</div></section>')


def encabezado_paso(numero, total, titulo, texto):
    return (f'<div class="paso"><div class="contador-paso">Paso {numero} de {total}</div><h2>{escape(titulo)}</h2>'
            f'<p>{escape(texto)}</p><div class="progreso"><span style="width:{numero / total * 100:.0f}%"></span>'
            '</div></div>')


def grupo_zona(zona, municipios, foto=None, frase=""):
    """Encabezado de zona en '¿Donde?': banner con foto, nombre y una frase corta."""
    img = f'<img src="{foto}" alt="Paisaje de la zona {zona}" loading="eager">' if foto else ""
    return (f'<div class="banner-zona">{img}<div class="banner-texto"><div class="grupo-zona" style="color:{COLOR[zona]}">'
            f'{icono(ICONO_ZONA[zona], 26)} {zona.capitalize()}<span>· {escape(municipios)}</span></div>'
            f'<p>{escape(frase)}</p></div></div>')


ESCENA_NIVEL = {"bajo": "sol", "medio": "nublado", "alto": "tormenta", None: "nublado"}


_EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F]")


def sin_emoji(texto):
    return _EMOJI.sub("", texto).strip()


def resultado_grande(nivel, titulo, frase, lugar, base):
    frase = sin_emoji(frase)
    color = COLOR_NIVEL.get(nivel, COLOR["suave"])
    veredicto = titulo.split(" ", 1)[1] if titulo[:1] in "🟢🟡🔴" else titulo
    tipo = ESCENA_NIVEL.get(nivel, "nublado")
    return (f'<section class="cielo {tipo} resultado-grande" style="--nivel:{color}">{escena(tipo)}<div class="centro">'
            f'<div class="lugar">{icono("ubicacion", 16)} {escape(lugar)}</div>'
            f'<div class="veredicto">{escape(veredicto)}</div><div class="explica">{escape(frase)}</div>'
            f'<div class="base">{escape(base)}</div></div></section>')
