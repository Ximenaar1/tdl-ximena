"""Escenas de pantalla completa (portada y resultado): foto de Colima + cielo animado en <canvas>.

Se insertan con streamlit.components.v1.html (iframe), porque ahi si corre JavaScript.
El cielo cambia segun el clima: despejado (luz y polen), nublado (niebla y llovizna) o tormenta (lluvia y
relampagos que iluminan la foto). Respetan prefers-reduced-motion y se pausan si la pestana no esta visible.
Fotos: solo paisajes de Colima, desde el CDN de Unsplash (Unsplash License); creditos en FOTOS y en el pie.
Las cifras (temperatura, mm, decision) llegan ya calculadas desde tablero/datos.py.
"""
import json
from html import escape

from . import estilo

FOTOS = {
    "portada": {"id": "photo-1603751178823-dbb4110907a6", "autor": "Kyle Petzer",
                "pagina": "https://unsplash.com/photos/sD_JW9vvUUA", "lugar": "Volcán de Colima"},
    "valle": {"id": "photo-1579563676678-0d0fd35062a3", "autor": "Daniel Jiménez",
              "pagina": "https://unsplash.com/photos/E5EqswrgAIo", "lugar": "Volcán de Colima"},
    "costa": {"id": "photo-1579554132669-9a3cfea7e73e", "autor": "Sergio R. Ortiz",
              "pagina": "https://unsplash.com/photos/CP-eg3N16jQ", "lugar": "Las Hadas, Manzanillo"},
    "sierra": {"id": "photo-1652056040716-3dfcf13fa1f8", "autor": "Jose Rivera",
               "pagina": "https://unsplash.com/photos/dcEG_RfUHnU", "lugar": "Comala, Colima"},
}


def url_foto(clave, ancho=1920):
    return f"https://images.unsplash.com/{FOTOS[clave]['id']}?auto=format&fit=crop&w={ancho}&q=72"


def creditos_html():
    partes = [f'<a href="{f["pagina"]}" target="_blank">{escape(f["autor"])}</a> ({escape(f["lugar"])})'
              for f in FOTOS.values()]
    return "Fotos de Colima: " + ", ".join(partes) + ", en Unsplash (Unsplash License). Cielos e iconos animados propios."


# parametros del motor de clima por tipo de cielo
CLIMA = {
    "despejado": {"sol": True, "polen": 60, "niebla": 2, "filtro": "saturate(1.08) brightness(.92)",
                  "velo": "linear-gradient(180deg,rgba(22,99,199,.38) 0%,rgba(10,40,90,.12) 42%,rgba(6,16,38,.78) 100%)"},
    "nublado": {"gotas": 90, "fuerza": .75, "niebla": 7, "viento": -0.1, "filtro": "saturate(.7) brightness(.8) contrast(1.04)",
                "velo": "linear-gradient(180deg,rgba(68,89,122,.55) 0%,rgba(40,55,80,.3) 45%,rgba(10,18,36,.82) 100%)"},
    "tormenta": {"gotas": 460, "fuerza": 1.25, "rayos": True, "viento": -0.22, "filtro": "saturate(.75) brightness(.55) contrast(1.1)",
                 "velo": "linear-gradient(180deg,rgba(5,9,22,.55) 0%,rgba(8,14,32,.4) 45%,rgba(5,9,22,.9) 100%)"},
}

_PLANTILLA = """<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@500;600;700&family=Inter:wght@300;400;500;600&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%;background:#0B1222;overflow:hidden;font-family:Inter,system-ui,sans-serif;color:#fff}
.foto{position:absolute;inset:-6%;background:#0B1222 url('__FOTO__') center/cover no-repeat;transform-origin:55% 45%;
 animation:kb 34s ease-in-out infinite alternate;filter:__FILTRO__;transition:filter .12s}
@media (max-width:760px){.foto{background-image:url('__FOTO_M__')}}
@keyframes kb{from{transform:scale(1.02)}to{transform:scale(1.13) translate3d(-2%,-1.2%,0)}}
.velo{position:absolute;inset:0;background:__VELO__}
.fundido{position:absolute;left:0;right:0;bottom:0;height:__FUNDIDO__;background:linear-gradient(180deg,transparent,__BASE__)}
canvas{position:absolute;inset:0;width:100%;height:100%}
.flash{position:absolute;inset:0;background:radial-gradient(1200px 700px at var(--fx,60%) 0%,rgba(215,228,255,.85),rgba(160,185,255,.25) 45%,transparent 75%);opacity:0;pointer-events:none}
.barra-sup{position:absolute;top:0;left:0;right:0;display:flex;justify-content:space-between;align-items:center;padding:22px min(6vw,72px);z-index:3}
.marca{display:flex;gap:10px;align-items:center;font-family:'Inter Tight',Inter,system-ui,sans-serif;font-weight:700;font-size:18px;letter-spacing:-.01em}
.marca small{font-family:Inter;font-weight:500;font-size:13px;opacity:.8;margin-left:6px}
.lado{font-size:13px;opacity:.85}
.bloque{position:absolute;left:min(6vw,72px);right:min(6vw,72px);bottom:__ABAJO__;z-index:3;max-width:880px}
.chip{display:inline-flex;gap:8px;align-items:center;font-size:12.5px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;
 padding:8px 14px;border-radius:999px;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.24);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px)}
h1{font-family:'Inter Tight',Inter,sans-serif;font-weight:700;font-size:clamp(46px,7.2vw,116px);line-height:.95;letter-spacing:-.035em;margin:18px 0 16px;
 text-shadow:0 18px 60px rgba(0,0,0,.35)}
.sub{font-size:clamp(16px,1.5vw,20px);line-height:1.5;max-width:620px;color:rgba(255,255,255,.9)}
.w{display:inline-block;opacity:0;transform:translateY(.35em);filter:blur(10px);animation:w 1s cubic-bezier(.16,.84,.24,1) forwards}
@keyframes w{to{opacity:1;transform:none;filter:none}}
.aparece{opacity:0;animation:w 1s forwards}
.ahora{position:absolute;right:min(6vw,72px);top:96px;z-index:3;width:330px;padding:20px 22px;border-radius:24px;background:rgba(255,255,255,.14);
 border:1px solid rgba(255,255,255,.24);backdrop-filter:blur(22px) saturate(150%);-webkit-backdrop-filter:blur(22px) saturate(150%);box-shadow:0 30px 80px rgba(0,0,0,.25)}
.ahora .t1{font-size:12.5px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;opacity:.85}
.ahora .fila{display:flex;align-items:center;justify-content:space-between;margin:6px 0 2px}
.ahora .grados{font-family:'Inter Tight',Inter,system-ui,sans-serif;font-weight:500;font-size:76px;line-height:1;letter-spacing:-.04em}
.ahora .cond{font-size:15px;opacity:.92}
.mini{display:grid;grid-template-columns:repeat(7,1fr);gap:4px;margin-top:16px;padding-top:14px;border-top:1px solid rgba(255,255,255,.2);text-align:center;font-size:11.5px}
.mini b{display:block;font-weight:600;opacity:.85;text-transform:uppercase;letter-spacing:.04em}
.mini span{display:block;opacity:.85;margin-top:2px}
.nivel{display:inline-flex!important;gap:8px;align-items:center;font-size:13px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:__NIVEL__;
 background:rgba(255,255,255,.92);padding:7px 13px;border-radius:999px;margin-top:16px}
.nivel i{width:9px;height:9px;border-radius:50%;background:__NIVEL__}
.decision{display:block!important;font-family:'Inter Tight',Inter,system-ui,sans-serif;font-weight:700;font-size:clamp(52px,8vw,128px);line-height:.95;letter-spacing:-.04em;margin:14px 0 14px;text-shadow:0 18px 60px rgba(0,0,0,.4)}
.frase{font-size:clamp(15px,1.45vw,19px);line-height:1.55;max-width:760px;color:rgba(255,255,255,.93)}
.base{font-size:12.5px;opacity:.75;margin-top:10px}
.credito{position:absolute;right:16px;bottom:__CREDITO__;font-size:11px;color:rgba(255,255,255,.6);z-index:3}
.credito a{color:inherit}
@media (max-width:760px){.ahora{left:16px;right:16px;width:auto;top:70px;padding:14px 16px}.ahora .grados{font-size:54px}
 .lado{display:none}.mini{display:none}.bloque{left:18px;right:18px}}
@media (prefers-reduced-motion:reduce){.foto{animation:none}.w,.aparece{animation:none;opacity:1;transform:none;filter:none}}
</style></head><body>
<div class="foto" id="foto"></div><div class="velo"></div><canvas id="c"></canvas><div class="flash" id="flash"></div><div class="fundido"></div>
__CONTENIDO__
<div class="credito">Foto: <a href="__PAGINA__" target="_blank">__AUTOR__</a> · __LUGAR__ · Unsplash</div>
"""

MOTOR = """<script>
const CFG=__CFG__;
const quieto=matchMedia('(prefers-reduced-motion: reduce)').matches;
const c=document.getElementById('c'),x=c.getContext('2d'),foto=document.getElementById('foto'),flash=document.getElementById('flash');
let W,H,dpr;function tam(){dpr=Math.min(devicePixelRatio||1,1.5);W=c.clientWidth;H=c.clientHeight;c.width=W*dpr;c.height=H*dpr;x.setTransform(dpr,0,0,dpr,0,0)}
tam();addEventListener('resize',tam);
const R=(a,b)=>a+Math.random()*(b-a);
// ---- lluvia con 3 profundidades ----
const viento=CFG.viento||-0.18;let gotas=[],chispas=[];
function nuevaGota(inicio){const z=Math.random();const capa=z<.55?0:z<.85?1:2;
 return{x:R(-60,W+60),y:inicio?R(-H,H):R(-120,-10),capa,v:[7,12,19][capa]*R(.85,1.15)*(CFG.fuerza||1),
 l:[10,18,30][capa]*R(.8,1.25),a:[.18,.32,.55][capa]*R(.7,1.1),g:[.6,1,1.5][capa]}}
for(let i=0;i<(CFG.gotas||0);i++)gotas.push(nuevaGota(true));
function lluvia(){x.lineCap='round';
 for(const g of gotas){g.y+=g.v;g.x+=g.v*viento;
  x.strokeStyle=`rgba(${CFG.color||'190,212,255'},${g.a})`;x.lineWidth=g.g;x.beginPath();x.moveTo(g.x,g.y);x.lineTo(g.x-g.l*viento,g.y-g.l);x.stroke();
  const suelo=H*(.86+g.capa*.05);
  if(g.y>suelo){if(g.capa===2&&Math.random()<.6)for(let k=0;k<3;k++)chispas.push({x:g.x,y:suelo,vx:R(-1.6,1.6),vy:R(-3.2,-1.2),t:0});
   Object.assign(g,nuevaGota(false))}}
 for(const s of chispas){s.t++;s.x+=s.vx;s.vy+=.22;s.y+=s.vy;x.fillStyle=`rgba(200,220,255,${.5*(1-s.t/22)})`;x.fillRect(s.x,s.y,1.4,1.4)}
 chispas=chispas.filter(s=>s.t<22)}
// ---- relampagos: rayo ramificado + destello que ilumina la foto ----
let rayos=[],proximo=performance.now()+R(1800,3500);
function trazo(x1,y1,x2,y2,d,lista){if(d<4){lista.push([x1,y1,x2,y2]);return}
 const mx=(x1+x2)/2+R(-d/2,d/2),my=(y1+y2)/2+R(-d/6,d/6);trazo(x1,y1,mx,my,d/2,lista);trazo(mx,my,x2,y2,d/2,lista);
 if(Math.random()<.18&&lista.length<260){const ang=R(-.9,.9);trazo(mx,my,mx+Math.cos(ang+1.2)*d*.6,my+Math.sin(1.2)*d*.6,d/2.4,lista)}}
function relampago(t){if(!CFG.rayos||t<proximo)return;proximo=t+R(3500,7500);
 const x0=R(W*.2,W*.85),lista=[];trazo(x0,-10,x0+R(-W*.15,W*.15),H*R(.45,.7),H*.5,lista);rayos.push({s:lista,t:0});
 flash.style.setProperty('--fx',(x0/W*100)+'%');
 const pulsos=[[0,.95],[70,.15],[140,.75],[260,0]];
 for(const [ms,o] of pulsos)setTimeout(()=>{flash.style.opacity=o;foto.style.filter=o>.1?`${CFG.filtro} brightness(${1+o*1.3})`:CFG.filtro},ms)}
function dibujaRayos(){for(const r of rayos){r.t++;const a=Math.max(0,1-r.t/16);x.save();x.shadowColor='rgba(170,200,255,.9)';x.shadowBlur=18;
 x.strokeStyle=`rgba(235,242,255,${a})`;x.lineWidth=1.6;x.beginPath();for(const [a1,b1,a2,b2] of r.s){x.moveTo(a1,b1);x.lineTo(a2,b2)}x.stroke();x.restore()}
 rayos=rayos.filter(r=>r.t<16)}
// ---- niebla (riesgo medio) ----
const bancos=[...Array(CFG.niebla||0)].map(()=>({x:R(0,1),y:R(.15,.75),r:R(.35,.7),v:R(.00006,.00018),a:R(.05,.11)}));
function niebla(){for(const b of bancos){b.x+=b.v;if(b.x>1.4)b.x=-.4;const gx=b.x*W,gy=b.y*H,rr=b.r*Math.max(W,H);
 const g=x.createRadialGradient(gx,gy,0,gx,gy,rr);g.addColorStop(0,`rgba(${CFG.niebla_color||'205,214,232'},${b.a})`);g.addColorStop(1,`rgba(${CFG.niebla_color||'205,214,232'},0)`);x.fillStyle=g;x.fillRect(0,0,W,H)}}
// ---- sol: rayos de luz + polen flotando (riesgo bajo) ----
const polen=[...Array(CFG.polen||0)].map(()=>({x:R(0,1),y:R(0,1),r:R(.6,2.2),v:R(.0002,.0006),f:R(0,6.28)}));
function sol(t){if(!CFG.sol)return;const sx=W*.78,sy=H*.16;x.save();x.globalCompositeOperation='lighter';
 for(let i=0;i<9;i++){const ang=t/9000+i*.7;const g=x.createLinearGradient(sx,sy,sx+Math.cos(ang)*W,sy+Math.sin(ang)*W);
  g.addColorStop(0,'rgba(255,214,140,.035)');g.addColorStop(1,'rgba(255,214,140,0)');x.fillStyle=g;x.beginPath();x.moveTo(sx,sy);
  x.lineTo(sx+Math.cos(ang-.05)*W*1.4,sy+Math.sin(ang-.05)*W*1.4);x.lineTo(sx+Math.cos(ang+.05)*W*1.4,sy+Math.sin(ang+.05)*W*1.4);x.fill()}
 const h=x.createRadialGradient(sx,sy,0,sx,sy,W*.35);h.addColorStop(0,'rgba(255,226,170,.45)');h.addColorStop(.25,'rgba(255,200,120,.12)');h.addColorStop(1,'rgba(255,200,120,0)');
 x.fillStyle=h;x.fillRect(0,0,W,H);
 for(const p of polen){p.y-=p.v;p.f+=.01;if(p.y<-.05){p.y=1.05;p.x=Math.random()}x.fillStyle='rgba(255,236,200,.55)';x.beginPath();x.arc((p.x+Math.sin(p.f)*.01)*W,p.y*H,p.r,0,6.28);x.fill()}
 x.restore()}
let activo=true;document.addEventListener('visibilitychange',()=>{activo=!document.hidden;if(activo)requestAnimationFrame(cuadro)});
const cuentas=document.querySelectorAll('.cuenta');const t0=performance.now();
function cuentaArriba(t){for(const el of cuentas){const m=+el.dataset.meta;const p=quieto?1:Math.min(1,Math.max(0,(t-t0-1100)/1200));el.textContent=Math.round(m*(1-Math.pow(1-p,3)))}}
function cuadro(t){cuentaArriba(t);if(!activo)return;x.clearRect(0,0,W,H);sol(t);niebla();lluvia();relampago(t);dibujaRayos();if(!quieto)requestAnimationFrame(cuadro)}
if(quieto)cuentaArriba(performance.now()+1e5);
requestAnimationFrame(cuadro);
</script>"""


_MARCA = ('<svg width="26" height="26" viewBox="0 0 24 24" aria-hidden="true"><circle cx="15.5" cy="8.5" r="4" fill="#FFC23D"/>'
          '<path d="M7.5 19h9.8a4.2 4.2 0 0 0 .6-8.36A6 6 0 0 0 6.4 9.3 4.9 4.9 0 0 0 7.5 19z" fill="#fff"/></svg>')
_PIN = ('<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
        'stroke-linejoin="round"><path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>')


def _armar(clave_foto, cielo, contenido, abajo, fundido="0px", base="#000", nivel_color="#fff"):
    cfg = CLIMA[cielo]
    f = FOTOS[clave_foto]
    js = {k: v for k, v in cfg.items() if k != "velo"}
    html = (_PLANTILLA.replace("__FOTO_M__", url_foto(clave_foto, 900)).replace("__FOTO__", url_foto(clave_foto))
            .replace("__FILTRO__", cfg["filtro"]).replace("__VELO__", cfg["velo"]).replace("__ABAJO__", abajo)
            .replace("__FUNDIDO__", fundido).replace("__CREDITO__", "10px" if fundido == "0px" else "auto;top:26px").replace("__BASE__", base).replace("__NIVEL__", nivel_color)
            .replace("__PAGINA__", f["pagina"]).replace("__AUTOR__", escape(f["autor"])).replace("__LUGAR__", escape(f["lugar"]))
            .replace("__CONTENIDO__", contenido))
    return html + MOTOR.replace("__CFG__", json.dumps(js)) + "</body></html>"


def portada(cielo, hoy, semana, municipio="Colima"):
    """Portada: foto del Volcan de Colima con el cielo de hoy en Colima y el resumen de la semana."""
    palabras = ["¿Va", "a", "llover", "en", "tu", "evento?"]
    h1 = " ".join(f'<span class="w" style="animation-delay:{0.3 + i * 0.1:.2f}s">{p}</span>' for i, p in enumerate(palabras))
    ahora = ""
    if hoy:
        mini = "".join(f'<div><b>{escape(d["dia"])}</b>{estilo.icono_clima(d["cielo"], 26)}<span>{d["mm"]:.0f} mm</span></div>'
                       for d in semana)
        ahora = (f'<div class="ahora aparece" style="animation-delay:1.1s"><div class="t1">Ahora en {escape(municipio)}</div>'
                 f'<div class="fila"><div class="grados"><span class="cuenta" data-meta="{hoy["tmax"]:.0f}">0</span>°</div>'
                 f'{estilo.icono_clima(hoy["cielo"], 64)}</div>'
                 f'<div class="cond">{estilo.CIELOS[hoy["cielo"]]["etiqueta"]} · {hoy["mm"]:.0f} mm de lluvia · máxima de hoy</div>'
                 f'<div class="mini">{mini}</div></div>')
    contenido = (f'<div class="barra-sup aparece" style="animation-delay:.05s"><div class="marca">{_MARCA} Cielo de Colima'
                 '<small>observatorio del clima</small></div><div class="lado">Para quien renta mobiliario y organiza eventos'
                 f'</div></div>{ahora}<div class="bloque"><span class="chip w" style="animation-delay:.1s">{_PIN} Colima, '
                 f'México · 10 municipios</span><h1>{h1}</h1><p class="sub aparece" style="animation-delay:1s">Elige dónde '
                 'y cuándo. Te decimos si va a llover y cómo preparar tu evento, con datos reales que se revisan '
                 'cada 6 horas.</p></div>')
    return _armar("portada", cielo, contenido, abajo="calc(24vh + 74px)")


def resultado(ficha, lugar, base):
    """Resultado: foto de la zona del municipio con el cielo del riesgo; la decision como protagonista."""
    cielo = ficha["cielo"]
    nivel_color = estilo.NIVEL.get(ficha["nivel"], "#6B7A90")
    contenido = (f'<div class="barra-sup aparece"><div class="marca">{_MARCA} Cielo de Colima</div></div>'
                 f'<div class="bloque"><span class="chip w">{_PIN} {escape(lugar)}</span><div></div>'
                 f'<span class="nivel w" style="animation-delay:.25s"><i></i>{escape(estilo.ETIQUETA_NIVEL[ficha["nivel"]])}</span>'
                 f'<div class="decision w" style="animation-delay:.45s">{escape(ficha["decision"])}</div>'
                 f'<p class="frase aparece" style="animation-delay:.9s">{escape(estilo.sin_emoji(ficha["detalle"]))}</p>'
                 f'<p class="base aparece" style="animation-delay:1.1s">{escape(base)}</p></div>')
    return _armar(ficha["zona"], cielo, contenido, abajo="110px", fundido="90px",
                  base=estilo.CIELOS[cielo]["base"], nivel_color=nivel_color)


# ---------------- Fondo animado para las demas pantallas (iframe fijo y transparente) ----------------
FONDO = {
    "despejado": {"niebla": 4, "niebla_color": "255,255,255", "sol": True, "polen": 25},
    "nublado": {"niebla": 7, "niebla_color": "255,255,255", "gotas": 170, "fuerza": .8, "viento": -0.12,
                "color": "36,92,170"},
    "tormenta": {"niebla": 5, "niebla_color": "150,165,200", "gotas": 380, "fuerza": 1.2, "viento": -0.2,
                 "rayos": True, "color": "190,212,255"},
}

_FONDO_HTML = """<!doctype html><html><head><meta charset="utf-8"><style>
html,body{margin:0;height:100%;background:transparent;overflow:hidden}canvas{position:absolute;inset:0;width:100%;height:100%}
#foto{display:none}.flash{position:absolute;inset:0;background:radial-gradient(1200px 700px at var(--fx,60%) 0%,rgba(215,228,255,.55),transparent 70%);opacity:0}
</style></head><body><div id="foto"></div><canvas id="c"></canvas><div class="flash" id="flash"></div>"""


def fondo(cielo):
    """Cielo animado sin foto, transparente, para ir detras de las tarjetas: nubes que pasan y, si el cielo no esta
    despejado, lluvia (y relampagos en tormenta)."""
    cfg = {**FONDO.get(cielo, FONDO["despejado"]), "filtro": "none"}
    return _FONDO_HTML + MOTOR.replace("__CFG__", json.dumps(cfg)) + "</body></html>"
