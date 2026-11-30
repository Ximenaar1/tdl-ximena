"""Escenas animadas de pantalla completa (portada y resultado) con foto + clima en <canvas>.

Se insertan con streamlit.components.v1.html (iframe), porque ahi si corre JavaScript.
Efectos: lluvia con profundidad y salpicaduras, relampagos que iluminan la foto, niebla y luz de sol.
Respetan prefers-reduced-motion y se pausan cuando la pestana no esta visible.
Las fotos se sirven desde el CDN de Unsplash (Unsplash License); creditos en FOTOS y en el pie de pagina.
"""
import json
from html import escape

FOTOS = {
    "portada": {"id": "photo-1579798453683-60c7bd09f3a3", "autor": "Sergio R. Ortiz",
                "pagina": "https://unsplash.com/photos/9-Jl6OMufUA", "lugar": "Volcán de Fuego, Colima"},
    "bajo": {"id": "photo-1780728955106-48b649e0dd8f", "autor": "Troy Olson",
             "pagina": "https://unsplash.com/photos/Gw2ODMZDeK4", "lugar": "Bonners Ferry, EUA"},
    "medio": {"id": "photo-1483167496759-08cd7175e235", "autor": "Les Anderson",
              "pagina": "https://unsplash.com/photos/jZbuoLamSG4", "lugar": ""},
    "alto": {"id": "photo-1763568972598-02eeb63efce1", "autor": "Justin Wolff",
             "pagina": "https://unsplash.com/photos/HhV8vUbxJdM", "lugar": "San Antonio, EUA"},
    "costa": {"id": "photo-1579554132669-9a3cfea7e73e", "autor": "Sergio R. Ortiz",
              "pagina": "https://unsplash.com/photos/CP-eg3N16jQ", "lugar": "Las Hadas, Manzanillo"},
    "valle": {"id": "photo-1603751178823-dbb4110907a6", "autor": "Kyle Petzer",
              "pagina": "https://unsplash.com/photos/sD_JW9vvUUA", "lugar": "Colima, Colima"},
    "sierra": {"id": "photo-1652056040716-3dfcf13fa1f8", "autor": "Jose Rivera",
               "pagina": "https://unsplash.com/photos/dcEG_RfUHnU", "lugar": "Comala, Colima"},
}


def url_foto(clave, ancho=1920):
    return f"https://images.unsplash.com/{FOTOS[clave]['id']}?auto=format&fit=crop&w={ancho}&q=72"


def creditos_html():
    vistos, partes = set(), []
    for f in FOTOS.values():
        if f["pagina"] in vistos:
            continue
        vistos.add(f["pagina"])
        partes.append(f'<a href="{f["pagina"]}" target="_blank">{escape(f["autor"])}</a>')
    return "Fotos de " + ", ".join(partes) + " en Unsplash (Unsplash License). Iconos e ilustraciones propios."


# ---------------- Plantilla comun ----------------
_BASE = """<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="preload" as="image" href="__FOTO__" imagesrcset="__FOTO_M__ 900w, __FOTO__ 1920w" imagesizes="100vw">
<style>
*{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%;background:#070B16;overflow:hidden;font-family:Inter,system-ui,sans-serif;color:#fff}
.foto{position:absolute;inset:-6%;background:#0B1222 url('__FOTO__') center/cover no-repeat;
 transform-origin:60% 40%;animation:kb 32s ease-in-out infinite alternate;filter:__FILTRO__;transition:filter .12s}
@media (max-width:760px){.foto{background-image:url('__FOTO_M__')}}
@keyframes kb{from{transform:scale(1.02) translate3d(0,0,0)}to{transform:scale(1.14) translate3d(-2.5%,-1.5%,0)}}
.velo{position:absolute;inset:0;background:__VELO__}
.grano{position:absolute;inset:-50%;opacity:.07;pointer-events:none;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");animation:grano 1.2s steps(6) infinite}
@keyframes grano{to{transform:translate3d(8%,-6%,0)}}
canvas{position:absolute;inset:0;width:100%;height:100%}
.flash{position:absolute;inset:0;background:radial-gradient(1200px 700px at var(--fx,60%) 0%,rgba(215,228,255,.85),rgba(160,185,255,.25) 45%,transparent 75%);opacity:0;pointer-events:none}
.texto{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 6vw 14vh}
.chip{display:inline-flex;gap:8px;align-items:center;font-size:12px;letter-spacing:.16em;text-transform:uppercase;color:rgba(255,255,255,.78);
 padding:8px 16px;border:1px solid rgba(255,255,255,.18);border-radius:999px;background:rgba(10,16,32,.35);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px)}
h1{font-family:'Instrument Serif',Georgia,serif;font-weight:400;font-size:clamp(54px,10.5vw,168px);line-height:.92;letter-spacing:-.02em;margin:26px 0 22px;
 text-shadow:0 20px 80px rgba(0,0,0,.55)}
h1 em{font-style:italic;color:__ACENTO__}
.w{display:inline-block;opacity:0;transform:translateY(.45em) rotate(2deg);filter:blur(14px);animation:w 1.1s cubic-bezier(.16,.84,.24,1) forwards}
@keyframes w{to{opacity:1;transform:none;filter:none}}
.sub{max-width:640px;font-size:clamp(16px,1.6vw,20px);line-height:1.55;color:rgba(235,240,250,.86);opacity:0;animation:w 1.2s 1.4s forwards}
.credito{position:absolute;right:18px;bottom:14px;font-size:11px;color:rgba(255,255,255,.55)}
.credito a{color:inherit}
.indicio{position:absolute;left:50%;bottom:26px;transform:translateX(-50%);width:22px;height:36px;border:1.5px solid rgba(255,255,255,.4);border-radius:12px;opacity:0;animation:w 1s 3s forwards}
.indicio::after{content:"";position:absolute;left:50%;top:7px;width:3px;height:7px;margin-left:-1.5px;border-radius:2px;background:#fff;animation:baja 1.8s 3.2s infinite}
@keyframes baja{0%{opacity:0;transform:translateY(-3px)}40%{opacity:1}100%{opacity:0;transform:translateY(10px)}}
.nivel{font-size:13px;letter-spacing:.2em;text-transform:uppercase;color:__ACENTO__;font-weight:600;opacity:0;animation:w 1s .2s forwards}
.veredicto{font-family:'Instrument Serif',Georgia,serif;font-size:clamp(56px,9vw,140px);line-height:.95;margin:14px 0 18px;opacity:0;animation:w 1.2s .45s forwards;text-shadow:0 20px 70px rgba(0,0,0,.6)}
.veredicto em{font-style:italic;color:__ACENTO__}
.tarjeta{max-width:720px;padding:20px 26px;border-radius:22px;background:rgba(8,13,26,.42);border:1px solid rgba(255,255,255,.14);
 backdrop-filter:blur(18px) saturate(140%);-webkit-backdrop-filter:blur(18px) saturate(140%);box-shadow:0 30px 90px rgba(0,0,0,.45);opacity:0;animation:w 1.2s 1s forwards}
.tarjeta p{font-size:clamp(15px,1.5vw,19px);line-height:1.6;color:rgba(240,244,252,.92)}
.tarjeta small{display:block;margin-top:10px;font-size:12.5px;color:rgba(220,228,242,.6)}
@media (prefers-reduced-motion:reduce){.foto,.grano{animation:none}.w,.sub,.nivel,.veredicto,.tarjeta,.indicio{animation:none;opacity:1;transform:none;filter:none}}
</style></head><body>
<div class="foto" id="foto"></div><div class="velo"></div><canvas id="c"></canvas><div class="flash" id="flash"></div><div class="grano"></div>
__CONTENIDO__
<div class="credito">Foto: <a href="__PAGINA__" target="_blank">__AUTOR__</a> / Unsplash</div>
<script>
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
  x.strokeStyle=`rgba(190,212,255,${g.a})`;x.lineWidth=g.g;x.beginPath();x.moveTo(g.x,g.y);x.lineTo(g.x-g.l*viento,g.y-g.l);x.stroke();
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
 const g=x.createRadialGradient(gx,gy,0,gx,gy,rr);g.addColorStop(0,`rgba(205,214,232,${b.a})`);g.addColorStop(1,'rgba(205,214,232,0)');x.fillStyle=g;x.fillRect(0,0,W,H)}}
// ---- sol: rayos de luz + polen flotando (riesgo bajo) ----
const polen=[...Array(CFG.polen||0)].map(()=>({x:R(0,1),y:R(0,1),r:R(.6,2.2),v:R(.0002,.0006),f:R(0,6.28)}));
function sol(t){if(!CFG.sol)return;const sx=W*.78,sy=H*.16;x.save();x.globalCompositeOperation='lighter';
 for(let i=0;i<9;i++){const ang=t/9000+i*.7;const g=x.createLinearGradient(sx,sy,sx+Math.cos(ang)*W,sy+Math.sin(ang)*W);
  g.addColorStop(0,'rgba(255,214,140,.055)');g.addColorStop(1,'rgba(255,214,140,0)');x.fillStyle=g;x.beginPath();x.moveTo(sx,sy);
  x.lineTo(sx+Math.cos(ang-.05)*W*1.4,sy+Math.sin(ang-.05)*W*1.4);x.lineTo(sx+Math.cos(ang+.05)*W*1.4,sy+Math.sin(ang+.05)*W*1.4);x.fill()}
 const h=x.createRadialGradient(sx,sy,0,sx,sy,W*.35);h.addColorStop(0,'rgba(255,226,170,.45)');h.addColorStop(.25,'rgba(255,200,120,.12)');h.addColorStop(1,'rgba(255,200,120,0)');
 x.fillStyle=h;x.fillRect(0,0,W,H);
 for(const p of polen){p.y-=p.v;p.f+=.01;if(p.y<-.05){p.y=1.05;p.x=Math.random()}x.fillStyle='rgba(255,236,200,.55)';x.beginPath();x.arc((p.x+Math.sin(p.f)*.01)*W,p.y*H,p.r,0,6.28);x.fill()}
 x.restore()}
let activo=true;document.addEventListener('visibilitychange',()=>{activo=!document.hidden;if(activo)requestAnimationFrame(cuadro)});
function cuadro(t){if(!activo)return;x.clearRect(0,0,W,H);sol(t);niebla();lluvia();relampago(t);dibujaRayos();if(!quieto)requestAnimationFrame(cuadro)}
requestAnimationFrame(cuadro);
</script></body></html>"""

_PIN = ('<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
        'stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 '
        '12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>')

CLIMA = {  # parametros de cada escena
    "portada": {"gotas": 420, "fuerza": 1.15, "rayos": True, "viento": -0.2,
                "filtro": "saturate(.85) brightness(.62) contrast(1.08)",
                "velo": "linear-gradient(180deg,rgba(6,10,22,.55) 0%,rgba(6,10,22,.25) 40%,rgba(6,10,22,.9) 100%)",
                "acento": "#9CCBFF"},
    "alto": {"gotas": 520, "fuerza": 1.3, "rayos": True, "viento": -0.24,
             "filtro": "saturate(.8) brightness(.55) contrast(1.1)",
             "velo": "linear-gradient(180deg,rgba(6,10,22,.45) 0%,rgba(6,10,22,.35) 45%,rgba(6,10,22,.92) 100%)",
             "acento": "#FF7B6B"},
    "medio": {"gotas": 140, "fuerza": .8, "niebla": 7, "viento": -0.1,
              "filtro": "saturate(.75) brightness(.72) contrast(1.05)",
              "velo": "linear-gradient(180deg,rgba(14,20,36,.35) 0%,rgba(10,16,30,.35) 45%,rgba(6,10,22,.9) 100%)",
              "acento": "#F7C25E"},
    "bajo": {"sol": True, "polen": 70, "filtro": "saturate(1.08) brightness(.82)",
             "velo": "linear-gradient(180deg,rgba(10,16,30,.25) 0%,rgba(10,16,30,.2) 45%,rgba(6,10,22,.88) 100%)",
             "acento": "#5FE0B0"},
}


def _armar(clave_foto, clima, contenido):
    cfg = CLIMA[clima]
    f = FOTOS[clave_foto]
    js = {k: v for k, v in cfg.items() if k not in ("velo", "acento")}
    return (_BASE.replace("__FOTO_M__", url_foto(clave_foto, 900)).replace("__FOTO__", url_foto(clave_foto))
            .replace("__FILTRO__", cfg["filtro"]).replace("__VELO__", cfg["velo"]).replace("__ACENTO__", cfg["acento"])
            .replace("__PAGINA__", f["pagina"]).replace("__AUTOR__", escape(f["autor"]))
            .replace("__CFG__", json.dumps(js)).replace("__CONTENIDO__", contenido))


def portada():
    palabras = ["¿Va", "a", "llover", "en", "tu", "<em>evento?</em>"]
    h1 = " ".join(f'<span class="w" style="animation-delay:{0.35 + i * 0.13:.2f}s">{p}</span>'
                  for i, p in enumerate(palabras))
    contenido = (f'<div class="texto"><span class="chip w" style="animation-delay:.1s">{_PIN} Colima, México · '
                 f'10 municipios</span><h1>{h1}</h1><p class="sub">Dinos dónde y cuándo. Te decimos el riesgo de '
                 'lluvia y qué preparar: toldo, plan B o nada.</p></div><div class="indicio"></div>')
    return _armar("portada", "portada", contenido)


def resultado(nivel, frase, lugar, base):
    nivel = nivel if nivel in ("bajo", "medio", "alto") else "medio"
    palabra = {"bajo": "bajo", "medio": "medio", "alto": "alto"}[nivel]
    contenido = (f'<div class="texto"><div class="nivel">{_PIN} {escape(lugar)}</div>'
                 f'<div class="veredicto">Riesgo de lluvia <em>{palabra}</em></div>'
                 f'<div class="tarjeta"><p>{escape(frase)}</p><small>{escape(base)}</small></div></div>')
    return _armar(nivel, nivel, contenido)
