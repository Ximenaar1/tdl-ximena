"""Sistema visual "Cielo vivo" del tablero (ver tablero/DESIGN.md).

Idea: el cielo es la interfaz. Toda la app cambia de color segun el clima de lo que se consulta:
despejado (claro, azul y luz calida), nublado (gris perla) o tormenta (azul noche).
Aqui solo hay presentacion: ninguna cifra se calcula en este modulo; todas llegan desde tablero/datos.py.
Iconos: dibujos SVG propios del proyecto.
"""
import re
from html import escape

# ---------------- Tokens ----------------
CIELOS = {
    "despejado": {"c1": "#1663C7", "c2": "#3C8EE6", "c3": "#8DC2F2", "base": "#EEF4FB", "texto": "#0B1D33",
                  "suave": "#4A5D75", "tarjeta": "#FFFFFF", "borde": "rgba(11,29,51,.08)", "acento": "#F29D0C",
                  "sombra": "0 18px 50px rgba(19,64,122,.14)", "etiqueta": "Despejado"},
    "nublado": {"c1": "#44597A", "c2": "#6C82A2", "c3": "#A9B8CC", "base": "#EDF1F6", "texto": "#111E31",
                "suave": "#4E5D72", "tarjeta": "#FFFFFF", "borde": "rgba(17,30,49,.09)", "acento": "#E58E1A",
                "sombra": "0 18px 50px rgba(40,56,84,.16)", "etiqueta": "Nublado"},
    "tormenta": {"c1": "#060B1A", "c2": "#101B36", "c3": "#1A2847", "base": "#0D1630", "texto": "#F1F4FA",
                 "suave": "#B3BFD4", "tarjeta": "rgba(27,39,70,.92)", "borde": "rgba(255,255,255,.10)",
                 "acento": "#FF7B6B", "sombra": "0 18px 50px rgba(0,0,0,.35)", "etiqueta": "Tormenta"},
}
NIVEL = {"bajo": "#1F9D62", "medio": "#E08A00", "alto": "#E5484D", None: "#6B7A90"}
ZONA_COLOR = {"costa": "#1E88E5", "valle": "#1F9D62", "sierra": "#7C4DDB"}
ETIQUETA_NIVEL = {"bajo": "Riesgo de lluvia bajo", "medio": "Riesgo de lluvia medio", "alto": "Riesgo de lluvia alto",
                  None: "Sin datos"}

# ---------------- Iconos de interfaz (lineales, 24x24) ----------------
LINEAS = {
    "ubicacion": '<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    "calendario": '<rect x="3.5" y="5" width="17" height="15.5" rx="2.5"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
    "gota": '<path d="M12 3.5s6 6.6 6 11a6 6 0 0 1-12 0c0-4.4 6-11 6-11z"/>',
    "termometro": '<path d="M14 14.8V5a2 2 0 0 0-4 0v9.8a4 4 0 1 0 4 0z"/>',
    "viento": '<path d="M3 8h11a3 3 0 1 0-3-3M3 12h16a3 3 0 1 1-3 3M3 16h7"/>',
    "porcentaje": '<path d="M19 5 5 19"/><circle cx="7" cy="7" r="2.5"/><circle cx="17" cy="17" r="2.5"/>',
    "toldo": '<path d="M3 9 12 4l9 5H3z"/><path d="M5 9v11M19 9v11M3 9c1.5 2 3 2 4.5 0 1.5 2 3 2 4.5 0 1.5 2 3 2 4.5 0 1.5 2 3 2 4.5 0"/>',
    "sol": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    "noche": '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/>',
    "escudo": '<path d="M12 3 5 6v5.5c0 4.4 3 8 7 9.5 4-1.5 7-5.1 7-9.5V6l-7-3z"/><path d="m9 12 2 2 4-4"/>',
    "barras": '<path d="M4 20V10M10 20V4M16 20v-7M21 20H3"/>',
    "mapa": '<path d="M9 4 3.5 6v14L9 18l6 2 5.5-2V4L15 6 9 4zM9 4v14M15 6v14"/>',
    "capas": '<path d="m12 3 9 5-9 5-9-5 9-5z"/><path d="m3 13 9 5 9-5"/>',
    "lupa": '<circle cx="11" cy="11" r="6.5"/><path d="m20 20-4.2-4.2"/>',
    "flecha": '<path d="M5 12h14M13 6l6 6-6 6"/>',
}


def icono(nombre, tam=20, grosor=1.8):
    return (f'<svg class="ico" width="{tam}" height="{tam}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="{grosor}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'{LINEAS[nombre]}</svg>')


# ---------------- Iconos del clima (rellenos, a color) ----------------
_NUBE = "M7.5 19h9.8a4.2 4.2 0 0 0 .6-8.36A6 6 0 0 0 6.4 9.3 4.9 4.9 0 0 0 7.5 19z"
_NUBE_ALTA = "M7.5 15h9.8a4 4 0 0 0 .6-7.96A5.7 5.7 0 0 0 6.6 5.8 4.6 4.6 0 0 0 7.5 15z"


def icono_clima(cielo, tam=44):
    if cielo == "despejado":
        rayos = "".join(f'<rect x="11.2" y="1.2" width="1.6" height="3.6" rx=".8" fill="#FFC23D" '
                        f'transform="rotate({a} 12 12)"/>' for a in range(0, 360, 45))
        cuerpo = (f'<g class="rayos-sol">{rayos}</g><circle cx="12" cy="12" r="5.2" fill="#FFC23D"/>'
                  '<circle cx="12" cy="12" r="5.2" fill="url(#gs)"/>')
        defs = ('<radialGradient id="gs" cx=".35" cy=".35"><stop offset="0" stop-color="#FFE7A3"/>'
                '<stop offset="1" stop-color="#FFB21C" stop-opacity="0"/></radialGradient>')
    elif cielo == "nublado":
        defs = ""
        cuerpo = (f'<circle cx="16.5" cy="7.5" r="3.6" fill="#FFC23D"/>'
                  f'<path class="nube" d="{_NUBE}" fill="#F4F7FB" stroke="#C9D3E1" stroke-width=".6"/>')
        cuerpo += ('<path class="gota-anim" d="M9 21.2l-.6 1.4M13 21.2l-.6 1.4" stroke="#4DA3FF" stroke-width="1.5" '
                   'stroke-linecap="round"/>')
    else:
        defs = ""
        cuerpo = (f'<path class="nube" d="{_NUBE_ALTA}" fill="#8E9BB2"/><path d="M13 14.5l-3 4.3h3.2l-2.2 4" fill="none" '
                  f'stroke="#FFC23D" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
                  '<path class="gota-anim" d="M7.5 17.5l-1 2.4M17 17.5l-1 2.4" stroke="#4DA3FF" stroke-width="1.6" stroke-linecap="round"/>')
    return (f'<svg class="clima" width="{tam}" height="{tam}" viewBox="0 0 24 24" aria-hidden="true">'
            f'<defs>{defs}</defs>{cuerpo}</svg>')


_EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿️]")


def sin_emoji(texto):
    return _EMOJI.sub("", texto or "").strip()


# ---------------- CSS ----------------
_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter+Tight:wght@500;600;700&family=Inter:wght@300;400;500;600&display=swap');
:root{--c1:__c1__;--c2:__c2__;--c3:__c3__;--base:__base__;--texto:__texto__;--suave:__suave__;--tarjeta:__tarjeta__;
 --borde:__borde__;--acento:__acento__;--sombra:__sombra__;--titulo:'Inter Tight','Inter',system-ui,sans-serif;
 --cuerpo:'Inter',system-ui,sans-serif;--r:24px}
html,body,.stApp,[class*="css"]{font-family:var(--cuerpo)!important;color:var(--texto)}
.stApp{background:linear-gradient(180deg,var(--c1) 0,var(--c2) 230px,var(--c3) 430px,var(--base) 640px)!important;overflow-x:hidden}
#MainMenu,footer,header[data-testid="stHeader"],[data-testid="stToolbar"],[data-testid="stDecoration"]{display:none!important}
.block-container,[data-testid="stMainBlockContainer"],[data-testid="stAppViewBlockContainer"]{padding-top:0!important;max-width:1200px}
[data-testid="stAppViewContainer"]>section,[data-testid="stMain"]{padding-top:0!important}
h1,h2,h3,h4{font-family:var(--titulo)!important;letter-spacing:-.02em;color:inherit}
.ico{vertical-align:-4px;flex:none}
p,li{line-height:1.55}
/* ----- cielo animado detras de todo (iframe fijo y transparente) ----- */
.st-key-fondo{position:fixed!important;inset:0;z-index:0;pointer-events:none;height:0}
.st-key-fondo iframe{position:fixed!important;inset:0;width:100vw!important;height:100vh!important;pointer-events:none;border:0}
[class*="st-key-pantalla_"]{position:relative;z-index:1}
/* ----- entrada de cada pantalla ----- */
[class*="st-key-pantalla_"]{animation:entrar .6s cubic-bezier(.2,.7,.2,1) both}
@keyframes entrar{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:none}}
/* ----- encabezado sobre el cielo ----- */
.encabezado{color:#fff;padding:54px 0 26px;max-width:820px}
.encabezado .chip{display:inline-flex;gap:8px;align-items:center;font-size:.8rem;font-weight:600;letter-spacing:.06em;
 text-transform:uppercase;padding:7px 14px;border-radius:999px;background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.22)}
.encabezado h1{font-size:clamp(2.3rem,4.6vw,3.8rem)!important;line-height:1.03;margin:16px 0 10px!important;font-weight:700!important;
 color:#fff!important;padding:0!important}
.encabezado p{font-size:1.12rem;color:rgba(255,255,255,.9);margin:0;max-width:640px}
.pasos{display:flex;gap:8px;margin-top:18px}.pasos i{width:34px;height:5px;border-radius:9px;background:rgba(255,255,255,.3)}
.pasos i.on{background:#fff}
/* ----- botones ----- */
.stButton button{font-family:var(--cuerpo)!important;font-weight:600!important;border-radius:14px!important;
 transition:transform .15s ease,box-shadow .2s ease,background .2s ease!important}
.stButton button:hover{transform:translateY(-1px)}
[class*="st-key-volver_"] button{background:rgba(255,255,255,.16)!important;color:#fff!important;border:1px solid rgba(255,255,255,.3)!important;
 border-radius:999px!important;padding:.35rem 1rem!important;min-height:0!important}
[class*="st-key-volver_"]{margin-top:26px;margin-bottom:-26px;position:relative;z-index:3}
.st-key-ir_tablero button,.st-key-ver_resultado button,.st-key-cta button{background:var(--texto)!important;color:var(--base)!important;
 border:0!important;border-radius:999px!important;min-height:52px;padding:0 1.6rem!important}
/* ----- portada: escena en iframe a pantalla completa + botones encima ----- */
[class*="st-key-escena_"]{width:100vw;margin-left:calc(50% - 50vw)}
[class*="st-key-escena_"] iframe{width:100vw!important;display:block;border:0}
.st-key-escena_portada iframe{height:100vh!important;min-height:640px}
[class*="st-key-escena_resultado"] iframe{height:68vh!important;min-height:520px}
.st-key-cta{position:relative;z-index:6;margin-top:-24vh;max-width:1200px;opacity:0;animation:aparecer .8s 1.5s forwards;padding-left:min(6vw,72px)}
.st-key-cta button{background:#fff!important;color:#0B1D33!important;font-size:1.08rem!important;min-height:58px!important;
 padding:0 2.2rem!important;box-shadow:0 18px 50px rgba(0,0,0,.35)!important}
.st-key-cta2{position:relative;z-index:6;padding-left:min(6vw,72px);opacity:0;animation:aparecer .8s 1.8s forwards}
.st-key-cta2 button{background:transparent!important;color:#fff!important;border:0!important;text-decoration:underline;
 text-underline-offset:4px;padding:0!important;min-height:0!important}
@keyframes aparecer{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
[class*="st-key-acc_"] button{background:var(--tarjeta)!important;color:var(--texto)!important;border:1px solid var(--borde)!important;
 border-radius:999px!important;min-height:52px}
.st-key-acciones{margin-top:22px}
/* ----- tarjetas genericas ----- */
.tarjeta{background:var(--tarjeta);border:1px solid var(--borde);border-radius:var(--r);box-shadow:var(--sombra);padding:22px 24px}
[class*="st-key-sec_"]{background:var(--tarjeta);border:1px solid var(--borde);border-radius:var(--r);box-shadow:var(--sombra);
 padding:26px 28px!important;margin-top:18px}
.titulo-seccion{display:flex;gap:12px;align-items:center}
.titulo-seccion .ico{color:var(--acento)}
.titulo-seccion h2{margin:0!important;padding:0!important;font-size:1.65rem!important;font-weight:700!important}
.bajada{color:var(--suave);margin:6px 0 4px;max-width:760px}
.bajada b{color:var(--texto)}
/* ----- zonas en "¿donde?" ----- */
[class*="st-key-zona_"]{background:var(--tarjeta);border:1px solid var(--borde);border-radius:var(--r);box-shadow:var(--sombra);
 overflow:hidden;padding:0 0 12px!important;gap:.2rem!important}
.cabecera-zona{position:relative;height:200px;overflow:hidden}
.cabecera-zona img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;animation:kbz 22s ease-in-out infinite alternate}
@keyframes kbz{from{transform:scale(1.02)}to{transform:scale(1.14) translate(-2%,-1%)}}
[class*="st-key-zona_"]{transition:transform .35s cubic-bezier(.2,.7,.2,1),box-shadow .35s}
[class*="st-key-zona_"]:hover{transform:translateY(-6px);box-shadow:0 28px 60px rgba(19,64,122,.22)}
.cabecera-zona::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,0) 35%,rgba(0,0,0,.62))}
.cabecera-zona .txt{position:absolute;z-index:2;left:20px;right:20px;bottom:16px;color:#fff}
.cabecera-zona h3{margin:0!important;padding:0!important;font-size:1.9rem!important;font-weight:700!important;color:#fff!important}
.cabecera-zona span{font-size:.92rem;opacity:.92}
.dato-zona{display:flex;gap:10px;align-items:center;color:var(--suave);font-size:.92rem;padding:12px 20px 6px}
.dato-zona .ico{color:var(--acento)}
[class*="st-key-mun_"]{padding:0 12px}
[class*="st-key-mun_"] button{width:100%;justify-content:space-between!important;background:transparent!important;border:0!important;
 border-radius:12px!important;color:var(--texto)!important;font-size:1.05rem!important;font-weight:500!important;min-height:48px;
 padding:0 12px!important}
[class*="st-key-mun_"] button:hover{background:rgba(30,110,220,.08)!important}
[class*="st-key-mun_"]{border-top:1px solid var(--borde)}
[class*="st-key-mun_"] button div,[class*="st-key-mun_"] button p{width:100%}
[class*="st-key-mun_"] button p{display:flex!important;justify-content:space-between;align-items:center;text-align:left}
[class*="st-key-mun_"] button p::after{content:"›";color:var(--suave);font-size:1.4rem;line-height:1}
/* ----- "¿cuando?" ----- */
[class*="st-key-dia_"] button{flex-direction:column!important;gap:4px;min-height:118px;width:100%;background:var(--tarjeta)!important;
 border:1px solid var(--borde)!important;border-radius:18px!important;color:var(--texto)!important;box-shadow:var(--sombra)}
[class*="st-key-dia_"] button p{white-space:pre-line;text-align:center;font-size:.95rem!important;line-height:1.35}
[class*="st-key-dia_"] button [data-testid="stIconMaterial"]{font-size:2.1rem!important;color:var(--acento)}
[class*="st-key-dia_"] button:hover{border-color:#3C8EE6!important;box-shadow:0 0 0 3px rgba(60,142,230,.18)!important}
[class*="st-key-rapida_"] button{width:100%;background:var(--tarjeta)!important;border:1px solid var(--borde)!important;
 border-radius:999px!important;color:var(--texto)!important;min-height:46px}
.etiqueta-bloque{font-family:var(--titulo);font-weight:700;font-size:1.15rem;margin:26px 0 10px;color:var(--texto)}
/* ----- resultado ----- */
.widgets{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin-top:-40px;position:relative;z-index:5}
.widget{background:var(--tarjeta);border:1px solid var(--borde);border-radius:22px;box-shadow:var(--sombra);padding:18px 20px;
 animation:entrar .7s cubic-bezier(.2,.7,.2,1) both}
.widget{transition:transform .3s cubic-bezier(.2,.7,.2,1)}.widget:hover{transform:translateY(-5px)}
.widget:nth-child(2){animation-delay:.08s}.widget:nth-child(3){animation-delay:.16s}.widget:nth-child(4){animation-delay:.24s}
.widget .etq{display:flex;gap:8px;align-items:center;font-size:.78rem;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--suave)}
.widget .etq .ico{color:var(--acento)}
.widget .valor{font-family:var(--titulo);font-weight:600;font-size:clamp(2.2rem,4vw,3.1rem);line-height:1;margin:14px 0 6px;
 font-variant-numeric:tabular-nums}
.widget .valor small{font-size:1.05rem;font-weight:500;color:var(--suave);margin-left:4px}
.widget .pie{font-size:.88rem;color:var(--suave)}
.barra{height:7px;border-radius:9px;background:var(--borde);overflow:hidden;margin-top:10px}
.barra span{display:block;height:100%;border-radius:9px;background:linear-gradient(90deg,#4DA3FF,#1663C7);animation:llenar 1.2s .3s both}
@keyframes llenar{from{width:0}}
.preparar{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px 22px;margin-top:10px}
.preparar div{display:flex;gap:12px;align-items:flex-start;padding:10px 0;border-bottom:1px solid var(--borde)}
.preparar .ico{color:var(--acento);margin-top:2px}
/* ----- franja de 7 dias ----- */
.franja{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:8px;margin-top:12px}
.franja .d{position:relative;overflow:hidden;text-align:center;padding:12px 6px;border-radius:16px;transition:transform .25s}
.franja .d:hover{transform:translateY(-4px)}
.franja .d .gotas{position:absolute;inset:0;pointer-events:none}
.franja .d .gotas i{position:absolute;top:-20%;width:1.5px;height:14px;border-radius:2px;background:linear-gradient(transparent,#3C8EE6);
 opacity:.7;animation:gotita 1.1s linear infinite}
@keyframes gotita{to{transform:translate(-6px,170px)}}
.franja .d.sel{background:rgba(60,142,230,.12);box-shadow:inset 0 0 0 1.5px #3C8EE6}
.franja .n{font-size:.78rem;font-weight:600;text-transform:uppercase;letter-spacing:.06em;color:var(--suave)}
.franja .f{font-weight:600;margin:2px 0 6px}
.franja .mm{font-family:var(--titulo);font-weight:600;font-size:1.2rem;margin-top:6px}
.franja .t{font-size:.85rem;color:var(--suave)}
/* ----- iconos del clima con vida propia ----- */
.clima .rayos-sol{transform-origin:12px 12px;animation:girar 18s linear infinite}
.clima .nube{animation:flotar 5s ease-in-out infinite alternate}
.clima .gota-anim{animation:caer 1.2s linear infinite}
@keyframes girar{to{transform:rotate(360deg)}}
@keyframes flotar{to{transform:translateX(1.2px)}}
@keyframes caer{0%{transform:translateY(-2px);opacity:0}30%{opacity:1}100%{transform:translateY(3px);opacity:0}}
/* ----- contadores ----- */
@property --n{syntax:'\\3C integer\\3E';initial-value:0;inherits:false}
.contar{animation:contar 1.6s cubic-bezier(.2,.7,.2,1) .2s forwards;counter-reset:n var(--n)}
.contar::before{content:counter(n)}
@keyframes contar{from{--n:0}to{--n:var(--meta)}}
/* ----- secciones que aparecen al bajar ----- */
@supports (animation-timeline: view()){[class*="st-key-sec_"]{animation:aparecer linear both;animation-timeline:view();
 animation-range:entry 0% cover 20%}}
/* ----- indicadores del tablero ----- */
.kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}
/* ----- zonas en el tablero ----- */
.zonas{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-top:14px}
.zona{border-radius:20px;overflow:hidden;border:1px solid var(--borde);background:var(--tarjeta)}
.zona .cabecera-zona{height:150px}
.zona .cuerpo{padding:14px 18px 18px;font-size:.95rem}
.zona .cuerpo div{display:flex;gap:10px;margin:8px 0;color:var(--texto)}
.zona .cuerpo .ico{color:var(--acento);margin-top:2px}
.leyenda{display:flex;flex-wrap:wrap;gap:16px;color:var(--suave);font-size:.88rem;margin-top:10px}
.leyenda span{display:inline-flex;gap:6px;align-items:center}
/* ----- pie ----- */
.pie-pagina{margin:56px 0 30px;padding-top:22px;border-top:1px solid var(--borde);display:grid;grid-template-columns:2fr 1fr 1fr;
 gap:26px;color:var(--suave);font-size:.88rem}
.pie-pagina h4{font-family:var(--cuerpo)!important;font-size:.76rem!important;letter-spacing:.12em;text-transform:uppercase;color:var(--texto);margin:0 0 8px!important}
.pie-pagina a{color:#1E6FD9}
/* ----- widgets de Streamlit ----- */
[data-testid="stExpander"]{border:1px solid var(--borde)!important;border-radius:16px!important;background:transparent}
[data-testid="stCaptionContainer"],.stCaption{color:var(--suave)!important}
[data-testid="stMarkdownContainer"] p{color:var(--texto)}
[data-baseweb="select"]>div,[data-testid="stDateInput"] input{border-radius:12px!important}
/* ----- celular y proyector ----- */
@media (max-width:760px){
 .widgets{grid-template-columns:repeat(2,minmax(0,1fr));margin-top:-24px}
 .kpis{grid-template-columns:repeat(2,minmax(0,1fr))}
 .preparar,.zonas,.pie-pagina{grid-template-columns:1fr}
 .franja{display:flex;overflow-x:auto;scroll-snap-type:x mandatory}.franja .d{min-width:76px;scroll-snap-align:start}
 .encabezado{padding-top:36px}
 [class*="st-key-sec_"]{padding:20px 18px!important}
 .st-key-cta{margin-top:-30vh}
}
@media (min-width:1400px){html{font-size:17px}}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}
 .st-key-cta,.st-key-cta2{opacity:1}.contar{--n:var(--meta)}.st-key-fondo{display:none}}
"""


def css(cielo="despejado"):
    """CSS de la app para un tipo de cielo. OJO: no debe llevar el signo "<": el filtro de seguridad de st.html
    (DOMPurify) borra completo un bloque <style> cuyo texto lo contenga."""
    t = CIELOS.get(cielo, CIELOS["despejado"])
    texto = _CSS
    for k in ("c1", "c2", "c3", "base", "texto", "suave", "tarjeta", "borde", "acento", "sombra"):
        texto = texto.replace(f"__{k}__", t[k])
    return f"<style>{texto}</style>"


# ---------------- Piezas de HTML ----------------

def encabezado(titulo, texto, chip="", paso=None, total=2):
    chip_html = f'<span class="chip">{icono("ubicacion", 14)} {escape(chip)}</span>' if chip else ""
    pasos = ""
    if paso:
        pasos = '<div class="pasos">' + "".join(f'<i class="{"on" if i <= paso else ""}"></i>'
                                                 for i in range(1, total + 1)) + "</div>"
    return (f'<div class="encabezado">{chip_html}<h1>{escape(titulo)}</h1><p>{escape(texto)}</p>{pasos}</div>')


def titulo_seccion(nombre_icono, titulo, bajada_html=""):
    bajada = f'<p class="bajada">{bajada_html}</p>' if bajada_html else ""
    return f'<div class="titulo-seccion">{icono(nombre_icono, 26)}<h2>{escape(titulo)}</h2></div>{bajada}'


def cabecera_zona(zona, foto, municipios_txt, dato_html):
    return (f'<div class="cabecera-zona"><img src="{foto}" alt="Paisaje de la zona {zona} de Colima" loading="eager">'
            f'<div class="txt"><h3>{zona.capitalize()}</h3><span>{escape(municipios_txt)}</span></div></div>'
            f'<div class="dato-zona">{icono("gota", 17)}<span>{dato_html}</span></div>')


def widget(nombre_icono, etiqueta, valor, unidad="", pie="", barra=None):
    barra_html = f'<div class="barra"><span style="width:{max(0, min(barra, 1)) * 100:.0f}%"></span></div>' \
        if barra is not None else ""
    unidad_html = f"<small>{escape(unidad)}</small>" if unidad else ""
    texto_valor = str(valor)
    cifra = (f'<span class="contar" style="--meta:{texto_valor}" aria-label="{texto_valor}"></span>'
             if texto_valor.isdigit() and len(texto_valor) <= 5 else escape(texto_valor))
    return (f'<div class="widget"><div class="etq">{icono(nombre_icono, 15)} {escape(etiqueta)}</div>'
            f'<div class="valor">{cifra}{unidad_html}</div>{barra_html}'
            f'<div class="pie">{pie}</div></div>')


def widgets(lista, clase="widgets"):
    return f'<div class="{clase}">{"".join(lista)}</div>'


def lista_preparar(items):
    filas = "".join(f'<div>{icono(i, 20)}<span>{escape(t)}</span></div>' for i, t in items)
    return f'<div class="preparar">{filas}</div>'


def franja_semana(semana, seleccion=None):
    """semana: lista de dicts de datos.semana_de()."""
    celdas = []
    for d in semana:
        sel = " sel" if d["fecha"] == seleccion else ""
        gotas = ""
        if d["cielo"] != "despejado":
            n = 6 if d["cielo"] == "nublado" else 12
            gotas = '<span class="gotas">' + "".join(
                f'<i style="left:{(k * 37) % 100}%;animation-delay:-{(k * 0.29) % 1.1:.2f}s"></i>' for k in range(n)) + "</span>"
        celdas.append(f'<div class="d{sel}">{gotas}<div class="n">{escape(d["dia"])}</div><div class="f">{escape(d["num"])}</div>'
                      f'{icono_clima(d["cielo"], 36)}<div class="mm">{d["mm"]:.0f} mm</div>'
                      f'<div class="t">{d["tmax"]:.0f}°</div></div>')
    return f'<div class="franja">{"".join(celdas)}</div>'


def tarjetas_zonas(zonas, fotos):
    """zonas: lista de dicts con zona, municipios y datos [(icono, html)] ya redactados con cifras de datos.py."""
    bloques = []
    for z in zonas:
        cuerpo = "".join(f"<div>{icono(i, 18)}<span>{t}</span></div>" for i, t in z["datos"])
        bloques.append(f'<div class="zona"><div class="cabecera-zona"><img src="{fotos[z["zona"]]}" '
                       f'alt="Paisaje de la zona {z["zona"]} de Colima" loading="lazy"><div class="txt">'
                       f'<h3>{z["zona"].capitalize()}</h3><span>{escape(z["municipios"])}</span></div></div>'
                       f'<div class="cuerpo">{cuerpo}</div></div>')
    return f'<div class="zonas">{"".join(bloques)}</div>'


def leyenda(pares):
    return '<div class="leyenda">' + "".join(
        f'<span><i style="display:inline-block;width:10px;height:10px;border-radius:50%;background:{c}"></i> {escape(t)}</span>'
        for t, c in pares) + "</div>"


def pie(creditos_html):
    return ('<footer class="pie-pagina"><div><h4>Cielo de Colima · observatorio del clima para eventos</h4>'
            "Proyecto académico del TecNM Campus Colima (Trusted Data Lab). Los datos se descargan y revisan solos cada "
            '6 horas. Código y evidencia: <a href="https://github.com/Ximenaar1/tdl-ximena" target="_blank">'
            "github.com/Ximenaar1/tdl-ximena</a></div>"
            '<div><h4>Fuentes de datos</h4><a href="https://open-meteo.com/" target="_blank">Open-Meteo</a> (CC BY 4.0)'
            "<br>NASA LaRC POWER Project<br>Lugares: © colaboradores de OpenStreetMap (ODbL)</div>"
            f"<div><h4>Imágenes</h4>{creditos_html}</div></footer>")


# ---------------- Tema de las graficas (Altair) ----------------

def tema_grafica(chart, cielo="despejado", alto=320):
    t = CIELOS.get(cielo, CIELOS["despejado"])
    oscuro = cielo == "tormenta"
    rejilla = "rgba(255,255,255,0.08)" if oscuro else "rgba(11,29,51,0.07)"
    return (chart.properties(height=alto, background="transparent")
            .configure(font="Inter")
            .configure_view(stroke=None)
            .configure_axis(labelColor=t["suave"], titleColor=t["suave"], gridColor=rejilla, domainColor=rejilla,
                            tickColor=rejilla, labelFontSize=12, titleFontSize=12, titleFontWeight=500, labelPadding=8)
            .configure_legend(labelColor=t["texto"], titleColor=t["suave"], orient="top", labelFontSize=12,
                              titleFontSize=12, symbolType="circle")
            .configure_text(font="Inter"))
