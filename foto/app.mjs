import fs from 'fs';const s=fs.readFileSync('/home/claude/repo/index.html','utf8');
const a=s.lastIndexOf('const ART=')>=0?s.lastIndexOf('const ART='):0,b=s.indexOf('// ---------- estado ----------');
const pre=s.slice(0,a).match(/const BASE=.*?;/s);const code=(pre&&!s.slice(a,b).includes('const BASE=')?pre[0]:'')+'const isW=p=>p===p.toUpperCase();'+s.slice(a,b).replace(/const isW=[^;]*;/,'')+';return svgOf';
const f=new Function(code)();fs.mkdirSync('app',{recursive:true});for(const p of 'PNBRQKpnbrqk')fs.writeFileSync('app/'+(p<'a'?'w':'b')+p.toUpperCase()+'.svg',f(p).replace('<svg ','<svg xmlns="http://www.w3.org/2000/svg" '));
