// Envoltura de la voz Kokoro (Dora): habla con su proceso aparte (kokoro-worker.js) para que la app nunca se trabe.
(()=>{const base=document.currentScript?document.currentScript.src:location.href;let w=null,n=0;const P=new Map;
const W=()=>w||(w=new Worker(new URL("kokoro-worker.js?v=1",base),{type:"module"}),w.onmessage=e=>{const{id,ok,err,prog}=e.data,o=P.get(id);if(!o)return;if(prog){o.p&&o.p(prog[0],prog[1]);return}P.delete(id);err?o.rej(new Error(err)):o.res(ok)},
  w.onerror=()=>{for(const o of P.values())o.rej(new Error("La voz Dora no pudo arrancar"));P.clear();w=null},w);
const call=(op,o,p)=>new Promise((res,rej)=>{const id=++n;P.set(id,{res,rej,p});W().postMessage({id,op,...o})});
window.VozK={say:(t,v="kokoro-dora",p)=>call("say",{text:t,voice:v},p).then(b=>new Blob([b],{type:"audio/wav"})),ready:(v="kokoro-dora")=>call("ready",{voice:v}),
  warm:(v="kokoro-dora")=>call("warm",{voice:v}),download:(v,p)=>call("download",{voice:v},p),forget:v=>call("forget",{voice:v})}})();
