import asyncio,subprocess,time,json
srv=subprocess.Popen(["python3","-m","http.server","8831"],cwd="/home/claude/ajedrez",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
from playwright.async_api import async_playwright
JS=r"""async()=>{await __vcx.data();const VCD=__vcx.fams(),VC=__vcx.vc,hablable=__vcx.hab,vcSteps=__vcx.steps,vcVarSteps=__vcx.var;const out={};VC.seenNow=new Set();VC.j0=0;
 const fixed=["¡Exacto! Lo encontraste.","No es esa. Mira el golpe.","No es esa. Mira la jugada.","Casi. La repasamos mañana.","¡Perfecta!","Listo.","¿Cómo lo castigas? Toca la jugada en el tablero.","Ahora tú: juega la línea completa.","¿Y tú, cuál jugarías?"];
 const add=(k,t)=>{if(!t)return;const h=hablable(t).trim();if(h)(out[k]=out[k]||new Set()).add(h)};
 fixed.forEach(t=>add("_fijas",t));
 for(const f of VCD){const k=f.k;let st=[];try{st=vcSteps(f,null);for(let j=1;j<f.v.length;j++)st=st.concat(vcVarSteps(f,j,null,j+1))}catch(e){continue}
   let last="";for(const s of st){if(s.k==="card")last="";if(s.k==="move"){if(s.quiet)continue;let say=s.say;if(s.ln){const tail=last&&s.ln.startsWith(last)?s.ln.slice(last.length).replace(/^,\s*/,""):s.ln;last=s.ln;say=tail.charAt(0).toUpperCase()+tail.slice(1)+". "+s.say}add(k,say)}
     else if(s.k==="quiz")add(k,s.q||"¿Cómo lo castigas? Toca la jugada en el tablero.");else if(s.say)add(k,s.say)}}
 const r={};for(const k in out)r[k]=[...out[k]];return r}"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();pg=await b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto('http://localhost:8831/index.html');await pg.wait_for_timeout(1500)
    r=await pg.evaluate(JS);json.dump(r,open('/home/claude/vclase/textos_voz.json','w'),ensure_ascii=False)
    print(len(r),errs[:2]);await b.close()
asyncio.run(main());srv.kill()
