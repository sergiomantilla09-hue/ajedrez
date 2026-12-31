# Celular en horizontal (DISENO.md 1.9). Uso: python3 auditoria-horizontal.py 844 390 [completo]   (también 667 375)
import asyncio,subprocess,time,sys,json,os
AQUI=os.path.dirname(os.path.abspath(__file__));CAP=os.environ.get('CAPTURAS','/tmp/horizontal');PUERTO=str(8000+int(sys.argv[1]));os.makedirs(CAP,exist_ok=True)
srv=subprocess.Popen(["python3","-m","http.server",PUERTO],cwd=AQUI,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
from playwright.async_api import async_playwright
PGN='[White "Sergio"]\n[Black "Rival"]\n\n1. e4 e5 2. Nf3 Nc6 3. Bc4 Nd4 4. Nxe5 Qg5 5. Nxf7 Qxg2 6. Rf1 Qxe4+ 7. Be2 Nf3# 0-1'
OVER="""(()=>{const out=[];document.querySelectorAll('*').forEach(e=>{const cs=getComputedStyle(e);if(!/(auto|scroll)/.test(cs.overflowY)&&e!==document.scrollingElement)return;const r=e.getBoundingClientRect();if(r.width<5||r.height<5||cs.display==='none'||cs.visibility==='hidden')return;
 let p=e;while(p){const c=getComputedStyle(p);if(c.display==='none'||c.visibility==='hidden'||+c.opacity===0)return;p=p.parentElement}
 if(!e.matches(".cmesc,.cmcp,.cmpan")&&e.scrollHeight>e.clientHeight+3)out.push((e.id?'#'+e.id:'')+'.'+[...e.classList].join('.')+' '+e.scrollHeight+'>'+e.clientHeight)});
 const d=document.documentElement;if(d.scrollHeight>innerHeight+2)out.push('PAGE '+d.scrollHeight+'>'+innerHeight);return out})()"""
CUT="""(()=>{const H=innerHeight,out=[];document.querySelectorAll('button,.btn,input,select').forEach(e=>{const r=e.getBoundingClientRect();if(r.height<4||r.width<4)return;
 let k=e,op=1;while(k&&k.nodeType===1){const cs=getComputedStyle(k);if(cs.display==='none'||cs.visibility==='hidden')return;op*=+cs.opacity;k=k.parentElement}if(op<.2)return;
 if(r.bottom>H+1&&r.top<H*1.5)out.push('cortado: '+(e.innerText||e.id||e.className).trim().slice(0,30))});return out})()"""
async def shot(pg,name,tag):
  await pg.wait_for_timeout(700)
  o=await pg.evaluate(OVER)+await pg.evaluate(CUT); print(f'[{tag}] {name}:', 'OK' if not o else o)
  await pg.screenshot(path=f'{CAP}/{tag}-{name}.png')
async def main(W,H,tag,deep):
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=os.environ.get('CHROME') or None); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=1,color_scheme='dark');await c.add_init_script("window.__sinTrofeos=1;window.__sinVd=1;localStorage.setItem('ajedrez-videodia',JSON.stringify(new Date().toLocaleDateString('en-CA')))")
    pg=await c.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.route('**/huggingface.co/**', lambda r: r.abort())
    await pg.goto(f'http://localhost:{PUERTO}/index.html?a=1'); await pg.wait_for_timeout(1500)
    await shot(pg,'01-inicio',tag)
    await pg.evaluate("document.querySelector('#home [data-go=bReset]').click()"); await pg.wait_for_timeout(600); await shot(pg,'02-jugar',tag)
    await pg.evaluate("$=id=>document.getElementById(id);document.getElementById('bOp').click()"); await shot(pg,'03-aperturas-lista',tag)
    await pg.evaluate("document.querySelector('#list button.op[data-id]').click()"); await shot(pg,'04-apertura-practica',tag)
    await pg.evaluate("document.getElementById('bCas').click()"); await shot(pg,'05-castigalos-lista',tag)
    await pg.click('[data-cas="0"]'); await shot(pg,'06-castigalos-practica',tag)
    await pg.evaluate("document.getElementById('bEx').click()"); await pg.wait_for_timeout(700); await shot(pg,'07a-temas',tag); await pg.evaluate("document.getElementById('ejNivel').click()"); await pg.wait_for_timeout(2500); await shot(pg,'07-ejercicios',tag)
    await pg.evaluate("__cm.open()"); await shot(pg,'07b-camino',tag); await pg.evaluate("document.querySelector('#cmTab [data-v=dia]').click()"); await shot(pg,'07c-camino-dia',tag)
    await pg.evaluate("__cm.open('rey-peon')"); await shot(pg,'07e-estudio',tag); await pg.evaluate("__cm.open('examen-1')"); await shot(pg,'07d-camino-examen',tag); await pg.evaluate("document.getElementById('cmSheet').classList.remove('on')")
    await pg.evaluate("document.getElementById('bPlan').click()"); await shot(pg,'08-mi-plan-vacio',tag)
    await pg.evaluate("document.getElementById('bAna').click()"); await shot(pg,'09-analizar-entrada',tag)
    if deep:
      await pg.evaluate("document.querySelector('#dSeg')&&0")
      await pg.fill('#pgnIn',PGN); await pg.click('#aGo'); await pg.wait_for_timeout(1200)
      if await pg.query_selector('[data-me="w"]'): await pg.click('[data-me="w"]')
      await pg.wait_for_selector('#rev.on',timeout=150000); await pg.wait_for_timeout(1500); await shot(pg,'10-resumen',tag)
      await pg.evaluate("document.getElementById('rvGo')&&document.getElementById('rvGo').click()"); await shot(pg,'11-analisis-inicio',tag)
      await pg.evaluate("document.querySelectorAll('#moves button')[6].click()"); await shot(pg,'12-analisis-jugada',tag)
      await pg.evaluate("document.getElementById('bPlan').click()"); await shot(pg,'13-mi-plan',tag)
      await pg.evaluate("document.getElementById('bAna').click()"); await shot(pg,'14-analizar-otra-vez',tag)
    # castígalos hasta el final → tarjeta
    await pg.evaluate("document.getElementById('bCas').click()"); await pg.click('[data-cas="0"]'); await pg.wait_for_timeout(500)
    await pg.click('#oDemo'); await pg.wait_for_selector('#lpw.on',timeout=60000); await pg.wait_for_timeout(3500); await shot(pg,'15-tarjeta-linea',tag)
    await pg.click('#lpShow'); await pg.wait_for_timeout(1500); await shot(pg,'16-voz-barra',tag)
    await pg.click('#tbClose')
    await pg.evaluate("document.getElementById('bOp').click()"); await pg.evaluate("document.querySelector('#list button.op[data-id]').click()"); await pg.wait_for_timeout(500)
    await pg.evaluate("document.getElementById('oStudy')&&document.getElementById('oStudy').click()"); await shot(pg,'17-estudio',tag)
    print('errores',errs[:3]); await b.close()
deep=len(sys.argv)>3
asyncio.run(main(int(sys.argv[1]),int(sys.argv[2]),f'{sys.argv[1]}x{sys.argv[2]}',deep)); srv.kill()
