# Comprueba que voz y video van juntos (DISENO 5.4q), también en un iPhone que deja pegado currentTime. Uso: CHROME=/ruta python probar-audio.py
import os,subprocess,sys,time
from playwright.sync_api import sync_playwright
R=sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));mal=0
srv=subprocess.Popen([sys.executable,'-m','http.server','9784'],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.6)
I="""window.saltos=0;const d=Object.getOwnPropertyDescriptor(HTMLMediaElement.prototype,'currentTime');window.real=()=>window.AU?d.get.call(window.AU):-1;
Object.defineProperty(HTMLMediaElement.prototype,'currentTime',{configurable:true,get(){if(this.duration>700||!this.duration)window.AU=this;const r=d.get.call(this);if(!window.PEGA)return r;if(this._q==null)this._q=r;return this._q},set(v){window.saltos++;this._q=v;d.set.call(this,v)}});"""
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path=os.environ.get('CHROME'),args=['--autoplay-policy=no-user-gesture-required'])
  for pega in (0,1):
   g=b.new_context(viewport={'width':390,'height':844},service_workers='block').new_page();g.on('pageerror',lambda e:print('ERR',e));g.add_init_script(I+f'window.PEGA={pega}');g.add_init_script("window.__sinVd=1;localStorage.setItem('ajedrez-videodia',JSON.stringify(new Date().toLocaleDateString('en-CA')))")
   g.goto('http://localhost:9784/index.html');g.wait_for_function('window.LECCION&&LECCION.tiene("colle")',timeout=40000);g.evaluate("LECCION.abrir('colle')");g.click('#l3 [data-a=ver]:not([disabled])');g.wait_for_function('LECCION.motor()');M=[]
   def mide(n):
    for _ in range(n):g.wait_for_timeout(500);M.append(g.evaluate('LECCION.motor().estado().t-real()'))
   mide(16);s1=g.evaluate('saltos');g.click('#l3 [data-a=pausa]');g.wait_for_timeout(300);g.click('#l3 [data-a=pausa]');mide(4);g.keyboard.press('ArrowRight');mide(4);g.click('#l3 [data-a=rep]');mide(4)
   print('pegado' if pega else 'normal','desfase máx',round(max(map(abs,M)),3),'saltos solos',s1-1,g.evaluate('LECCION.motor().estado()'))
   mal|=max(map(abs,M))>.25 or s1>1
   r=g.evaluate("(()=>{const r=document.querySelector('.ct-pr').getBoundingClientRect();return[r.left,r.top,r.width,r.height]})()");g.mouse.click(r[0]+r[2]*.995,r[1]+r[3]/2);g.wait_for_function("LECCION.motor().estado().modo=='fin'",timeout=15000);print('termina')
finally:srv.kill()
print('FALLA' if mal else 'bien');sys.exit(mal)
