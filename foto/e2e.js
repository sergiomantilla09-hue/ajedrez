const F=require('/home/claude/repo/foto.js'),fs=require('fs');const m=fs.readFileSync('/home/claude/repo/foto-modelo.bin');F.loadNet(m.buffer.slice(m.byteOffset,m.byteOffset+m.length));
const T=JSON.parse(fs.readFileSync('e2e/t.json'));let ok=0,n=0,sq=0,perf=0,ms=0,flag=0,bad=0,kings=0;
for(const f in T){const b=fs.readFileSync(f),w=b.readUInt32LE(0),h=b.readUInt32LE(4),g=new Uint8Array(b.buffer,b.byteOffset+8,w*h),t=Date.now(),r=F.find(g,w,h);ms+=Date.now()-t;n++;
 const c=Math.hypot(T[f].q[1][0]-T[f].q[0][0],T[f].q[1][1]-T[f].q[0][1])/8,e=r.q?Math.max(...r.q.map((p,i)=>Math.hypot(p[0]-T[f].q[i][0],p[1]-T[f].q[i][1])))/c:9;
 if(e<.25)ok++;else console.log('detección',f,'error casillas',e.toFixed(2),'s',r.s.toFixed(2),T[f].book?'libro':'pantalla');
 const x=F.read(g,w,h,T[f].q);let d=0;for(let i=0;i<64;i++)if(!'Kk'.includes(T[f].b[i])&&x.b[i]!=='K'&&x.b[i]!=='k'&&!((i<8||i>55)&&'Pp'.includes(T[f].b[i]))){sq++;if(x.b[i]!==T[f].b[i]){d++;bad++;if(x.p[i]<.75)flag++}}if(!d)perf++}
console.log('detectados',ok+'/'+n,'ms',ms/n|0,'casillas ok',(1-bad/sq).toFixed(4),'tableros perfectos',perf+'/'+n,'errores marcados',flag+'/'+bad)
