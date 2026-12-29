// Mide la fuerza de los niveles de la máquina con partidas entre motores. Usa el código real de index.html
// (reglas, motor propio y niveles) y el mismo Stockfish que carga la app. Ver README.md.
//   node niveles/calibrar.js salida.jsonl 40 400-600 600-800 uci1320-1200 ...
// Jugadores: 400…3200 (nivel de la app) · viejo1, viejo2 (Fácil y Media de antes) · uci1320… (UCI_Elo oficial de Stockfish)
//            · azar · prueba:<d>:<t> y sk:<habilidad> (para buscar parámetros)
// Los resultados se agregan a la salida; al final se ajusta el Elo con todo lo que haya en ese archivo.
const fs=require("fs"),path=require("path"),{spawn}=require("child_process"),os=require("os");
const RAIZ=path.join(__dirname,".."),html=fs.readFileSync(RAIZ+"/index.html","utf8");
const corte=(a,b)=>{const i=html.indexOf(a),j=html.indexOf(b,i);if(i<0||j<0)throw Error("no encuentro "+a);return html.slice(i,j)};
const A=new Function(corte("const FILES=","// ---------- datos ----------")+corte("const toFen=","let sfw=")+corte("const START=","\n")+
  ";return{legal,play,fromFen,toFen,uci,keyOf,inCheck,think,NIV,nivOf,nivGo,nivPick,START}")();

class Motor{ // el mismo Stockfish de la app, en otro proceso
  constructor(){this.p=spawn(process.execPath,[RAIZ+"/stockfish-19-lite-single.js"]);this.buf="";this.lines=[];this.fin=null;
    this.p.stdout.on("data",d=>{this.buf+=d;const L=this.buf.split("\n");this.buf=L.pop();for(const l of L)this.linea(l.trim())})}
  linea(l){if(l.startsWith("info")&&l.includes(" pv ")){const k=+(l.match(/ multipv (\d+)/)||[0,1])[1],s=l.match(/ score (cp|mate) (-?\d+)/);
      if(s)this.lines[k-1]={cp:s[1]==="cp"?+s[2]:null,mate:s[1]==="mate"?+s[2]:null,pv:l.split(" pv ")[1].split(" ")}}
    else if(l.startsWith("bestmove")&&this.fin){const f=this.fin;this.fin=null;f({best:l.split(" ")[1],lines:this.lines.filter(Boolean)})}}
  di(c){this.p.stdin.write(c+"\n")}
  corre(fen,g,elo){this.lines=[];this.di("setoption name UCI_LimitStrength value "+(elo?"true":"false"));if(elo)this.di("setoption name UCI_Elo value "+elo);
    this.di("setoption name Skill Level value "+g.skill);this.di("setoption name MultiPV value "+g.multi);this.di("position fen "+fen);
    return new Promise(r=>{this.fin=r;this.di(g.go)})}}

// UCI_Elo → habilidad, según search.h de Stockfish. Elige en la profundidad 1+habilidad: calcular más hondo no cambia la jugada, solo tarda
const habilidad=elo=>{const e=(elo-1320)/(3190-1320);return Math.max(0,Math.min(19,((37.2473*e-40.8525)*e+22.2943)*e-.311438))};
const tiempos={};
async function juega(M,q,P,L){
  if(q==="azar")return L[Math.floor(Math.random()*L.length)];
  if(q==="viejo1")return A.think(P,1,60);
  if(q==="viejo2")return A.think(P,2,8);
  const t0=process.hrtime.bigint();let u;
  if(q.startsWith("uci"))u=(await M.corre(A.toFen(P),{go:"go depth "+(3+Math.ceil(habilidad(+q.slice(3)))),multi:1,skill:20},+q.slice(3))).best;
  else{const x=q.split(":"),N=x[0]==="prueba"?{d:+x[1],t:+x[2]}:x[0]==="sk"?{sk:+x[1]}:A.nivOf(+q);u=A.nivPick(await M.corre(A.toFen(P),A.nivGo(N,L.length)),N)}
  (tiempos[q]=tiempos[q]||[]).push(Number(process.hrtime.bigint()-t0)/1e6);
  const m=L.find(m=>A.uci(m)===u.slice(0,4));if(!m)throw Error("jugada ilegal "+u+" en "+A.toFen(P));if(u[4])m.p=u[4].toUpperCase();return m}
const pocas=b=>{const s=b.replace(/[.kK]/g,"");return s===""||/^[nbNB]$/.test(s)};
async function partida(M,b,n,inicio){let P=A.fromFen(A.START);for(const u of inicio){P=A.play(P,A.legal(P).find(m=>A.uci(m)===u.slice(0,4)))}
  M.di("ucinewgame");const v={};let quieto=0;
  for(let k=0;k<400;k++){const L=A.legal(P);if(!L.length)return A.inCheck(P)?(P.w?0:1):.5;
    const c=A.keyOf(P);if((v[c]=(v[c]||0)+1)>=3||quieto>=100||pocas(P.b))return .5;
    const m=await juega(M,P.w?b:n,P,L);quieto=P.b[m.t]!=="."||P.b[m.f].toUpperCase()==="P"?0:quieto+1;P=A.play(P,m)}
  return .5}

// Elo de máxima verosimilitud (Bradley-Terry; tablas = medio punto) con uci1320 fijo en 1320
function ajuste(R,ancla="uci1320"){const J=[...new Set(R.flatMap(r=>[r.b,r.n]))],e=Object.fromEntries(J.map(j=>[j,1320])),info={};
  for(let it=0;it<20000;it++){let mx=0;const g={},h={};for(const r of R){const p=1/(1+10**((e[r.n]-e[r.b])/400)),w=p*(1-p);
      g[r.b]=(g[r.b]||0)+r.r-p;g[r.n]=(g[r.n]||0)-(r.r-p);h[r.b]=(h[r.b]||0)+w;h[r.n]=(h[r.n]||0)+w}
    for(const j of J){info[j]=h[j];if(j===ancla)continue;const d=Math.max(-50,Math.min(50,.5*g[j]/(h[j]+1e-3)*400/Math.LN10));e[j]+=d;mx=Math.max(mx,Math.abs(d))}if(mx<.01)break}
  return J.map(j=>({j,elo:Math.round(e[j]),n:R.filter(r=>r.b===j||r.n===j).length})).sort((a,b)=>a.elo-b.elo)}
function informe(R){const par={};for(const r of R){const a=[r.b,r.n].sort((x,y)=>x<y?-1:1),k=a.join(" – "),q=par[k]=par[k]||{g:0,t:0,p:0};if(r.r===.5)q.t++;else if((r.r===1?r.b:r.n)===a[0])q.g++;else q.p++}
  console.log("\nEnfrentamiento: gana 1.º / tablas / gana 2.º · puntos del 1.º");for(const k in par){const q=par[k],n=q.g+q.t+q.p;console.log(k.padEnd(34),`${q.g}/${q.t}/${q.p}`.padEnd(12),((q.g+q.t/2)/n*100).toFixed(1)+"%")}
  console.log("\nElo ajustado (ancla: uci1320 = 1320)");for(const x of ajuste(R))console.log(x.j.padEnd(18),String(x.elo).padStart(5),"  partidas",x.n)}

(async()=>{const[sal,n,...pares]=process.argv.slice(2);if(!sal)return console.log("uso: node calibrar.js salida.jsonl partidas a-b …");
  const lee=()=>fs.existsSync(sal)?fs.readFileSync(sal,"utf8").trim().split("\n").filter(Boolean).map(JSON.parse):[];
  const ap=JSON.parse(fs.readFileSync(RAIZ+"/openings.json","utf8")).map(r=>r[2].split(" ")).filter(m=>m.length>=6),cola=[];
  for(let i=0;i<+n/2;i++)for(const p of pares){const[a,b]=p.split("-"),o=ap[Math.floor(Math.random()*ap.length)].slice(0,6);cola.push([a,b,o],[b,a,o])} // cada apertura, con los dos colores
  await Promise.all(Array.from({length:os.cpus().length},async()=>{const M=new Motor();for(let t;t=cola.shift();){const r=await partida(M,t[0],t[1],t[2]);fs.appendFileSync(sal,JSON.stringify({b:t[0],n:t[1],r})+"\n")}M.p.kill()}));
  informe(lee());for(const q in tiempos){const t=tiempos[q].sort((a,b)=>a-b);console.log("ms por jugada",q.padEnd(16),"mediana",t[t.length>>1].toFixed(0),"· p95",t[Math.floor(t.length*.95)].toFixed(0))}})();
