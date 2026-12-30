# Prueba las medallas de los retos (DISENO 5.4p) como las gana el usuario. Uso: CHROME=/ruta python3 plan/probar-medallas.py [ANCHOxALTO] [carpeta de capturas]
import sys,os,json,subprocess,time
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));W,H=map(int,(sys.argv[1] if len(sys.argv)>1 else '390x844').split('x'));F=sys.argv[2] if len(sys.argv)>2 else None
P=9400+W%500;srv=subprocess.Popen([sys.executable,'-m','http.server',str(P)],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);mal=[]
def ver(ok,t):
  print('ok ' if ok else 'MAL',t)
  if not ok:mal.append(t)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path=os.environ.get('CHROME'));g=b.new_context(viewport={'width':W,'height':H},service_workers='block',device_scale_factor=float(os.environ.get('ESCALA','1'))).new_page();g.on('pageerror',lambda e:'aborted' in str(e) or mal.append('error: '+str(e)))
  def foto(n):
    x=g.evaluate("(()=>{const z=document.querySelector('#cmSheet.on .cmsh,#cmSheet.on .sh');return z&&z.scrollHeight>z.clientHeight+2?z.scrollHeight-z.clientHeight:0})()")
    if x:mal.append(f'{n}: la hoja desliza {x} px')
    if F:g.screenshot(path=f'{F}/{W}_{n}.png')
  J=g.evaluate
  g.goto(f'http://localhost:{P}/index.html');g.wait_for_function('window.__cm&&window.__est');J('Promise.all([__cm.data(),__est.data()])');g.click('#home [data-go=bEst]');g.click('#cmX')
  pon=lambda i,d:J('([i,d])=>{const c=__cm.f.cmGet();c.p[i]=d;__cm.f.cmPut(c)}',[i,d]);lee=lambda i:J('i=>__cm.f.cmGet().p[i]',i);D=86400000;ya=time.time()*1000
  # ejercicios: se simulan resueltos llamando al mismo cierre que usa la pantalla
  def trampa(i,seg,falla=0):
    J('i=>{document.querySelector("#cmSheet").classList.remove("on");__cm.reto(i)}',i);g.wait_for_timeout(900);foto('titulo')
    for k in range(2):
      if not J('!!__cm.run()'):break
      J('([s,f])=>{__cm.t0(s*1000);if(f)__cm.pzFalla();__cm.pzFin()}',[seg,falla])
      if k==0 and not falla:g.wait_for_timeout(1500);foto('parte');J("()=>document.querySelector('#pzNext').click()");g.wait_for_timeout(700)
    g.wait_for_timeout(2300)
  T='trampas-raras';pon(T,None);trampa(T,0);d=lee(T);ver(d['m']==4 and d['ok']==1 and d['pt']>=95,f'rápido y sin errores: platino {d}');foto('platino')
  pon(T,None);trampa(T,70);d=lee(T);ver(d['m'] in(2,3),f'lento y sin errores: plata u oro {d}');foto('plata')
  pon(T,None);trampa(T,400);d=lee(T);ver(d['m']==2 and d['pt']==70,f'muy lento: 70 puntos y plata {d}')
  pon(T,{'r':1,'f':0,'ok':1,'due':ya+5*D,'m':3,'pt':88});trampa(T,400);d=lee(T);ver(d['m']==3 and d['pt']==88 and d['r']==1 and abs(d['due']-ya-5*D)<9,f'un intento peor no baja la medalla ni mueve el repaso {d}');foto('sin-mejora')
  pon(T,{'r':1,'f':0,'ok':1,'due':ya-D,'m':3,'pt':88});trampa(T,0);d=lee(T);ver(d['m']==3 and d['r']==2,f'el repaso no da medalla {d}')
  pon(T,{'r':1,'f':0,'ok':1,'due':ya+5*D});J('i=>__cm.open(i)',T);g.wait_for_timeout(300);ver(g.locator('.cmmd .ya').count()==1 and 'plata' in g.inner_text('#cmReto'),'lo aprobado antes vale bronce y ofrece la plata');foto('bronce')
  # caminos: circuito por la medalla, con un error en uno
  E='e-ulvestad';n=J("__est.data().then(d=>d.find(x=>x.id==='ulvestad').l.length)");pon(E,{'r':0,'f':0,'ok':1,'due':ya+2*D,'v':{str(i):2 for i in range(n)}});J('i=>{document.querySelector("#cmSheet").classList.remove("on");__cm.reto(i)}',E);hechos=0;z=time.time();sucio=0
  while J('!!__cm.run()') and time.time()-z<75:
    s=J('__est.st()');k=J('(__cm.run()||{pp:[]}).pp||[]')
    if s['mode']=='est' and not s['done']:
      if len(k)==1 and not sucio:
        sucio=J("()=>{const s=__est.st();if((s.w?'w':'b')===s.rival||!__est.next())return 0;__est.juega();return __cm.run().sucia?1:0}")
        if sucio:foto('camino-error')
      J("()=>{const s=__est.st(),u=__est.next();if(u&&(s.w?'w':'b')!==s.rival){const b=document.querySelector('#esSa');b?b.click():__est.juega(u)}}")
    if len(k)==3 and not hechos:hechos=1;foto('caminos')
    g.wait_for_timeout(100)
  d=lee(E);x=round(70*(n-1)/n+30*(n-1)/n);ver(sucio and d['m']==(3 if x>=85 else 2) and abs(d['pt']-x)<=3 and all(v==2 for v in d['v'].values()),f'circuito de {n} caminos con un error, tope {x}: {d}');g.wait_for_timeout(2800);foto('circuito')
  pon('doble-caballo',{'r':2,'f':0,'ok':1,'due':ya+9*D,'m':4,'pt':97});pon('clavada',{'r':1,'f':0,'ok':1,'due':ya+D,'m':3});J("__cm.open(null,null,'ej')");g.wait_for_timeout(500);foto('ejercicios')
  J("async()=>{const A=(await __cm.data(),await (await fetch('camino.json')).json()),c=__cm.f.cmGet(),m={pensar:4,seguras:3,castiga:2,'alfil-ap':1};A[0].e.forEach(e=>{if(m[e.id])e.p.forEach(x=>c.p[x[0]]={r:1,f:0,ok:1,due:Date.now()+9e8,m:m[e.id]})});__cm.f.cmPut(c);await __cm.open(null,null,'est')}");g.wait_for_timeout(2300);foto('mapa');J("()=>__cm.open('pensar')");g.wait_for_timeout(400);foto('estudio')
finally:srv.kill()
print('fallos:',mal or 'ninguno');sys.exit(bool(mal))
