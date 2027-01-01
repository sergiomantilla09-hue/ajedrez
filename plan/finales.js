// Finales del examen de nivel: los busca en partidas entre niveles y mide su dificultad jugándolos. Ver DISENO.md 5.4p.
//   node plan/finales.js busca salida.jsonl segundos [s]     posiciones ganadas (g) y difíciles de salvar (s); con «s», sobre todo de las segundas
//   node plan/finales.js mide salida.jsonl parte partes candidatos.jsonl…   juega cada una 12 veces y anota cuántas salieron bien
//   node plan/finales.js reparte mide.jsonl…                 las ordena de fácil a difícil y escribe plan/finales-examen.json
const fs=require("fs"),path=require("path"),N0=path.join(__dirname,"..","niveles"),src=fs.readFileSync(N0+"/calibrar.js","utf8").replace(/__dirname/g,JSON.stringify(N0));
const{A,Motor}=new Function("require","process",src.slice(0,src.indexOf("const pocas="))+";return{A,Motor}")(require,process);
const val={p:1,n:3,b:3,r:5,q:9,k:0},mat=b=>{let w=0,n=0,pz=0,pe=0,q=0;for(const c of b){if(c===".")continue;const l=c.toLowerCase(),v=val[l];c===l?n+=v:w+=v;if(l==="p")pe++;else if(l==="q")q++;else if(l!=="k")pz++}return{w,n,pz,pe,q}};
const lee=f=>fs.readFileSync(f,"utf8").trim().split("\n").filter(Boolean).map(JSON.parse),pon=(P,L,u)=>{const m=L.find(m=>A.uci(m)===u.slice(0,4));if(m&&u[4])m.p=u[4].toUpperCase();return m&&A.play(P,m)};
const clave=f=>f.split(" ").slice(0,4).join(" ");
async function busca(out,seg,solo){const fin=Date.now()+seg*1000,M=new Motor(),lv=[1300,1500,1700,1900],az=()=>lv[Math.random()*4|0],OP=JSON.parse(fs.readFileSync(N0+"/../openings.json")).map(o=>o[2].split(" ")).filter(m=>m.length>=6);
  while(Date.now()<fin){let P=A.fromFen(A.START);for(const u of OP[Math.random()*OP.length|0].slice(0,10))P=pon(P,A.legal(P),u);
    const q=[az(),az()],ya={g:+!!solo,s:0};let ult=-9;
    for(let k=0;k<170;k++){const L=A.legal(P);if(!L.length)break;const t=mat(P.b);
      if(k>30&&!t.q&&t.pz<=4&&t.pe>=3&&t.pz+t.pe<=13&&k-ult>=2&&!A.inCheck(P)&&(!ya.g||!ya.s)){ult=k;const yo=P.w?t.w-t.n:t.n-t.w,fen=A.toFen(P),r=await M.corre(fen,{go:"go depth 14",multi:1,skill:20}),l=r.lines[0],cp=l&&l.mate==null?l.cp:null,bm=L.find(m=>A.uci(m)===r.best.slice(0,4)),cap=bm&&P.b[bm.t]!==".",tipo=cp==null||cap?0:cp>=280&&cp<=1100&&yo<=4?"g":Math.abs(cp)<=35&&yo<=-1&&yo>=-4?"s":0;
        if(tipo&&!ya[tipo]){const c=(await M.corre(fen,{go:"go depth 24 movetime 9000",multi:tipo==="g"?4:12,skill:20})).lines.map(x=>x.mate!=null?x.mate>0?9999:-9999:x.cp),nb=c.filter(x=>x>=-60).length;
          if(tipo==="g"?c[0]>=330:Math.abs(c[0])<=25&&(nb<=3||L.length>=8&&nb<=L.length*.6)){ya[tipo]=1;fs.appendFileSync(out,JSON.stringify({k:tipo,f:fen,c})+"\n")}}}
      const N=A.nivOf(q[P.w?0:1]);P=pon(P,L,A.nivPick(await M.corre(A.toFen(P),A.nivGo(N,L.length)),N));if(!P)break}}}
// una partida con la regla de la app: ganar = mate, o dama propia sin dama ni torre enfrente; salvar = tablas, o aguantar 25 jugadas sin estar perdido
async function juega(M,f,k,nv){let P=A.fromFen(f);const yo=P.w,v={};let quieto=0,mias=0;
  for(let i=0;i<160;i++){const L=A.legal(P);if(!L.length)return A.inCheck(P)?k==="g"&&P.w!==yo:k==="s";const c=A.keyOf(P);
    if((v[c]=(v[c]||0)+1)>=3||quieto>=100||/^[nbNB]?$/.test(P.b.join?P.b.join("").replace(/[.kK]/g,""):P.b.replace(/[.kK]/g,"")))return k==="s";
    if(P.w===yo){const u=x=>yo?x:x.toLowerCase(),e=x=>yo?x.toLowerCase():x,b=[...P.b];if(k==="g"&&!f.split(" ")[0].includes(u("Q"))&&b.includes(u("Q"))&&!b.includes(e("Q"))&&!b.includes(e("R")))return true;
      if(k==="s"&&mias===25){const l=(await M.corre(A.toFen(P),{go:"go depth 14",multi:1,skill:20})).lines[0];return!!l&&(l.mate!=null?l.mate>0:l.cp>-120)}mias++}
    const N=A.nivOf(nv),u=A.nivPick(await M.corre(A.toFen(P),A.nivGo(N,L.length)),N),m=L.find(m=>A.uci(m)===u.slice(0,4));if(!m)return k==="s";if(u[4])m.p=u[4].toUpperCase();quieto=P.b[m.t]!=="."||P.b[m.f].toUpperCase()==="P"?0:quieto+1;P=A.play(P,m)}
  return k==="s"}
async function mide(out,i,n,fs_){const X=new Map();for(const f of fs_)for(const x of lee(f))X.set(clave(x.f),x);const ya=new Set(fs.existsSync(out)?lee(out).map(x=>clave(x.f)):[]),M=new Motor();
  for(const[j,x]of[...X.values()].entries()){if(j%n!==i||ya.has(clave(x.f)))continue;const r=[];for(const nv of[1300,1700,2200]){let b=0;for(let z=0;z<4;z++)b+=await juega(M,x.f,x.k,nv)?1:0;r.push(b)}fs.appendFileSync(out,JSON.stringify({k:x.k,f:x.f,r})+"\n")}}
// el espejo de izquierda a derecha y de colores es otra posición con la misma dificultad: completa los cupos
const gemela=f=>{const[b,t]=f.split(" ");return b.split("/").reverse().map(l=>[...l].reverse().map(c=>c===c.toLowerCase()?c.toUpperCase():c.toLowerCase()).join("")).join("/")+` ${t==="w"?"b":"w"} - -`};
function reparte(F){const X=F.flatMap(lee),sal={};for(const[k,cupo]of[["g",12],["s",8]]){const su=x=>x.r.reduce((a,b)=>a+b),tot=11*cupo;let L=X.filter(x=>x.k===k&&su(x)>0&&(k==="s"||su(x)<12)).sort((a,b)=>su(b)-su(a)||b.r[0]-a.r[0]).map(x=>({f:clave(x.f),p:su(x)}));
    const sirve=f=>f.split(" ")[3]==="-"&&f.split(" ")[2]==="-",ge=L.filter(x=>sirve(x.f)).map(x=>({f:gemela(x.f),p:x.p}));while(L.length<tot&&ge.length)L.push(ge.splice(Math.random()*ge.length|0,1)[0]);L.sort((a,b)=>b.p-a.p);
    const porN=L.length/11;sal[k]=L.map((x,i)=>[Math.min(11,Math.floor(i/porN)+1),x.f]);console.log(k,L.length,Array.from({length:11},(_,n)=>{const z=L.filter((x,i)=>sal[k][i][0]===n+1);return`N${n+1}: ${z.length} (${Math.round(z.reduce((a,x)=>a+x.p,0)/z.length/12*100)} %)`}).join(" · "))}
  fs.writeFileSync(path.join(__dirname,"finales-examen.json"),JSON.stringify(sal).replace(/\],\[/g,"],\n["))}
(async()=>{const[q,o,...a]=process.argv.slice(2);if(q==="busca")await busca(o,+a[0],a[1]);else if(q==="mide")await mide(o,+a[0],+a[1],a.slice(2));else if(q==="reparte")reparte([o,...a]);else console.log("uso: busca, mide o reparte (ver arriba)");process.exit()})();
