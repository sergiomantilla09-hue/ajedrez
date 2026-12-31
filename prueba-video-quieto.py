# El video no mueve nada mientras pasa (DISENO.md 5.4f). Uso: python3 prueba-video-quieto.py 390 844 [apertura]
import asyncio,subprocess,time,sys,os
AQUI=os.path.dirname(os.path.abspath(__file__));CAP=os.environ.get('CAPTURAS','/tmp/video-quieto');PUERTO=str(8000+int(sys.argv[1]));os.makedirs(CAP,exist_ok=True)
srv=subprocess.Popen(["python3","-m","http.server",PUERTO],cwd=AQUI,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
from playwright.async_api import async_playwright
W,H=int(sys.argv[1]),int(sys.argv[2]);Q=sys.argv[3] if len(sys.argv)>3 else 'caro'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=os.environ.get('CHROME') or None);c=await b.new_context(viewport={'width':W,'height':H});await c.add_init_script("window.__sinTrofeos=1;window.__sinVd=1;localStorage.setItem('ajedrez-videodia',JSON.stringify(new Date().toLocaleDateString('en-CA')))");pg=await c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto(f'http://localhost:{PUERTO}/index.html');await pg.wait_for_timeout(800)
    await pg.evaluate("localStorage.setItem('ajedrez-voz',JSON.stringify('none'))");await pg.reload();await pg.wait_for_timeout(800)
    await pg.evaluate("document.getElementById('home').classList.remove('on');document.getElementById('bOp').click()");await pg.wait_for_timeout(500)
    await pg.fill('#opQ',Q);await pg.wait_for_timeout(400);await pg.click('#list .op');await pg.wait_for_timeout(700);await pg.click('#oVid')
    seen=set();bad=[];shots=0;caps=set()
    for i in range(200):
      await pg.wait_for_timeout(300)
      r=await pg.evaluate("""(()=>{const g=id=>document.getElementById(id).getBoundingClientRect(),c=document.getElementById('vcCap'),h=document.getElementById('vcH');
        return [Math.round(g('vcB').top),Math.round(g('vcB').height),Math.round(g('vcPause').top),Math.round(g('vcPause').bottom),c.scrollHeight>c.clientHeight+1,c.textContent.slice(0,40),innerHeight,getComputedStyle(c).fontSize,h.scrollWidth>h.clientWidth]})()""")
      seen.add(tuple(r[:4]))
      if r[4] or r[3]>r[6]:bad.append(r)
      if r[7]!='19px' and r[5] not in caps and shots<3:caps.add(r[5]);await pg.screenshot(path=f'{CAP}/st_{W}x{H}_{shots}.png');shots+=1
      if await pg.evaluate("!!document.querySelector('.vccard.full.on')"):
        await pg.screenshot(path=f'{CAP}/st_{W}x{H}_list.png');await pg.click('#vcMore')
    print(W,H,'posiciones distintas:',seen,'malos:',bad[:4],errs[:2])
    await b.close()
asyncio.run(main());srv.kill()
