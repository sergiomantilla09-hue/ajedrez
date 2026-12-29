# Prueba un estudio en la app como lo usaría Sergio: lo abre desde Estudiar, mira capítulos, repite un camino, salta al final y practica en el tablero normal.
# Uso: CHROME=/ruta python probar.py [ANCHOxALTO] [carpeta de capturas] [id] [--entero: deja correr el video completo]
import sys,os,json,time,subprocess
from playwright.sync_api import sync_playwright
A=[a for a in sys.argv[1:] if a[0]!='-'];R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));W,H=map(int,(A[0] if A else '390x844').split('x'));F=A[1] if len(A)>1 else None;ID=A[2] if len(A)>2 else 'colle'
L=next(x for x in json.load(open(R+'/animadas/indice.json')) if x['id']==ID);J=json.load(open(f"{R}/animadas/{ID}-{L['h']}.json"));P=9100+W%800+H%90;srv=subprocess.Popen([sys.executable,'-m','http.server',str(P)],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.7);mal=[]
def ver(ok,t):
  if not ok:mal.append(t)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path=os.environ.get('CHROME'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required']);g=b.new_context(viewport={'width':W,'height':H},service_workers='block').new_page();g.on('pageerror',lambda e:'aborted' in str(e) or mal.append('error '+str(e)[:200]))
  foto=lambda n:F and g.screenshot(path=f'{F}/{W}_{n}.png');st=lambda:g.evaluate('LECCION.motor().estado()');q=lambda s:g.click('#l3 '+s)
  g.goto(f'http://localhost:{P}/index.html');g.wait_for_function(f'window.LECCION&&LECCION.tiene("{ID}")',timeout=40000);g.wait_for_timeout(600)
  g.click('#home [data-go=bEst]');g.click(f'#cmSheet [data-es="{ID}"]');g.wait_for_selector('#cmVerE:not([disabled])',timeout=15000);g.wait_for_timeout(500);foto('ficha');g.click('#cmVerE');g.wait_for_selector('#l3 [data-a=ver]:not([disabled])',timeout=60000);g.wait_for_timeout(300);foto('0')
  dur=g.evaluate("(async()=>{const a=new Audio('voz/lecciones/%s-%s.m4a');await new Promise(r=>{a.onloadedmetadata=a.onerror=()=>r()});return a.duration||0})()"%(ID,L['h']));ver(abs(dur-J['dur'])<.6,f"el audio dura {dur} y el video {J['dur']}")
  q('[data-a=ver]');g.wait_for_timeout(2000);e=st();ver(e['modo']=='corre' and e['t']>.3,f'no arranca {e}')
  if '--entero' in sys.argv:
    z=time.time()
    while time.time()-z<J['dur']*1.6 and st()['modo']!='fin':g.wait_for_timeout(3000)
    print('entero en',round(time.time()-z),'s de',J['dur'],st())
  else:
    q('[data-a=lista]');g.wait_for_timeout(300);foto('capitulos');c=g.evaluate("(()=>{const m=document.querySelector('.ct-m'),b=[...m.querySelectorAll('button')].map(x=>x.getBoundingClientRect());return[b[0].top,Math.max(...b.map(x=>x.bottom)),innerHeight,Math.min(...b.map(x=>x.height))]})()");ver(c[0]>=56 and c[1]<=c[2] and c[3]>=40,f'los capítulos no caben {c}')
    q('[data-cap="3"]');g.wait_for_timeout(1500);e=st();ver(abs(e['t']-J['caps'][3]['t'])<3,f'no salta al capítulo {e}');g.keyboard.press('ArrowRight');g.wait_for_timeout(900);foto('camino')
    q('[data-a=rep]');g.wait_for_timeout(700);e=st();ver(abs(e['t']-J['caps'][3]['t'])<4,f'"Ver otra vez" no vuelve al inicio del camino {e}')
    q('[data-a=estilo]');g.wait_for_timeout(200);foto('estilos')
    for k in g.evaluate("[...document.querySelectorAll('.ct-e [data-e]')].map(b=>b.dataset.e)"):t0=st()['t'];q(f'[data-e={k}]');g.wait_for_timeout(500);ver(st()['modo']=='corre' and st()['t']>t0,f'el estilo {k} detiene el video');foto('estilo_'+k)
    q('[data-a=x]');g.wait_for_timeout(500);ver(not g.query_selector('#l3'),'no cierra');g.click('#cmVerE');g.wait_for_selector('#l3 [data-a=sigue]:not([hidden])',timeout=30000);foto('sigue');ver(g.evaluate("document.querySelector('[data-e=libro]').ariaPressed")=='true','no recuerda el estilo');q('[data-a=sigue]');g.wait_for_timeout(1200);ver(st()['t']>J['caps'][3]['t']-3,'no sigue donde iba')
    r=g.evaluate("(()=>{const r=document.querySelector('.ct-pr').getBoundingClientRect();return[r.left,r.top,r.width,r.height]})()");g.mouse.click(r[0]+r[2]*.997,r[1]+r[3]/2);z=time.time()
    while time.time()-z<30 and st()['modo']!='fin':g.wait_for_timeout(300)
  g.wait_for_timeout(400);ver(st()['modo']=='fin',f'no termina {st()}');foto('fin');q('[data-fin="0"]');g.wait_for_function("__est.st().mode==='est'",timeout=15000);g.wait_for_timeout(900);foto('practica');ver(not g.query_selector('#l3'),'el video tapa la práctica')
  # juega todos los caminos en el tablero normal
  n=g.evaluate(f"__est.data().then(d=>d.find(x=>x.id==='{ID}').l.length)");hechos=0
  for j in range(n):
    g.evaluate(f"__est.play('{ID}',{j})");z=time.time()
    while time.time()-z<60:
      s=g.evaluate('__est.st()')
      if s['done']:hechos+=1;break
      if g.evaluate("(()=>{const s=__est.st(),u=__est.next();if(!u||(s.w?'w':'b')===s.rival)return 0;__est.juega(u);return 1})()"):g.wait_for_timeout(60)
      else:g.wait_for_timeout(120)
    else:mal.append(f'camino {j} no termina {s}')
    if j==0:g.wait_for_timeout(500);foto('camino_jugado')
  print(hechos,'de',n,'caminos jugados')
finally:srv.kill()
print('fallos:',mal or 'ninguno');sys.exit(bool(mal))
