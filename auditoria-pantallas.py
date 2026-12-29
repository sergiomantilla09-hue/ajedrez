# Recorre TODAS las pantallas y ventanas de la app y revisa las reglas de DISENO.md en cada una:
#   desliza · cortado (botón por debajo del borde) · texto (que se sale de su botón o caja) · emoji (dibujo realista)
#   · encima (botones montados) · chico (botón de menos de 30 px)
# Uso: python3 auditoria-pantallas.py [tamaño] [claro|oscuro] [carpeta de capturas]
#   tamaño: iphone (390x844 con las barras del iPhone) · se · mini · max · pc   (por defecto, todos)
import asyncio, subprocess, time, sys, os, json, socket
from playwright.async_api import async_playwright
AQUI = os.path.dirname(os.path.abspath(__file__))
# (ancho, alto, borde de arriba, borde de abajo): la app instalada usa toda la pantalla y respeta esos bordes
TAM = {"iphone": (390, 844, 47, 34), "se": (375, 667, 20, 0), "mini": (375, 812, 50, 34), "max": (430, 932, 59, 34), "pc": (1440, 900, 0, 0)}
FUENTE = os.environ.get("MANROPE")  # .woff2 de Manrope si no hay internet (sin ella los anchos no son los reales)
PGN = '[White "Sergio"]\n[Black "Rival con nombre largo"]\n[WhiteElo "1180"]\n[BlackElo "1204"]\n[Result "0-1"]\n\n1. e4 e5 2. Nf3 Nc6 3. Bc4 Nd4 4. Nxe5 Qg5 5. Nxf7 Qxg2 6. Rf1 Qxe4+ 7. Be2 Nf3# 0-1'
REVISA = r"""()=>{
const out=[],H=innerHeight,W=innerWidth,n=e=>(e.id?'#'+e.id:e.tagName.toLowerCase()+'.'+[...e.classList].slice(0,2).join('.'))+' "'+(e.innerText||'').trim().replace(/\s+/g,' ').slice(0,22)+'"';
const vis=e=>{let o=1,p=e;while(p&&p.nodeType===1){const c=getComputedStyle(p);if(c.display==='none'||c.visibility==='hidden')return false;o*=+c.opacity;p=p.parentElement}return o>.15};
const capas=[...document.querySelectorAll('.home.on,.rev.on,.sheet.on,.surp.on')].filter(vis),alto=capas.sort((a,b)=>(+getComputedStyle(b).zIndex||0)-(+getComputedStyle(a).zIndex||0))[0];
const raiz=alto||(document.body.classList.contains('menu')?document.querySelector('.tabs'):document.body);
const todo=[...raiz.querySelectorAll('*')].filter(e=>{if(!alto&&raiz===document.body&&e.closest('.home,.rev,.sheet,.surp,.tabs,.wait,.toast'))return false;const r=e.getBoundingClientRect();return r.width>3&&r.height>3&&vis(e)});
for(const e of todo){const c=getComputedStyle(e);
  if(!e.matches('.pl')&&/(auto|scroll)/.test(c.overflowY)&&e.scrollHeight>e.clientHeight+3)out.push('desliza '+n(e)+' '+e.scrollHeight+'>'+e.clientHeight);
  if(c.overflowY==='hidden'&&e.closest('.dock,.sh,.rv2')&&!e.closest('svg,.pl,.board,.bar,.pbar')&&e.scrollHeight>e.clientHeight+4&&c.webkitLineClamp==='none'&&!/ellipsis/.test(c.textOverflow))out.push('escondido '+n(e)+' '+e.scrollHeight+'>'+e.clientHeight)}
const bt=todo.filter(e=>e.matches('button,.btn,input:not([hidden]),select,[role=button]')&&!e.closest('.pl'));
for(const e of bt){const r=e.getBoundingClientRect();
  if(r.bottom>H+1||r.right>W+1||r.left<-1||r.top<-1)out.push('cortado '+n(e));
  let p=e.parentElement;while(p&&p!==raiz.parentElement){const c=getComputedStyle(p);if(/(hidden|auto|scroll|clip)/.test(c.overflowY)){const q=p.getBoundingClientRect();if(r.bottom>q.bottom+2||r.top<q.top-2){out.push('cortado '+n(e)+' por '+n(p).slice(0,14));break}}p=p.parentElement}
  if(!e.matches('.foh')&&(r.height<29||r.width<29))out.push('chico '+n(e)+' '+Math.round(r.width)+'x'+Math.round(r.height));
  if(e.matches('button')){const t=document.createTreeWalker(e,4);let x;while(x=t.nextNode()){if(!x.data.trim())continue;const g=document.createRange();g.selectNodeContents(x);const q=g.getBoundingClientRect(),pe=x.parentElement,pc=getComputedStyle(pe);
    if(q.width&&pc.textOverflow!=='ellipsis'&&pc.webkitLineClamp==='none'&&(q.right>r.right-2||q.left<r.left+2||q.bottom>r.bottom+2||q.top<r.top-2))out.push('texto se sale '+n(e)+' '+Math.round(q.width)+' en '+Math.round(r.width))}}}
for(let i=0;i<bt.length;i++)for(let j=i+1;j<bt.length;j++){const a=bt[i],b=bt[j];if(a.contains(b)||b.contains(a)||a.closest('.foimg')||b.closest('.foimg'))continue;const p=a.getBoundingClientRect(),q=b.getBoundingClientRect(),w=Math.min(p.right,q.right)-Math.max(p.left,q.left),h=Math.min(p.bottom,q.bottom)-Math.max(p.top,q.top);if(w>2&&h>2)out.push('encima '+n(a)+' y '+n(b))}
const EM=/[\u{1F000}-\u{1FAFF}\u2600-\u26FF\u2700-\u2712\u2714\u2716-\u27BF\u23E9-\u23FA\u25B6\u25C0\u2B00-\u2BFF\uFE0F\u21BA\u21C5\u26F6]/u,tw=document.createTreeWalker(raiz,4);let x;
while(x=tw.nextNode())if(EM.test(x.data)&&!x.parentElement.closest('script,style,template,.hbg,.spk')&&vis(x.parentElement)&&(alto||raiz!==document.body||!x.parentElement.closest('.home,.rev,.sheet,.surp,.tabs')))out.push('emoji "'+x.data.trim().slice(0,24)+'"');
const bo=document.querySelector('.board').getBoundingClientRect();if(!alto&&vis(document.querySelector('.stage'))&&W<900&&bo.width<Math.min(W-46,620)-2)out.push('tablero chico '+Math.round(bo.width));
for(const e of todo)if(e.matches('.a3'))out.push('letra al mínimo '+n(e));
if(document.documentElement.scrollHeight>H+2&&!alto)out.push('desliza la página');
return [...new Set(out)]}"""

async def recorre(nav, puerto, tam, tema, cap):
    W, H, sa, sb = TAM[tam]; mal = 0; tag = f"{tam}-{tema}"
    ctx = await nav.new_context(viewport={"width": W, "height": H}, device_scale_factor=1, color_scheme={"claro": "light", "oscuro": "dark"}[tema], has_touch=tam != "pc", reduced_motion="reduce", service_workers="block")
    pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    cdp = await ctx.new_cdp_session(pg)
    await cdp.send("Emulation.setSafeAreaInsetsOverride", {"insets": {"top": sa, "bottom": sb}})
    if FUENTE:
        await pg.route("**/fonts.googleapis.com/**", lambda r: r.fulfill(content_type="text/css", body="@font-face{font-family:Manrope;font-weight:200 800;src:url(https://fonts.gstatic.com/m.woff2) format('woff2')}"))
        await pg.route("**/fonts.gstatic.com/**", lambda r: r.fulfill(path=FUENTE, content_type="font/woff2", headers={"Access-Control-Allow-Origin": "*"}))
    for u in ("huggingface.co", "lichess.org"): await pg.route(f"**/{u}/**", lambda r: r.abort())
    # partidas de chess.com de mentira, para revisar la lista
    juego = {"white": {"username": "Sergiomantilla", "result": "win"}, "black": {"username": "UnRivalConNombreLargo", "result": "resigned"}, "end_time": 1766000000, "time_class": "rapid", "pgn": PGN}
    async def chess(r):
        await r.fulfill(json={"archives": ["https://api.chess.com/pub/player/x/games/2026/12"]} if r.request.url.endswith("archives") else {"games": [juego] * 12})
    await pg.route("**/api.chess.com/**", chess)
    pg.on("dialog", lambda d: asyncio.ensure_future(d.accept(d.default_value or "")))
    async def ver(nombre, ms=450):
        nonlocal mal
        await pg.wait_for_timeout(ms); o = await pg.evaluate(REVISA)
        # excepción de DISENO.md 1.1: en pantallas de menos de 700 px de alto lo de debajo del tablero puede deslizar
        if H < 700: o = [x for x in o if not x.startswith(("desliza", "cortado", "encima", "letra", "escondido"))]
        mal += bool(o)
        print(f"[{tag}] {nombre}: " + ("OK" if not o else " | ".join(o)), flush=True)
        if cap: await pg.screenshot(path=f"{cap}/{tag}-{nombre}.png")
    js = pg.evaluate
    async def clic(sel): await js("s=>{const e=document.querySelector(s);if(!e)throw new Error('falta '+s);e.click()}", sel)
    hay = lambda sel: js("s=>!!document.querySelector(s)", sel)
    async def ir(id, ms=500):
        await js("()=>{document.querySelectorAll('.sheet.on').forEach(e=>e.classList.remove('on'));document.body.classList.remove('menu')}"); await clic("#" + id); await pg.wait_for_timeout(ms)
    async def mover(a, b):
        for q in (a, b):
            p = await js("q=>{const b=document.querySelector('#board').getBoundingClientRect(),f=document.querySelector('.sq i.f').textContent==='h',x='abcdefgh'.indexOf(q[0]),y=8-+q[1],k=b.width/8;return[b.left+((f?7-x:x)+.5)*k,b.top+((f?7-y:y)+.5)*k]}", q)
            await pg.mouse.click(*p); await pg.wait_for_timeout(120)

    await pg.goto(f"http://localhost:{puerto}/index.html"); await pg.wait_for_timeout(900)
    await ver("01-inicio")
    await clic("#home [data-go=bReset]"); await ver("02-jugar", 900)
    await clic("#bMenu"); await ver("03-menu"); await clic("#scrim")
    await clic('#rivSeg [data-v="b"]'); await mover("e2", "e4"); await ver("04-jugar-maquina", 3500)
    # hoja Partida, reloj, rendirse y tarjeta del final (DISENO.md 5.6 a 5.8)
    await clic("#aPar"); await ver("04b-hoja-partida"); await clic('[data-v="15+10"]'); await clic("#prX"); await ver("04c-reloj")
    await clic("#aPar"); await clic("#parRen"); await ver("04d-rendirse"); await clic("#prSi"); await ver("04e-final-con-reloj", 2600)
    await js("()=>{const s=window.__fin.S();s.fin={t:'tiempotab',g:null}}"); await clic("#bFlip"); await ver("04f-final-largo"); await clic("#bFlip")
    await clic("#aPar" if await hay("#aPar") else "#finPgn"); await clic('[data-v="no"]'); await clic("#prX"); await clic("#finNew"); await ver("04g-otra-partida")
    await mover("e2", "e4"); await pg.wait_for_timeout(3000)
    await clic("#bMic"); await ver("05-jugar-voz"); await clic("#bMic")
    await clic("#aSaved"); await ver("06-guardadas-vacio"); await clic("#gdClose")
    await js("""()=>{const L=[];for(let i=0;i<17;i++)L.push({id:1000+i,n:i%3?'Partida contra el primo '+i:'Final de torres del libro que me regalaron',start:'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq',moves:i%3?['e2e4','e7e5']:[],flip:false,d:'2026-12-20T10:00:00Z',k:i%3?'game':'pos'});localStorage.setItem('ajedrez-guardadas',JSON.stringify(L))}""")
    await clic("#aSaved"); await ver("07-guardadas"); await clic(".gdx"); await ver("07b-borrar"); await clic("#prNo"); await clic("#gdClose")
    await clic("#aSave"); await ver("07c-guardar"); await clic("#prNo")
    await clic("#aEdit"); await ver("08-editor"); await clic('.edp[data-t="m"]'); await ver("09-editor-mover")
    await clic('.edp[data-t="Q"]'); await clic("#edClear"); await clic('.edp[data-t="x"]'); await mover("e1", "a4"); await ver("10-editor-aviso")
    await clic("#edInit"); await clic("#edGo"); await pg.wait_for_timeout(300)
    # foto: se usa un tablero dibujado por la propia app
    await clic("#aFoto"); await ver("11-foto-elegir")
    foto = await pg.locator("#board").screenshot() if False else None
    if os.path.exists(AQUI + "/foto/prueba.png"):
        await pg.set_input_files("#foGal", AQUI + "/foto/prueba.png")
        await pg.wait_for_selector(".fotr", timeout=40000); await ver("12-foto-quien-mueve")
        await clic('[data-f="w"]'); await ver("13-foto-lista"); await clic('[data-f="fix"]'); await ver("14-foto-esquinas")
        await clic('[data-f="read"]'); await pg.wait_for_selector(".fotr", timeout=40000); await clic('[data-f="w"]')
        await clic('[data-f="edit"]'); await ver("15-foto-corregir"); await clic("#edGo"); await pg.wait_for_timeout(300)
        await clic('[data-f="w"]'); await clic('[data-f="play"]'); await ver("16-jugar-desde-foto", 2600)
        await clic("#aBoard"); await ver("17-posicion-pensando", 60); await pg.wait_for_selector("[data-po]", timeout=60000); await ver("18-posicion")
        await clic("#aNext"); await ver("19-posicion-jugada")
    else: await clic('[data-f="x"]')
    await ir("bOp"); await ver("20-aperturas")
    for k in await js("()=>[...document.querySelectorAll('#opG button')].map(b=>b.dataset.g)"):
        await clic(f'#opG [data-g="{k}"]'); await ver("21-aperturas-" + k, 150)
    await pg.fill("#opQ", "sic"); await ver("22-aperturas-buscar", 1500); await pg.fill("#opQ", "zzz"); await ver("23-aperturas-nada"); await pg.fill("#opQ", "")
    await clic("#bRec"); await ver("24-grabar-linea"); await mover("e2", "e4"); await clic("#recSave"); await ver("25-linea-mia", 1800)
    if await hay("#lpw.on"): await clic("#lpClose")
    await ir("bOp"); await clic('#opG [data-g="Mis líneas"]'); await ver("26-mis-lineas"); await clic('#opG [data-g="e5"]'); await pg.wait_for_timeout(300)
    await clic("#list button.op[data-id]"); await ver("27-apertura")
    await clic("#oDemo"); await pg.wait_for_selector("#lpw.on", timeout=90000); await ver("28-tarjeta-idea", 2500)
    for v, t in (("t", "tablero"), ("p", "plan"), ("v", "voz")): await clic(f'#lpTabs [data-v="{v}"]'); await ver("29-tarjeta-" + t)
    await clic("#vzOpen"); await ver("30-voces"); await clic("#vzClose")
    await clic("#lpShow"); await ver("31-explicacion", 2500)
    for i in range(3):
        await clic("#tbNext"); await ver(f"32-explicacion-{i+2}", 1200)
        if not await hay("#tourBar.on"): break
    if await hay("#tourBar.on"): await clic("#tbClose")
    if await hay("#lpw.on"): await clic("#lpClose")
    await ver("33-apertura-completa", 2500)
    await clic("#oStudy"); await ver("34-estudio", 900)
    for v in ("g", "p", "c", "v"):
        if await hay(f'#stTabs [data-v="{v}"]'): await clic(f'#stTabs [data-v="{v}"]'); await ver("35-estudio-" + v)
    if await hay('#stTabs [data-v="j"]'): await clic('#stTabs [data-v="j"]')
    await clic("#sNext"); await ver("36-estudio-jugada"); await clic("#sLast"); await ver("37-estudio-final", 900)
    await ir("bCas"); await ver("38-castigalos"); await clic('[data-cas="0"]'); await ver("39-castigo", 1200)
    n = await js("()=>document.querySelectorAll('[data-cas]').length")
    await clic("#oMic"); await ver("40-castigo-voz"); await clic("#oMic")
    await clic("#oDemo"); await pg.wait_for_selector("#lpw.on", timeout=60000); await ver("41-castigo-tarjeta", 2500); await clic("#lpClose"); await ver("42-castigo-completo", 2500)
    await ir("bCas"); await clic("#bSurpC"); await ver("43-sorpresa", 900); await pg.wait_for_timeout(2300)
    await ir("bEx"); await ver("44-ejercicio", 2600)
    await clic("#pzLvB"); await ver("45-nivel"); await clic("#lvX")
    await clic("#pzHint"); await ver("46-ejercicio-pista", 200); await clic("#pzSol"); await pg.wait_for_timeout(5000); await ver("47-ejercicio-resuelto")
    if await hay("#pzExp"): await clic("#pzExp"); await ver("48-ejercicio-explicado", 2500); await clic("#tbClose")
    await ir("bPlan"); await ver("49-plan-vacio")
    await ir("bAna"); await ver("50-analizar")
    await pg.fill("#pgnIn", PGN); await clic("#aGo"); await ver("51-cual-eres")
    if await hay('[data-me="w"]'): await clic('[data-me="w"]')
    await ver("52-analizando", 700); await pg.wait_for_selector("#rev.on", timeout=240000); await ver("53-resumen", 1500)
    await clic("#rvGo"); await ver("54-analisis-jugada", 800)
    for i in (3, 6, 9, 14):
        await js("i=>document.querySelectorAll('#moves button')[i-1].click()", i); await ver(f"55-analisis-{i}", 700)
    await js("()=>document.querySelectorAll('#moves button')[7].click()"); await pg.wait_for_timeout(400)
    await clic("#aRamas"); await ver("56-analisis-ramas")
    if await hay("[data-br]"): await clic("[data-br]"); await ver("56b-analisis-rama")
    await clic("#aFirst"); await clic("#aFirst"); await pg.wait_for_timeout(300)
    if await hay("#brX"): await clic("#brX")
    await clic("#aFirst"); await ver("57-analisis-inicio")
    await clic("#aGuide"); await ver("58-guiado", 3000); await clic("#tbNext"); await ver("59-guiado-2", 1500)
    if await hay("#tourBar.on"): await clic("#tbClose")
    # más partidas en el historial, para ver el plan lleno
    await js("""()=>{const p=JSON.parse(localStorage.getItem('ajedrez-progreso')),r=JSON.parse(localStorage.getItem('ajedrez-recientes'));const P=[],R=[];for(let i=0;i<9;i++){P.push({...p[0],id:'x'+i,pz:(p[0].pz||[]).map((z,j)=>({...z,id:z.id+'x'+i+j}))});R.push({...r[0],id:'x'+i})}
      localStorage.setItem('ajedrez-progreso',JSON.stringify(P));localStorage.setItem('ajedrez-recientes',JSON.stringify(R.slice(0,8)))}""")
    await ir("bPlan"); await ver("60-plan")
    if await hay('#panel [data-go="tr"]'):
        await clic('#panel [data-go="tr"]'); await ver("61-corrige", 1500); await clic("#tSol"); await ver("62-corrige-resuelto", 3000)
    await ir("bAna"); await clic('#anTab [data-v="rec"]'); await ver("63-analizar-recientes")
    await clic('#anTab [data-v="chess"]'); await js("()=>{document.querySelector('#cUser').value='Sergiomantilla'}"); await clic("#cFind"); await ver("64-analizar-chesscom", 1200)
    await js("()=>document.querySelector('.logo').click()"); await ver("65-inicio-otra-vez")
    if errs: mal += 1; print(f"[{tag}] errores de la página:", errs[:4])
    print(f"[{tag}] pantallas con problemas: {mal}", flush=True); await ctx.close(); return mal

async def main():
    a = sys.argv[1:]; tams = [x for x in a if x in TAM] or list(TAM); temas = [x for x in a if x in ("claro", "oscuro")] or ["claro", "oscuro"]
    cap = next((x for x in a if "/" in x), None)
    if cap: os.makedirs(cap, exist_ok=True)
    with socket.socket() as s: s.bind(("", 0)); puerto = s.getsockname()[1]
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(puerto)], cwd=AQUI, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            nav = await p.chromium.launch(executable_path=os.environ.get("CHROME") or None)
            mal = 0
            for t in tams:
                for c in temas: mal += await recorre(nav, puerto, t, c, cap)
            await nav.close()
    finally: srv.kill()
    sys.exit(1 if mal else 0)
asyncio.run(main())
