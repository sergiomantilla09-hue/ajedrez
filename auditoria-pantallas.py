# Recorre TODAS las pantallas y ventanas de la app y revisa las reglas de DISENO.md en cada una:
#   desliza · cortado (botón por debajo del borde) · texto (que se sale de su botón o caja) · emoji (dibujo realista)
#   · compiten (dos botones principales a la vez) · encima (botones montados) · chico (botón de menos de 30 px) · gigante (botón estirado) · lista vacía o sin espacio
# También falla si una pantalla no abre, si un botón del recorrido ya no está, no se ve o quedó tapado, si la página da
# un error, o si la app tiene una ventana o una entrada de menú que este recorrido no visita.
# Uso: python3 auditoria-pantallas.py [tamaño] [claro|oscuro] [tramo] [carpeta/de/capturas]
#   tamaño: iphone (390x844 con las barras del iPhone) · se · mini · max · pc   (por defecto, todos)
#   tramo: una parte del recorrido (ver TRAMOS, al final), para revisar rápido lo que se está cambiando
# Los tramos son independientes y corren a la vez (A_LA_VEZ=4 por defecto): si uno se rompe, los demás siguen.
# En GitHub corre sola con cada cambio: .github/workflows/pantallas.yml
import asyncio, base64, contextlib, hashlib, re, subprocess, time, sys, os, json, socket, urllib.parse, urllib.request
from playwright.async_api import async_playwright
AQUI = os.path.dirname(os.path.abspath(__file__))
# (ancho, alto, borde de arriba, borde de abajo): la app instalada usa toda la pantalla y respeta esos bordes
TAM = {"chrome": (390, 674, 0, 0), "iphone": (390, 844, 47, 34), "se": (375, 667, 20, 0), "mini": (375, 812, 50, 34), "max": (430, 932, 59, 34), "pc": (1440, 900, 0, 0)}
NUBE = {l.split()[2] for l in open(os.path.join(AQUI, "materiales.txt")) if len(l.split()) == 3}
FUENTE = os.environ.get("MANROPE")  # .woff2 de Manrope si no hay internet (sin ella los anchos no son los reales)
PGN = '[White "Sergio"]\n[Black "Rival con nombre largo"]\n[WhiteElo "1180"]\n[BlackElo "1204"]\n[Result "0-1"]\n\n1. e4 e5 2. Nf3 Nc6 3. Bc4 Nd4 4. Nxe5 Qg5 5. Nxf7 Qxg2 6. Rf1 Qxe4+ 7. Be2 Nf3# 0-1'
REVISA = r"""()=>{
const out=[],H=innerHeight,W=innerWidth,n=e=>(e.id?'#'+e.id:e.tagName.toLowerCase()+'.'+[...e.classList].slice(0,2).join('.'))+' "'+(e.innerText||'').trim().replace(/\s+/g,' ').slice(0,22)+'"';
const vis=e=>{let o=1,p=e;while(p&&p.nodeType===1){const c=getComputedStyle(p);if(c.display==='none'||c.visibility==='hidden')return false;o*=+c.opacity;p=p.parentElement}return o>.15};
const capas=[...document.querySelectorAll('.home.on,.rev.on,.sheet.on,.surp.on,.vc.on,#l3.on')].filter(vis),alto=capas.sort((a,b)=>(+getComputedStyle(b).zIndex||0)-(+getComputedStyle(a).zIndex||0))[0];
const raiz=alto||(document.body.classList.contains('menu')?document.querySelector('.tabs'):document.body);
const todo=[...raiz.querySelectorAll('*')].filter(e=>{if(!alto&&raiz===document.body&&e.closest('.home,.rev,.sheet,.surp,.vc,#l3,.tabs,.wait,.toast'))return false;const r=e.getBoundingClientRect();return r.width>3&&r.height>3&&vis(e)});
for(const e of todo){const c=getComputedStyle(e);
  if(!e.matches('.pl,.cmesc,.cmcp')&&/(auto|scroll)/.test(c.overflowY)&&e.scrollHeight>e.clientHeight+3)out.push('desliza '+n(e)+' '+e.scrollHeight+'>'+e.clientHeight);
  if(c.overflowY==='hidden'&&e.closest('.dock,.sh,.rv2')&&!e.closest('svg,.pl,.board,.bar,.pbar')&&e.scrollHeight>e.clientHeight+4&&c.webkitLineClamp==='none'&&!/ellipsis/.test(c.textOverflow))out.push('escondido '+n(e)+' '+e.scrollHeight+'>'+e.clientHeight)}
// un botón que hay que deslizar para ver ya queda señalado con el «desliza» de su caja: no se repite botón por botón
const fuera=e=>{let p=e;while((p=p.parentElement)&&raiz.contains(p)){const c=getComputedStyle(p);if(/(auto|scroll)/.test(c.overflowY)&&p.scrollHeight>p.clientHeight+3){const r=e.getBoundingClientRect(),q=p.getBoundingClientRect();if(r.bottom>Math.min(q.bottom,innerHeight)+1||r.top<q.top-1)return true}if(c.position==='fixed')return false}return false};
// la franja de niveles de Estudiar corre de lado: lo que queda fuera por un costado no está cortado
const lado=e=>{const f=e.closest('.cmfr');if(!f)return false;const r=e.getBoundingClientRect(),q=f.getBoundingClientRect();return r.left<q.left-1||r.right>q.right+1};
const bt=todo.filter(e=>e.matches('button,.btn,input:not([hidden]),select,[role=button]')&&!e.closest('.pl')&&!lado(e)&&!fuera(e));
for(const e of bt){const r=e.getBoundingClientRect();
  if(r.bottom>H+1||r.right>W+1||r.left<-1||r.top<-1)out.push('cortado '+n(e));
  let p=getComputedStyle(e).position==='fixed'?null:e.parentElement;while(p&&p!==raiz.parentElement){const c=getComputedStyle(p);if(p!==e&&/(hidden|auto|scroll|clip)/.test(c.overflowY)){const q=p.getBoundingClientRect();if(r.bottom>q.bottom+2||r.top<q.top-2){out.push('cortado '+n(e)+' por '+n(p).slice(0,14));break}}if(c.position==='fixed')break;p=p.parentElement}
  if(e.matches('.btn')&&r.height>110)out.push('gigante '+n(e)+' '+Math.round(r.width)+'x'+Math.round(r.height));
  if(!e.matches('.foh')&&(r.height<29||r.width<29))out.push('chico '+n(e)+' '+Math.round(r.width)+'x'+Math.round(r.height));
  if(e.matches('button')){const t=document.createTreeWalker(e,4);let x;while(x=t.nextNode()){if(!x.data.trim())continue;const g=document.createRange();g.selectNodeContents(x);const q=g.getBoundingClientRect(),pe=x.parentElement,pc=getComputedStyle(pe);
    if(q.width&&pc.textOverflow!=='ellipsis'&&pc.webkitLineClamp==='none'&&(q.right>r.right-2||q.left<r.left+2||q.bottom>r.bottom+2||q.top<r.top-2))out.push('texto se sale '+n(e)+' '+Math.round(q.width)+' en '+Math.round(r.width))}}}
for(let i=0;i<bt.length;i++)for(let j=i+1;j<bt.length;j++){const a=bt[i],b=bt[j];if(a.contains(b)||b.contains(a)||a.closest('.foimg')||b.closest('.foimg'))continue;const p=a.getBoundingClientRect(),q=b.getBoundingClientRect(),w=Math.min(p.right,q.right)-Math.max(p.left,q.left),h=Math.min(p.bottom,q.bottom)-Math.max(p.top,q.top);if(w>2&&h>2)out.push('encima '+n(a)+' y '+n(b))}
const EM=/[\u{1F000}-\u{1FAFF}\u2600-\u26FF\u2700-\u2712\u2714\u2716-\u27BF\u23E9-\u23FA\u25B6\u25C0\u2B00-\u2BFF\uFE0F\u21BA\u21C5\u26F6]/u,tw=document.createTreeWalker(raiz,4);let x;
while(x=tw.nextNode())if(EM.test(x.data)&&!x.parentElement.closest('script,style,template,.hbg,.spk')&&vis(x.parentElement)&&(alto||raiz!==document.body||!x.parentElement.closest('.home,.rev,.sheet,.surp,.vc,#l3,.tabs')))out.push('emoji "'+x.data.trim().slice(0,24)+'"');
const bo=document.querySelector('.board').getBoundingClientRect();if(!alto&&vis(document.querySelector('.stage'))&&W<900&&bo.width<Math.min(W-46,620)-2)out.push('tablero chico '+Math.round(bo.width));
for(const e of todo)if(e.matches('.a3'))out.push('letra al mínimo '+n(e));
if(document.documentElement.scrollHeight>H+2&&!alto)out.push('desliza la página');
// el botón del caballo está en todas las pantallas, a la vista y con buen tamaño (DISENO.md 1.12b); Sorpresa es un aviso de dos segundos
if(!(alto&&alto.matches('.surp'))){const c=alto?alto.querySelector('[data-cab]'):document.querySelector('.top [data-cab]'),r=c&&c.getBoundingClientRect();
  if(!c||!vis(c)||r.width<36||r.height<36||r.top<0||r.left<0||r.right>W||r.bottom>H)out.push('falta el caballo');
  else{const q=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);if(!q||!c.contains(q))out.push('el caballo está tapado por '+(q?n(q):'nada'));
    if(!getComputedStyle(c).backgroundImage.includes('logo'))out.push('el botón del logo no tiene el caballo')}}
// jerarquía (DISENO.md 1.5b): una sola acción llena del color principal por pantalla, y las que sacan de la ventana no destacan
{const d=document.createElement('i');raiz.appendChild(d);d.style.color='var(--pri)';const pri=getComputedStyle(d).color;d.remove();
const ll=[...raiz.querySelectorAll('button')].filter(e=>{if(getComputedStyle(e).backgroundColor!==pri||!vis(e))return false;const r=e.getBoundingClientRect(),q=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return r.width>0&&q&&e.contains(q)});
if(ll.length>1)out.push('compiten '+ll.length+' botones principales: '+ll.slice(0,3).map(n).join(', '));
for(const e of ll)if(e.matches('.calla,.on,.cur'))out.push('destaca sin ser la acción que sigue '+n(e))}
// en toda pantalla con tablero se puede volver atrás (DISENO.md 1.12c)
if(!alto&&!document.body.classList.contains('menu')){const e=document.querySelector('#bAtras'),r=e.getBoundingClientRect(),q=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);if(!vis(e)||r.width<36||r.top<0||r.right>W||!q||!e.contains(q))out.push('falta volver atrás')}
// listas que se quedaron sin espacio o sin contenido: la ventana abre, pero no hay nada que tocar
for(const e of raiz.querySelectorAll('.list,.pgl,.gdl,.vclist')){if(!e.parentElement.getClientRects().length||!vis(e))continue;const r=e.getBoundingClientRect();
  if(r.height<40||r.width<40)out.push('lista sin espacio '+n(e)+' '+Math.round(r.width)+'x'+Math.round(r.height));else if(!e.innerText.trim())out.push('lista vacía '+n(e))}
return [...new Set(out)]}"""
# ¿se puede tocar? Devuelve "" o el motivo. Se usa para cada botón del recorrido y para comprobar que cada pantalla abrió
TOCABLE = r"""([s,tocar,rueda])=>{const e=document.querySelector(s);if(!e)return'falta '+s;if(tocar||rueda)e.scrollIntoView({block:'nearest',inline:'nearest'});
const r=e.getBoundingClientRect();let p=e;while(p&&p.nodeType===1){const c=getComputedStyle(p);if(c.display==='none'||c.visibility==='hidden'||+c.opacity<.15)return'no se ve '+s;p=p.parentElement}
if(r.width<4||r.height<4)return'no se ve '+s;const x=r.left+r.width/2,y=r.top+Math.min(r.height/2,innerHeight/2);
if(x<0||y<0||x>innerWidth||y>innerHeight)return'fuera de la pantalla '+s;const q=document.elementFromPoint(x,y);
if(!tocar){const c=q&&!e.contains(q)&&q.closest('.home.on,.rev.on,.sheet.on,.surp.on,.vc.on');return c&&!c.contains(e)?'tapado '+s+' por #'+c.id:''}
if(e.disabled)return'apagado '+s;if(q&&q!==e&&!e.contains(q)&&!q.contains(e))return'tapado '+s+' por '+(q.id?'#'+q.id:q.tagName.toLowerCase()+'.'+[...q.classList].join('.'));return''}"""
# azar fijo (cada corrida ve lo mismo), un micrófono de mentira que solo escucha, y registro de las ventanas que se abrieron y las entradas que se tocaron
PREPARA = r"""(()=>{let a=20261229;Math.random=()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}})();
window.__sinTrofeos=1;window.__sinVd=!sessionStorage.getItem('vd');if(window.__sinVd)localStorage.setItem('ajedrez-videodia',JSON.stringify(new Date().toLocaleDateString('en-CA')));
window.SpeechRecognition=window.webkitSpeechRecognition=class{start(){this.onstart&&this.onstart()}stop(){}abort(){}addEventListener(){}};"""
CAPAS = ".home,.rev,.sheet,.surp,.vc,.lpw,.tourbar,.promo,.cdown,.vmcard"
ENTRADAS = "#home [data-go],#home [data-hoy],#home #hProg,#home #hEst,#home #hCta,#home #hMenu,.tabs .mb"
NOMBRE = "e=>e.id?'#'+e.id:e.dataset.go?'inicio '+e.dataset.go:'hoy '+e.dataset.hoy"
MIRA = """()=>{window.__vistas=new Set();window.__tocadas=new Set();const nom=%s;
const mira=()=>document.querySelectorAll('%s').forEach(e=>{if(e.classList.contains('on'))window.__vistas.add('#'+e.id)});mira();
new MutationObserver(mira).observe(document.body,{subtree:true,attributes:true,attributeFilter:['class']});
document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('%s');if(b)window.__tocadas.add(nom(b))},true)}""" % (NOMBRE, CAPAS, ENTRADAS)

# Detalles de diseño que ya estaban cuando estas pantallas entraron a la auditoría (29-dic-2026). Se siguen mostrando
# en cada corrida como PENDIENTE, pero no la hacen fallar. Al arreglar uno, se borra de aquí; no se agregan nuevos.
# Una pantalla rota (que no abre, tapada, vacía) nunca va en esta lista.   (pantalla, problema)
PENDIENTES = [
    (r"estudio-final|juego-guiado|hoy-gui", r'letra al mínimo .*'),
]
def pendiente(nombre, x): return any(re.fullmatch(a, nombre) and re.fullmatch(b, x) for a, b in PENDIENTES)

class Falla(Exception): pass

class Rec:
    """Una app recién abierta, en un tamaño y un tema, para recorrer un tramo."""
    def __init__(s, nav, puerto, tam, tema, tramo, cap):
        s.nav, s.puerto, s.tam, s.tema, s.tramo, s.cap = nav, puerto, tam, tema, tramo, cap
        s.W, s.H, s.sa, s.sb = TAM[tam]; s.tag = f"{tam}-{tema}"; s.malas = []; s.pend = []; s.n = 0; s.errs = []; s.vistas = set(); s.tocadas = set(); s.ult = "inicio"
    maestro = None
    async def abre(s, datos=None):
        s.ctx = await s.nav.new_context(viewport={"width": s.W, "height": s.H}, device_scale_factor=1, color_scheme={"claro": "light", "oscuro": "dark"}[s.tema], has_touch=s.tam != "pc", reduced_motion="reduce", service_workers="block", locale="es-CO", timezone_id="America/Bogota")
        pg = s.pg = await s.ctx.new_page(); pg.on("pageerror", lambda e: s.errs.append(str(e)))
        cdp = await s.ctx.new_cdp_session(pg)
        await cdp.send("Emulation.setSafeAreaInsetsOverride", {"insets": {"top": s.sa, "bottom": s.sb}})
        # de afuera solo entra la letra; lo demás se corta para que el resultado no dependa de otros servicios
        await pg.route(lambda u: not u.startswith((f"http://localhost:{s.puerto}/", "blob:", "data:", "https://fonts.")), lambda r: r.abort())
        if FUENTE:
            await pg.route("**/fonts.googleapis.com/**", lambda r: r.fulfill(content_type="text/css", body="@font-face{font-family:Manrope;font-weight:200 800;src:url(https://fonts.gstatic.com/m.woff2) format('woff2')}"))
            await pg.route("**/fonts.gstatic.com/**", lambda r: r.fulfill(path=FUENTE, content_type="font/woff2", headers={"Access-Control-Allow-Origin": "*"}))
        # partidas de chess.com de mentira, para revisar la lista
        juego = {"white": {"username": "Sergiomantilla", "result": "win"}, "black": {"username": "UnRivalConNombreLargo", "result": "resigned"}, "end_time": 1766000000, "time_class": "rapid", "url": "https://www.chess.com/game/live/123", "pgn": PGN}
        async def chess(r):
            await r.fulfill(json={"archives": ["https://api.chess.com/pub/player/x/games/2026/12"]} if r.request.url.endswith("archives") else {"games": [juego] * 12})
        await pg.route("**/api.chess.com/**", chess)
        async def nube(q): # el audio que vive en R2 no está en GitHub: se da por bueno si materiales.txt lo tiene anotado (este navegador no toca m4a)
            n = q.request.url.split("?")[0].split(f":{s.puerto}/")[-1]
            await (q.fulfill(body=b"\0" * 4000, content_type="audio/mp4") if n in NUBE and not os.path.exists(os.path.join(AQUI, n)) else q.fallback())
        await pg.route("**/voz/lecciones/*.m4a*", nube)
        pg.on("dialog", lambda d: asyncio.ensure_future(d.accept(d.default_value or "")))
        await pg.add_init_script(PREPARA)
        if s.tema == "claro": await pg.add_init_script("if(!localStorage['ajedrez-estilo'])localStorage.setItem('ajedrez-estilo','\"suave\"')")  # claro: el estilo de día; oscuro: el de tarde
        # con un maestro en el álbum, para revisar que acompañe los análisis sin tapar nada
        if s.maestro: await pg.add_init_script("if(!localStorage['ajedrez-trofeos'])localStorage.setItem('ajedrez-trofeos','{\"gm-%s\":1,\"gmv-%s\":1}')" % (s.maestro, s.maestro))
        if datos: await pg.add_init_script("(()=>{if(sessionStorage.getItem('aud'))return;sessionStorage.setItem('aud',1);const d=%s;for(const k in d)localStorage.setItem(k,JSON.stringify(d[k]))})()" % json.dumps(datos))
        await pg.goto(f"http://localhost:{s.puerto}/index.html"); await s.js(MIRA)
        await s.hasta("#home.on [data-go]", 15000)
        if not await s.js("()=>Promise.race([document.fonts.load('700 16px Manrope').then(f=>f.length>0,()=>false),new Promise(r=>setTimeout(()=>r(false),15000))])"):
            s.anota("letra", ["no cargó la letra Manrope: los anchos no son los reales"])
        await s.js("()=>window.dispatchEvent(new Event('resize'))")
    async def js(s, f, a=None): return await s.pg.evaluate(f, a)
    async def espera(s, ms): await s.pg.wait_for_timeout(ms)
    async def hay(s, sel): return not await s.js(TOCABLE, [sel, False])
    async def hasta(s, sel, ms=6000, tocar=False):
        # en pantallas bajas se permite deslizar hasta lo que se busca (DISENO.md 1.1)
        fin = time.monotonic() + ms / 1000
        while True:
            m = await s.js(TOCABLE, [sel, tocar, s.H < 700])
            if not m: return
            if time.monotonic() > fin: raise Falla(m)
            await s.espera(80)
    async def clic(s, sel, ms=6000):
        """Toca un botón solo si una persona podría tocarlo."""
        await s.hasta(sel, ms, True); await s.js("s=>document.querySelector(s).click()", sel)
    def anota(s, nombre, o):
        s.n += 1; pend = [x for x in o if pendiente(nombre, x)]; o = [x for x in o if x not in pend]
        if o: s.malas.append((s.tag, nombre, o))
        if pend: s.pend.append((s.tag, nombre, pend))
        print(f"[{s.tag}] {nombre}: " + (" | ".join(o) or "OK") + (" | PENDIENTE: " + " | ".join(pend) if pend else ""), flush=True)
    async def foto(s, nombre):
        if s.cap: await s.pg.screenshot(path=f"{s.cap}/{s.tag}-{nombre}.png")
    async def ver(s, nombre, debe, ms=6000, asienta=350):
        """Comprueba que la pantalla abrió (debe: lo que tiene que verse en ella) y revisa las reglas."""
        s.ult = nombre
        try: await s.hasta(debe, ms)
        except Falla as e: s.anota(nombre, [f"la pantalla no abrió bien: {e}"]); await s.foto(nombre); return False
        for intento in range(2):  # si algo sale mal se mira otra vez: puede ser una animación a medias
            await s.espera(asienta if not intento else 900); o = await s.js(REVISA)
            # excepción de DISENO.md 1.1: en pantallas de menos de 700 px de alto lo de debajo del tablero puede deslizar
            if s.H < 700 and not await s.js("()=>!!document.querySelector('.sheet.on')"): o = [x for x in o if not x.startswith(("desliza", "cortado", "encima", "letra", "escondido"))]
            if m := await s.js(TOCABLE, [debe, False, s.H < 700]): o.append(f"la pantalla se abrió y desapareció: {m}")
            if not o: break
        n = len(s.malas); s.anota(nombre, o); await s.foto(nombre); return len(s.malas) == n
    async def ir(s, id):
        """Cambia de sección como lo haría una persona: por el menú (en el teléfono, antes hay que abrirlo)."""
        if not await s.hay("#" + id): await s.clic("#bMenu"); await s.espera(250)
        await s.clic("#" + id); await s.espera(300)
    async def fuera_del_menu(s):
        """En el teléfono, toca fuera del menú para cerrarlo."""
        if await s.js("()=>document.body.classList.contains('menu')"): await s.clic("#scrim"); await s.espera(300)
    async def entra(s, go):
        await s.clic(f'#home [data-go="{go}"]'); await s.espera(450)
    async def a_inicio(s):
        if not await s.hay("#home.on"): await s.ir("bInicio")
    async def casilla(s, *qs):
        for q in qs:
            p = await s.js("q=>{const b=document.querySelector('#board').getBoundingClientRect(),f=document.querySelector('.sq i.f').textContent==='h',x='abcdefgh'.indexOf(q[0]),y=8-+q[1],k=b.width/8;return[b.left+((f?7-x:x)+.5)*k,b.top+((f?7-y:y)+.5)*k]}", q)
            await s.pg.mouse.click(*p); await s.espera(120)
    async def jugada(s, i):
        """Toca la jugada número i en la planilla."""
        await s.js("i=>{const b=document.querySelectorAll('#moves button')[i-1];if(!b)throw new Error('falta la jugada '+i);b.click()}", i); await s.espera(250)
    async def cierra(s):
        with contextlib.suppress(Exception): s.vistas = set(await s.js("()=>[...window.__vistas]")); s.tocadas = set(await s.js("()=>[...window.__tocadas]"))
        with contextlib.suppress(Exception): await s.ctx.close()

# ---------- datos de ejemplo ----------
DIA = 864e5
def guardadas(): return [{"id": 1000 + i, "n": f"Partida contra el primo {i}" if i % 3 else "Final de torres del libro que me regalaron", "start": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq", "moves": ["e2e4", "e7e5"] if i % 3 else [], "flip": False, "d": "2026-12-20T10:00:00Z", "k": "game" if i % 3 else "pos"} for i in range(17)]
def avance():
    """Alguien que lleva semanas usando la app: Mi progreso con todo lleno."""
    ya = time.time() * 1000; rep = {}
    for i, (n, v, m) in enumerate([("Apertura Italiana", "Giuoco Piano", "e2e4 e7e5 g1f3 b8c6 f1c4 f8c5"), ("Defensa Siciliana", "Najdorf", "e2e4 c7c5 g1f3 d7d6 d2d4 c5d4 f3d4 g8f6"), ("Gambito de Dama", "Rehusado", "d2d4 d7d5 c2c4 e7e6 b1c3 g8f6"), ("Defensa Francesa", "Avance", "e2e4 e7e6 d2d4 d7d5 e4e5 c7c5")]):
        rep["w|" + m] = {"n": n, "v": v, "c": "w", "m": m, "box": i + 1, "runs": 4, "ok": 3, "fails": {}, "due": ya - DIA if i < 2 else ya + DIA, "last": ya}
    return {"ajedrez-repaso": rep, "ajedrez-repertorio": {"Apertura Italiana": "w"}, "ajedrez-pz-hist": [{"w": i % 4 > 0, "th": ["fork", "pin"]} for i in range(30)],
        "ajedrez-momentos": [{"k": "m1", "fam": "Apertura Italiana", "base": ["e2e4", "e7e5", "g1f3", "b8c6"], "u": "f1c4", "say": "Alfil a c4, mira a f7.", "due": ya - DIA}],
        "ajedrez-mis-errores": [{"id": "vq-1", "fen": "r1bqkbnr/pppp1ppp/2n5/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 0 1", "sol": ["h5f7"], "title": "Del video: Apertura Italiana"}]}
RAPIDO = {"ajedrez-vc-vel": 1.5, "ajedrez-sonido": False}  # videos sin voz y a más velocidad

# ---------- tramos ----------
async def t_jugar(r):
    await r.abre()
    await r.ver("inicio", '#home.on [data-go="bPlan"]')
    # el menú + y la cuenta, desde el inicio (DISENO 1.8c)
    await r.clic("#hMenu"); await r.ver("inicio-menu", ".tabs #bApa"); await r.pg.mouse.click(r.W / 2, r.sa + 110); await r.espera(300)
    if await r.js("()=>document.body.classList.contains('menu')||!document.querySelector('#home.on')||!!document.querySelector('.sheet.on')"): r.anota("inicio-menu", ["tocar fuera no solo cierra el menú"])
    await r.clic("#hMenu"); await r.clic(".tabs #bApa"); await r.ver("inicio-menu-cuenta", "#nbSheet.on #bkS"); await r.clic("#nbX"); await r.hasta("#home.on #hCta")
    await r.clic("#hCta"); await r.ver("inicio-cuenta", "#nbSheet.on #bkS"); await r.clic("#nbX"); await r.hasta("#home.on #hCta")
    await r.clic("#hMenu"); await r.clic(".tabs #bInicio"); await r.espera(400); await r.hasta("#home.on #hMenu", tocar=True)
    await r.clic("#hMenu"); await r.clic(".tabs #bOp"); await r.hasta("#sheet.on"); await r.clic("#sheet .shh .close"); await r.hasta("#home.on #hMenu", tocar=True)
    for e in ("suave", "noche"): await r.clic("#hEst"); await r.ver("inicio-estilo-" + e, "#home.on.home")
    await r.clic("#hEst"); await r.clic("#hProg"); await r.ver("progreso-vacio", "#prSheet .prni")
    for v in ("res", "ape", "rep"): await r.clic(f'#prTab [data-v="{v}"]'); await r.ver("progreso-vacio-" + v, f'#prSheet .prb.on[data-p="{v}"]')
    await r.clic("#prX")
    await r.entra("bReset"); await r.ver("jugar", "#rivSeg")
    if await r.hay("#bMenu"): await r.clic("#bMenu"); await r.ver("menu", ".tabs .mb"); await r.fuera_del_menu()
    for e in ("suave", "noche", "clasico"):
        await r.ir("bEstilo"); await r.fuera_del_menu()
        if e != "clasico": await r.ver("jugar-estilo-" + e, "#rivSeg")
    await r.ir("bPant")
    await r.ir("bVozM"); await r.ver("voces", "#vzSheet #vzClose"); await r.clic("#vzClose"); await r.fuera_del_menu()
    await r.clic('#rivSeg [data-v="b"]'); await r.casilla("e2", "e4"); await r.ver("jugar-maquina", "#lvSeg"); await r.pg.wait_for_function("()=>document.querySelectorAll('#moves button').length>1", timeout=30000)
    await r.clic("#bMic"); await r.ver("jugar-voz", "#vmCard.on #vmTalk");  await r.clic("#vmOff")
    await r.clic("#bSave"); await r.ver("guardar-partida", "#prSheet #prV"); await r.clic("#prNo")
    await r.ir("bInicio"); await r.ver("inicio-otra-vez", "#home.on #hCont")
async def t_partida(r):
    """Hoja Partida, reloj, rendirse y tarjeta del final (DISENO.md 5.6 a 5.8)."""
    await r.abre(); await r.entra("bReset"); await r.clic('#rivSeg [data-v="b"]'); await r.casilla("e2", "e4")
    await r.pg.wait_for_function("()=>document.querySelectorAll('#moves button').length>1", timeout=30000)
    await r.clic("#aPar"); await r.ver("partida-hoja", "#prSheet #prX"); await r.clic('[data-v="15+10"]'); await r.clic("#prX"); await r.ver("partida-reloj", "#aPar")
    await r.clic("#aPar"); await r.clic("#parRen"); await r.ver("partida-rendirse", "#prSheet #prSi"); await r.clic("#prSi"); await r.ver("partida-final", "#finNew", asienta=2600)
    await r.js("()=>{const s=window.__fin.S();s.fin={t:'tiempotab',g:null}}"); await r.clic("#bFlip"); await r.ver("partida-final-largo", "#finNew"); await r.clic("#bFlip")
    await r.clic("#finNew"); await r.ver("partida-otra", "#rivSeg")
async def t_caballo(r):
    """El caballo lleva al inicio desde cualquier parte y, en el inicio, regresa a donde ibas (DISENO.md 1.12b)."""
    await r.abre(RAPIDO); fondos = []
    for _ in range(3): fondos.append(await r.js("()=>getComputedStyle(document.querySelector('.hcab')).backgroundImage")); await r.clic("#hEst")
    if not all("logo" in f for f in fondos): r.anota("caballo", ["falta el logo en algún estilo"])
    inicio = "#home.on .hcab"
    await r.clic("#home .hcab"); await r.espera(400); await r.ver("caballo-regresa", ".top .logo"); await r.clic(".top .logo"); await r.hasta(inicio)
    await r.entra("bOp"); await r.clic("#sheet [data-cab]"); await r.hasta(inicio)
    await r.entra("cas"); await r.clic("#bCasVid"); await r.hasta("#vc.on"); await r.clic("#vc [data-cab]"); await r.hasta(inicio)
    await r.clic("#hCont"); await r.espera(400); await r.js("()=>{LECCION.abrir('colle')}"); await r.hasta("#l3 [data-a=ver]:not([disabled])", 40000); await r.clic("#l3 [data-cab]"); await r.hasta(inicio)
    if await r.js("()=>!!document.querySelector('#l3')"): r.anota("caballo", ["dejó abierto el video del estudio"])
    if await r.js("()=>document.querySelectorAll('.sheet.on,.vc.on').length"): r.anota("caballo", ["dejó una ventana abierta detrás del inicio"])
    await r.entra("bReset"); await r.casilla("e2", "e4"); await r.clic("#bSave"); await r.clic("#prSheet [data-cab]"); await r.hasta(inicio)
    await r.clic("#home .hcab"); await r.espera(400)
    if await r.js("()=>document.querySelectorAll('#moves button').length") != 1: r.anota("caballo", ["al regresar se perdió la partida"])
async def t_equis(r):
    """La equis deja en el menú anterior: donde se abrió la ventana, un nivel a la vez (DISENO.md 1.12c)."""
    await r.abre({**avance(), **RAPIDO, "ajedrez-pz-rating": 1200}); inicio = "#home.on .hcab"
    async def queda(nombre, sel, no=None):
        """Lo que se ve al cerrar es sel, sin otra ventana encima."""
        await r.espera(350)
        try: await r.hasta(sel, 6000)
        except Falla as e: r.anota("equis-" + nombre, [f"no volvió al menú anterior: {e}"]); raise
        if no and await r.js("s=>!!document.querySelector(s)", no): r.anota("equis-" + nombre, ["quedó abierto " + no])
        else: r.anota("equis-" + nombre, [])
    nada = ".sheet.on,.vc.on,#l3,.home.on,.rev.on"
    # desde el inicio, cada ventana vuelve al inicio
    for go, x in (("bOp", "#shClose"), ("cas", "#casClose"), ("bEst", "#cmX"), ("bEx", "#cmX")): await r.entra(go); await r.clic(x); await queda("inicio-" + go, inicio, ".sheet.on")
    # un video vuelve a la ventana donde se tocó, y esa ventana todavía sabe volver al inicio
    for go, b, hoja, x in (("cas", "#bCasVid", "#casSheet", "#casClose"), ("cas", "#bCelVid", "#casSheet", "#casClose"), ("bOp", "#bVcR", "#sheet", "#shClose")):
        await r.entra(go); await r.clic(b); await r.hasta("#vc.on", 15000); await r.clic("#vcX"); await queda("video-" + b[1:], hoja + ".on " + x, "#vc.on"); await r.clic(x); await queda("video-inicio-" + b[1:], inicio)
    await r.clic('#home [data-hoy="0"]'); await r.hasta("#l3 [data-a=ver]:not([disabled])", 40000); await r.clic("#l3 [data-a=x]"); await queda("hoy-video", "#cmSheet.on #cmVerE", "#l3"); await r.clic("#cmX"); await r.clic("#cmX") if await r.hay("#cmSheet.on #cmX") else None; await queda("hoy-video-inicio", inicio, ".sheet.on")
    await r.clic("#hProg"); await r.clic('#prTab [data-v="res"]'); await r.clic("#prMom"); await r.hasta("#vc.on", 15000); await r.clic("#vcX"); await queda("momentos", "#prSheet.on #prX"); await r.clic("#prX"); await queda("progreso", inicio, ".sheet.on")
    # Estudiar: por donde se bajó se sube, también después de un video
    await r.entra("bEst"); await r.hasta("#cmSheet .cmesc"); await r.clic('[data-niv="2"]'); await r.js("()=>document.querySelector('.cmesc [data-es=colle]').click()"); await r.hasta("#cmVerE")
    await r.clic("#cmVerE"); await r.hasta("#l3 [data-a=ver]:not([disabled])", 40000); await r.clic("#l3 [data-a=x]"); await queda("videoclase", "#cmSheet.on #cmVerE", "#l3")
    await r.clic("#cmSheet .cmpg [data-cm]"); await r.hasta("#cmReto, #cmSheet .cmno"); await r.clic("#cmX"); await queda("practica", "#cmVerE"); await r.clic("#cmX"); await queda("estudio", "#cmSheet .cmesc"); await r.clic("#cmX"); await queda("estudiar", inicio, ".sheet.on")
    await r.entra("bEst"); await r.clic('#cmTab [data-v="dia"]'); await r.clic('[data-dia="ej"]'); await r.hasta("#ejNivel"); await r.clic("#cmX"); await queda("tu-dia", '#cmSheet [data-dia="ej"]')
    # el caballo cierra todo de una vez y no se confunde con la equis
    await r.clic('[data-dia="ej"]'); await r.hasta("#ejNivel"); await r.clic("#cmSheet [data-cab]"); await queda("caballo", inicio, ".sheet.on")
    # abierta desde el tablero, vuelve al tablero; un reto en marcha sigue ahí
    await r.entra("bReset"); await r.ir("bOp"); await r.clic("#shClose"); await queda("tablero", "#rivSeg", nada); await r.ir("bEst"); await r.clic("#cmX"); await queda("tablero-estudiar", "#rivSeg", nada)
    await r.js("()=>{__cm.reto('lucena')}"); await r.hasta("#cmLec", 15000); await r.espera(600); await r.clic("#cmLec"); await r.hasta("#cmVuelve"); await r.clic("#cmX"); await queda("reto", "#cmRinde", nada)
    await r.ir("bOp"); await r.clic("#bRec"); await r.clic("#recCancel"); await queda("grabar", "#sheet.on #shClose"); await r.clic("#shClose"); await queda("grabar-tablero", "#rivSeg", nada)
async def t_atras(r):
    """La flecha de arriba saca de cualquier tablero hacia el menú de donde salió, y de ahí se llega al inicio (DISENO.md 1.12c)."""
    await r.abre({**avance(), **RAPIDO, "ajedrez-pz-rating": 1200, "ajedrez-camino": {"p": {}, "e": {"1": {"pz": 1, "g": []}}}}); inicio = "#home.on .hcab"
    async def va(nombre, sel, *equis):
        await r.clic("#bAtras"); await r.espera(350)
        try: await r.hasta(sel, 8000); r.anota("atras-" + nombre, [])
        except Falla as e: r.anota("atras-" + nombre, [f"no volvió: {e}"]); raise
        for x in equis: await r.clic(x); await r.espera(350)
        if equis: await r.hasta(inicio, 6000)
    await r.entra("bReset"); await va("jugar", inicio)
    await r.entra("bOp"); await r.clic('#opG [data-g="e5"]'); await r.clic("#list button.op[data-id]"); await r.hasta("#oStudy")
    await r.clic("#oStudy"); await r.hasta("#stTabs", 15000); await va("linea-guiada", "#oStudy"); await va("apertura", "#sheet.on #opG", "#shClose")
    await r.entra("bOp"); await r.clic("#bRec"); await r.hasta("#recSave"); await va("grabar", "#sheet.on #opG", "#shClose")
    await r.entra("cas"); await r.clic('[data-cas="0"]'); await r.hasta(".opb"); await va("castigo", "#casSheet.on [data-cas]", "#casClose")
    await r.entra("bEx"); await r.clic("#ejNivel"); await r.hasta("#pzHint", 15000); await va("ejercicio", "#cmSheet.on #ejNivel", "#cmX")
    await r.entra("bPlan"); await r.hasta("#guCol"); await va("guiado", inicio)
    await r.entra("bAna"); await r.hasta("#pgnIn"); await va("analizar", inicio)
    # analizar y editar vuelven a la partida, con sus jugadas
    await r.entra("bReset"); await r.casilla("e2", "e4"); await r.casilla("e7", "e5"); jugadas = "()=>document.querySelectorAll('#moves button').length"
    await r.clic("#aBoard"); await r.hasta("#rev.on, #aStop", 60000)
    await r.hasta("#rev.on #rvGo", 120000); await r.clic("#rvGo"); await va("analisis", "#rivSeg")
    if await r.js(jugadas) != 2: r.anota("atras-analisis", ["se perdió la partida"])
    await r.clic("#aEdit"); await r.hasta(".edpal"); await r.clic("#edClear"); await va("editor", "#rivSeg")
    if await r.js(jugadas) != 2: r.anota("atras-editor", ["se perdió la partida"])
    # un reto: a su ficha, al estudio, a El Ascenso y al inicio
    await r.js("()=>{__cm.reto('e-colle')}"); await r.hasta("#cmLec", 15000); await r.ver("atras-reto", "#bAtras"); await va("reto", "#cmSheet.on #cmReto", "#cmX", "#cmX", "#cmX")
    await r.js("()=>{__cm.reto('lucena')}"); await r.clic("#home .hcab"); await r.espera(500); await r.hasta("#cmLec", 15000); await va("reto-final", "#cmSheet.on #cmVuelve")
    await r.js("()=>document.querySelector('#cmSheet').classList.remove('on')"); await r.js("()=>{const c=__cm.f.cmGet();c.e[1]={pz:1,pn:[1,1,1,1]};__cm.f.cmPut(c);return __cm.reto('examen-1')}"); await r.hasta("#cmRinde", 15000); await va("examen-pregunta", "#prSheet.on #prSi"); await r.clic("#prNo"); await r.hasta("#cmRinde")
    await va("examen", "#prSheet.on #prSi"); await r.clic("#prSi"); await r.hasta("#cmSheet.on #cmVuelve"); await r.js("()=>document.querySelector('#cmSheet').classList.remove('on')")
    # la tarjeta de una línea no se queda sobre un reto (30-dic)
    await r.js("()=>{__cm.suelta();document.querySelector('#bCas').click()}"); await r.clic('[data-cas="0"]'); await r.clic("#oDemo"); await r.hasta("#lpw.on", 90000)
    await r.js("()=>{__cm.reto('e-colle')}"); await r.hasta("#cmLec", 15000); await r.espera(1800)
    r.anota("tarjeta-en-reto", ["quedó abierta la tarjeta de otra línea"] if await r.js("()=>document.querySelector('#lpw').classList.contains('on')") else [])
async def t_esc(r):
    """La tecla Esc sube un paso, como la equis o la flecha, y repetida siempre llega al inicio (DISENO.md 1.12c)."""
    await r.abre({**avance(), **RAPIDO, "ajedrez-pz-rating": 1200}); inicio = "#home.on:not(.out) .hcab"
    async def va(nombre, *pasos):
        """Cada paso: lo que se ve después de un Esc y, si hace falta, lo que ya no puede estar."""
        for i, q in enumerate(pasos):
            sel, no = q if isinstance(q, tuple) else (q, ".sheet.on,.vc.on,#l3,.rev.on,body.menu" if q == inicio else None)
            await r.espera(300); await r.pg.keyboard.press("Escape"); await r.espera(400)
            try: await r.hasta(sel, 8000)
            except Falla as e: r.anota(f"esc-{nombre}-{i + 1}", [f"Esc no volvió un paso: {e}"]); raise
            if no and await r.js("s=>!!document.querySelector(s)", no): r.anota(f"esc-{nombre}-{i + 1}", ["Esc dejó abierto " + no])
        r.anota("esc-" + nombre, [])
    for go in ("bOp", "cas", "bEst", "bEx", "bReset", "bPlan", "bAna"): await r.entra(go); await va("inicio-" + go, inicio)
    await va("en-el-inicio", inicio)
    await r.clic("#hMenu"); await va("menu-del-inicio", (inicio, "body.menu"))
    await r.clic("#hMenu"); await r.clic("#home .hcab"); await r.espera(400); await r.hasta("#bMenu,#rivSeg"); r.anota("caballo-con-menu", ["quedó abierto el menú"] if await r.js("()=>document.body.classList.contains('menu')") else []); await r.clic(".top .logo"); await r.hasta(inicio)
    await r.clic("#hProg"); await r.clic('#prTab [data-v="res"]'); await r.clic("#prMom"); await r.hasta("#vc.on", 15000); await va("video", ("#prSheet.on #prX", "#vc.on"), inicio)
    await r.entra("bEst"); await r.hasta("#cmSheet .cmesc"); await r.clic('[data-niv="2"]'); await r.js("()=>document.querySelector('.cmesc [data-es=colle]').click()"); await r.clic("#cmVerE")
    await r.hasta("#l3 [data-a=ver]:not([disabled])", 40000); await r.clic("#l3 [data-a=lista]"); await va("videoclase", ("#l3 [data-a=ver]", "#l3 .ct-m.on"), ("#cmVerE", "#l3"), "#cmSheet .cmesc", inicio)
    await r.entra("bOp"); await r.clic('#opG [data-g="e5"]'); await r.clic("#list button.op[data-id]"); await r.clic("#oStudy"); await r.hasta("#stTabs", 15000); await va("linea-guiada", "#oStudy", "#sheet.on #opG", inicio)
    # lo escrito no se pierde con el primer Esc, y una pregunta se cancela sin salir de la pantalla
    await r.entra("bOp"); await r.pg.fill("#opQ", "sic"); await r.pg.focus("#opQ"); await va("buscador", "#sheet.on #opG button", inicio)
    await r.entra("bReset"); await r.clic("#aEdit"); await r.clic("#edFen"); await va("pregunta", (".edpal", ".sheet.on"), "#rivSeg", inicio)
    await r.entra("bReset"); await r.clic("#bMic"); await va("microfono", ("#rivSeg", "#vmCard.on"), inicio)
    if await r.js("()=>innerWidth<900"): await r.entra("bReset"); await r.clic("#bMenu"); await va("menu", ("#rivSeg", "body.menu"), inicio)
async def t_datos(r):
    """Lo que se guarda no se pierde y lo que se pega se entiende."""
    jug = "()=>{const s=__fin.S();return[s.moves.length,s.all.length]}"
    def igual(nombre, hay, debe): r.anota(nombre, [] if hay == debe else [f"quedó {hay} y debía ser {debe}"])
    await r.abre(); await r.entra("bReset"); await r.casilla("e2", "e4", "e7", "e5", "g1", "f3"); await r.jugada(1)
    await r.clic("#bSave"); await r.clic("#prSi"); await r.espera(300); await r.ir("bReset"); await r.clic("#aSaved"); await r.clic(".gdo"); await r.espera(500); igual("guardada-completa", await r.js(jug), [1, 3])
    # coronar: Esc o tocar fuera lo cancela, y cambiar de partida cierra la pregunta
    await r.js("""()=>localStorage.setItem('ajedrez-guardadas',JSON.stringify([{id:1,n:'Corona',start:'7k/4P3/8/8/8/8/8/K7 w -',moves:[],flip:false,d:'2026-12-20T10:00:00Z',k:'pos'}]))""")
    await r.clic("#aSaved"); await r.clic(".gdo"); await r.espera(400); abierta = "()=>document.querySelector('#promo').classList.contains('on')"
    for nombre, sale in (("esc", lambda: r.pg.keyboard.press("Escape")), ("fuera", lambda: r.casilla("a8")), ("jugar", lambda: r.js("()=>document.querySelector('#bReset').click()"))):
        await r.casilla("e7", "e8"); antes = await r.js(abierta); await sale(); await r.espera(300); igual("coronar-" + nombre, [antes, await r.js(abierta), *await r.js(jug)], [True, False, 0, 0])
    # una línea propia no se borra sin preguntar
    await r.ir("bOp"); await r.clic("#bRec"); await r.casilla("e2", "e4"); await r.clic("#recSave"); await r.espera(700); await r.ir("bOp"); await r.clic('#opG [data-g="Mis líneas"]')
    await r.clic("#list [data-del]"); await r.ver("linea-borrar", "#prSheet #prSi"); await r.clic("#prNo"); await r.hasta("#list [data-del]"); await r.clic("#list [data-del]"); await r.clic("#prSi"); await r.espera(400)
    igual("linea-borrada", await r.js("()=>JSON.parse(localStorage.getItem('ajedrez-lineas')).length"), 0)
    # PGN de otros programas
    F = '[FEN "%s"]\n\n'
    for nombre, pgn, debe in (("normal", "1. e4 {[%clk 0:09:59]} e5 2. Nf3 $1 (2. f4 exf4) 2... Nc6 *", "e2e4 e7e5 g1f3 b8c6"), ("español", "1. e4 e5 2. Cf3 Cc6 3. Ab5", "e2e4 e7e5 g1f3 b8c6 f1b5"), ("tablas", "1. e4 e5 ½-½", "e2e4 e7e5"),
        ("varias", '1. e4 e5 1-0\n\n[Event "x"]\n\n1. d4 d5 0-1', "e2e4 e7e5"), ("corona", F % "7k/4P3/8/8/8/8/8/K7 w - - 0 1" + "1. e8N", "e7e8n"), ("al-paso", F % "4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 2" + "1. exd6 e.p.", "e5d6"), ("señas", "1. e4 e5 2. Ng1f3", "e2e4 e7e5 g1f3")):
        igual("pgn-" + nombre, await r.js("p=>{try{return __fin.lee(p).moves.join(' ')}catch(e){return e.message}}", pgn), debe)
    igual("pgn-malo", await r.js("()=>{try{return __fin.lee('1. e4 e5 2. Ke3').moves.join(' ')}catch(e){return e.message}}"), "No entiendo la jugada «Ke3» (jugada 2)")
async def t_aparatos(r):
    """Entrando con el mismo correo, dos aparatos quedan con el mismo avance y ninguno pisa al otro (DISENO.md 5b.4). Google y la nube son de mentira; con NUBE_PRUEBA=http://127.0.0.1:8799 se usa el guardado de verdad (ver nube-avances/prueba.mjs)."""
    nube = {}; boletos = {}; real = os.environ.get("NUBE_PRUEBA"); corta = [False]; yo = f"yo-{time.time_ns()}@x.co"
    async def sirve(q):
        k = q.request; ruta = k.url.split("nube.prueba")[1]; c = k.headers.get("authorization", "")[7:].split(":")[0]; v = int(k.headers.get("x-version") or 0); h = {"access-control-allow-origin": "*", "access-control-allow-headers": "authorization, content-type, x-version", "access-control-allow-methods": "GET, PUT, POST, DELETE", "access-control-expose-headers": "x-version"}
        if corta[0]: return await q.abort()
        if real: return await q.fulfill(response=await q.fetch(url=real + ruta))
        if k.method == "OPTIONS": return await q.fulfill(status=204, headers=h)
        if ruta == "/entrar": d = json.loads(base64.urlsafe_b64decode(json.loads(k.post_data)["credencial"].split(".")[1] + "==")); boletos[d["nonce"]] = d["email"]; return await q.fulfill(headers=h, json={"correo": d["email"]})
        if ruta == "/boleto": m = boletos.pop(hashlib.sha256(json.loads(k.post_data)["secreto"].encode()).hexdigest(), None); return await (q.fulfill(headers=h, json={"c": m + ":x", "m": m, "u": m}) if m else q.fulfill(status=204, headers=h))
        if ruta == "/salir": return await q.fulfill(status=204, headers=h)
        if ruta == "/cuenta": nube.pop(c, None); return await q.fulfill(status=204, headers=h)
        if c == "cerrada": return await q.fulfill(status=401, headers=h)
        d = nube.get(c)
        if k.method == "GET": return await q.fulfill(status=404 if not d else 304 if d[0] == v else 200, headers={**h, **({"x-version": str(d[0])} if d else {})}, body=d[1] if d and d[0] != v else "")
        if (d[0] if d else 0) != v: return await q.fulfill(status=409, headers=h)
        nube[c] = (v + 1, k.post_data); await q.fulfill(status=200, headers={**h, "x-version": str(v + 1)})
    config = lambda q: q.fulfill(content_type="text/javascript", body='window.CUENTA={nube:"https://nube.prueba",google:"prueba"}')
    async def aparato(x, datos):
        await x.abre(datos); await x.ctx.route("https://nube.prueba/**", sirve); await x.ctx.route("https://accounts.google.com/**", lambda q: q.fulfill(content_type="text/html", body="Google")); await x.pg.unroute_all(); await x.pg.route("**/cuenta.js*", config); await x.pg.reload(); await x.js(MIRA); await x.hasta("#home.on [data-go]", 15000)
    async def credencial(correo, n):
        if real: return await asyncio.to_thread(lambda: urllib.request.build_opener(urllib.request.ProxyHandler({})).open(f"http://127.0.0.1:8798/firma?email={correo}&nonce={n}").read().decode())
        return "x." + base64.urlsafe_b64encode(json.dumps({"email": correo, "nonce": n}).encode()).decode().rstrip("=") + ".x"
    async def vuelve(x, correo, propio):
        """Toca «Entrar con Google», elige el correo y vuelve a la app: en el mismo navegador, o en otro, como en la app del ícono del iPhone."""
        u = urllib.parse.parse_qs(urllib.parse.urlparse(await x.js("()=>document.querySelector('#nbG').href")).query); n = u["nonce"][0]
        if u["response_type"] != ["id_token"] or not u["redirect_uri"][0].endswith("/entrar.html"): r.anota("aparatos-google", [f"dirección rara: {u}"])
        async with x.ctx.expect_page() as nueva: await x.clic("#nbG")
        await (await nueva.value).close(); await x.hasta("#nbVu"); num = await x.js("()=>document.querySelector('.nbc').textContent")
        otro = x.ctx if propio else await x.nav.new_context(viewport={"width": x.W, "height": x.H}); pg = await otro.new_page(); await pg.route("**/cuenta.js*", config); await pg.route("https://nube.prueba/**", sirve)
        await pg.goto(f"http://localhost:{x.puerto}/entrar.html#id_token={await credencial(correo, n)}&state=x")
        if not propio: igual("numero", await pg.text_content(".n"), num); await pg.click("button:not(.no)")
        await pg.wait_for_function("()=>document.querySelector('#t').textContent==='Listo'", timeout=8000); igual("sin-credencial-en-la-direccion", "#" in pg.url, False)
        if x.cap: await pg.screenshot(path=f"{x.cap}/{x.tag}-entrar-{'propio' if propio else 'otro'}.png")
        await (pg.close() if propio else otro.close())
    lee = "()=>{const d=__nb.lee(),c=d['ajedrez-camino']||{p:{},n:{}};return{g:(c.p['e-colle']||{}).g,p:Object.keys(c.p).sort(),z:((c.n||{})[1]||{}).z||0,m:(d['ajedrez-guardadas']||[]).map(x=>x.id),v:d['ajedrez-animadas']}}"
    def igual(nombre, hay, debe): r.anota("aparatos-" + nombre, [] if hay == debe else [f"quedó {hay} y debía ser {debe}"])
    cam = lambda g, otro, z: {"v": 2, "p": {"e-colle": {"r": 0, "f": 0, "t": 1, "g": g}, otro: {"ok": 1, "r": 0, "f": 0, "t": 1, "due": 9e12, "g": [3]}}, "e": {}, "n": {"1": {"z": z}}, "a": 1, "r": 0}
    G = lambda *i: [{**guardadas()[0], "id": x} for x in i]
    await aparato(r, {"ajedrez-camino": cam([3, 1], "lucena", 4), "ajedrez-animadas": {"pensar": 2}, "ajedrez-guardadas": G(1)})
    b = Rec(r.nav, r.puerto, r.tam, r.tema, r.tramo, r.cap)
    try:
        await aparato(b, {"ajedrez-camino": cam([1, 2], "philidor", 2), "ajedrez-animadas": {"seguras": 2}, "ajedrez-guardadas": G(2)})
        await r.clic("#hProg"); await r.clic('#prTab [data-v="res"]'); await r.ver("aparatos-progreso", "#prApa"); await r.clic("#prApa"); await r.ver("aparatos", "#nbSheet #nbG[href]"); await vuelve(r, yo, True); await r.hasta("#nbYa", 9000); await r.pg.wait_for_function("()=>__nb.cfg().h"); await r.ver("aparatos-dentro", "#nbYa")
        await r.clic("#nbNo"); await r.ver("aparatos-salir", "#prSheet #prSi"); await r.clic("#prNo")
        await b.entra("bReset"); await b.ir("bApa"); await b.hasta("#nbG[href]"); await b.js("()=>document.querySelector('#nbG').addEventListener('click',e=>e.preventDefault())"); await b.clic("#nbG"); await b.ver("aparatos-esperando", "#nbVu"); await b.clic("#nbVu"); await b.hasta("#nbG[href]")
        await vuelve(b, yo, False); await b.hasta("#nbYa", 9000); await b.pg.wait_for_function("()=>__nb.cfg().h"); await r.clic("#nbYa"); await r.espera(700)
        junto = {"g": [3, 2], "p": ["e-colle", "lucena", "philidor"], "z": 4, "m": [2, 1], "v": {"pensar": 2, "seguras": 2}}
        igual("el-primero", await r.js(lee), junto); igual("el-segundo", await b.js(lee), junto)
        # los dos avanzan sin internet; al volver, cuenta lo de ambos y lo borrado se queda borrado
        corta[0] = True; await r.js("()=>{__cm.f.cmSuma('z');__cm.f.cmSuma('z')}"); await b.js("()=>{__cm.f.cmSuma('z')}"); await b.js("()=>localStorage.setItem('ajedrez-guardadas',JSON.stringify(JSON.parse(localStorage.getItem('ajedrez-guardadas')).slice(0,1)))")
        igual("sin-internet", await r.js("()=>__nb.sync()"), False); corta[0] = False
        await asyncio.gather(r.js("()=>__nb.sync()"), b.js("()=>__nb.sync()")); await r.js("()=>__nb.sync()"); await b.js("()=>__nb.sync()")
        junto.update(z=7, m=[2]); igual("despues-uno", await r.js(lee), junto); igual("despues-otro", await b.js(lee), junto)
        # se junta solo: avanzar en uno, sin tocar nada, llega al otro
        await r.js("()=>__cm.f.cmSuma('z')"); await r.espera(5200); await b.js("()=>__nb.sync()"); igual("solo", (await b.js(lee))["z"], 8)
        await r.clic("#nbX"); await r.hasta("#prSheet.on #prX"); await r.clic("#prX"); await r.hasta("#home.on [data-go]"); igual("nombre-en-el-inicio", await r.js("()=>document.querySelector('#hCtaL').textContent"), yo.split("@")[0]); await b.clic("#nbX"); await b.hasta("#rivSeg")
        # una copia en un archivo se junta, no reemplaza
        copia = json.dumps({"app": "ajedrez-progreso", "fecha": "2026-12-20T10:00:00Z", "nivel": 1200, "datos": {"ajedrez-camino": json.dumps(cam([1, 3], "torre-7", 1))}})
        await r.clic("#hProg"); await r.clic('#prTab [data-v="res"]'); await r.clic("#prApa"); await r.pg.set_input_files("#bkF", {"name": "copia.txt", "mimeType": "text/plain", "buffer": copia.encode()}); await r.clic("#prSi"); await r.espera(2500); await r.hasta("#home.on [data-go]", 15000)
        q = await r.js(lee); igual("copia", [q["g"], q["p"], q["z"]], [[3, 3], ["e-colle", "lucena", "philidor", "torre-7"], 8])
        await r.js(MIRA); await r.entra("bReset"); await r.ir("bApa");  # juntar la copia recarga la página: se vuelve a anotar lo que se toca
        await r.ver("aparatos-menu", "#nbSheet #nbYa")
        # la copia en un archivo no lleva la sesión; si la sesión se cierra, el avance sigue aquí y se vuelve a entrar; con otra cuenta, pregunta antes de juntar
        igual("copia-sin-sesion", await r.js("()=>Object.keys(__nb.copia().datos).filter(k=>/nube|boleto/.test(k))"), [])
        await r.js("()=>{const c=__nb.cfg();c.c='cerrada'+(c.c.length>40?'x'.repeat(36):'');localStorage.setItem('ajedrez-nube',JSON.stringify(c));return __nb.sync()}"); await r.ver("aparatos-cerrada", "#nbG[href]"); igual("cerrada", (await r.js(lee))["z"], 8)
        await vuelve(r, "otra-" + yo, True); await r.ver("aparatos-otra-cuenta", "#prSheet #prSi", 9000); await r.clic("#prNo"); await r.hasta("#nbG[href]"); igual("otra-cuenta", await r.js("()=>__nb.cfg()"), None)
        # borrar la cuenta la quita de internet y deja el avance en el aparato
        await b.ir("bApa"); await b.hasta("#nbYa", 9000); await b.clic("#nbBo"); await b.ver("aparatos-borrar", "#prSheet #prSi"); await b.clic("#prSi"); await b.hasta("#nbG[href]", 9000); igual("borrada", [await b.js("()=>__nb.cfg()"), (await b.js(lee))["z"]], [None, 8]); real or igual("borrada-de-la-nube", yo in nube, False)
        pg = await r.ctx.new_page(); await pg.goto(f"http://localhost:{r.puerto}/privacidad.html"); igual("privacidad", "Borrar mi cuenta" in await pg.inner_text("main") and await pg.evaluate("()=>document.documentElement.scrollWidth<=innerWidth"), True)
        if r.cap: await pg.screenshot(path=f"{r.cap}/{r.tag}-privacidad.png", full_page=True)
        await pg.close()
        await r.clic("#nbX"); await r.hasta("#rivSeg")
    finally: r.malas += b.malas; r.errs += b.errs; await b.cierra()
async def t_flechas(r):
    """Las flechas del teclado recorren las jugadas, y no estorban al escribir ni con una ventana encima."""
    donde = "()=>__fin.S().moves.length"; await r.abre(); await r.entra("bReset"); await r.casilla("e2", "e4", "e7", "e5", "g1", "f3")
    async def va(nombre, teclas, debe):
        for t in teclas: await r.pg.keyboard.press("Arrow" + {"i": "Left", "d": "Right"}[t]); await r.espera(450)
        n = await r.js(donde); r.anota("flechas-" + nombre, [] if n == debe else [f"quedó en la jugada {n} y debía ser {debe}"])
    await va("atras", "ii", 1); await va("adelante", "d", 2); await va("tope", "ddd", 3); await va("principio", "iiiii", 0)
    await va("vuelve", "ddd", 3); await r.clic("#aSaved"); await va("ventana", "i", 3); await r.clic("#gdClose")
    await r.ir("bInicio"); await va("inicio", "i", 3); await r.clic("#hCont"); await r.espera(500); await va("regresa", "i", 2)
    # la línea guiada, y el buscador que se queda con sus flechas
    await r.ir("bOp"); await r.pg.fill("#opQ", "sic"); await r.pg.focus("#opQ"); await va("escribiendo", "i", 2); await r.pg.fill("#opQ", ""); await r.clic('#opG [data-g="e5"]'); await r.clic("#list button.op[data-id]")
    await r.clic("#oStudy"); await r.hasta("#stTabs", 15000); n = await r.js(donde); await va("linea-guiada", "dd", n + 2); await va("linea-guiada-atras", "i", n + 1)
async def t_guardadas(r):
    await r.abre(); await r.entra("bReset")
    await r.clic("#aSaved"); await r.ver("guardadas-vacio", "#gdSheet .gde"); await r.clic("#gdClose")
    await r.js("L=>localStorage.setItem('ajedrez-guardadas',JSON.stringify(L))", guardadas())
    await r.clic("#aSaved"); await r.ver("guardadas", "#gdSheet .gdr"); await r.clic("#gdNext"); await r.ver("guardadas-pagina-2", "#gdPrev:not([disabled])")
    await r.clic(".gdx"); await r.ver("guardadas-borrar", "#prSheet #prSi"); await r.clic("#prNo")
    await r.clic(".gdo"); await r.ver("guardada-abierta", "#rivSeg")
    # peón que corona: hay que elegir la pieza
    await r.js("""()=>localStorage.setItem('ajedrez-guardadas',JSON.stringify([{id:1,n:'Corona',start:'7k/4P3/8/8/8/8/8/K7 w -',moves:[],flip:false,d:'2026-12-20T10:00:00Z',k:'pos'}]))""")
    await r.clic("#aSaved"); await r.clic(".gdo"); await r.espera(400); await r.casilla("e7", "e8"); await r.ver("coronar", "#promo.on [data-x=Q]"); await r.clic("#promo [data-x=Q]")
    await r.ver("coronado", "#rivSeg")
async def t_editor(r):
    await r.abre(); await r.entra("bReset")
    await r.clic("#aEdit"); await r.ver("editor", ".edpal"); await r.clic('.edp[data-t="m"]'); await r.ver("editor-mover", '.edp.on[data-t="m"]')
    await r.clic("#edFen"); await r.ver("editor-fen", "#prSheet #prV"); await r.clic("#prNo")
    await r.clic("#edSave"); await r.ver("editor-guardar", "#prSheet #prV"); await r.clic("#prNo")
    await r.clic("#edClear"); await r.clic('.edp[data-t="x"]'); await r.casilla("e1"); await r.ver("editor-aviso", ".edmsg.bad")
    await r.clic("#edInit"); await r.clic("#edGo"); await r.ver("editor-jugar", "#rivSeg")
async def t_foto(r):
    await r.abre(); await r.entra("bReset")
    await r.clic("#aFoto"); await r.ver("foto-elegir", '#foSheet [data-f="gal"]')
    await r.pg.set_input_files("#foGal", AQUI + "/foto/prueba.png")
    if not await r.ver("foto-quien-mueve", ".fotr", 60000): raise Falla("no se leyó la foto de prueba")
    await r.clic('[data-f="w"]'); await r.ver("foto-lista", '[data-f="play"]:not([disabled])'); await r.clic('[data-f="fix"]'); await r.ver("foto-esquinas", "#foBox .foh")
    await r.clic('[data-f="read"]'); await r.hasta(".fotr", 60000); await r.clic('[data-f="w"]')
    for pasos in (("fix",), ("fix", "new")):
        for k in pasos: await r.clic(f'#foSheet [data-f="{k}"]'); await r.hasta("#foBox" if k == "fix" else '#foSheet [data-f="gal"]')
        await r.clic('#foSheet [data-f="x"]'); await r.ver("foto-equis-" + pasos[-1], '#foSheet [data-f="play"]:not([disabled])')
    await r.clic('[data-f="edit"]'); await r.ver("foto-corregir", ".edpal"); await r.clic("#edGo")
    await r.clic('[data-f="w"]'); await r.clic('[data-f="play"]'); await r.ver("foto-jugar", "#foBack")
    await r.clic("#aBoard"); await r.ver("posicion-pensando", "#panel h2, [data-po]", asienta=30); await r.hasta("[data-po]", 90000); await r.ver("posicion", "[data-po]")
    await r.clic("#aNext"); await r.ver("posicion-jugada", "#poPl")
async def t_aperturas(r):
    await r.abre(); await r.entra("bOp"); await r.ver("aperturas", "#list button.op")
    for k in await r.js("()=>[...document.querySelectorAll('#opG button')].map(b=>b.dataset.g)"):
        await r.clic(f'#opG [data-g="{k}"]'); await r.ver("aperturas-" + k.replace(" ", "-"), f'#opG [data-g="{k}"]')
    await r.clic('#colorSeg [data-c="b"]'); await r.ver("aperturas-negras", '#colorSeg .on[data-c="b"]'); await r.clic('#colorSeg [data-c="w"]')
    await r.pg.fill("#opQ", "sic"); await r.ver("aperturas-buscar", "#list button.op", 15000); await r.pg.fill("#opQ", "zzz"); await r.ver("aperturas-nada", "#list .pgempty"); await r.pg.fill("#opQ", "")
    await r.clic("#bRec"); await r.ver("grabar-linea", "#recSave"); await r.casilla("e2", "e4"); await r.clic("#recSave"); await r.ver("linea-mia", "#lpw.on, .opb", asienta=1800)
    await r.ir("bOp"); await r.clic('#opG [data-g="Mis líneas"]'); await r.ver("mis-lineas", "#list [data-del]"); await r.clic("#bSurp"); await r.ver("sorpresa-apertura", "#surp.on .sc", asienta=250)
    await r.ver("sorpresa-abierta", ".opb", 9000)
async def abre_apertura(r):
    await r.abre(); await r.entra("bOp"); await r.clic('#opG [data-g="e5"]'); await r.clic("#list button.op[data-id]")
async def t_apertura(r):
    await abre_apertura(r); await r.ver("apertura", "#oDemo")
    await r.clic("#oDemo"); await r.hasta("#lpw.on", 90000); await r.ver("tarjeta-idea", "#lpShow", asienta=1200)
    for v, t in (("t", "tablero"), ("p", "plan"), ("v", "voz")): await r.clic(f'#lpTabs [data-v="{v}"]'); await r.ver("tarjeta-" + t, f'#lpTabs .on[data-v="{v}"]')
    await r.clic("#vzOpen"); await r.ver("tarjeta-voces", "#vzSheet #vzClose"); await r.clic("#vzClose")
    await r.clic("#lpClose"); await r.ver("apertura-completa", "#oPlan"); await r.clic("#oPlan")
    await r.clic("#lpShow"); await r.ver("explicacion-cuenta", "#cdown.on", asienta=50); await r.ver("explicacion", "#tourBar.on #tbNext", 15000)
    for i in range(2, 5):
        await r.clic("#tbNext")
        if not await r.ver(f"explicacion-{i}", "#tourBar.on #tbNext", 3000, 1000): return
    await r.clic("#tbClose"); await r.ver("explicacion-cerrada", "#oPlan")
async def t_estudio(r):
    await abre_apertura(r); await r.clic("#oStudy"); await r.ver("estudio", "#stTabs", 15000)
    for v in ("g", "p", "c", "v"): await r.clic(f'#stTabs [data-v="{v}"]'); await r.ver("estudio-" + v, f'#stTabs .on[data-v="{v}"]')
    await r.clic('#stTabs [data-v="j"]'); await r.clic("#sNext"); await r.ver("estudio-jugada", "#sNext"); await r.clic("#sLast"); await r.ver("estudio-final", ".casn.fin")
async def t_castigalos(r):
    # se entra por el botón de la pantalla de inicio y por el del menú
    await r.abre(); await r.entra("cas"); ok = await r.ver("castigalos", '#casSheet [data-cas="0"]')
    if ok:
        await r.clic('[data-cas="0"]'); await r.ver("castigo", ".opb")
    else:  # la lista está rota: queda señalada, y el resto se revisa entrando por Sorpresa
        await r.clic("#bSurpC"); await r.ver("castigo", ".opb", 9000)
    await r.clic("#oMic"); await r.ver("castigo-voz", "#vmCard.on"); await r.clic("#oMic")
    await r.clic("#oDemo"); await r.hasta("#lpw.on", 90000); await r.ver("castigo-tarjeta", "#lpClose", asienta=1200); await r.clic("#lpClose"); await r.ver("castigo-completo", "#oPlan")
    await r.ir("bCas"); await r.clic("#bSurpC"); await r.ver("castigo-sorpresa", "#surp.on .sc", asienta=250)
async def t_video_castigos(r):
    await r.abre(RAPIDO); await r.entra("cas"); await r.clic("#bCasVid"); await r.ver("video-castigos-portada", "#vc.on #vcCard h1", asienta=150)
    await r.clic("#vcNext"); await r.hasta("#vc:not(:has(#vcCard.on))", 9000); await r.ver("video-castigos-jugada", "#vcCap", asienta=600)
    await r.clic("#vcNext"); await r.ver("video-castigos-lista", "#vcCard .vcrow", 9000); await r.clic("#vcX"); await r.hasta("#casSheet.on #bCelVid")
    # la portada pasa rápido: las esperas de la página se detienen en cuanto aparece, desde la propia página, para que un equipo lento alcance a revisarla
    await r.js("()=>{const c=document.querySelector('#vcCard'),h=c.querySelector('h1'),o=new MutationObserver(()=>{const x=c.querySelector('h1');if(!c.classList.contains('on')||!x||x===h)return;o.disconnect();const n=setTimeout(()=>{},0);for(let i=1;i<=n;i++)clearTimeout(i);window.setTimeout=()=>0});o.observe(c,{attributes:true,childList:true})}")
    await r.clic("#bCelVid"); await r.hasta("#vc.on #vcCard.on h1", 15000)
    await r.ver("video-celadas", "#vc.on #vcCard h1", 15000, 150); await r.clic("#vcX")
async def t_video_apertura(r):
    await r.abre(RAPIDO); await r.entra("bOp"); await r.clic("#bVcR"); await r.ver("video-portada", "#vc.on #vcCard h1", 15000, 150); await r.clic("#vcX"); await r.hasta("#sheet.on #opG")
    await r.clic('#opG [data-g="e5"]'); await r.clic("#list button.op[data-id]"); await r.clic("#oVid"); await r.hasta("#vcBar [data-ch]", 15000)
    await r.hasta("#vc:not(:has(#vcCard.on))", 30000); await r.ver("video-jugada", "#vcCap", asienta=600)
    await r.clic("#vcPause"); await r.ver("video-probar", "#vcB.try"); await r.clic("#vcPause")
    for _ in range(8):
        if await r.hay("#vcExam"): break
        await r.clic("#vcNext"); await r.espera(500)
    await r.ver("video-variantes", "#vcExam", 9000)
    await r.clic("#vcExam"); await r.ver("video-resumen", ".vcideas, #vcCard h1", asienta=200)
    await r.ver("video-pregunta", "#vcB.ask", 30000)
    for _ in range(12):
        if await r.js("()=>/^\\d+\\/\\d+$/.test(document.querySelector('#vcCard.on .vcnum')?.textContent||'')"): break
        if await r.hay("#vcB.ask"): await r.clic("#vcNext")
        await r.espera(400)
    await r.ver("video-nota", "#vcCard.on .vcnum", asienta=100); await r.clic("#vcX")
async def t_progreso(r):
    await r.abre({**avance(), **RAPIDO, "ajedrez-racha": {"n": 0, "last": ""}}); await r.ver("inicio-con-avance", "#hoy [data-hoy]")
    await r.clic("#hProg"); await r.ver("progreso", "#prSheet .prni"); await r.clic('#prTab [data-v="res"]'); await r.ver("progreso-errores", "#prMom")
    await r.clic('#prTab [data-v="ape"]'); await r.ver("progreso-aperturas", "#prRep"); await r.clic('#prTab [data-v="rep"]'); await r.ver("progreso-repertorio", "#prSheet .prrep [data-rep]")
    await r.clic("#prSheet [data-pg='1']"); await r.clic(".prrep [data-rep]"); await r.ver("progreso-repertorio-2", ".prrep .on .cdot"); await r.clic('#prTab [data-v="res"]')
    await r.clic("#prMom")
    if not await r.ver("progreso-momentos", "#vc.on #vcCap"): await r.clic("#hCont")  # se abrió detrás del inicio: se quita el inicio para poder revisarla
    await r.ver("video-momentos", "#vc.on #vcCap", 15000); await r.ver("video-ahora-tu", "#vcB.play", 30000); await r.clic("#vcX"); await r.clic("#prSheet #prX")
    for boton, nombre, debe in (("prErr", "progreso-mis-errores", "#pzHint"), ("prRep", "progreso-repasar", ".opb")):
        await r.a_inicio(); await r.clic("#hProg")
        await r.clic('#prTab [data-v="%s"]' % ("ape" if boton == "prRep" else "res"))
        await r.clic("#" + boton)
        if not await r.ver(nombre, debe): await r.clic("#hCont"); await r.ver(nombre + "-detras", debe)
async def t_hoy(r):
    """El progreso es el del estudio (DISENO.md 5c.2): cada parte de la lección lleva a lo suyo, y ver el video o aprobar una práctica suma."""
    ya = time.time() * 1000; hecho = lambda n: {"ok": 1, "r": 0, "f": 0, "t": ya, "due": ya + 2 * DIA, "g": [3] * n, "m": 3}
    lee = "()=>({n:document.querySelector('#hTi b').textContent,ok:document.querySelectorAll('#hoy .ok').length,va:document.querySelector('#hoy .va')&&document.querySelector('#hoy .va').dataset.hoy,b:document.querySelectorAll('#hoy [data-hoy]').length})"
    await r.abre({**avance(), **RAPIDO}); await r.hasta("#hoy .va"); await r.ver("estudio-inicio", "#hoy .va")
    if (x := await r.js(lee)) != {"n": "Cómo pensar", "ok": 0, "va": "0", "b": 4}: r.anota("estudio-inicio-partes", [str(x)])
    # la ruta del caballo: 11 casillas hasta el rey, cada salto es legal, y el caballo se ve sin tarjetas encima (DISENO.md 1.8d)
    r.anota("inicio-ruta", await r.js("()=>{const m=[],e=[...document.querySelectorAll('.mesa svg')].find(x=>x.getClientRects().length),n=e.querySelectorAll('polygon,.mpu').length,i=e.querySelector('image').getBoundingClientRect(),c=document.querySelector('#hoy').getBoundingClientRect();if(n!==11)m.push('casillas: '+n);if(i.bottom>c.top+14&&i.right>c.left&&i.left<c.right)m.push('la tarjeta tapa al caballo '+Math.round(i.bottom)+'>'+Math.round(c.top));if(!/inicio.(tarde|dia|noche)/.test(getComputedStyle(document.querySelector('.mesa')).backgroundImage))m.push('falta la mesa');return m}"))
    for k in "123": await r.clic(f'#home [data-hoy="{k}"]'); await r.ver("estudio-parte-" + k, "#cmSheet.on #cmX"); await r.clic("#cmSheet [data-cab]"); await r.hasta("#home.on .hcab")
    await r.clic("#hProg"); await r.clic("#prSig"); await r.ver("estudio-seguir", "#l3 [data-a=ver]:not([disabled])", 40000); await r.clic("#l3 [data-cab]"); await r.hasta("#home.on .hcab")
    # con el video visto y una práctica aprobada, cuentan dos partes; al pasar una parte, el día suma a la racha una sola vez
    antes = await r.js("()=>{const p=__pr.todo();return[p.ok,p.n]}")
    await r.js("p=>{localStorage.setItem('ajedrez-animadas',JSON.stringify({pensar:2}));localStorage.setItem('ajedrez-camino',JSON.stringify({v:2,a:1,p}));__pr.pinta()}", {"primero-jaques": hecho(6)})
    luego = await r.js("()=>{const p=__pr.todo();return[p.ok,p.n]}")
    if luego != [antes[0] + 2, antes[1]]: r.anota("estudio-suma", [f"{antes} pasó a {luego}"])
    if (await r.js(lee))["ok"] != 2: r.anota("estudio-inicio-hechas", [str(await r.js(lee))])
    n = await r.js("()=>{localStorage.removeItem('ajedrez-racha');localStorage.removeItem('ajedrez-hoy');const n=()=>(JSON.parse(localStorage['ajedrez-racha']||'{}').n||0),a=[];__pr.marca('ej');a.push(n());__pr.marca('est');a.push(n());__pr.marca('est');a.push(n());return a}")
    if n != [0, 1, 1]: r.anota("estudio-racha", [str(n)])
async def t_ejercicios(r):
    await r.abre({"ajedrez-pz-rating": 1200}); await r.entra("bEx"); await r.ver("ejercicios-temas", "#ejNivel"); await r.clic("#ejNivel"); await r.ver("ejercicio", "#pzHint", 15000, 1800)
    await r.clic("#pzLvB"); await r.ver("nivel", "#pzSheet #lvAp"); await r.clic("#lvAp"); await r.ver("nivel-aparatos", "#nbSheet #bkS")
    copia = json.dumps({"app": "ajedrez-progreso", "fecha": "2026-12-20T10:00:00Z", "nivel": 1200, "datos": {}})
    await r.pg.set_input_files("#bkF", {"name": "copia.txt", "mimeType": "text/plain", "buffer": copia.encode()}); await r.ver("nivel-recuperar-copia", "#prSheet #prSi"); await r.clic("#prNo"); await r.clic("#nbX"); await r.clic("#lvX")
    await r.clic("#pzHint"); await r.ver("ejercicio-pista", "#pzSol", asienta=150); await r.clic("#pzSol"); await r.ver("ejercicio-resuelto", "#pzExp", 40000)
    await r.clic("#pzExp"); await r.ver("ejercicio-explicado", "#tourBar.on", 15000); await r.clic("#tbClose")
async def t_camino(r):
    # el plan de estudio (DISENO.md 5.4p): estudios, refuerzo, tu día, fichas y cada clase de reto
    ya = time.time() * 1000; paso = lambda ok, r, d: {"ok": ok, "r": r, "f": 0 if ok else 2, "due": ya + d * DIA}
    await r.abre({**RAPIDO, "ajedrez-camino": {"p": {"doble-caballo": paso(1, 2, 5), "clavada": paso(1, 1, 3), "descubierto": paso(1, 0, -1), "pasillo": paso(1, 3, 0), "mate-coz": paso(0, 0, 0)}, "e": {"1": {"pz": 1, "pn": [1, 1, 1, 1], "dv": [1, 1, 1, 1], "fn": [1, 1, 1, 1], "tb": [1, 1], "g": [1]}}}})
    await r.entra("bEst"); await r.ver("camino", "#cmSheet .cmgo"); 
    # las lecciones de cada nivel sí se deslizan (excepción de DISENO.md 1.1): se abren los once niveles y se miran el principio y el final
    baja = "()=>{for(const q of ['.cmesc','.cmcp'])document.querySelector(q).scrollTop=1e6}"
    for n in range(2, 12):
        await r.clic(f'[data-niv="{n}"]'); await r.ver(f"camino-nivel-{n}", "#cmAca")
        if n in (5, 11): await r.js(baja); await r.ver(f"camino-nivel-{n}-final", "#cmAca")
    await r.clic("#cmAca"); await r.js(baja); await r.ver("camino-panel", "#cmSheet .cmgo"); await r.clic('[data-niv="1"]'); await r.ver("camino-vuelve", ".cml.yo")
    fuera = await r.js("""async()=>{const D=await __cm.data(),m=[],$=q=>document.querySelector(q),$$=q=>[...document.querySelectorAll(q)];if($$('.cmni').length!==11)m.push('faltan niveles');
      const y=$('.cml.yo').getBoundingClientRect(),z=$('.cmesc').getBoundingClientRect(),q=$('.cmcp').getBoundingClientRect();if(y.top<(q.height?q:z).top||y.bottom>innerHeight)m.push('no se ve la lección en que vas');
      for(const t of D){$(`[data-niv="${t.n}"]`).click();const hay=$$('.cml').map(e=>e.dataset.es||e.dataset.cm).join(),debe=[...t.E.filter(e=>!e.lab).map(e=>e.id),t.l[t.l.length-1].id,...t.E.filter(e=>e.lab).map(e=>e.id)].join();if(hay!==debe)m.push('nivel '+t.n+': '+hay);
        const f=$('.cmfr').getBoundingClientRect(),o=$('.cmni.on').getBoundingClientRect();if(o.left<f.left-1||o.right>f.right+1)m.push('nivel '+t.n+' elegido fuera de la vista');const p=$('.cmpan');if(innerWidth>899&&p.scrollHeight>p.clientHeight+1)m.push('panel '+t.n+' no cabe')}
      $('[data-niv="1"]').click();return m.join(' · ')}""")
    if fuera: r.anota("camino-niveles", [fuera])
    for v, debe in (("ref", ".cmr [data-cm]"), ("dia", '[data-dia="par"]')): await r.clic(f'#cmTab [data-v="{v}"]'); await r.ver("camino-" + v, "#cmSheet " + debe)
    await r.clic('#cmTab [data-v="cam"]')
    for i, nombre in (("londres", "estudio-en-preparacion"), ("evans", "estudio-laboratorio"), ("colle", "estudio-completo"), ("rey-peon", "estudio-practicas"), ("negras-e4", "estudio-con-video"), ("e-ulvestad", "ficha-caminos"), ("trampas-raras", "ficha-trampas"), ("examen-1", "ficha-examen"), ("clavada", "ficha-repaso")):
        await r.js("i=>__cm.open(i)", i); await r.ver(nombre, "#cmVuelve")
        # la ficha de una lección: cada práctica dice su estado, todo cabe y no sobra espacio
        mal = await r.js("""()=>{const f=document.querySelector('#cmSheet .cmfe');if(!f)return'';const T=['Pendiente','En curso','Aprobada','Dominada','Toca repasar','Repetir','Bloqueada'],P=[...f.querySelectorAll('.cmpg [data-cm]')],m=P.filter(b=>!T.includes(b.querySelector('.cmpl').textContent.trim())).map(b=>'sin estado '+b.dataset.cm),
          z=document.querySelector('#cmSheet .cmbs').getBoundingClientRect().top,u=Math.max(...[...f.querySelectorAll('.cmpr,.cmn')].map(e=>e.getBoundingClientRect().bottom));if(u>z)m.push('las prácticas quedan bajo los botones');if(z-u>60)m.push('sobra espacio '+Math.round(z-u));return m.join(' · ')}""")
        if mal: r.anota(nombre, [mal])
    await r.js("()=>document.querySelector('#cmSheet').classList.remove('on')")
    for i, nombre, debe in (("trampas-dama", "reto-trampa", "#pzHint"), ("lucena", "reto-final", "#cmRinde"), ("italiana-idea", "reto-linea", ".opb"), ("cuanto-pienso", "reto-guiada", "#cmLec"), ("e-ulvestad", "reto-caminos", "#cmLec"), ("e-colle", "reto-caminos-largo", "#cmLec"), ("examen-1", "examen-partida", "#cmRinde"), ("clavada", "reto-sin-internet", "#cmSheet .coach")):
        if i == "clavada":  # la partida del examen quedó a medias: abrir otro reto pregunta primero, y dejarla cuenta como fallada (DISENO.md 5.4p)
            await r.js("i=>{__cm.reto(i)}", i); await r.ver("examen-dejar-por-otro-reto", "#prSheet.on #prSi"); await r.clic("#prSi"); await r.hasta("#cmSheet.on #cmVuelve", 9000); await r.js("()=>document.querySelector('#cmSheet').classList.remove('on')")
        await r.js("i=>{__cm.reto(i)}", i); await r.ver(nombre, debe, 15000, 2600)
async def t_examen(r):
    # el examen de un nivel (DISENO.md 5.4p): planes, rival que se desvía, finales y partidas, de principio a fin
    NIVEL1 = ["e-" + e["id"] for e in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "camino.json"), encoding="utf8"))[0]["e"]]  # cada videoclase nueva suma su reto: aquí ya van todos
    abre = {"v": 2, "p": {i: {"ok": 1, "r": 2, "f": 0, "t": 1, "due": 9e12} for i in "e-pensar primero-jaques que-amenaza candidatas e-seguras pieza-suelta ahogado e-castiga trampas-dama trampas-raras revisa e-ulvestad dos-caballos trampas-cg5 gd-idea trampas-gd en-ventaja dos-peones regla-cuadro oposicion rey-delante peon-torre peon-lejano rey-activo doble-caballo clavada descubierto pasillo mate-coz desviacion ensarte".split() + NIVEL1}, "r": 1210, "e": {"1": {"pz": 1}}}
    await r.abre({**RAPIDO, "ajedrez-camino": abre}); await r.entra("bEst"); await r.js("()=>__cm.open('examen-1')"); await r.ver("examen-abierto", "#cmReto:not([disabled])")
    E = "()=>__cm.f.cmGet().e[1]"; pulsa = "()=>{document.querySelector('#cmReto').click()}"
    donde = []  # en qué lugar sale la correcta en cada pregunta: cinco opciones y nunca dos veces seguidas en el mismo (DISENO.md 5.4p)
    async def plan(bien):
        for k in range(3):
            await r.hasta("[data-exop]"); o = await r.js("()=>[...document.querySelectorAll('[data-exop]')].map(b=>+b.dataset.exop)"); donde.append(o.index(0))
            if sorted(o) != [0, 1, 2, 3, 4] or donde[-2:-1] == donde[-1:]: r.anota("examen-plan-opciones", [f"opciones {o}, la correcta ha salido en {donde}"])
            await r.js("b=>document.querySelector(b?'[data-exop=\"0\"]':'[data-exop=\"1\"]').click()", bien); await r.espera(120)
        await r.hasta("#exSig")
    await r.js(pulsa); await r.ver("examen-plan", "[data-exop]"); await r.casilla("e2", "e4")
    if await r.js("()=>!document.querySelector('[data-exop]')"): r.anota("examen-plan-tablero", ["el tablero se mueve mientras se contesta"])
    await plan(True); await r.ver("examen-plan-bien", "#exSig"); await r.clic("#exSig"); await plan(False); await r.ver("examen-plan-mal", "#exSig"); await r.clic("#exSig")
    await r.hasta("[data-exop]"); await r.clic("[data-exop]"); await r.hasta("[data-exop]"); await r.clic("[data-exop]"); await r.ver("examen-plan-respuesta", "[data-exop]")
    await r.clic("#bAtras"); await r.ver("examen-pregunta-plan", "#prSheet.on #prSi"); await r.clic("#prNo"); await r.js("()=>__cm.exFin(true)"); await r.espera(3000); await r.js("()=>document.querySelector('#trSheet').classList.remove('on')"); await r.ver("examen-sigue", "#cmSheet.on #cmReto")
    await r.js(pulsa)
    for _ in range(2): await plan(True); await r.clic("#exSig"); await r.espera(500)
    await r.hasta("#cmSheet.on .coach"); m = [] if (x := await r.js(E)).get("pn") == [1, 0, 1, 1, 1] else [f"planes mal anotados: {x}"]
    for k, nombre, veces in (("dv", "examen-desvio", 4), ("fn", "examen-final", 4), ("tb", "examen-tablas", 2), ("g", "examen-partida-15", 2)):
        for i in range(veces):
            await r.hasta("#cmSheet.on #cmReto"); await r.js(pulsa); await r.hasta("#cmRinde", 15000)
            if not i: await r.ver(nombre, "#cmRinde")
            if (x := await r.js("()=>__cm.run().et")) != k: m.append(f"tocaba {k} y salió {x}")
            await r.js("()=>__cm.exFin(true)"); await r.espera(2000)
    x = await r.js(E)
    if not x.get("ok"): m.append(f"el examen no se aprobó: {x}")
    if len(set(x.get("u", []))) != 15: m.append(f"posiciones repetidas: {x.get('u')}")
    await r.js("()=>{const c=__cm.f.cmGet();c.e[1]={pz:1,pn:[0],u:['viejo']};__cm.f.cmPut(c);document.querySelectorAll('.sheet.on').forEach(e=>e.classList.remove('on'));__cm.reto('examen-1')}"); await plan(False); await r.clic("#exSig"); await r.ver("examen-perdido", "#cmSheet.on .c-err")
    x = await r.js(E)
    if x.get("n") != 1 or x.get("pz") or len(x.get("u", [])) != 2: m.append(f"al perder no vuelve a empezar: {x}")
    r.anota("examen-cuentas", m)
async def t_prueba(r):
    # la «Prueba del plan», última práctica de cada lección (DISENO.md 5.4p): una lección aprobada antes de que existiera sigue aprobada
    ya = {i: {"ok": 1, "r": 0, "f": 0, "t": 1, "due": 9e12, "m": 3, "g": [3] * 30} for i in "e-pensar primero-jaques que-amenaza candidatas".split()}
    await r.abre({**RAPIDO, "ajedrez-camino": {"v": 2, "p": ya}}); await r.entra("bEst"); await r.js("()=>__cm.open('pensar')"); await r.ver("prueba-leccion", "#cmSheet.on [data-cm=pa-pensar]")
    P = "i=>__cm.f.cmGet().p[i]"; m = []
    if not (await r.js(P, "pa-pensar") or {}).get("lib"): m.append("la lección ya aprobada no quedó libre")
    if not await r.js("()=>__cm.f.cmAbiertos().some(s=>s.e==='castiga')"): m.append("la prueba nueva le quitó el paso a la lección siguiente")
    await r.js("()=>__cm.open('pa-pensar')"); await r.ver("prueba-ficha", "#cmReto:not([disabled])"); await r.js("()=>document.querySelector('#cmReto').click()"); await r.ver("prueba-plan", "[data-exop]")
    async def plan(mal=0):
        for k in range(3): await r.hasta("[data-exop]"); await r.js("b=>document.querySelector(b?'[data-exop=\"1\"]':'[data-exop=\"0\"]').click()", k < mal); await r.espera(120)
        await r.hasta("#exSig")
    await plan(1); await r.ver("prueba-plan-plata", "#exSig"); await r.clic("#exSig"); await plan(); await r.clic("#exSig"); await plan(); await r.clic("#exSig")
    await r.ver("prueba-final", "#cmRinde"); await r.clic("#cmRinde"); await r.espera(2200); await r.js("()=>__cm.duFin(true)"); await r.espera(2600); await r.js("()=>document.querySelector('#trSheet').classList.remove('on')"); await r.ver("prueba-hecha", "#cmSheet.on .c-best")
    x = await r.js(P, "pa-pensar")
    if x.get("g") != [2, 3, 3, 2] or not x.get("ok"): m.append(f"medallas mal puestas: {x}")
    # una lección a la que le falta solo la prueba no está aprobada; la apertura se juega contra el rival que se desvía
    await r.js("()=>{document.querySelector('#cmSheet').classList.remove('on');__cm.reto('pa-castiga')}"); await plan(); await r.clic("#exSig"); await plan(); await r.clic("#exSig"); await plan(); await r.clic("#exSig"); await r.ver("prueba-desvio", "#cmRinde")
    if (k := await r.js("()=>__cm.run().k")) != "dv": m.append(f"tocaba el rival que se desvía y salió {k}")
    await r.js("()=>__cm.open('rey-peon')"); await r.ver("prueba-siete", "#cmSheet.on [data-cm=pa-rey-peon]")
    r.anota("prueba-cuentas", m)
async def t_estudiar(r):
    await r.abre({**RAPIDO}); await r.entra("bReset"); await r.js("()=>__est.play('ulvestad')"); await r.espera(600); await r.clic("#esLs"); await r.ver("lecciones", "#esSheet [data-ver]")
    await r.clic("#esSheet [data-jug]"); await r.ver("leccion-jugar", "#esVer", 15000, 900); await r.clic("#esLs"); await r.clic("#esSheet [data-ver]"); await r.ver("leccion-video", "#vc.on #vcCap", 15000); await r.clic("#vcX"); await r.hasta("#esSheet.on #esX"); await r.clic("#esX")
    # la videoclase de un estudio (5.4q): portada, capítulos y estilos
    await r.js("()=>{LECCION.abrir('colle')}"); await r.ver("estudio-portada", "#l3 [data-a=ver]:not([disabled])", 40000); await r.clic("#l3 [data-a=lista]"); await r.ver("estudio-capitulos", "#l3 .ct-m.on")
    await r.clic("#l3 [data-a=lista]"); await r.clic("#l3 [data-a=estilo]"); await r.ver("estudio-estilos", "#l3 .ct-e.on"); await r.clic('#l3 [data-e="libro"]'); await r.clic("#l3 [data-a=estilo]"); await r.ver("estudio-libro", "#l3 .papel")
async def t_guiado(r):
    await r.abre(); await r.entra("bPlan"); await r.ver("juego-guiado", "#guCol"); await r.espera(500)
    await r.casilla("e2", "e4"); await r.ver("juego-guiado-comentario", ".coach b", 40000)
    await r.hasta("#aBoard:not([disabled])", 20000)
async def t_analizar(r):
    r.maestro = "morphy"
    await r.abre(); await r.entra("bAna"); await r.ver("analizar", "#pgnIn")
    async def pestana(v):  # en el computador las tres partes se ven a la vez, sin pestañas
        if await r.hay("#anTab"): await r.clic(f'#anTab [data-v="{v}"]')
    await pestana("rec"); await r.ver("analizar-recientes-vacio", "#rcList .pgempty")
    await pestana("chess"); await r.ver("analizar-chesscom-vacio", "#gList .pgempty")
    await r.pg.fill("#cUser", "Sergiomantilla"); await r.clic("#cFind"); await r.ver("analizar-chesscom", "#gList [data-gi]", 9000)
    await pestana("pega"); await r.js("()=>localStorage.removeItem('ajedrez-usuario')")
    await r.pg.fill("#pgnIn", "https://www.chess.com/game/live/123 Sergiomantilla vs UnRivalConNombreLargo"); await r.clic("#aGo"); await r.ver("cual-eres", '[data-me="w"]'); await r.clic('[data-me="w"]')
    await r.ver("analizando", "#aStop"); await r.clic("#aStop"); await r.ver("analizar-cancelado", "#pgnIn")
async def analizada(r):
    """Abre la partida de ejemplo ya analizada. El motor la analiza una sola vez por corrida; después se usa lo guardado."""
    async with ANALISIS["llave"]:
        await r.abre(ANALISIS["datos"]); await r.entra("bAna"); await r.pg.fill("#pgnIn", PGN); await r.clic("#aGo")
        await r.hasta("#rev.on", 300000)
        if not ANALISIS["datos"]: ANALISIS["datos"] = await r.js("()=>Object.fromEntries(['ajedrez-cache'].map(k=>[k,JSON.parse(localStorage.getItem(k))]))")
async def t_resumen(r):
    r.maestro = "morphy"
    await analizada(r); await r.ver("resumen", "#rev.on #rvGuide", asienta=1000)
    await r.clic("#rvGo"); await r.ver("analisis-jugada", ".anab .ah")
    for i in (3, 6, 9, 14): await r.jugada(i); await r.ver(f"analisis-{i}", ".anab .ah")
    await r.jugada(8)
    if not await r.hay(".anab.conramas"): await r.clic("#aRamas")  # en el computador ya están a la vista
    await r.ver("analisis-ramas", ".anab.conramas [data-br]"); await r.clic("[data-br]"); await r.ver("analisis-rama", "#brX"); await r.clic("#brX")
    await r.clic("#aFirst"); await r.ver("analisis-inicio", ".anab .ah")
    await r.pg.keyboard.press("ArrowRight"); await r.espera(500); await r.pg.keyboard.press("ArrowRight"); await r.espera(500); await r.pg.keyboard.press("ArrowLeft"); await r.espera(400)
    n = await r.js("()=>__fin.S().moves.length"); r.anota("analisis-flechas", [] if n == 1 else [f"quedó en la jugada {n} y debía ser 1"])
    await r.clic("#aSave"); await r.ver("analisis-guardar", "#prSheet #prV"); await r.clic("#prNo")
    await r.ir("bAna")
    if await r.hay("#anTab"): await r.clic('#anTab [data-v="rec"]')
    await r.ver("analizar-recientes", "#rcList [data-rc]"); await r.clic("#rcList [data-rc]"); await r.ver("reciente-abierta", "#rev.on #rvGuide")
    await r.clic("#rvX"); await r.ver("reciente-cerrada", "#rcList [data-rc]")
async def t_analisis_guiado(r):
    await analizada(r); await r.clic("#rvGuide"); await r.ver("guiado", "#tourBar.on #tbNext", 20000); await r.clic("#tbNext"); await r.ver("guiado-2", "#tourBar.on", asienta=900); await r.clic("#tbClose"); await r.hasta("#rev.on #rvX"); await r.clic("#rvGo")
    await r.jugada(await r.js("()=>{const b=[...document.querySelectorAll('#moves button')];return b.length>7?8:b.length}"))
    if await r.hay("#aExp"): await r.clic("#aExp"); await r.ver("explicame-jugada", "#tourBar.on", 20000); await r.clic("#tbClose")
    await r.clic("#aErr"); await r.clic("#aWhy"); await r.ver("ver-por-que", "#whyCap.card", asienta=600)
async def t_a_punto(r):
    """Todo botón responde antes de activarse (DISENO.md 1.6b): con el mouse encima en el computador, con el dedo encima en el celular."""
    LISTOS = """()=>[...document.querySelectorAll('button,select,[role=button]')].flatMap(e=>{const q=e.getBoundingClientRect(),x=q.left+q.width/2,y=q.top+q.height/2,d=q.width&&!e.disabled&&document.elementFromPoint(x,y);
if(!d||d.closest('button,select,[role=button]')!==e)return[];const i=(window.__bt=window.__bt||[]).push(e)-1;return[[i,x,y]]})"""
    MIDE = "([i,hun])=>{const e=__bt[i],c=getComputedStyle(e);return/brightness/.test(c.filter)&&(!hun||parseFloat(c.scale)<1)?'':(hun?'no se hunde ':'no responde ')+(e.id?'#'+e.id:e.className)}"
    async def todos(nombre):
        malos = []; L = await r.js(LISTOS)
        if not L: malos.append("no hay botones que revisar")
        for i, x, y in L:
            if r.tam == "pc": await r.pg.mouse.move(x, y)
            else: await dedo.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y}]})
            await r.espera(30 if r.tam == "pc" else 60); m = await r.js(MIDE, [i, r.tam != "pc"])
            if r.tam != "pc": await dedo.send("Input.dispatchTouchEvent", {"type": "touchCancel", "touchPoints": []})  # sin activar el botón
            if m: malos.append(m)
        if r.tam != "pc":
            await r.espera(200)
            if await r.js("()=>document.querySelectorAll('.toc').length"): malos.append("un botón se quedó encendido al soltar")
        r.anota(nombre, sorted(set(malos)))
    await r.abre(RAPIDO); dedo = await r.ctx.new_cdp_session(r.pg); await todos("a-punto-inicio"); await r.entra("bAna"); await r.ver("a-punto-analizar", "#pgnIn"); await todos("a-punto-analizar")
    await r.js("()=>{LECCION.abrir('colle')}"); await r.hasta("#l3 [data-a=ver]:not([disabled])", 40000); await todos("a-punto-videoclase")
async def t_fichas(r):
    """Para recordar (DISENO.md 5.4v): toda videoclase tiene ficha, todas caben, con los pasos siempre a la vista y sin preguntas en el título, y «Volver a oírlo» abre ese tramo."""
    await r.abre({**RAPIDO, "ajedrez-animadas": {"pensar": 2, "seguras": 2}}); await r.entra("bEst"); await r.js("()=>__cm.open('seguras')"); await r.ver("ficha-leccion", "#cmSheet.on #cmFi"); await r.clic("#cmFi"); await r.ver("ficha", "#fiSheet.on .fips li")
    m = await r.js("async()=>Object.entries(await __fi.data()).flatMap(([k,v])=>v.filter(c=>/[¿?]/.test(c.q)).map(c=>k+': el título pregunta: '+c.q))")
    if await r.js("()=>[...document.querySelectorAll('.fips li')].some(x=>!x.querySelector('b').textContent||!x.querySelector('small').textContent)"): m.append("un paso no se ve")
    await r.clic('[data-fm="-1"]')
    if "Cómo pensar" not in await r.js("()=>document.querySelector('.fiti').innerText"): m.append("la flecha no llevó a la lección anterior")
    await r.clic("#fiVe"); await r.hasta("#l3 [data-a=sigue]:not([hidden])", 40000); await r.clic("#l3 [data-a=x]"); await r.hasta("#fiSheet.on .fips"); await r.clic("#fiX"); await r.hasta("#cmSheet.on #cmFi")
    # la pantalla final de la videoclase también la ofrece, y al cerrarla queda la lección
    await r.clic("#cmVerE"); await r.hasta("#l3 [data-a=ver]:not([disabled])", 40000); await r.js("()=>{document.querySelector('#l3 .ct-fin').classList.add('on')}"); await r.js("()=>{[...document.querySelectorAll('#l3 [data-fin]')].find(b=>/ficha/.test(b.textContent)).click()}"); await r.hasta("#fiSheet.on .fips"); await r.clic("#fiX"); await r.hasta("#cmSheet.on #cmFi")
    await r.js("()=>__cm.open()"); await r.clic('#cmTab [data-v="dia"]'); await r.ver("ficha-tu-dia", '[data-dia="fi"]'); await r.clic('[data-dia="fi"]'); await r.hasta("#fiSheet.on")
    m += await r.js("async()=>{const D=await __fi.data();return(await LECCION.lista()).filter(x=>!D[x.id]).map(x=>x.id+': videoclase sin ficha')}"); r.anota("fichas-pasos", m)
    for k, n in await r.js("async()=>{const D=await __fi.data(),L=await LECCION.lista();for(const k in D)if(!L.some(x=>x.id===k))L.push({id:k});return Object.entries(D).map(([k,v])=>[k,v.length])}"):
        for i in range(n): await r.js("([k,i])=>__fi.abre(k,i)", [k, i]); await r.ver(f"ficha-{k}-{i + 1}", "#fiSheet.on #fiVe")
async def t_trofeos(r):
    """Trofeos y premios (DISENO.md 5.4s): la ceremonia sale sola una vez, trae su premio, la vitrina cabe y el tablero ganado se queda puesto."""
    ya = time.time() * 1000; hecho = lambda g: {"ok": 1, "r": 0, "f": 0, "t": ya, "due": ya + 2 * DIA, "g": g, "m": min(g)}
    await r.abre({**RAPIDO, "ajedrez-camino": {"v": 2, "a": 1, "p": {"trampas-dama": hecho([3, 2]), "trampas-raras": hecho([2, 3]), "e-castiga": {**hecho([3] * 18), "v": {str(k): 1 for k in range(18)}}}}})
    abierta = "()=>document.querySelector('#trSheet').classList.contains('on')"
    r.anota("iconos-de-lecciones", await r.js("()=>__cm.iconos()"))
    await r.js("()=>__tr.entra()"); await r.ver("trofeo-ganado", "#trSheet.on #trSig"); await r.clic("#trSig"); await r.ver("maestro-sobre", "#trSheet.on #gmRo"); await r.clic("#gmRo"); await r.ver("maestro-nuevo", "#trSheet.on #gmHs")
    await r.clic("#gmHs"); await r.ver("maestro-ficha", "#gmSheet.on #gmJu"); await r.clic("#gmX"); await r.hasta("#trSheet.on .gmla"); await r.clic("#trSig"); await r.ver("trofeo-premio", "#trSheet.on #trPon"); await r.clic("#trPon")
    if await r.js(abierta): r.anota("trofeo-cierra", ["la ceremonia no se cerró"])
    if (c := await r.js("()=>getComputedStyle(document.documentElement).getPropertyValue('--dk').trim()")) != "#b58863": r.anota("trofeo-tablero", ["el tablero ganado no se puso: " + c])
    await r.js("()=>__tr.entra()"); await r.espera(300)
    if await r.js(abierta): r.anota("trofeo-otra-vez", ["la ceremonia salió dos veces por lo mismo"])
    await r.entra("bEst"); await r.clic('#cmTab [data-v="tro"]')
    await r.ver("trofeos-mosaico", "#cmSheet .trmo .on")
    r.anota("trofeos-todos", await r.js("()=>{const m=[],g=document.querySelector('.trmo'),b=[...g.children];if(b.length!==142)m.push('hay '+b.length+' de 142');if(g.scrollHeight>g.clientHeight+1)m.push('no caben');if(!g.querySelector('.on'))m.push('no se ven los ganados');return m}"))
    await r.clic('#cmSheet .trmo [data-tr="seguras"]'); await r.ver("trofeo-por-ganar", "#trSheet.on #trX"); await r.clic("#trX")
    await r.clic("#cmSheet .trco"); await r.ver("trofeo-copa", "#trSheet.on #trX"); await r.clic("#trX")
    await r.clic('#cmTab [data-v="alb"]'); await r.ver("maestros-album", "#cmSheet .gmmo .gms.on"); await r.clic("#cmSheet .gms.no"); await r.ver("maestro-por-ganar", "#gmSheet.on .gmfa"); await r.clic("#gmOk"); await r.hasta("#cmSheet .gmmo");
    # los cinco estados a la vez: puesta, dorada, sobre por abrir, sobre que espera el domingo y por ganar. El sobre se abre desde el álbum y queda pegado
    guarda = await r.js("()=>localStorage['ajedrez-trofeos']"); await r.js("()=>{const t=JSON.parse(localStorage['ajedrez-trofeos']);Object.assign(t,{'gm-morphy':1,'gmv-morphy':1,'gmd-morphy':80,'gm-alekhine':1,'gme-gaprindashvili':1});localStorage.setItem('ajedrez-trofeos',JSON.stringify(t))}")
    await r.clic('#cmTab [data-v="alb"]'); await r.ver("maestros-mosaico", "#cmSheet .gms.nu"); r.anota("maestros-estados", await r.js("()=>['on','or','nu','gan','no'].filter(x=>!document.querySelector('#cmSheet .gms.'+x)).map(x=>'falta el estado '+x)"))
    await r.clic("#cmSheet [data-so]"); await r.clic("#trSheet .gmpk"); await r.hasta("#trSheet.on .gmla"); await r.clic("#trSig"); await r.hasta('#cmSheet .gms.on[data-gr="alekhine"]')
    if await r.js("()=>!!document.querySelector('#cmSheet .gms.nu')"): r.anota("maestros-sobre-abierto", ["el sobre sigue cerrado después de abrirlo"])
    await r.js("g=>localStorage.setItem('ajedrez-trofeos',g)", guarda); await r.clic('#cmTab [data-v="alb"]'); await r.clic('#cmTab [data-v="tro"]'); await r.hasta("#trTabs")
    # las 26 fichas caben y cada una lleva a una lección que existe
    r.anota("maestros-lecciones", await r.js("()=>__gm.les()")); r.anota("maestros-caben", await r.js("async()=>{const m=[],g=localStorage['ajedrez-trofeos'],t=JSON.parse(g);for(const k of __gm.todos())t['gm-'+k]=1;localStorage.setItem('ajedrez-trofeos',JSON.stringify(t));for(const k of __gm.todos()){await __gm.abre(k);const e=document.querySelector('.gmsh'),b=e.getBoundingClientRect();if(e.scrollHeight>e.clientHeight+1||b.top<0||b.bottom>innerHeight+1)m.push('no cabe la ficha de '+k)}localStorage.setItem('ajedrez-trofeos',g);return m}")); await r.clic("#gmX")
    # la partida de cada maestro: las 26 se cargan enteras, terminan en la jugada que dicen y sus textos caben; «Juega como él» acepta la jugada real y vuelve al álbum
    await r.js("()=>__gm.juega('polgar')"); await r.hasta("#gmRe"); await r.ver("maestro-partida", "#sNext")
    r.anota("maestros-partidas", await r.js("async()=>{const m=[],D=await __gm.datos(),w=t=>new Promise(r=>setTimeout(()=>requestAnimationFrame(()=>requestAnimationFrame(r)),t));for(const k of __gm.todos()){const p=D[k];if(!p){m.push('sin partida: '+k);continue}await __gm.juega(k);await w(30);for(const n of Object.keys(p.c).sort((a,b)=>p.c[b].length-p.c[a].length).slice(0,1).concat(p.m.split(' ').length)){__gm.va1(+n);await w(30);if(__gm.st().k!==+n)m.push(k+' no llega a la jugada '+n);const e=document.querySelector('.anab');if(e.scrollHeight>e.clientHeight+2)m.push('no cabe el texto de '+k+' '+n+' por '+(e.scrollHeight-e.clientHeight))}}return m}"))
    await r.js("()=>__gm.juega('polgar',true)"); await r.hasta("#gmVer"); await r.ver("maestro-reto", "#gmVer"); await r.js("()=>__gm.prueba('a6a5')"); await r.js("()=>__gm.prueba('g7g5')"); await r.espera(500)
    if (e := await r.js("()=>__gm.st()"))["k"] != 20 or e["e"] != 1: r.anota("maestro-reto-jugada", [str(e)])
    for u in ("e7f5", "e3c2"): await r.clic("#gmSig"); await r.espera(400); await r.js("u=>__gm.prueba(u)", u); await r.espera(500)
    if (e := await r.js("()=>[__gm.st().fin,JSON.parse(localStorage['ajedrez-trofeos'])['gmj-polgar']]")) != [1, 1]: r.anota("maestro-reto-fin", [str(e)])
    await r.clic("#bAtras"); await r.ver("maestro-vuelve", "#gmSheet.on #gmJu"); await r.clic("#gmX")
    # al volver queda en el Álbum; están los 26 a la vista y todo cabe
    await r.ver("maestro-en-album", '#cmSheet .gms[data-gr="polgar"]'); await r.clic('#cmSheet .gms[data-gr="polgar"]'); await r.hasta("#gmSheet.on #gmJu"); await r.clic("#gmX")
    r.anota("maestros-album-completo", await r.js("()=>{const m=[],L=[...document.querySelectorAll('#cmSheet .gmmo .gms')],h=L.map(e=>e.dataset.gr||e.dataset.so),d=__gm.todos();if(h.join()!==d.join())m.push('en el álbum: '+h);for(const e of L){const b=e.querySelector('b'),i=e.querySelector('img');if(b.scrollWidth>b.clientWidth+1)m.push('nombre cortado: '+b.textContent);if(i&&i.getBoundingClientRect().height<32)m.push('retrato chico: '+b.textContent)}const g=document.querySelector('.gmmo'),z=document.querySelector('.gmst');if(g.scrollHeight>g.clientHeight+1||z.scrollHeight>z.clientHeight+1)m.push('no cabe el álbum');return m}"))
    # el maestro de la semana y «Estudia su partida»: igual, otra buena, dos fallos y verla; al terminar, lámina dorada
    await r.js("()=>__gm.juega('polgar','ad')"); await r.hasta("#gmAdV"); await r.ver("maestro-adivina", "#gmAdV:not(:disabled)")
    r.anota("maestro-adivina-puntos", await r.js("async()=>{const w=t=>new Promise(r=>setTimeout(()=>requestAnimationFrame(()=>requestAnimationFrame(r)),t)),A=()=>__gm.ad(),m=A().m,[n0,g]=A().g,p=[];for(let i=0;i<g.length;i++){for(let q=0;q<80&&!(A().q&&A().i===i);q++)await w(50);const a=A().pts,u=m[n0+2*i-1],o=g[i].split(' ')[0],malo=()=>__gm.mal([u,...g[i].split(' ')]);if(i===1&&o)__gm.prueba(o);else if(i===2){__gm.prueba(malo());__gm.prueba(malo())}else if(i===3)document.querySelector('#gmAdV').click();else __gm.prueba(u);p.push(A().pts-a)}await w(200);const v=JSON.parse(localStorage['ajedrez-trofeos']),e=[3,2,0,0,...Array(g.length-4).fill(3)],x=Math.round(100*(3*g.length-7)/(3*g.length));return p.join()===e.join()&&A().fin&&v['gmd-polgar']===x?[]:[p.join()+' '+v['gmd-polgar']+' debía ser '+x]}"))
    await r.ver("maestro-adivina-fin", "#gmAdA"); await r.clic("#gmAdA"); await r.hasta("#gmSheet.on #gmAd"); await r.clic("#gmX"); await r.ver("maestro-dorado", "#cmSheet .gms.or")
    r.anota("maestros-domingos", await r.js("()=>__gm.domingos()"))
    await r.clic('#cmSheet .gms[data-gr="polgar"]'); await r.clic("#gmPa"); await r.hasta("#gmRe"); await r.clic("#bAtras"); await r.hasta("#gmSheet.on"); await r.clic("#gmX"); await r.hasta("#cmSheet .gmmo"); await r.clic('#cmTab [data-v="tro"]'); await r.hasta("#trTabs")
    await r.clic("#trTabs"); await r.ver("trofeos-tableros", '#cmSheet [data-tab="nogal"].on'); await r.clic("#cmX"); await r.hasta("#trTabs")
    await r.js("()=>__tr.vid('pensar')"); await r.ver("trofeo-videoclase", "#trSheet.on #trJuega"); await r.clic("#trX")
    # jugado de verdad hasta el final: el otro reto de la lección sube el trofeo de plata a oro
    await r.js("()=>{const c=__cm.f.cmGet();c.p['trampas-dama'].g=[3,3];c.p['trampas-dama'].m=3;__cm.f.cmPut(c);document.querySelector('#cmSheet').classList.remove('on');__cm.reto('trampas-raras')}"); await r.espera(900)
    await r.js("()=>{__cm.pzErr(0);__cm.pzFin()}"); await r.hasta("#trSheet.on .m3", 6000); await r.ver("trofeo-sube-a-oro", "#trSheet.on #trSig"); await r.clic("#trSig"); await r.hasta("#trPon"); await r.clic("#trSheet [data-cab]"); await r.hasta("#home.on [data-go]")
async def t_refuerzo(r):
    """Refuerzo con calendario y puntos (DISENO.md 5.4t): un fallo vuelve a 1, 3, 7 y 21 días y sale; da puntos una vez; el domingo hay reto."""
    ya = time.time() * 1000; pto = lambda n: {f"2020-01-01|{i}": 10 for i in range(n)}
    await r.abre({**RAPIDO, "ajedrez-trofeos": {}, "ajedrez-refuerzo": {"h": pto(29)}, "ajedrez-camino": {"v": 2, "a": 1, "p": {**{i: {"r": 0, "f": 1, "t": ya - 3 * DIA} for i in ("trampas-raras", "ahogado", "mate-coz", "pasillo", "lucena", "descubierto")}, "clavada": {"ok": 1, "r": 0, "f": 0, "t": ya - 5 * DIA, "due": ya - DIA}}}})
    igual = lambda n, hay, debe: r.anota("refuerzo-" + n, [] if hay == debe else [f"quedó {hay} y debía ser {debe}"])
    n = [0]
    async def lichess(q):
        n[0] += 1; await q.fulfill(json={"puzzles": [{"game": {"pgn": "e4 e5 Qh5 Nc6 Bc4 Nf6"}, "puzzle": {"id": f"p{n[0]}x{i}", "rating": 1450, "plays": 9, "solution": ["h5f7"], "themes": ["mate"]}} for i in range(12)]})
    await r.pg.route("**/lichess.org/api/puzzle/**", lichess)
    await r.entra("bEst"); await r.clic('#cmTab [data-v="ref"]'); await r.ver("refuerzo", "#cmSheet .rfg:not(:disabled)")
    p = await r.js("()=>{const p=__rf.plan();return[p.V.length,p.L.length,p.sem[p.i0]]}"); igual("cupo", p, [1, 4, 5])
    pierde = "e=>{__cm.pzErr(e);__cm.pzFin()}"; item = "()=>{const x=__rf.get().i['trampas-raras'];return[x.b,x.due]}"
    va = "()=>{document.querySelector('#cmSheet').classList.remove('on');__rf.go('trampas-raras')}"
    await r.js(va); await r.espera(900); await r.ver("refuerzo-jugando", "#pzHint"); await r.clic("#bAtras"); await r.hasta("#cmSheet.on .rfc"); await r.js(va); await r.espera(900)
    await r.js(pierde, 0); await r.ver("refuerzo-puntos", "#trSheet.on .trpt"); igual("vuelta-1", await r.js(item), [1, await r.js("()=>__rf.dia(3)")])
    await r.clic("#trSig"); await r.ver("refuerzo-piezas", "#trSheet.on #trPonZ"); await r.clic("#trPonZ"); igual("piezas", await r.js("()=>getComputedStyle(document.documentElement).getPropertyValue('--pb').trim()"), "#6b4527")
    for e, debe in ((1, [2, 7]), (0, [3, 21]), (2, [0, 1])):
        await r.js(va); await r.espera(900); await r.js(pierde, e); await r.hasta("#trSheet.on .trpt"); await r.clic("#trX"); igual(f"con-{e}", await r.js(item), [debe[0], await r.js("n=>__rf.dia(n)", debe[1])])
    igual("sin-inflar", await r.js("()=>__rf.plan().pts"), 10)
    # la cuarta vuelta lo saca, y no vuelve sin fallos nuevos
    await r.js("()=>{const s=__rf.get();s.i['trampas-raras'].b=3;localStorage.setItem('ajedrez-refuerzo',JSON.stringify(s))}"); await r.js(va); await r.espera(900); await r.js(pierde, 0); await r.hasta("#trSheet.on .trpt"); await r.clic("#trX")
    igual("sale", await r.js("()=>[!!__rf.get().i['trampas-raras'].out,__rf.plan().L.some(x=>x.id==='trampas-raras')]"), [True, False])
    # el reto del domingo: diez ejercicios; se guarda uno por uno
    await r.js("()=>{Date.prototype.getDay=()=>0;return __rf.abre()}"); await r.ver("refuerzo-domingo", "#cmSheet .rfc"); await r.js("()=>{document.querySelector('#cmSheet').classList.remove('on');__rf.go('dom')}")
    for i in range(10):
        await r.hasta("#pzHint", 8000); await r.js(pierde, i % 2)
        if i < 9: await r.js("()=>document.querySelector('#pzNext').click()"); await r.espera(250)
    await r.hasta("#trSheet.on .trpt"); igual("domingo-puntos", await r.js("()=>Object.entries(__rf.get().h).filter(([k])=>k.includes('|dom')).reduce((a,[,x])=>a+x,0)"), 75); await r.ver("refuerzo-domingo-fin", "#trSheet.on .trpt"); await r.clic("#trSheet [data-cab]"); await r.hasta("#home.on [data-go]")
    await r.entra("bEst"); await r.clic('#cmTab [data-v="tro"]'); await r.clic("#trTabs"); await r.clic('#cmPrm [data-v="pie"]'); await r.ver("premios-piezas", '#cmSheet [data-pie="marfil"].on')
async def t_version_nueva(r):
    await r.abre(); await r.entra("bReset"); await r.pg.route("**/version.txt*", lambda q: q.fulfill(body="9999"))
    await r.js("()=>document.dispatchEvent(new Event('visibilitychange'))"); await r.ver("version-nueva", ".updbar")

async def t_video_del_dia(r):
    # la ventana sale cada vez que se entra mientras quede una videoclase sin ver, una vez por entrada; lleva a El Ascenso con esa lección a la vista
    abrir = "()=>{window.__sinVd=false;__vd.entra();sessionStorage.setItem('vd',1);localStorage.removeItem('ajedrez-videodia');return __vd.ya()}"
    await r.abre(); await r.js(abrir); await r.ver("video-del-dia", "#vdSheet.on #vdVer")
    await r.clic("#vdVer"); await r.ver("video-del-dia-ascenso", "#cmSheet.on .cml.nueva"); await r.clic("#cmX"); await r.hasta("#home.on [data-go]")
    await r.js("()=>__vd.ya()"); await r.espera(500)
    if await r.js("()=>document.querySelector('#vdSheet').classList.contains('on')"): r.anota("video-del-dia-otra-vez", ["la ventana salió dos veces sin volver a entrar"])
    await r.clic("#hEst"); await r.js("()=>localStorage.setItem('ajedrez-video',JSON.stringify(Object.fromEntries(['pensar','seguras','colle'].map(k=>[k,272]))))"); await r.js(abrir); await r.ver("video-del-dia-suave", "#vdSheet.on #vdNo")
    await r.clic("#vdNo"); await r.hasta("#home.on [data-go]")
    await r.pg.reload(); await r.js(MIRA); await r.hasta("#vdSheet.on #vdX", 9000); await r.clic("#vdX")
    # todas vistas: ofrece el reto que falta
    await r.js("async()=>{const L=await LECCION.lista();localStorage.setItem('ajedrez-animadas',JSON.stringify(Object.fromEntries(L.map(x=>[x.id,2]))))}"); await r.js(abrir); await r.ver("video-del-dia-vistas", "#vdSheet.on #vdVer")
    # el reto pendiente, en cambio, sale una vez al día
    await r.clic("#vdNo"); await r.pg.reload(); await r.js(MIRA); await r.espera(4500)
    if await r.js("()=>document.querySelector('#vdSheet').classList.contains('on')"): r.anota("video-del-dia-vistas-otra-vez", ["con todas vistas, la ventana volvió a salir el mismo día"])
    await r.js(abrir); await r.hasta("#vdSheet.on #vdNo")  # al día siguiente sí

TRAMOS = {k[2:].replace("_", "-"): f for k, f in list(globals().items()) if k.startswith("t_")}
ANALISIS = {"datos": None, "llave": None}

async def corre(nav, puerto, tam, tema, tramo, cap, fila):
    async with fila:
        r = Rec(nav, puerto, tam, tema, tramo, cap)
        try: await asyncio.wait_for(TRAMOS[tramo](r), 420)
        except Exception as e:
            motivo = str(e) if isinstance(e, Falla) else "tardó más de 7 minutos" if isinstance(e, asyncio.TimeoutError) else f"{type(e).__name__}: {str(e).splitlines()[0] if str(e) else ''}"
            r.anota(f"{tramo}: el recorrido se cortó después de «{r.ult}»", [motivo])
            with contextlib.suppress(Exception): await r.foto(tramo + "-cortado")
        if r.errs: r.anota(f"{tramo}: errores de la página", sorted(set(r.errs))[:4])
        await r.cierra(); return r

async def main():
    a = sys.argv[1:]; tams = [x for x in a if x in TAM] or list(TAM); temas = [x for x in a if x in ("claro", "oscuro")] or ["claro", "oscuro"]; tramos = [x for x in a if x in TRAMOS] or list(TRAMOS)
    raro = [x for x in a if x not in TAM and x not in TRAMOS and x not in ("claro", "oscuro") and "/" not in x]
    if raro: sys.exit(f"No conozco {', '.join(raro)}. Tamaños: {', '.join(TAM)}. Tramos: {', '.join(TRAMOS)}")
    cap = next((x for x in a if "/" in x), None)
    if cap: os.makedirs(cap, exist_ok=True)
    ANALISIS["llave"] = asyncio.Lock(); fila = asyncio.Semaphore(int(os.environ.get("A_LA_VEZ", 4))); t0 = time.monotonic()
    with socket.socket() as s: s.bind(("", 0)); puerto = s.getsockname()[1]
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(puerto)], cwd=AQUI, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            nav = await p.chromium.launch(executable_path=os.environ.get("CHROME") or None)
            rs = await asyncio.gather(*[corre(nav, puerto, t, c, x, cap, fila) for t in tams for c in temas for x in tramos])
            malas = [m for r in rs for m in r.malas]
            if len(tramos) == len(TRAMOS):  # recorrido completo: nada de la app puede quedar sin visitar
                r = Rec(nav, puerto, tams[0], temas[0], "", None); await r.abre()
                todas = set(await r.js("s=>[...document.querySelectorAll(s)].map(e=>'#'+e.id)", CAPAS)); puertas = set(await r.js("s=>[...document.querySelectorAll(s)].map(%s)" % NOMBRE, ENTRADAS)); await r.cierra()
                faltan = sorted(todas - set().union(*[r.vistas for r in rs])) + sorted(puertas - set().union(*[r.tocadas for r in rs]))
                if faltan: malas.append(("todas", "sin revisar", ["la auditoría no visita: " + ", ".join(faltan) + ". Agrégalo a un tramo"]))
            await nav.close()
    finally: srv.kill()
    def lista(m):
        junto = {}
        for tag, nombre, o in m:
            for x in o: junto.setdefault((nombre, re.sub(r"\d+", "#", x)), (x, []))[1].append(tag)
        return [f"- {nombre}: {x} ({', '.join(t)})" for (nombre, _), (x, t) in junto.items()]
    n = sum(r.n for r in rs); pend = [m for r in rs for m in r.pend]; peor = lista(malas); leve = lista(pend)
    cab = f"{n} revisiones en {time.monotonic() - t0:.0f} s. " + (f"FALLA: {len(malas)} pantallas con problemas" if malas else "Todo OK") + (f" · {len(pend)} con detalles pendientes" if pend else "")
    print("\n".join(["", cab, *peor, *(["", "Pendientes que ya se conocían (no hacen fallar):", *leve] if leve else [])]))
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        limpio = lambda L: "\n".join(x.replace("<", "&lt;") for x in L)
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf8") as f:
            f.write(f"### {'❌' if malas else '✅'} {', '.join(tams)}\n{cab}\n\n{limpio(peor)}\n" + (f"\n<details><summary>Pendientes que ya se conocían</summary>\n\n{limpio(leve)}\n</details>\n" if leve else ""))
    sys.exit(1 if malas else 0)
if __name__ == "__main__": asyncio.run(main())
