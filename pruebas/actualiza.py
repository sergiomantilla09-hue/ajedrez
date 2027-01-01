# Una persona que ya tenía la versión anterior entra con la nueva publicada: la primera vez debe ver la videoclase nueva.
# python3 pruebas/actualiza.py CARPETA_VIEJA [CARPETA_NUEVA]   (sirve una y luego la otra en la misma dirección)
import asyncio,http.server,os,sys,threading,time
from playwright.async_api import async_playwright
DIR=[sys.argv[1]];LENTO=[0];NUEVA=sys.argv[2] if len(sys.argv)>2 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,p):
        s.directory=DIR[0];return super().translate_path(p)
    def do_GET(s):
        if LENTO[0] and '/ascenso/' in s.path:time.sleep(LENTO[0])# red de celular: el trabajador nuevo tarda en instalarse
        super().do_GET()
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),H);threading.Thread(target=srv.serve_forever,daemon=True).start();U=f"http://localhost:{srv.server_port}/index.html"
# en localhost la app no registra el trabajador (solo con https): se registra aquí
REG="()=>navigator.serviceWorker.register('sw.js').then(()=>navigator.serviceWorker.ready).then(async()=>{for(let i=0;i<100&&!navigator.serviceWorker.controller;i++)await new Promise(r=>setTimeout(r,100));return!!navigator.serviceWorker.controller})"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=os.environ.get("CHROME"),args=["--no-sandbox"]);c=await b.new_context(viewport={"width":390,"height":844})
        g=await c.new_page();await g.goto(U);print("instalada la vieja:",await g.evaluate("()=>typeof APPV<'u'&&APPV"),await g.evaluate(REG))
        await g.evaluate("async()=>{const q=a=>fetch(a).then(r=>r.text());await q('animadas/indice.json');await q('estudios.json');localStorage['ajedrez-animadas']=JSON.stringify({pensar:2,seguras:2})}")
        await g.reload();await g.wait_for_timeout(6000);await g.close();DIR[0]=NUEVA;LENTO[0]=3
        g=await c.new_page();await g.goto(U);await g.wait_for_timeout(5500)
        r=[await g.evaluate("()=>APPV"),await g.evaluate("()=>__vd.cual().then(x=>x&&x.nu?x.e.id:null)"),await g.evaluate("()=>document.querySelector('#vdSheet.on .vdt b')?.textContent||null")]
        print("primera entrada con la nueva:",r)
        LENTO[0]=0;await g.wait_for_timeout(25000);await g.reload();await g.wait_for_timeout(1500);await c.set_offline(True);srv.shutdown()
        await g.reload();await g.wait_for_timeout(5000);print("sin internet:",await g.evaluate("()=>[APPV,document.querySelectorAll('#home button').length]"),await g.evaluate("()=>__vd.cual().then(x=>x&&x.nu?x.e.id:null).catch(e=>''+e)"))
        await b.close();return r[1]=="castiga"
ok=asyncio.run(main());print("OK" if ok else "FALLA: no sale la videoclase nueva");sys.exit(0 if ok else 1)
