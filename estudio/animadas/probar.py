# Juega de verdad las lecciones animadas en la app: abre Estudiar, entra a cada una, la salta al final y encuentra los golpes tocando el tablero.
# Uso: CHROME=/ruta python probar.py [ANCHOxALTO] [carpeta de capturas] [id ...]
import sys,os,json,time,subprocess
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));W,H=map(int,(sys.argv[1] if len(sys.argv)>1 else '390x844').split('x'));F=sys.argv[2] if len(sys.argv)>2 else None;I=json.load(open(R+'/animadas/indice.json'));solo=sys.argv[3:]
P=9100+W%800;srv=subprocess.Popen([sys.executable,'-m','http.server',str(P)],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.7);mal=[]
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path=os.environ.get('CHROME'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required']);c=b.new_context(viewport={'width':W,'height':H},service_workers='block');g=c.new_page();g.on('pageerror',lambda e:mal.append('página: '+str(e)[:200]))
  g.goto(f'http://localhost:{P}/index.html');g.wait_for_function('window.LECCION&&LECCION.tiene("'+I[0]['id']+'")',timeout=40000);g.wait_for_timeout(600)
  foto=lambda n:F and g.screenshot(path=f'{F}/{W}_{n}.png')
  g.click('#home [data-go=bEst]');g.wait_for_selector('#cmTab [data-v=les]',timeout=15000);g.wait_for_timeout(500);g.click('#cmTab [data-v=les]');g.wait_for_selector('.lcr',timeout=15000);g.wait_for_timeout(500);foto('hoja')
  d=g.evaluate("(()=>{const s=document.querySelector('#esSheet .sh'),r=s.getBoundingClientRect();return[s.scrollHeight-s.clientHeight,r.top,r.bottom,innerHeight]})()")
  if d[0]>1 or d[1]<0 or d[2]>d[3]+1:mal.append(f'la hoja no cabe {d}')
  st=lambda:g.evaluate('l3e()')
  for L in I:
    if solo and L['id'] not in solo:continue
    J=json.load(open(f"{R}/animadas/{L['id']}-{L['h']}.json"));g.click(f"[data-lec='{L['id']}']");g.wait_for_selector('#l3 [data-a=ver]:not([disabled])',timeout=60000);g.wait_for_timeout(300);foto(L['id']+'_0')
    g.evaluate("window.l3e=()=>LECCION.motor().estado()");dur=g.evaluate("(async()=>{const a=new Audio('voz/lecciones/%s-%s.m4a');await new Promise((r,e)=>{a.onloadedmetadata=r;a.onerror=()=>r()});return a.duration||0})()"%(L['id'],L['h']))
    if abs(dur-J['dur'])>.6:mal.append(f"{L['id']}: el audio dura {dur} y la lección {J['dur']}")
    g.click('#l3 [data-a=ver]');g.wait_for_timeout(1500);e=st()
    if e['modo']!='corre' or e['t']<.3:mal.append(f"{L['id']}: no arranca {e}")
    g.keyboard.press('ArrowRight');g.wait_for_timeout(300);foto(L['id']+'_1');g.evaluate('LECCION.motor().reto(0)');g.wait_for_timeout(700);foto(L['id']+'_2')
    for n,q in enumerate(J['paradas']):
      z=time.time()
      while time.time()-z<40 and not (st()['modo']=='espera' and st()['par']==n):g.wait_for_timeout(150)
      if st()['par']!=n:mal.append(f"{L['id']}: no llega al golpe {n+1} {st()}");break
      for s in(q['u'][:2],q['u'][2:4]):g.mouse.click(*g.evaluate('q=>LECCION.motor().pantalla(q)',s));g.wait_for_timeout(350)
      if st()['modo']!='corre':mal.append(f"{L['id']}: no acepta {q['u']} {st()}");break
    z=time.time()
    while time.time()-z<60 and st()['modo']!='fin':g.wait_for_timeout(200)
    foto(L['id']+'_3')
    if g.evaluate(f"LECCION.vista('{L['id']}')")!=2:mal.append(f"{L['id']}: no quedó resuelta {st()}")
    g.click('#l3 [data-a=x]');g.wait_for_timeout(300)
    if g.query_selector('#l3'):mal.append(L['id']+': no cierra')
    print(L['id'],'probada',flush=True)
  foto('hoja2')
finally:srv.kill()
print('fallos:',mal or 'ninguno');sys.exit(bool(mal))
