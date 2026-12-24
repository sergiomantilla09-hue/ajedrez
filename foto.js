// Lectura de tableros en fotos: corre en un proceso aparte (worker) para no congelar la pantalla, y todo pasa en el teléfono.
// 1) find: busca las 4 esquinas del tablero por el patrón claro/oscuro de las casillas (sirve con tramado de libro o colores).
// 2) read: endereza el tablero y reconoce cada casilla con una red pequeña entrenada con diagramas generados (foto-modelo.bin).
"use strict";
const PIE=".PNBRQKpnbrqk";
// homografía que lleva el tablero (0..8, 0..8) a las 4 esquinas [arriba izq, arriba der, abajo der, abajo izq]
function homog(q){const s=[[0,0],[8,0],[8,8],[0,8]],A=[];
  for(let i=0;i<4;i++){const[x,y]=s[i],[u,v]=q[i];A.push([x,y,1,0,0,0,-u*x,-u*y,u],[0,0,0,x,y,1,-v*x,-v*y,v])}
  for(let c=0;c<8;c++){let p=c;for(let r=c+1;r<8;r++)if(Math.abs(A[r][c])>Math.abs(A[p][c]))p=r;[A[c],A[p]]=[A[p],A[c]];const d=A[c][c]||1e-12;
    for(let r=0;r<8;r++)if(r!==c){const f=A[r][c]/d;if(f)for(let k=c;k<9;k++)A[r][k]-=f*A[c][k]}}
  const h=A.map((r,i)=>r[8]/(r[i]||1e-12));h.push(1);return h}
const at=(h,x,y)=>{const w=h[6]*x+h[7]*y+h[8];return[(h[0]*x+h[1]*y+h[2])/w,(h[3]*x+h[4]*y+h[5])/w]};
function shrink(g,w,h,W,H){const o=new Float32Array(W*H),fx=w/W,fy=h/H;
  for(let y=0;y<H;y++){const y0=Math.floor(y*fy),y1=Math.max(y0+1,Math.min(h,Math.ceil((y+1)*fy)));
    for(let x=0;x<W;x++){const x0=Math.floor(x*fx),x1=Math.max(x0+1,Math.min(w,Math.ceil((x+1)*fx)));let s=0;
      for(let j=y0;j<y1;j++)for(let i=x0;i<x1;i++)s+=g[j*w+i];o[y*W+x]=s/((y1-y0)*(x1-x0))}}
  return o}
function integral(g,w,h){const I=new Float64Array((w+1)*(h+1));for(let y=0;y<h;y++){let s=0;for(let x=0;x<w;x++){s+=g[y*w+x];I[(y+1)*(w+1)+x+1]=I[y*(w+1)+x+1]+s}}return{I,w,h}}
function box(T,x,y,r){let x0=Math.round(x-r),x1=Math.round(x+r)+1,y0=Math.round(y-r),y1=Math.round(y+r)+1;if(x0<0)x0=0;if(y0<0)y0=0;if(x1>T.w)x1=T.w;if(y1>T.h)y1=T.h;if(x1<=x0||y1<=y0)return-1;
  const W=T.w+1,I=T.I;return(I[y1*W+x1]-I[y0*W+x1]-I[y1*W+x0]+I[y0*W+x0])/((x1-x0)*(y1-y0))}
// qué tanto se parece a un tablero: en cada cruce interior, dos esquinas claras y dos oscuras (1 = perfecto)
const vtx=(a,b,c,d,s)=>{if(a<0||b<0||c<0||d<0)return-.3;const m=(a+b+c+d)/4,ss=(a-m)**2+(b-m)**2+(c-m)**2+(d-m)**2;return s*(a+d-b-c)/(2*Math.sqrt(ss+30))};
function scoreQ(T,q,off,rad,oy=off){const h=homog(q),cell=Math.hypot(q[1][0]-q[0][0]+q[2][0]-q[3][0],q[1][1]-q[0][1]+q[2][1]-q[3][1])/16;let s=0;
  for(let j=1;j<8;j++)for(let i=1;i<8;i++){const p=(dx,dy)=>{const[x,y]=at(h,i+dx,j+dy);return box(T,x,y,rad*cell)};
    s+=vtx(p(-off,-oy),p(off,-oy),p(-off,oy),p(off,oy),(i+j)&1?-1:1)}
  return s/49}
// comprobación completa: la casilla entera tiene que ser clara u oscura. Los renglones de texto inclinados engañan a la medida simple, a esta no.
const full=(T,q)=>(scoreQ(T,q,.13,.08)+scoreQ(T,q,.36,.08)+scoreQ(T,q,.13,.08,.38)+scoreQ(T,q,.38,.08,.13))/4;
function find(g,w,h){
  const k=Math.min(1,340/Math.max(w,h)),W=Math.round(w*k),H=Math.round(h*k),T=integral(shrink(g,w,h,W,H),W,H),cand=[],mn=Math.min(W,H);
  for(let S=mn*1.02;S>Math.max(60,mn*.26);S/=1.075){const c=S/8,st=Math.max(1.5,S/34),r=c*.12;
    for(const deg of[0,-5,5,-10,10]){const co=Math.cos(deg*Math.PI/180)*c,si=Math.sin(deg*Math.PI/180)*c,m=S/2;
      for(let cy=m*.97;cy<=H-m*.97;cy+=st)for(let cx=m*.97;cx<=W-m*.97;cx+=st){let s=0,n=0,cut=false;
        // cruces en orden salteado para descartar rápido
        for(let z=0;z<49;z++){const v=(z*19)%49,i=v%7-3,j=(v/7|0)-3,x=cx+i*co-j*si,y=cy+i*si+j*co,a=.24;
          const ax=a*(co-si),ay=a*(si+co),bx=a*(co+si),by=a*(si-co);
          s+=vtx(box(T,x-ax,y-ay,r),box(T,x+bx,y+by,r),box(T,x-bx,y-by,r),box(T,x+ax,y+ay,r),(i+j)&1?-1:1);n++;
          if(n===10&&s<2.2||n===22&&s<6){cut=true;break}}
        if(!cut)cand.push({s:s/49,cx,cy,S,deg})}}}
  cand.sort((a,b)=>b.s-a.s);const top=[];
  for(const c of cand){if(top.length>=40)break;if(top.every(t=>Math.abs(t.cx-c.cx)+Math.abs(t.cy-c.cy)>c.S*.07||Math.abs(t.S-c.S)>c.S*.12))top.push(c)}
  if(!top.length)return{q:null,s:0};
  const k2=Math.min(1,820/Math.max(w,h)),W2=Math.round(w*k2),H2=Math.round(h*k2),T2=integral(shrink(g,w,h,W2,H2),W2,H2);let best=null;
  const sq=c=>{const f=k2/k,a=c.deg*Math.PI/180,co=Math.cos(a)*c.S/2*f,si=Math.sin(a)*c.S/2*f,x=c.cx*f,y=c.cy*f;return[[-1,-1],[1,-1],[1,1],[-1,1]].map(([i,j])=>[x+i*co-j*si,y+i*si+j*co])};
  for(const c of top){c.q=sq(c);c.f=c.s-Math.max(0,.35-full(T2,c.q))*3}top.sort((a,b)=>b.f-a.f);top.length=Math.min(top.length,7);
  const climb=(q,steps)=>{let s=0;for(const[st,off,rad]of steps){s=scoreQ(T2,q,off,rad);
      for(let it=0;it<14;it++){let up=false;const cell=Math.hypot(q[1][0]-q[0][0],q[1][1]-q[0][1])/8,d=st*cell;
        const tr=n=>{const v=scoreQ(T2,n,off,rad);if(v>s+1e-4){s=v;q=n;up=true}};
        for(const[ex,ey]of[[d,0],[-d,0],[0,d],[0,-d]]){tr(q.map(p=>[p[0]+ex,p[1]+ey]));for(let i=0;i<4;i++)tr(q.map((p,j)=>j===i?[p[0]+ex,p[1]+ey]:p));for(let i=0;i<4;i++)tr(q.map((p,j)=>j===i||j===(i+1)%4?[p[0]+ex,p[1]+ey]:p))}
        if(!up)break}}
    return{q,s}};
  for(const c of top){const r=climb(c.q,[[.35,.24,.12],[.15,.2,.11]]);r.f=full(T2,r.q);r.s-=Math.max(0,.45-r.f)*3;if(!best||r.s>best.s)best=r}
  const fin=climb(best.q,[[.1,.15,.1],[.05,.12,.09],[.025,.1,.08]]);
  // con las esquinas ya puestas, se mide de nuevo con la separación normal
  return{q:fin.q.map(p=>[p[0]/k2,p[1]/k2]),s:full(T2,fin.q)}}
// recorte de cada casilla, igual que en el entrenamiento: 32×32, 12 % de margen, promedio de 2×2
function cells(g,w,h,q){const cell=Math.max(...[0,1,2,3].map(i=>Math.hypot(q[(i+1)%4][0]-q[i][0],q[(i+1)%4][1]-q[i][1])))/8,k=Math.min(1,42/cell);
  if(k<1){const W=Math.round(w*k),H=Math.round(h*k);g=shrink(g,w,h,W,H);q=q.map(p=>[(p[0])*W/w-.5,(p[1])*H/h-.5]);w=W;h=H}
  const H=homog(q),out=new Float32Array(64*1024),X=new Float32Array(512);for(let c=0;c<8;c++)for(let i=0;i<64;i++)X[c*64+i]=c+(i+.5)/64*1.24-.12;
  for(let j=0;j<512;j++)for(let i=0;i<512;i++){let[x,y]=at(H,X[i],X[j]);x=Math.max(0,Math.min(w-1.001,x));y=Math.max(0,Math.min(h-1.001,y));const a=x|0,b=y|0,u=x-a,v=y-b,p=b*w+a;
    out[((j>>6)*8+(i>>6))*1024+((j&63)>>1)*32+((i&63)>>1)]+=.25*((g[p]*(1-u)+g[p+1]*u)*(1-v)+(g[p+w]*(1-u)+g[p+w+1]*u)*v)}
  const lo=Float32Array.from(out).sort()[Math.floor(65536*.02)],hi=[];for(let c=0;c<64;c++)hi.push(out.slice(c*1024,c*1024+1024).sort()[972]);
  for(let c=0;c<64;c++){const r=c>>3,f=c&7;let m=0;for(let y=Math.max(0,r-1);y<=Math.min(7,r+1);y++)for(let x=Math.max(0,f-1);x<=Math.min(7,f+1);x++)m=Math.max(m,hi[y*8+x]);
    m=Math.max(m,lo+20)-lo;for(let i=c*1024;i<c*1024+1024;i++)out[i]=Math.max(-.2,Math.min(1.3,(out[i]-lo)/m))-.5}
  return out}
let NET=null;
// archivo: por capa, [nº de datos, escala] + pesos en 8 bits; sesgos en 32 bits
function loadNet(buf){const dv=new DataView(buf);let o=0;const n=dv.getUint32(o,true);o+=4;const L=[];for(let i=0;i<n;i++){const ty=dv.getUint32(o,true),len=dv.getUint32(o+4,true),sc=dv.getFloat32(o+8,true);o+=12;const a=new Float32Array(len);
    if(ty)for(let j=0;j<len;j++,o+=4)a[j]=dv.getFloat32(o,true);else{for(let j=0;j<len;j++)a[j]=dv.getInt8(o+j)*sc;o+=len+(4-len%4)%4}L.push(a)}
  NET=L}
function conv(x,N,ci,w,b,k,st){const co=b.length,M=Math.ceil(N/st),y=new Float32Array(M*M*co),tot=Math.max(0,(M-1)*st+k-N),pad=tot>>1;
  for(let r=0;r<M;r++)for(let c=0;c<M;c++){const oy=(r*M+c)*co;for(let q=0;q<co;q++)y[oy+q]=b[q];
    for(let i=0;i<k;i++){const Y=r*st+i-pad;if(Y<0||Y>=N)continue;for(let j=0;j<k;j++){const X=c*st+j-pad;if(X<0||X>=N)continue;
      for(let p=0;p<ci;p++){const v=x[(Y*N+X)*ci+p];if(v){const wo=((i*k+j)*ci+p)*co;for(let q=0;q<co;q++)y[oy+q]+=v*w[wo+q]}}}}
    for(let q=0;q<co;q++)if(y[oy+q]<0)y[oy+q]=0}
  return y}
function pool(x,N,c){const M=N>>1,y=new Float32Array(M*M*c);for(let r=0;r<M;r++)for(let k=0;k<M;k++)for(let q=0;q<c;q++){const p=(r*2*N+k*2)*c+q;y[(r*M+k)*c+q]=Math.max(x[p],x[p+c],x[p+N*c],x[p+N*c+c])}return y}
function dense(x,w,b,relu){const co=b.length,y=Float32Array.from(b);for(let p=0;p<x.length;p++){const v=x[p];if(v)for(let q=0;q<co;q++)y[q]+=v*w[p*co+q]}if(relu)for(let q=0;q<co;q++)if(y[q]<0)y[q]=0;return y}
function classify(x){const[w1,b1,w2,b2,w3,b3,w4,b4,w5,b5]=NET;let a=conv(x,32,1,w1,b1,5,2);a=pool(conv(a,16,b1.length,w2,b2,3,1),16,b2.length);a=pool(conv(a,8,b2.length,w3,b3,3,1),8,b3.length);
  const y=dense(dense(a,w4,b4,true),w5,b5,false),m=Math.max(...y);let s=0;for(let i=0;i<13;i++)s+=y[i]=Math.exp(y[i]-m);for(let i=0;i<13;i++)y[i]/=s;return y}
// arma la posición respetando las reglas: un rey por color y ningún peón en la primera ni en la última fila
function read(g,w,h,q){const c=cells(g,w,h,q),P=[];for(let i=0;i<64;i++){const p=classify(c.subarray(i*1024,i*1024+1024));if(i<8||i>55)p[1]=p[7]=0;P.push(p)}
  const arg=(p,no)=>{let b=0,v=-1;for(let k=0;k<13;k++)if(!no.includes(k)&&p[k]>v){v=p[k];b=k}return b},B=P.map(p=>arg(p,[6,12]));
  for(const K of[6,12]){let bi=-1,bv=.002;for(let i=0;i<64;i++)if(P[i][K]>bv&&!(K===12&&B[i]===6)){bv=P[i][K];bi=i}if(bi>=0)B[bi]=K}
  return{b:B.map(k=>PIE[k]).join(""),p:B.map((k,i)=>+P[i][k].toFixed(3))}}
if(typeof module!=="undefined")module.exports={find,read,loadNet,cells,classify,homog};
else{let ready=null;self.onmessage=async e=>{const d=e.data;try{
  let r;if(d.op==="find")r=find(d.g,d.w,d.h);
  else{if(!ready)ready=fetch("foto-modelo.bin").then(x=>{if(!x.ok)throw new Error("modelo");return x.arrayBuffer()}).then(loadNet).catch(x=>{ready=null;throw x});await ready;r=read(d.g,d.w,d.h,d.q)}
  self.postMessage({id:d.id,r})}catch(x){self.postMessage({id:d.id,err:String(x&&x.message||x)})}}}
