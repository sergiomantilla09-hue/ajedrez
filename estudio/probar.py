# Prueba de "Estudio y recree" (DISENO 5.4o): juega TODOS los patrones tocando el tablero, como lo haría una persona, y revisa que:
#   cada lección abre, el rival sigue la variante, el patrón queda marcado, una jugada equivocada no se acepta y "Seguir jugando" llama al motor.
# Uso: python3 estudio/probar.py [carpeta de capturas]   · CHROME=ruta si el navegador no está en su sitio
import asyncio, json, os, socket, subprocess, sys, time
from playwright.async_api import async_playwright
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CAP = sys.argv[1] if len(sys.argv) > 1 else None
DATOS = json.load(open(RAIZ + "/estudios.json"))
async def pagina(nav, puerto, errs, w=390, h=844, **k):
    c = await nav.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce", service_workers="block", **k); pg = await c.new_page()
    pg.on("pageerror", lambda e: errs.append(str(e)))
    await pg.route("**/*", lambda r: r.continue_() if "localhost" in r.request.url or r.request.url.startswith(("blob:", "data:")) else r.abort())
    await pg.add_init_script("localStorage.setItem('ajedrez-voz','\"none\"')")
    await pg.goto(f"http://localhost:{puerto}/index.html"); await pg.wait_for_timeout(600)
    await pg.evaluate("document.getElementById('home').classList.remove('on')"); return pg
async def tocar(pg, u):
    for q in (u[:2], u[2:4]):
        p = await pg.evaluate("q=>{const b=document.querySelector('#board').getBoundingClientRect(),f=document.querySelector('.sq i.f').textContent==='h',x='abcdefgh'.indexOf(q[0]),y=8-+q[1],k=b.width/8;return[b.left+((f?7-x:x)+.5)*k,b.top+((f?7-y:y)+.5)*k]}", q)
        await pg.mouse.click(*p); await pg.wait_for_timeout(60)
async def jugar(pg, L, j, mal):
    nombre = f'{L["id"]}/{L["l"][j]["n"]}'; await pg.evaluate("([a,b])=>__est.play(a,b)", [L["id"], j]); yo = L["c"] == "w"
    for _ in range(400):
        s = await pg.evaluate("__est.st()")
        if s["done"]: break
        u = await pg.evaluate("__est.next()")
        if s["w"] == yo and u: await tocar(pg, u)
        await pg.wait_for_timeout(80)
    v = await pg.evaluate("id=>JSON.parse(localStorage.getItem('ajedrez-estudio')||'{}')[id]||[]", L["id"])
    if not s["done"] or j not in v: mal.append(nombre + " no terminó: " + json.dumps(s))
async def main():
    with socket.socket() as s: s.bind(("", 0)); puerto = s.getsockname()[1]
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(puerto)], cwd=RAIZ, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(.6)
    mal, errs = [], []
    try:
        async with async_playwright() as p:
            nav = await p.chromium.launch(executable_path=os.environ.get("CHROME") or None)
            async def tanda(L, js):
                pg = await pagina(nav, puerto, errs)
                for j in js: await jugar(pg, L, j, mal)
                if CAP: await pg.screenshot(path=f'{CAP}/patron-{L["id"]}-{js[-1]}.png')
                await pg.context.close()
            async def detalles():
                pg = await pagina(nav, puerto, errs); await pg.evaluate("__est.play('ulvestad',0)")
                for _ in range(300):
                    s = await pg.evaluate("__est.st()")
                    if s["n"] == 9: break
                    u = await pg.evaluate("__est.next()")
                    if not s["w"] and u: await tocar(pg, u)
                    await pg.wait_for_timeout(80)
                await tocar(pg, "f6d5"); await pg.wait_for_timeout(200); s = await pg.evaluate("__est.st()")
                if s["n"] != 9 or "novato" not in s["est"]["msg"]: mal.append("aceptó el error de novato")
                await pg.evaluate("__est.play('ulvestad',3)"); await jugar(pg, DATOS[0], 2, mal); n = (await pg.evaluate("__est.st()"))["n"]
                await pg.click("#esSeg"); await pg.wait_for_timeout(5000)
                if (await pg.evaluate("__est.st()"))["n"] != n + 1: mal.append("Seguir jugando: el motor no respondió")
                vistos = set()
                for _ in range(8): await pg.evaluate("__est.play('ulvestad')"); vistos.add((await pg.evaluate("__est.st()"))["est"]["j"])
                if len(vistos) < 8: mal.append(f"al azar repite antes de pasar por todos: {vistos}")
                await pg.reload(); await pg.wait_for_timeout(1200)
                if (await pg.evaluate("__est.st()"))["mode"] != "est": mal.append("no sigue donde iba al volver a abrir")
                await pg.context.close()
            await asyncio.gather(detalles(), *[tanda(L, list(range(len(L["l"])))[k::2]) for L in DATOS for k in (0, 1)]); await nav.close()
    finally: srv.kill()
    print("patrones:", sum(len(L["l"]) for L in DATOS), "| fallos:", mal or "ninguno", "| errores de la página:", errs[:4] or "ninguno"); sys.exit(1 if mal or errs else 0)
asyncio.run(main())
