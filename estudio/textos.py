# Saca de la app todo lo que se dice en "Estudiar" (tal como lo lee la voz) y lo deja en un JSON para grabarlo.
# Uso: python3 estudio/textos.py salida.json   · CHROME=ruta del navegador si hace falta
import json, os, socket, subprocess, sys, time
from playwright.sync_api import sync_playwright
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with socket.socket() as s: s.bind(("", 0)); puerto = s.getsockname()[1]
srv = subprocess.Popen([sys.executable, "-m", "http.server", str(puerto)], cwd=RAIZ, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(.6)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROME") or None); pg = b.new_page()
        pg.route("**/*", lambda r: r.continue_() if "localhost" in r.request.url else r.abort())
        pg.goto(f"http://localhost:{puerto}/index.html"); pg.wait_for_timeout(500)
        t = pg.evaluate("""async()=>{const D=await __est.data(),o=new Set();for(const L of D.filter(x=>!x.video)){for(const s of [__est.steps(L),...L.l.map((_,j)=>__est.steps(L,j))].flat()){const x=s.k==="quiz"?s.q:s.say;if(x)o.add(__vcx.hab(x))}}return[...o]}""")
        b.close()
finally: srv.kill()
json.dump(t, open(sys.argv[1], "w"), ensure_ascii=False, indent=0); print(len(t), "textos")
