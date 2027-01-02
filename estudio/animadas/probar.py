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
  b=p.chromium.launch(executable_path=os.environ.get('CHROME'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required']);g=b.new_context(viewport={'width':W,'height':H},service_workers='block').new_page();g.add_init_script("window.__sinVd=1;localStorage.setItem('ajedrez-videodia',JSON.stringify(new Date().toLocaleDateString('en-CA')))");g.on('pageerror',lambda e:'aborted' in str(e) or mal.append('error '+str(e)[:200]))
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
    sg=[x['t'] for x in J['seg']]
    for _ in range(2):t0=st()['t'];sig=next(x for x in sg if x>t0);q('[data-a=salta]');g.wait_for_timeout(700);e=st();ver(e['modo'] in('corre','respiro') and sig-.1<=e['t']<sig+3,f'"Saltar variante" no va a {sig}: {e}')
    c=g.evaluate("(()=>{const r=s=>document.querySelector('#l3 '+s).getBoundingClientRect(),b=r('[data-a=salta]'),t=r('.ct-jt'),x=document.querySelector('.ct-jt small');return[b.height,b.right<=innerWidth-8,t.right<=b.left,x.scrollWidth<=x.clientWidth]})()");ver(c[0]>=44 and all(c[1:]),f'el botón de saltar no cabe {c}')
    q('[data-a=estilo]');g.wait_for_timeout(200);foto('estilos')
    for k in g.evaluate("[...document.querySelectorAll('.ct-e [data-e]')].map(b=>b.dataset.e)"):t0=st()['t'];q(f'[data-e={k}]');g.wait_for_timeout(500);e=st();ver(e['modo']=='corre' and e['t']>t0 or e['modo']=='respiro' and e['t']>=t0,f'el estilo {k} detiene el video');q('[data-a=estilo]');g.wait_for_timeout(150);foto('estilo_'+k);q('[data-a=estilo]')
    q('[data-a=x]');g.wait_for_timeout(500);ver(not g.query_selector('#l3'),'no cierra');g.click('#cmVerE');g.wait_for_selector('#l3 [data-a=sigue]:not([hidden])',timeout=30000);foto('sigue');ver(g.evaluate("document.querySelector('[data-e=libro]').ariaPressed")=='true','no recuerda el estilo');q('[data-a=sigue]');g.wait_for_timeout(1200);ver(st()['t']>J['caps'][3]['t']-3,'no sigue donde iba')
    r=g.evaluate("(()=>{const r=document.querySelector('.ct-pr').getBoundingClientRect();return[r.left,r.top,r.width,r.height]})()");g.mouse.click(r[0]+r[2]*.997,r[1]+r[3]/2);z=time.time()
    while time.time()-z<30 and st()['modo']!='fin':g.wait_for_timeout(300)
  g.wait_for_timeout(400);ver(st()['modo']=='fin',f'no termina {st()}');ver(g.evaluate(f'LECCION.vista("{ID}")')==2,'al terminar no queda como vista');foto('fin');q('[data-fin="0"]');g.wait_for_function("__est.st().mode==='est'",timeout=15000);g.wait_for_timeout(900);foto('practica');ver(not g.query_selector('#l3'),'el video tapa la práctica')
  # "Saltar": en el reto, nada que saltar sin caminos limpios; con otros limpios, solo hasta donde se separan. Por tu cuenta, hasta la clave
  s=g.evaluate("""async()=>{const E=ms=>new Promise(r=>setTimeout(r,ms)),{cmGet,cmPut}=__cm.f,L=(await __est.data()).find(x=>x.id==='%s'),nt=L.tr.split(' ').length,r=__cm.run(),j=1,S=i=>(L.tr+' '+L.l[i].m).split(' '),B=()=>document.querySelector('#esSa'),o={};
    if(r){const pon=v=>{const c=cmGet();c.p[r.s.id]={r:0,f:0,v};cmPut(c)};pon({});await __cm.es(L.id,j);await E(1200);o.vacio=!!B();pon({0:1});await __cm.es(L.id,j);await E(1200);let k=0;while(S(0)[k]===S(j)[k])k++;o.debe=Math.min(k,nt+L.l[j].q);if(B())B().click();await E(1800);o.va=__est.st().n;o.sigue=!!__cm.run();pon({});__cm.suelta()}
    await __est.play(L.id,j);await E(1200);o.libre=!!B();if(B())B().click();await E(1200);o.n=__est.st().n;o.q=nt+L.l[j].q;return o}"""%ID);print('saltar en la práctica:',s);foto('salto')
  ver(s.get('vacio') is False and s.get('sigue') and 0<=s['va']-s['debe']<=1 and s['libre'] and s['n']==s['q'],f'"Saltar" en la práctica {s}')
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
