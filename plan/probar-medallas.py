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
  b=p.chromium.launch(executable_path=os.environ.get('CHROME'));g=b.new_context(viewport={'width':W,'height':H},service_workers='block',device_scale_factor=float(os.environ.get('ESCALA','1'))).new_page();g.add_init_script("window.__sinTrofeos=1;window.__sinVd=1;localStorage.setItem('ajedrez-videodia',JSON.stringify(new Date().toLocaleDateString('en-CA')))");g.on('pageerror',lambda e:'aborted' in str(e) or mal.append('error: '+str(e)))
  def foto(n):
    x=g.evaluate("(()=>{const z=document.querySelector('#cmSheet.on .cmsh,#cmSheet.on .sh');return z&&z.scrollHeight>z.clientHeight+2?z.scrollHeight-z.clientHeight:0})()")
    if x:mal.append(f'{n}: la hoja desliza {x} px')
    if F:g.screenshot(path=f'{F}/{W}_{n}.png')
  J=g.evaluate
  g.goto(f'http://localhost:{P}/index.html');g.wait_for_function('window.__cm&&window.__est');J('Promise.all([__cm.data(),__est.data()])');g.click('#home [data-go=bEst]');g.click('#cmX');J('()=>{const h=document.querySelector("#home");h.classList.remove("on");document.body.classList.remove("home")}')
  pon=lambda i,d:J('([i,d])=>{const c=__cm.f.cmGet();c.p[i]=d;__cm.f.cmPut(c)}',[i,d]);lee=lambda i:J('i=>__cm.f.cmGet().p[i]',i);D=86400000;ya=time.time()*1000
  cierra='document.querySelectorAll("#cmSheet,#trSheet").forEach(e=>e.classList.remove("on"))';md=lambda i:J('i=>__cm.md(i)',i)
  # ejercicios: E = errores de cada uno; se cierran con lo mismo que usa la pantalla
  def trampa(i,E,n=''):
    J('i=>{'+cierra+';__cm.reto(i)}',i);g.wait_for_timeout(800)
    for k,e in enumerate(E):
      if not J('!!__cm.run()'):break
      if k:J("()=>document.querySelector('#pzNext').click()");g.wait_for_timeout(700)
      J('e=>{e<0?__cm.vio():__cm.pzErr(e);__cm.pzFin()}',e)
      if k==0 and n:g.wait_for_timeout(1500);foto(n)
    g.wait_for_timeout(1700)
  T='trampas-raras';pon(T,None);trampa(T,[1,2],'parte');d=lee(T);ver(d['g']==[2,1] and d['m']==1 and d['ok']==1 and not d.get('pl'),f'un error es plata, dos bronce, y vale el más flojo {d}');foto('bronce')
  trampa(T,[0]);d=lee(T);ver(d['g'] in([3,1],[2,3]),f'una parte del intento guarda su oro {d}');J(cierra+';__cm.suelta()')
  trampa(T,[0,0]);d=lee(T);ver(d['g']==[3,3] and d['m']==3 and d.get('pl'),f'repite solo los que faltan, llega a oro y empiezan los 3 días {d}');foto('oro')
  trampa(T,[0,1]);d=lee(T);ver(d['g']==[3,3] and md(T)==3 and d['ok']==1,f'antes de los 3 días, repetir no quita nada ni da platino {d}');foto('espera')
  d['pl']=ya-4*D;pon(T,d);J('i=>__cm.open(i)',T);g.wait_for_timeout(300);ver('platino' in g.inner_text('#cmReto'),'a los 3 días ofrece el platino');foto('lista')
  trampa(T,[0,1]);d=lee(T);ver(d['m']==3 and ya-2.1*D<d['pl']<ya and d['ok']==1,f'fallar el examen deja los oros y espera un día {d}');foto('platino-no')
  d['pl']=ya-4*D;d['due']=ya-D;pon(T,d);trampa(T,[0,0]);d=lee(T);ver(d['m']==4 and d['r']==1,f'examen limpio en el repaso: platino y repaso aprobado {d}');foto('platino')
  trampa(T,[0,3]);ver(md(T)==4,'el platino no se pierde')
  pon(T,None);trampa(T,[3,0]);d=lee(T);ver(J('!!__cm.run()') and d['g']==[0,3] and not d.get('ok'),f'con tres errores no hay medalla y vuelve a salir {d}')
  J("()=>document.querySelector('#pzNext').click()");g.wait_for_timeout(700);J('()=>{__cm.vio();__cm.pzFin()}');ver(lee(T)['g']==[0,3],'ver la respuesta no da medalla');J("()=>document.querySelector('#pzNext').click()");g.wait_for_timeout(700);J('()=>{__cm.pzErr(0);__cm.pzFin()}');g.wait_for_timeout(1700);d=lee(T);ver(d['ok']==1 and d['m']==3 and d.get('pl'),f'al repetirlo bien se aprueba {d}')
  d['due']=ya-D;pon(T,d);trampa(T,[1]);d=lee(T);ver(d['ok']==0 and d['g']==[3,3] and md(T)==3,f'fallar el repaso no quita medallas {d}')
  pon(T,{'r':1,'f':0,'ok':1,'due':ya+5*D,'m':2,'pt':80});ver(md(T)==2,'la medalla de antes se respeta');pon(T,{'r':1,'f':0,'ok':1,'due':ya+5*D,'m':4});ver(md(T)==4,'el platino de antes también')
  # una trampa jugada de verdad: un error y una pista
  pon(T,None);J('i=>{'+cierra+';__cm.reto(i)}',T);g.wait_for_timeout(1900);J("()=>document.querySelector('#pzHint').click()");g.wait_for_timeout(200);J("()=>document.querySelector('#pzHint').click()");ver(J('__cm.run().e')==1,'la pista cuenta una vez por jugada');foto('titulo');J("()=>document.querySelector('#pzSol').click()");g.wait_for_timeout(5000);ver(lee(T)['g'][0]==0,'Solución deja sin medalla');J('__cm.suelta()')
  # subir a oro sin haber terminado el reto; y el examen del platino de un reto largo son 8 al azar
  C='e-colle';nc=J("__est.data().then(d=>d.find(x=>x.id==='colle').l.length)");pon(C,{'r':0,'f':0,'g':[3]*6+[1]+[0]*(nc-7)});J('i=>__cm.open(i)',C);g.wait_for_timeout(300);t=g.inner_text('.cmmd');ver(f'7 de {nc} hechos' in t and f'faltan {nc-7}' in t,'un solo total: '+t.replace('\n',' '));foto('total')
  g.click('#cmSube');g.wait_for_timeout(1200);ver(J('__cm.run().todo')==[6],'Subir a oro repite solo el que quedó en bronce');J('__cm.camino()');g.wait_for_timeout(2900);d=lee(C);ver(d['g'][6]==3 and not d.get('ok') and d['f']==0 and not J('!!__cm.run()'),f'pasó de bronce a oro y el reto sigue abierto {d}');foto('subio')
  pon(C,{'r':1,'f':0,'ok':1,'due':ya+5*D,'g':[3]*nc,'pl':ya-4*D});J('i=>{'+cierra+';__cm.reto(i)}',C);ver(J('__cm.run().todo.length')==8 and J('__cm.run().racha'),'platino de un reto largo: 8 al azar');J(cierra+';__cm.suelta()')
  # finales: cada intento perdido es un error
  F0='ahogado';pon(F0,None);J('i=>{'+cierra+';__cm.reto(i)}',F0);g.wait_for_timeout(900);J("()=>document.querySelector('#cmRinde').click()");g.wait_for_timeout(2200);ver(J('__cm.run()&&__cm.run().e')==1 and J('__cm.run().todo.length')==2,'final perdido: otro intento, por plata');foto('final')
  for k in range(2):J("()=>document.querySelector('#cmRinde').click()");g.wait_for_timeout(2200)
  d=lee(F0);ver(not J('!!__cm.run()') and d['f']==1 and not d.get('ok'),f'tres intentos perdidos cierran el reto {d}')
  # caminos: todos, con un error en uno
  E='e-ulvestad';n=J("__est.data().then(d=>d.find(x=>x.id==='ulvestad').l.length)");pon(E,{'r':0,'f':0,'v':{'0':2,'1':1}});ver(J('i=>{const c=__cm.f.cmGet();return c.p[i].v[0]}',E)==2,'avance de antes');J('i=>{'+cierra+';__cm.reto(i)}',E);ver(J('__cm.run().todo.length')==n-2,'el avance de antes cuenta como oro');hechos=0;z=time.time();sucio=0
  while J('!!__cm.run()') and time.time()-z<75:
    s=J('__est.st()');k=n-2-J('__cm.run()?__cm.run().todo.length:0')
    if s['mode']=='est' and not s['done']:
      if k==1 and not sucio:
        sucio=J("()=>{const s=__est.st();if((s.w?'w':'b')===s.rival||!__est.next())return 0;__est.juega();return __cm.run().e}")
        if sucio:foto('camino-error')
      J("()=>{const s=__est.st(),u=__est.next();if(u&&(s.w?'w':'b')!==s.rival){const b=document.querySelector('#esSa');b?b.click():__est.juega(u)}}")
    if k==3 and not hechos:hechos=1;foto('caminos')
    g.wait_for_timeout(100)
  d=lee(E);ver(sucio==1 and sorted(d['g'])==[2]+[3]*(n-1) and d['m']==2 and d['ok']==1,f'{n} caminos con un error: plata {d}');g.wait_for_timeout(2800);foto('circuito')
  pon('doble-caballo',{'r':2,'f':0,'ok':1,'due':ya+9*D,'m':4});pon('clavada',{'r':1,'f':0,'ok':1,'due':ya+D,'g':[3,3,2,3,1,3],'m':1});J("__cm.open(null,null,'ej')");g.wait_for_timeout(500);foto('ejercicios')
  J("""async()=>{const A=await __cm.data(),c=__cm.f.cmGet(),m={pensar:[3,3,3,3,3,3],seguras:[3,3,2,3,1,3],castiga:[2,1]};A[0].E.forEach((e,i)=>{if(m[e.id])e.p.forEach(x=>c.p[x.id]={r:1,f:0,ok:1,due:Date.now()+9e8,g:m[e.id].slice(0,e.id==='pensar'?6:x.id==='ahogado'?2:6)})});const u=A[0].E.find(e=>e.id==='alfil-ap');c.p['e-ulvestad']={r:0,f:0,g:[3,3,3,2,2,1,0,0,0]};__cm.f.cmPut(c);await __cm.open(null,null,'est')}""");g.wait_for_timeout(2300);foto('mapa')
  t=J("()=>[...document.querySelectorAll('.cmqt')].map(q=>{const a=q.getBoundingClientRect(),z=q.closest('.cmtj').getBoundingClientRect();return[q.innerText.replace(/\\s+/g,' '),a.left>=z.left&&a.right<=z.right,[...document.querySelectorAll('.cml b,.cml u,.cml em,.cmfi')].some(x=>{const b=x.getBoundingClientRect();return b.left<a.right-1&&b.right>a.left+1&&b.top<a.bottom-1&&b.bottom>a.top+1})]})")
  ver(len(t)>=3 and all(x[1] and not x[2] for x in t),f'el conteo de cada lección cabe y no tapa nada: {t}')
  J("()=>__cm.open('seguras')");g.wait_for_timeout(400);foto('estudio');J("()=>__cm.open('pieza-suelta')");g.wait_for_timeout(400);foto('ficha')
finally:srv.kill()
print('fallos:',mal or 'ninguno');sys.exit(bool(mal))
