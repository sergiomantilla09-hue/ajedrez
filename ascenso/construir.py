# Dibujos de «El Ascenso»: los once mundos del camino de Estudiar, cada uno a la manera de un artista (DISENO 5.4p).
# Todo es composición propia: se evoca el estilo, no se copia ninguna obra ni firma. Las caras salen de ../grandes/*.svg.
# python3 ascenso/construir.py  -> *.svg (jugadores j-, puertas p, objetos), f*.webp (fondos) y los escaques dentro de index.html
import re,math,random,os,sys
K='#1b1410';W,H=360,620
AQ=os.path.dirname(os.path.abspath(__file__));RA=os.path.dirname(AQ)
B={f[:-4]:re.sub(r'^.*?<svg[^>]*>|</svg>\s*$','',open(RA+'/grandes/'+f).read(),flags=re.S) for f in sorted(os.listdir(RA+'/grandes')) if f.endswith('.svg')}
PZ=dict(p="M50 14a15 15 0 0 1 9 27l8 6H58c1 16 6 26 15 34H27c9-8 14-18 15-34H33l8-6a15 15 0 0 1 9-27ZM22 85h56v11H22Z",b="M50 6a6 6 0 0 1 4 10c12 9 18 19 18 29 0 8-4 14-10 18 1 8 4 13 9 18H29c5-5 8-10 9-18-6-4-10-10-10-18 0-10 6-20 18-29a6 6 0 0 1 4-10ZM20 85h60v11H20Z",r="M26 12h11v8h8v-8h10v8h8v-8h11v22l-8 7 3 32 8 8H23l8-8 3-32-8-7ZM18 85h64v11H18Z",q="M50 6a7 7 0 0 1 4 13l9 23 12-18a6 6 0 1 1 8 4L73 70l4 11H23l4-11L17 28a6 6 0 1 1 8-4l12 18 9-23a7 7 0 0 1 4-13ZM18 85h64v11H18Z",k="M46 2h8v7h8v8h-8v8c5 1 8 4 8 8l12 3-9 25 5 20H30l5-20-9-25 12-3c0-4 3-7 8-8v-8h-8V9h8ZM18 85h64v11H18Z",
n="M30 90C31 78 36 68 43 60C38 58 35 55 33 52L19 54C12 54 9 50 10 45L15 37C21 29 29 21 37 15L42 1L48 10L53 0L57 12C68 19 77 31 78 48C79 62 76 76 75 90ZM18 100C20 92 25 88 30 86H80C86 89 91 94 92 100Z")
g=lambda x,y,s,h,r=0,sy=None:f'<g transform="translate({x} {y}) rotate({r}) scale({s} {sy or s})">{h}</g>'
P=lambda d,f='none',st=K,w=2.4,x='':f'<path d="{d}" fill="{f}" stroke="{st}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {x}/>'
pz=lambda k,x,y,s,f,st=K,w=4.5,r=0,sy=None:g(x,y,s/100,g(-50,-98,1,P(PZ[k],f,st,w)),r,sy and sy/100)
C=lambda x,y,r,f,x2='':f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{f}" {x2}/>'
R=lambda x,y,w,h,f,x2='':f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}" {x2}/>'
T=lambda x,y,z,c,t,a='middle',x2='':f'<text x="{x}" y="{y}" font-size="{z}" fill="{c}" text-anchor="{a}" {x2}>{t}</text>'
rgb=lambda h:tuple(int((h if len(h)==7 else '#'+''.join(c*2 for c in h[1:]))[i:i+2],16) for i in(1,3,5))
lum=lambda h:sum(a*b for a,b in zip(rgb(h),(.3,.59,.11)))
def tinta(v,f): return re.sub(r'#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b',lambda m:f(m[0]),v)
def rampa(*cs): # de oscuro a claro
  return lambda h:cs[min(len(cs)-1,int(lum(h)/256*len(cs)))]
def busto(k,x,y,s,f=None,r=0,sy=None,v=None): # x,y = centro de abajo
  v=v or B[k];v=tinta(v,f) if f else v;return g(x,y,s,g(-44,-104,1,v),r,sy)
def curva(p): # Catmull-Rom
  d=f'M{p[0][0]:.1f} {p[0][1]:.1f}'
  for i in range(len(p)-1):
    a,b,c,e=p[max(0,i-1)],p[i],p[i+1],p[min(len(p)-1,i+2)]
    d+=f'C{b[0]+(c[0]-a[0])/6:.1f} {b[1]+(c[1]-a[1])/6:.1f} {c[0]-(e[0]-b[0])/6:.1f} {c[1]-(e[1]-b[1])/6:.1f} {c[0]:.1f} {c[1]:.1f}'
  return d
SA={}
def obj(n,w,h,s,d=''): SA[n]=(w,h,f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-w/2:g} {-h} {w} {h}" width="{w}" height="{h}">'+(f'<defs>{d}</defs>' if d else '')+s+'</svg>')
FT='font-family="-apple-system,system-ui,Inter,Arial,sans-serif" font-weight="800"'
RAMAS=[('e4',['c5 Siciliana','e6 Francesa','c6 Caro-Kann','e5 Abiertas']),('d4',['d5 Cerradas','Cf6 Indias','f5 Holandesa','e6 Francesa'])]
def arbol(n,v,copa,tronco,rot,ro,tj='#fff',st=K): # el árbol de aperturas, a la manera de cada mundo: copa y tronco dibujados, rótulo(x,y,ancho,i)
  j,L=RAMAS[v];s=tronco+copa
  for i,t in enumerate(L):
    x,y=((-10,-94),(10,-121),(-8,-148),(8,-175))[i];w=len(t)*7.2+16;s+=ro(x,y,w,i)+f'<text x="{x}" y="{y+4.5}" font-size="12.5" text-anchor="middle" fill="{rot[i] if isinstance(rot,list) else rot}" {FT}>{t}</text>'
  obj(n,150,216,s+f'<text x="0" y="-32" font-size="14" text-anchor="middle" fill="{tj}" {FT}>{j}</text>')
COPA='M-46 -78C-74 -96 -60 -130 -52 -134C-66 -172 -30 -186 -22 -182C-10 -212 30 -206 34 -184C62 -184 66 -150 54 -138C72 -116 56 -82 36 -86C16 -68 -26 -66 -46 -78Z'
TRON='M-15 -2C-9 -50 -9 -80 -8 -118H8C9 -80 9 -50 15 -2Z'
som=lambda r,o=.2:f'<ellipse cx="0" cy="-4" rx="{r}" ry="{r*.16:.1f}" fill="#000" opacity="{o}"/>'
JUG={1:['polgar','morphy'],2:['alekhine'],3:['steinitz','menchik'],4:['lasker'],5:['anand'],6:['hou'],7:['capablanca','ding','nakamura'],8:['karpov','caruana','kasparov'],9:['fischer','tal'],10:['carlsen'],11:['gukesh']}
jug=lambda k,s,d='':obj('j-'+k,120,132,g(0,0,1,s),d)

# ---- 1 Pollock
cP=['#1a1712','#1a1712','#fbf7ea','#fbf7ea','#7f8a8c','#b5642a','#d6a22a','#2c6f74','#a92c22']
def chorro(q,c,w,n=9,x=0,y=0,paso=95,o=1):
  a=q.uniform(0,6.3);p=[]
  for _ in range(n):p.append((x,y));a+=q.uniform(-1.5,1.5);x+=math.cos(a)*q.uniform(.3,1)*paso;y+=math.sin(a)*q.uniform(.3,1)*paso
  h=P(curva(p),'none',c,w,f'opacity="{o}"' if o<1 else '')
  for a1,b1 in p:
    if q.random()<.75:h+=C(a1,b1,w*q.uniform(.7,2.1),c)
    for _ in range(q.randint(0,4)):h+=C(a1+q.gauss(0,16),b1+q.gauss(0,16),q.uniform(.6,2.8),c)
  return h
def mancha(q,x,y,r,c,n=15):
  p=[(x+math.cos(a*2*math.pi/n)*r*q.uniform(.85,1.15),y+math.sin(a*2*math.pi/n)*r*q.uniform(.85,1.15)) for a in range(n)];return P(curva(p+[p[0]]),c,c,1)+''.join(C(x+math.cos(a)*r*z,y+math.sin(a)*r*z,q.uniform(1,3.6),c) for a,z in((q.uniform(0,6.3),q.uniform(1.12,1.32)) for _ in range(14)))
q=random.Random(5)
for n,k,z,f,w,h in(('1a','n',84,'#1a1712',96,122),('1b','q',80,'#fbf7ea',92,118),('1c','r',66,'#a92c22',78,102),('1d','p',64,'#d6a22a',72,100)):
  o='#1a1712' if f!='#1a1712' else '#fbf7ea';y=-h+z+4
  obj(n,w,h,pz(k,0,y,z,f,o,5)+''.join(P(f'M{x} {y-4}q{q.uniform(-3,3):.1f} {l/2} 0 {l}','none',f,3.4)+C(x,y+l-3,3.4,f) for x,l in((-15,18),(2,30),(17,13)))+''.join(C(q.gauss(0,w*.3),q.uniform(-h+8,-8),q.uniform(1,2.6),q.choice(cP)) for _ in range(12)))
cr=''.join(mancha(q,x,y,r,c) for x,y,r,c in((0,-138,50,'#2c6f74'),(-24,-110,34,'#1a1712'),(24,-160,32,'#d6a22a'),(26,-108,32,'#fbf7ea'),(-24,-166,28,'#fbf7ea')))+''.join(chorro(q,c,1.8,4,0,-138,34) for c in('#1a1712','#a92c22','#fbf7ea'))
arbol('1t',0,cr,P(TRON,'#1a1712','#1a1712',3),'#fff',lambda x,y,w,i:R(x-w/2,y-12,w,24,['#a92c22','#1d5a60','#1a1712','#8a4414'][i],'rx="9" stroke="#fbf7ea" stroke-width="1.6"'))
for i,k in enumerate(JUG[1]):
  a,b=(('#2c6f74','#d6a22a'),('#a92c22','#fbf7ea'))[i]
  jug(k,mancha(q,0,-66,52,a)+mancha(q,0,-66,43,b)+busto(k,0,-14,1.06,rampa('#1a1712','#1a1712','#a92c22' if i==0 else '#2c6f74','#d6a22a','#fff8e6'))+''.join(chorro(q,c,1.6,4,q.uniform(-30,30),-60,30) for c in(a,'#1a1712')))

# ---- 2 Dalí
lin=lambda i,a,b,x2=1,y2=0:f'<linearGradient id="{i}" x1="0" y1="0" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
dG=lin('d3','#fff3cf','#c98d3c')
obj('2a',124,176,P('M-34-6L-60-2M-14-6L-40-2M22-6L-6-2M38-6L10-2','none','#5a3216',3,'opacity=".45"')+'<g transform="translate(-4 -212)">'+''.join(P(f'M{a} 118Q{a+b} 150 {a} 164Q{a-b} 184 {a+1} 206','none','#6b4326',2.6) for a,b in((-26,4),(-8,-4),(20,4),(34,-3)))+P('M-32 120Q-34 96-8 96H20Q30 74 38 58L34 46 44 50 50 40 54 54Q66 66 74 78Q70 86 60 82L52 80Q46 100 42 120Q6 130-32 120Z','#e9dcc3','#6b4326',2.2)+C(52,62,2.4,'#6b4326')+P('M-32 104Q-48 116-42 136','none','#6b4326',2.6)+pz('r',4,97,40,'#c8553d','#6b4326',5)+'</g>')
rel=P('M322 346V238M300 226Q322 246 344 226','none','#7a4a22',5)+P('M284 222Q280 188 300 186Q322 180 344 186Q358 190 354 226Q356 258 350 288Q344 300 337 288Q334 262 338 240Q328 226 314 234Q312 258 308 270Q300 278 294 266Q286 246 284 222Z','#b5532f','#5a2a16',2.4)+P('M296 186q-2-10 8-11t9 9M330 183q0-9 9-8t8 10','#ffd34d','#5a2a16',2)+'<g transform="translate(303 212) rotate(-8) scale(1 1.25)">'+C(0,0,14,'#fff6e0','stroke="#5a2a16" stroke-width="2"')+P('M0 0V-9M0 0L7 4','none','#241309',2)+'</g>'+P('M331 200Q344 190 350 204Q354 232 348 262Q342 270 338 258Q342 236 332 222Q326 210 331 200Z','#fff6e0','#5a2a16',2)+P('M341 214L340 200M341 214Q347 226 344 240','none','#241309',2)
obj('2b',84,180,som(20)+g(-319,-352,1,rel))
obj('2c',84,140,som(22)+P('M-24-6V-70M-34-74Q-24-62-14-74','none','#7a4a22',4)+P(PZ['q'],'url(#d3)','#7a4a22',3,'transform="translate(-34 -132) rotate(9 50 50) scale(.74 1)"')+P('M-30-54Q-34-20-26-16Q-18-14-18-46M8-46Q8-22 16-22Q24-24 24-52','#c98d3c','#7a4a22',2),dG)
obj('2d',70,104,som(26)+P(PZ['r'],'url(#d3)','#7a4a22',4,'transform="translate(-38 -98) scale(.76 .98)"')+''.join(R(-14,y,28,13,'#e2b06a','stroke="#7a4a22" stroke-width="1.8"')+C(0,y+7,2,'#7a4a22') for y in(-62,-45))+P('M-14-30h28l5 9h-38Z','#8a5526','#7a4a22',1.8)+R(-19,-21,38,8,'#e2b06a','stroke="#7a4a22" stroke-width="1.8"'),dG)
jug('alekhine','<ellipse cx="6" cy="-7" rx="46" ry="5" fill="#4a2510" opacity=".35"/>'+P('M0-6V-44M-13-46Q0-32 13-46','none','#6b4326',5)+'<g transform="translate(0 -40) skewX(-9) rotate(-5)">'+g(-44,-94,1,B['alekhine'],0,1)+'</g>'+P('M-40-44Q-46-22-36-12Q-28-8-28-24Q-28-38-20-42Q10-32 24-42Q30-26 28-16Q34-8 38-20Q40-34 42-46Q0-52-40-44Z','#3a3f52',K,2))

# ---- 3 Van Gogh
def trazo(x,y,a,l,c,w,cu=0,x2=''):return P(f'M{x-math.cos(a)*l/2:.1f} {y-math.sin(a)*l/2:.1f}q{math.cos(a)*l/2-math.sin(a)*cu:.1f} {math.sin(a)*l/2+math.cos(a)*cu:.1f} {math.cos(a)*l:.1f} {math.sin(a)*l:.1f}','none',c,w,x2)
q=random.Random(11);tr=lambda x,y,a,l,cs,w:trazo(x,y,a+q.gauss(0,.2),l,q.choice(cs),w)
oro=['#ffe27a','#c97a12','#fff0b0','#f4c430']
obj('3a',60,190,g(-49*.96,-190,.96,P(PZ['b'],'#12352b','#0c211d',4),0,1.95)+''.join(trazo(q.gauss(0,8),-q.uniform(20,172),-1.57+q.gauss(0,.35),18,q.choice(['#1f5a3f','#3f7f4a','#0c211d','#77a052']),3) for _ in range(70)))
for n,k,z,f,w,h in(('3b','n',88,'#e8a317',96,96),('3c','r',76,'#c8553d',84,84)):
  cs=oro if k=='n' else ['#e8845a','#8f2f1e','#ffb58a','#d9663f'];o=pz(k,0,-5,z,f,'#3a1f0c',5)
  for _ in range(26):
    y=q.uniform(-z*.62,-16);o+=tr(q.uniform(-z*.17,z*.17),y,1.35,11,cs,2.6)
  o+=''.join(tr(-z*.3+i*z*.066,-8,.05,9,cs,2.6) for i in range(10));obj(n,w,h,o)
def gira(x,y,r,a0=0):
  return ''.join(g(x,y,1,P(f'M0 {-r*.45}Q{r*.34} {-r*.8} 0 {-r*1.2}Q{-r*.34} {-r*.8} 0 {-r*.45}Z',['#f4c430','#ffde59','#e8a317'][i%3],'#7a4a10',1.4),a0+i*24) for i in range(15))+C(x,y,r*.56,'#5a3214','stroke="#3a1f0c" stroke-width="2"')+''.join(R(x-9+i*4.5,y-9+j*4.5,4.5,4.5,'#d99a3a' if (i+j)%2 else '#3a1f0c') for i in range(4) for j in range(4))
obj('3d',96,150,P('M0-4Q-6-50 4-104M0-30Q-26-40-34-62','none','#3f7f3a',6)+P('M2-46Q24-66 38-54Q26-34 2-40ZM-4-22Q-30-26-36-10Q-18-2-2-14Z','#5a9a48','#234a22',2)+gira(6,-108,30)+gira(-28,-66,17,10))
def vg(k,x0,cs_t,extra=''):
  halo=C(0,-62,54,'#2a7f86' if x0==0 else '#d99a1e')+''.join(trazo(math.cos(a)*r,-62+math.sin(a)*r,a+1.57,14,q.choice(['#1f5f70','#5fb3a8','#9fd6c0','#2a7f86'] if x0==0 else ['#f4c430','#ffe27a','#c97a12','#e8a317']),4) for a,r in((q.uniform(0,6.3),q.uniform(30,56)) for _ in range(150)))
  o=halo+busto(k,0,-10,1.04);bx=lambda u,v:((u-44)*1.04,-10+(v-104)*1.04)
  for u0,v0,su,sv,n,cs,a in cs_t:
    for _ in range(n):
      x,y=bx(q.gauss(u0,su*.75),min(101,q.gauss(v0,sv*.75)));o+=trazo(x,y,a+q.gauss(0,.25),8,q.choice(cs),2.2)
  jug(k,o)
piel=['#e59a70','#ffd9a8','#c9d08a','#ffe6c0'];az=['#6f7fc4','#2c2f6b','#9c6fb0']
vg('steinitz',0,((44,82,12,8,55,['#e0702a','#b8481a','#f39a3f','#7d2f10'],1.45),(44,30,10,3.5,14,['#ffe0b0','#f0b98a','#fff0c8'],.1),(32,59,3,2,7,piel,.7),(57,59,3,2,7,piel,2.4),(16,34,2.5,5,8,['#e0702a','#7d2f10'],1.3),(72,34,2.5,5,8,['#e0702a','#7d2f10'],1.8),(15,97,5,3,12,az,-.6),(73,97,5,3,12,az,.6)))
vg('menchik',1,((44,19,12,3,22,['#6b4a2a','#a9773f','#3a2414'],.1),(31,58,3,2,7,piel,.7),(57,58,3,2,7,piel,2.4),(16,96,7,3,16,['#3f8f6a','#9fd6c0','#1f5f50'],-.5),(72,96,7,3,16,['#3f8f6a','#9fd6c0','#1f5f50'],.5)))

# ---- 4 Mondrian
kM,rM,aM,zM,bM='#141414','#d8261c','#f5c518','#1b4da0','#f6f2e7'
blo=lambda x,y,u,rs,w=4:''.join(f'<rect x="{x+i*u:g}" y="{y+j*u:g}" width="{a*u:g}" height="{h*u:g}" fill="{c}" stroke="{kM}" stroke-width="{w}"/>' for i,j,a,h,c in rs)
obj('4a',78,100,blo(-29.5,-96,14,[(0,0,1,1.5,bM),(1.6,0,1,1.5,bM),(3.2,0,1,1.5,bM),(0,1.5,4.2,1,rM),(.6,2.5,3,2.8,bM),(-.4,5.3,5,1.2,zM)]))
obj('4b',62,90,blo(-25,-86,14,[(.9,0,1.8,1.8,aM),(.8,1.8,2,2.7,bM),(0,4.5,3.6,1.4,rM)]))
obj('4c',84,100,blo(-34,-94,15,[(0,1.2,2.4,1.6,bM),(1.5,0,2.6,1.8,aM),(1.9,1.8,2.2,2.8,zM),(.9,4.6,3.9,1.3,rM)]))
obj('4d',88,104,blo(-36,-100,14,[(0,0,1,2.2,aM),(2.05,-.1,1,2.3,rM),(4.1,0,1,2.2,zM),(0,2.2,5.1,1.1,bM),(.9,3.3,3.3,2.4,aM),(-.1,5.7,5.3,1.1,rM)]))
arbol('4t',1,blo(-70,-204,1,[(0,0,62,70,zM),(62,0,78,44,bM),(62,44,78,46,rM),(0,70,40,60,aM),(40,90,60,40,bM),(100,90,40,40,zM)],5),R(-13,-76,26,74,'#fff',f'stroke="{kM}" stroke-width="5"'),kM,lambda x,y,w,i:R(x-w/2,y-12,w,24,'#fff',f'stroke="{kM}" stroke-width="3"'),kM)
m=lambda i,j,w,h,c:(i,j,w,h,c);jug('lasker',R(-57,-129,114,126,bM,f'stroke="{kM}" stroke-width="5"')+blo(-57,-129,1,[(0,96,114,30,zM),(0,0,24,50,aM),(92,0,22,36,rM),(26,24,62,72,'#f3d3ad'),(26,10,62,18,kM),(17,22,12,34,kM),(85,22,12,34,kM),(31,46,24,17,'#fff'),(61,46,24,17,'#fff'),(52,50,11,22,'#e2a878'),(34,73,48,10,kM),(47,86,22,6,rM),(46,98,22,28,bM),(53,101,8,25,rM)],3.6)+R(-57+40,-129+49,9,11,kM)+R(-57+70,-129+49,9,11,kM)+R(-57+30,-129+38,25,5,kM)+R(-57+61,-129+38,25,5,kM))

# ---- 5 Hokusai
az0,az2,az3,cr,ar='#17335f','#3c6e9e','#9cc3cf','#f4ead0','#d8b98a';q=random.Random(3)
cab=lambda x,y,z,r:pz('n',x,y,z,cr,az0,5,r)
obj('5a',130,176,'<g transform="translate(-68 -262)">'+P('M4 260C0 236 0 190 60 150C100 128 142 150 150 186C130 172 112 176 104 194C96 214 104 232 96 260Z',az0,az0,2.4)+''.join(P(f'M{10+i*17} 258C{8+i*13} 236 {16+i*11} 210 {60+i*8} {166+i*8}','none',c,3.6) for i,c in enumerate((az3,az2,cr,az2,az3)))+cab(56,176,46,-22)+cab(90,152,48,-2)+cab(118,184,38,24)+cab(22,214,38,-34)+''.join(C(q.uniform(8,126),q.uniform(96,250),q.uniform(1.4,3),cr,f'stroke="{az0}" stroke-width="1"') for _ in range(20))+'</g>')
barca=lambda w:P(f'M{-w/2} -30Q0 -8 {w/2} -34Q{w*.44} -8 {w*.34} -6H{-w*.3}Q{-w*.44} -10 {-w/2} -30Z',ar,az0,2.4)+P(f'M{-w*.46} -8q{w*.12}-9 {w*.23} 0t{w*.23} 0 {w*.23} 0 {w*.23} 0','none',cr,2.4)
obj('5b',84,96,pz('q',0,-18,72,cr,az0,4.5)+barca(80))
obj('5c',84,96,pz('r',0,-18,68,'#c23b22',az0,4.5)+barca(80))
obj('5d',34,50,R(-16,-49,32,48,'#c23b22','rx="3"')+pz('p',0,-8,36,cr,'#c23b22',0))
obj('5e',60,120,P('M-2-4Q-6-60 4-116M-1-40Q-24-52-28-72M1-70Q22-80 26-98','none','#4a3222',5)+''.join(C(x+a,y+b,5.4,'#e8a0a8',f'stroke="{az0}" stroke-width="1.2"') for x,y in((-20,-70),(20,-98),(2,-108),(-12,-50),(14,-78)) for a,b in((-5,0),(5,0),(0,-6),(0,5))))
jug('anand',busto('anand',0,-20,1.06,lambda h:{0:az0,1:az2,2:ar,3:'#eccb9c',4:cr}[min(4,int(lum(h)/52))])+P('M-59-38Q0-12 59-44Q52-8 38-6H-34Q-54-10-59-38Z',ar,az0,2.6)+P('M-52-27Q0-6 54-32M-44-16Q0-2 48-20','none',az0,1.6)+P('M-59-3q14-11 28 0t28 0 28 0 28 0','none',cr,3))

# ---- 6 Botero
rad=lambda i,a,b,m='':f'<radialGradient id="{i}" cx=".36" cy=".28" r=".9"><stop offset="0" stop-color="{a}"/>'+(f'<stop offset=".65" stop-color="{m}"/>' if m else '')+f'<stop offset="1" stop-color="{b}"/></radialGradient>'
kB='#3a2218';dB=rad('b1','#ffe3c4','#c78259','#efb98c')+rad('b2','#fff6e0','#b98f5a','#e8cfa0')+rad('b3','#7d675e','#2c211f')+rad('b5','#8fae5a','#4c6b34')+rad('b6','#e0533f','#97241f')+rad('b7','#ffb648','#d9731a')
GO={'p':P('M-26 0Q-34-22-14-30Q-24-40-10-46Q-24-62-14-76Q0-90 14-76Q24-62 10-46Q24-40 14-30Q34-22 26 0Q0 8-26 0Z','F',kB,2),'r':P('M-34 0Q-42-20-30-34Q-36-60-34-76Q-38-94-26-96L-22-86H-10L-8-97H8L10-86H22L26-96Q38-94 34-76Q36-60 30-34Q42-20 34 0Q0 10-34 0Z','F',kB,2),'n':P('M-34 0Q-42-20-26-28Q-22-44-10-52Q-34-42-46-52Q-54-66-36-78Q-24-92-10-98L-6-110 6-100Q38-94 40-58Q42-38 32-26Q42-16 36 0Q0 10-34 0Z','F',kB,2)+C(-16,-78,2.4,kB)+P('M-46-58q4 3 8 1M18-94q14 14 12 40M10-96q12 14 10 34','none',kB,1.8)}
go=lambda t,z,f:som(z*40,.22)+g(0,-9,z,GO[t].replace('"F"',f'"url(#{f})"'))
obj('6a',100,120,go('n',.96,'b2'),dB);obj('6b',84,108,go('r',.96,'b3'),dB);obj('6c',66,92,go('p',.94,'b6'),dB)
obj('6d',112,86,som(50,.2)+''.join(P(f'M{x} {y}q-5 24 0 44q22 6 44 0q5-20 0-44Z',c,kB,1.6)+P(f'M{x-6} {y+3}Q{x+22} {y-32} {x+50} {y+3}Q{x+22} {y+10} {x-6} {y+3}Z',t,kB,1.6)+P(f'M{x+16} {y+44}v-14q6-8 12 0v14Z','#5a7f86',kB,1.4) for x,y,c,t in((-48,-58,'#f2e2c4','#b8492f'),(4,-50,'#e9b7a0','#a03f28'))))
obj('6e',84,98,som(28,.22)+P('M-7-6Q-3-20-6-38H6Q4-20 8-6Z','#8a5a34',kB,1.8)+P('M-30-34Q-48-60-24-80Q0-102 26-78Q46-56 28-34Q0-24-30-34Z','url(#b5)',kB,2)+''.join(C(x,y,6.5,'url(#b7)',f'stroke="{kB}" stroke-width="1.3"') for x,y in((-20,-54),(2,-72),(20,-52),(0,-44))),dB)
ho=P('M-70 0Q-78-40-34-48H34Q78-40 70 0Q0 12-70 0Z','url(#b6)',kB,2)+P('M-52-50Q-66-134 0-136Q66-134 52-50Q48-34 38-42H-38Q-48-34-52-50Z','#2a2020',kB,2)+P('M-14-52h28v14q-14 10-28 0Z','#d99a6e',kB,1.4)+P('M-47-84Q-46-126 0-126Q46-126 47-84Q48-42 0-40Q-48-42-47-84Z','url(#b1)',kB,2)+P('M-48-84Q-46-130 2-130Q48-128 48-84Q38-108 4-114Q-34-110-48-84Z','#2a2020',kB,1.6)+''.join(P(f'M{a-6} -86q6-5 12 0q-6 5-12 0Z','#fff',kB,1.4)+C(a,-86,2.3,kB)+P(f'M{a-7} -95q7-4 14 0','none',kB,1.6) for a in(-13,13))+P('M-1-85q-4 9 0 11q3 1 5-1','none','#a8623c',1.6)+P('M-6-64q6-4 12 0q-6 6-12 0Z','#c0392b','#7d2118',1)+C(-28,-70,8,'#e58a6a','opacity=".45"')+C(28,-70,8,'#e58a6a','opacity=".45"')+P('M-18-38Q0-22 18-38','none','#ffe0a0',4,'stroke-dasharray="1 6"')+P('M-30-8Q-34-26-14-28Q2-28 2-16Q0-2-16-1Q-28 0-30-8Z','url(#b1)',kB,1.7)+pz('p',-14,-20,24,'#fff6e0',kB,7)
jug('hou',g(0,-12,.8,ho),dB)

# ---- 7 Leonardo
kL='#5a3216';q=random.Random(8);ll=lambda d,w=1.4,o=.85,x='':P(d,'none',kL,w,f'opacity="{o}" {x}')
def letra(x,y,w,n):
  o=''
  for j in range(n):
    d=f'M{x} {y+j*8}';u=0
    while u<w-8:
      z=q.randint(2,5);d+=''.join(f'q1.2 {-q.uniform(1.5,5):.1f} 2.4 0' for _ in range(z))+'m3 0';u+=z*2.4+3
    o+=ll(d,.9,.7)
  return o
obj('7a',142,164,'<g transform="translate(-74 -230)">'+ll('M14 96H134V216H14Z',1.4)+f'<circle cx="74" cy="148" r="68" fill="none" stroke="{kL}" stroke-width="1.4" opacity=".85"/>'+ll('M74 78V222M6 148H142M14 96L134 216M134 96L14 216',.7,.5)+pz('n',74,206,104,'#f4e6c0',kL,2.4)+''.join(ll(f'M{82+i*2.6} {116+i*4}q9 16 7 {34-i}',1,.6) for i in range(9))+letra(20,226,100,1)+'</g>')
obj('7b',96,124,'<g transform="translate(-316 -142)">'+pz('r',316,120,92,'#f1e0b4',kL,2.6)+''.join(f'<g transform="translate({x} {y})">'+''.join(ll(f'M0 {-r}v-5',3.2,.9,f'transform="rotate({i*30})"') for i in range(12))+f'<circle r="{r}" fill="#ecd9aa" stroke="{kL}" stroke-width="1.5"/><circle r="{r*.35}" fill="none" stroke="{kL}" stroke-width="1.3"/>'+ll(f'M0 {-r}V{r}M{-r} 0H{r}',.9)+'</g>' for x,y,r in((316,74,13),(338,92,8),(294,96,7)))+ll('M316 74L352 40M352 40h-10M352 40v10',1.4)+letra(280,132,76,2)+'</g>')
obj('7c',104,86,g(0,-22,1,pz('p',0,0,50,'#f4e6c0',kL,3)+''.join(f'<g transform="translate(0 -26) scale({f} 1)">'+ll('M4-2Q22-30 46-26Q38-4 26 14Q16 4 4 6',1.6)+ll('M4 0L46-26M4 2L38-6M5 4L27 13M14-14L18 6M28-24L32 2',.9,.7)+'</g>' for f in(1,-1)))+letra(-38,-12,76,2))
obj('7d',84,110,pz('b',0,-22,80,'#f1e0b4',kL,2.6)+ll('M0-108V-18M-34-60H34M-30-100L30-24M30-100L-30-24',.7,.5)+f'<circle cx="0" cy="-62" r="36" fill="none" stroke="{kL}" stroke-width="1" opacity=".6"/>'+letra(-34,-12,68,2))
arbol('7t',0,P(COPA,'#f1e0b4',kL,2)+''.join(ll(f'M{x} {y}q6-9 13-2',1,.6) for x,y in((q.uniform(-52,40),q.uniform(-190,-84)) for _ in range(26))),P(TRON,'#d9b67c',kL,1.8)+''.join(ll(f'M{-5+i*3} -8q2-40 0-60',.9,.5) for i in range(4)),'#43230d',lambda x,y,w,i:R(x-w/2,y-12,w,24,'#fbf1d2',f'stroke="{kL}" stroke-width="1.4"'),'#43230d')
for k in JUG[7]:
  jug(k,f'<circle cx="0" cy="-72" r="54" fill="#f4e6c0" opacity=".6"/>'+ll('M0-130V-10M-56-72H56',.8,.5)+f'<ellipse cx="0" cy="-70" rx="46" ry="56" fill="none" stroke="{kL}" stroke-width=".8" opacity=".5"/>'+busto(k,0,-12,1.12,lambda h:'#f4e6c0' if lum(h)>165 else ('#d9b67c' if lum(h)>105 else ('#9c6a38' if lum(h)>62 else '#6a3d1c')))+''.join(ll(f'M{-38+i*3.4} {-76+i*2.5}l-9 13',1,.55) for i in range(8))+''.join(ll(f'M{16+i*3} {-66-i*1.5}l-10 15',1,.6) for i in range(8))+''.join(ll(f'M{-54+i*6} -12l12-16',1,.6) for i in range(17)))

# ---- 8 Picasso
kP='#17130f';cS=['#c8a878','#8f7a5c','#e3cfa2','#6f8791','#a9b8b4','#4d5f6b','#b5673f','#d9c08a','#7d8f6a'];LP=lambda p,f,w=3:P('M'+'L'.join(f'{a} {b}' for a,b in p)+'Z',f,kP,w)
obj('8a',120,146,'<g transform="translate(-56 -138)">'+LP([(18,120),(34,64),(78,58),(98,120)],'#4d5f6b')+LP([(34,64),(48,18),(84,26),(92,120),(60,120)],'#e3cfa2')+LP([(48,18),(0,52),(6,68),(44,62),(60,40)],'#f5ead0')+LP([(48,18),(44,-2),(60,14)],'#b5673f')+LP([(62,16),(66,-4),(76,22)],'#6f8791')+LP([(76,22),(100,56),(92,120),(80,70)],kP)+LP([(4,120),(12,134),(108,134),(98,118)],'#b5673f')+P('M26 40q10-10 20 0q-10 9-20 0Z','#fff',kP,2.4)+C(36,40,3.4,kP)+P('M50 34q8-8 16 0q-8 7-16 0Z','#fff',kP,2.2)+C(58,34,2.8,kP)+P('M6 58l14-2M10 52h1','none',kP,2.4)+'</g>')
obj('8b',84,122,g(0,-18,1,LP([(-28,0),(-20,-54),(0,-60),(0,0)],'#6f8791')+LP([(0,0),(0,-60),(20,-50),(30,0)],'#d99a3a')+LP([(-22,-54),(-34,-88),(-14,-70),(-2,-100),(0,-56)],'#f5ead0')+LP([(0,-56),(4,-92),(16,-70),(36,-82),(22,-50)],'#b5673f')+LP([(-34,0),(34,0),(38,14),(-36,12)],kP)+C(-10,-34,5,'#fff',f'stroke="{kP}" stroke-width="2"')+C(-9,-34,2,kP)))
obj('8c',84,84,'<g transform="translate(-22 -76) rotate(14)">'+R(-2,-2,64,64,kP)+''.join(R(i*15,j*15,15,15,'#f3e6c4' if (i+j)%2 else kP) for i in range(4) for j in range(4))+'</g>')
obj('8d',80,112,g(0,-16,1,LP([(-26,0),(-16,-48),(4,-52),(2,0)],'#e3cfa2')+LP([(2,0),(4,-52),(18,-46),(28,0)],'#4d5f6b')+LP([(-22,-66),(0,-92),(4,-50),(-14,-46)],'#b5673f')+LP([(0,-92),(22,-64),(16,-46),(4,-50)],'#d9c08a')+P('M6-84L-4-62','none',kP,3.4)+LP([(-32,0),(32,0),(36,13),(-34,12)],'#7d8f6a')))
def cubo(k,pe1,pe2,ca,cb,o1,o2,tj,ex=''):
  o=LP([(-66,0),(-46,-32),(0,-26),(0,0)],tj[0])+LP([(0,0),(0,-26),(44,-36),(66,0)],tj[1])+LP([(-14,-40),(16,-44),(10,-8),(-8,-6)],'#c78a5a')+LP([(-10,-26),(10,-28),(4,0),(-6,0)],tj[2])
  o+=LP([(-40,-96),(-6,-124),(0,-36),(-24,-42),(-42,-66)],ca)+LP([(-6,-124),(38,-108),(40,-66),(22,-38),(0,-36)],cb)+LP([(-6,-124),(-4,-94),(-26,-62),(-4,-56),(0,-80)],'#e0a068')
  o+=LP([(-46,-88),(-44,-124),(-8,-142),(-4,-118),(-28,-112)],pe1)+LP([(-8,-142),(36,-132),(48,-92),(38,-104),(-4,-118)],pe2)+''.join(P(f'M{-36+i*8} {-112-i*3}l4-16','none',kP,1.4) for i in range(4))+''.join(P(f'M{8+i*8} {-116+i*2}l2-17','none',kP,1.4) for i in range(4))
  o+=P('M-38-86q10-11 20 0q-10 10-20 0Z','#fff',kP,2.6)+C(-28,-86,4,o1,f'stroke="{kP}" stroke-width="1.6"')+LP([(8,-98),(32,-94),(30,-76),(10,-78)],'#fff',2.6)+C(21,-87,5,o2,f'stroke="{kP}" stroke-width="1.6"')+P('M-40-98l22-4M8-106l26 6','none',kP,4)+LP([(-20,-54),(14,-50),(6,-44),(-14,-46)],'#a5302a',2)+P('M-18-52L10-48','none',kP,1.6)+LP([(38,-92),(48,-88),(44,-68),(38,-70)],'#e0a068',2.2)+ex
  jug(k,g(0,-12,.82,o))
cubo('karpov','#6b4a2a','#a9773f','#f4d9ae','#a9b8b4','#2f6b8a','#2f6b8a',('#4d5f6b','#8f7a5c','#a5302a'))
cubo('caruana','#3a2318','#5a3a24','#f0c59a','#d9c08a','#4a2c17','#4a2c17',('#2f5d8c','#6f8791','#c23b3b'),P('M-42-96H-14V-75H-40ZM4-102L36-97 34-72 6-74ZM-14-88L4-90','none',kP,3.4)+''.join(C(x,y,7,c,f'stroke="{kP}" stroke-width="2"') for x,y,c in((-40,-116,'#3a2318'),(-24,-136,'#5a3a24'),(-4,-142,'#3a2318'),(16,-140,'#5a3a24'),(34,-128,'#3a2318'),(44,-108,'#5a3a24'))))
cubo('kasparov','#2a2426','#4a4248','#e0a878','#b98d6a','#3d2615','#3d2615',('#27364f','#4d5f6b','#c22f2f'),P('M-42-101L-14-94-15-88-42-94ZM6-101L38-108 37-101 8-94Z',kP,kP,2)+P('M-16-47L10-43','none',kP,2))

# ---- 9 Warhol
kW='#17131a'
def dos(n,k,c,b): obj(n,96,102,pz(k,5,-9,88,b,'none',0)+pz(k,-1,-6,88,c,kW,5))
dos('9a','n','#ff6a2b','#00b8d9');dos('9b','q','#ffd400','#ff4f9a');dos('9c','r','#7ed321','#9b4dff');dos('9d','k','#ff4f9a','#ffd400');dos('9e','b','#00b8d9','#ff6a2b')
pal=[('#17131a','#ffd400','#ff4f9a','#ffe9f2'),('#17131a','#ff4f9a','#00b8d9','#fff6a8'),('#17131a','#9b4dff','#7ed321','#ffd9c2'),('#17131a','#00b8d9','#ff6a2b','#ffe100')];fo=['#00b8d9','#ff6a2b','#ffd400','#9b4dff']
for v,k in enumerate(JUG[9]):
  o='';d=''
  for n,(a,b) in enumerate(((0,0),(1,0),(0,1),(1,1))):
    x,y=-58+a*58,-126+b*58;d+=f'<clipPath id="c{n}"><rect x="{x}" y="{y}" width="58" height="58"/></clipPath>';p=pal[(n+v)%4]
    o+=R(x,y,58,58,fo[(n+v*3)%4])+f'<g clip-path="url(#c{n})">'+busto(k,x+30,y+65,.66,lambda h,p=p:p[0] if lum(h)<62 else p[1] if lum(h)<125 else p[2] if lum(h)<190 else p[3])+'</g>'+R(x,y,58,58,'none','stroke="#fff" stroke-width="3"')
  jug(k,o+R(-58,-126,116,116,'none',f'stroke="{kW}" stroke-width="3.4"'),d)

# ---- 10 Magritte
kG='#141a26';bomb=P('M-24-66Q0-60 24-66L22-71H15Q17-90 0-90T-15-71H-22Z','#10141f','#5a6786',2)
pe=lambda z:g(0,-3,z,g(-50,-98,1,P(PZ['p'],'#1c2333','#6b7896',3))+bomb)
obj('10a',46,76,pe(.78));obj('10b',34,56,pe(.56))
obj('10c',92,124,'<g transform="translate(-48 -400)">'+P('M8 352Q0 330 26 324H72Q94 330 88 350Q78 372 62 384Q50 400 40 384Q18 372 8 352Z','#6d7480',kG,2)+P('M22 340q14 8 30 2M40 362q12 4 24-6','none','#4d5563',2)+pz('r',48,328,48,'#8f98a5',kG,4)+'</g>')
obj('10d',108,108,P('M-50-6V-66L0-102 50-66V-6Z','#22304c','#0c1322',2)+''.join(R(x,y,18,22,c,'stroke="#0c1322" stroke-width="2"') for x,y,c in((-38,-54,'#ffd76a'),(-9,-54,'#3a4a6c'),(20,-54,'#ffd76a')))+pz('n',0,-6,30,'#ffd76a','#0c1322',5))
obj('10e',84,96,P('M-38-4V-92H38V-4Z','#8a5a34',kG,2)+R(-31,-85,62,74,'#7fb8e0',f'stroke="{kG}" stroke-width="1.6"')+P('M-28-50C-34-60-20-68-14-62C-10-74 8-72 10-62C20-66 26-54 18-50Z','#fff','none',0)+pz('q',0,-12,50,'none','#fff',5)+pz('q',0,-12,50,'#4f9bd6','#fff',4))
hoja='M0-78C-58-84-70-140-46-176C-32-198-10-206 0-214C10-206 32-198 46-176C70-140 58-84 0-78Z'
arbol('10t',1,P(hoja,'#4f8a3c',kG,2.2)+P('M0-206V-80M0-180L-26-196M0-180L26-196M0-150L-40-172M0-150L40-172M0-118L-42-140M0-118L42-140','none','#a7d27a',1.8),P('M-17-2Q-12-40-10-90H10Q12-40 17-2Z','#6b4a2e',kG,2),kG,lambda x,y,w,i:R(x-w/2,y-12,w,24,'#f6f2e6',f'stroke="{kG}" stroke-width="1.6"'))
BL=P('M-44-86Q0-74 44-86L40-94H30Q34-138 0-138T-30-94H-40Z','#171b27','#5a6786',2)+P('M-29-99Q0-91 29-99','none','#5a6786',3)
dG2=rad('m4','#b9e07a','#4f8a2c')
sv=lambda k:busto(k,0,-10,1.08)
_jug=jug;jug=lambda k,o,d='':_jug(k,g(0,-1,.91,o),d)
jug('carlsen',g(0,7,1,sv('carlsen'))+g(0,1,1.04,BL)+g(0,-31,.38,g(-50,-98,1,P(PZ['p'],'url(#m4)','#27481a',5)))+P('M1-66q4-8 12-7q-3 8-12 7Z','#6fae3c','#27481a',1.4),dG2)

jug=_jug
# ---- 11 Klimt
o1,o2,o3,kK='#e2b23c','#c48f22','#f8dc82','#3a2408';q=random.Random(4)
def esp(x,y,r,v=2.6,sg=1,a0=0,w=4,c=kK):
  p=[(x+math.cos(a0+sg*t)*r*(1-t/(v*2*math.pi)),y+math.sin(a0+sg*t)*r*(1-t/(v*2*math.pi))) for t in[i*.45 for i in range(int(v*2*math.pi/.45))]];return P(curva(p),'none',c,w)
def mos(n,k0,z,w,h,col):
  c=''
  for a in range(0,100,11):
    for b in range(0,100,11):
      c+=R(a,b,10.4,10.4,q.choice(col))+(C(a+5.2,b+5.2,3,q.choice(['#fff6d8',kK,o1])) if q.random()<.35 else '')
  obj(n,w,h,g(0,-4,z/100,g(-50,-98,1,f'<g clip-path="url(#k)">{c}</g>'+P(PZ[k0],'none',kK,4.5))),f'<clipPath id="k"><path d="{PZ[k0]}"/></clipPath>')
mos('11a','k',100,92,112,['#17120c','#f3e8c8','#e2b23c','#17120c','#c0392b']);mos('11b','q',98,94,104,['#2f6b8a','#7d3f8c','#e2b23c','#3f8f6a','#f3e8c8','#c0392b']);mos('11c','n',92,96,98,['#f3e8c8','#e2b23c','#c0392b','#f8dc82','#17120c'])
tK='#6b4212'
obj('11d',130,190,P('M-9 0Q-4-60-6-110M0-60Q26-80 34-104M-4-80Q-30-84-36-112','none',tK,11)+''.join(esp(x,y,r,2.7,s1,a,6,tK)+esp(x,y,r-1,2.7,s1,a,1.6,o3) for x,y,r,s1,a in((-4,-150,34,1,1.57),(40,-122,20,-1,1.9),(-40,-126,20,1,1.2)))+''.join(g(x,y,.6,P('M-14 0Q0-13 14 0Q0 13-14 0Z','#fff6d8',kK,2)+C(0,0,6,'#2f6b8a')+C(0,0,2.8,kK)) for x,y in((-26,-70),(24,-56))))
m='M-60 0Q-58-52-22-60Q0-34 22-60Q58-52 60 0Z';o=C(0,-74,52,o3,f'stroke="{kK}" stroke-width="2"')+''.join(g(0,-74,1,R(-4,-51,8,11,['#c0392b','#2f6b8a','#f3e8c8'][i%3],f'stroke="{kK}" stroke-width="1"'),i*15) for i in range(24))+busto('gukesh',0,-26,.94)+'<g clip-path="url(#km)">'+R(-62,-64,124,66,o1)
for i in range(11):
  for j in range(6):
    x,y=-62+i*12,-62+j*12;o+=R(x,y,11,11,q.choice([o1,o3,'#17120c','#f3e8c8','#c0392b','#2f6b8a','#3f8f6a',o2]))+(C(x+5.5,y+5.5,3,q.choice([kK,o3])) if q.random()<.3 else '')
jug('gukesh',o+esp(-34,-32,12,2,1,0,2.6)+esp(34,-32,12,2,-1,3.14,2.6)+'</g>'+P(m,'none',kK,2.4)+P('M-20-108L-26-127-12-118 0-131 12-118 26-127 20-108Q0-113-20-108Z',o3,kK,2.2)+C(0,-114,3.4,'#c0392b')+C(-14,-113,2.2,'#2f6b8a')+C(14,-113,2.2,'#2f6b8a'),f'<clipPath id="km"><path d="{m}"/></clipPath>')

# ---- la puerta del examen de cada mundo (mismo castillo, distinta mano)
CAS='M-82 0V-74h12v-11h14v11h12v-11h14v11h12v-22h12v-12h12v12h12v22h12v-11h14v11h12v-11h14v11h8V0Z'
def puerta(i,pint,borde,pu='#7a4a2a',ban='#d8402a',w=2.6,enc='',defs='',ta=lambda d:d):
  dr='M-23 0V-32Q0-62 24-32V0Z'
  SA[f'p{i}']=(172,157,'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-86 -140 172 157" width="172" height="157"><defs>'+f'<clipPath id="cc"><path d="{ta(CAS)}"/></clipPath>{defs}</defs><ellipse cx="0" cy="3" rx="84" ry="10" fill="#000" opacity=".2"/><g clip-path="url(#cc)">{pint}</g>'+P(ta(CAS),'none',borde,w)+P(dr,pu,borde,w)+P('M-11-2v-38M0-2v-43M12-2v-38','none',borde,1.5)+C(14,-20,3.2,'#ffd34d',f'stroke="{borde}" stroke-width="1.4"')+P('M0-108v-26l24 8-24 9',ban,borde,2.2)+enc+'</svg>')
fr=lambda c:R(-90,-110,180,112,c);q=random.Random(9)
puerta(1,fr('#fbf7ea')+''.join(chorro(q,q.choice(cP),q.choice([1.4,2.4,3.4]),6,q.uniform(-80,80),q.uniform(-90,0),50) for _ in range(26)),'#1a1712','#a92c22','#d6a22a',3.4)
puerta(2,fr('url(#d3)')+P('M-60-50q14 8 26 0M34-56q12 8 24 0M-56-20q8 5 18 0M36-24q10 5 20 0','none','#7a4a22',2),'#6b3f1a','#5a2a16','#c8553d',2.6,P('M-82-6Q-84 12-74 12Q-66 12-67-3M50-4Q50 15 59 15Q68 14 67-4','#d9a75c','#6b3f1a',2.4),dG,lambda d:d.replace('M-82 0V-74h12v-11h14v11h12v-11h14v11h12','M-82 0Q-88-40-80-72q6-4 12 0l-2-13q8 4 14 0l1 13q6-4 12-1l0-12q7 3 14 0l0 12h12'))
puerta(3,fr('#f3dc8c')+''.join(tr(q.uniform(-84,84),q.uniform(-106,0),.05,15,['#fff8d8','#e8a317','#f4c430','#c98a4a','#ffe9a8','#8fc0c4'],4) for _ in range(210)),'#23305e','#8f3a1a','#d8402a',3.4)
puerta(4,blo(-84,-108,1,[(0,0,168,110,bM),(0,20,38,50,rM),(38,20,30,30,bM),(68,0,34,40,aM),(102,20,34,34,bM),(136,20,34,30,zM),(0,70,38,40,bM),(118,54,52,56,bM),(136,74,34,36,aM)],4),kM,zM,rM,4.4)
puerta(5,fr(cr)+R(-90,-30,180,32,az3)+''.join(P(f'M-90 {-4-i*9}'+'q9-8 18 0'+'t18 0'*9,'none',[az0,az2][i%2],2) for i in range(4))+P('M-66-62h16M-50-50h14M38-60h16M50-48h14','none',az2,2),az0,az0,'#c23b22',2.6)
puerta(6,fr('url(#b2)'),kB,'url(#b6)','#c0392b',2,P('M-62-46q8 4 14 0M44-50q8 4 14 0','none',kB,1.6),dB,lambda d:'M-78 0Q-90-36-80-72Q-80-88-68-86Q-62-86-60-74H-50Q-48-88-38-87Q-28-86-28-74Q-24-84-22-96Q-14-114 0-112Q16-114 22-96Q26-84 28-74Q28-86 38-87Q48-88 50-74H60Q62-86 70-86Q82-86 80-70Q90-36 78 0Q0 10-78 0Z')
puerta(7,fr('#f1e0b4')+''.join(ll(f'M{x} 0l22-60',.9,.4) for x in range(26,84,6)),kL,'#b98a52','#c98d4a',1.9,ll('M-84-112V10M84-112V10M-86-74H86M0-140V14M-86 0L0-108L86 0',.7,.5))
_p=''.join(LP([(a+q.randint(-6,6),b),(a+28,b+q.randint(-8,8)),(a+q.randint(4,20),b+30)],q.choice(cS),1.6)+LP([(a+28,b),(a+30,b+30),(a+8,b+30)],q.choice(cS),1.6) for a in range(-92,90,26) for b in range(-112,0,28))
puerta(8,fr('#c8a878')+_p,kP,'#a5302a','#e58a2e',3.4)
puerta(9,fr('#ffd400')+R(-90,-110,60,112,'#ff4f9a')+R(-30,-110,60,112,'#00b8d9')+''.join(C(x,y,2,kW,'opacity=".2"') for x in range(-84,90,8) for y in range(-106,0,8)),kW,'#fff','#ff6a2b',3.6)
puerta(10,fr('#5fa5dc')+R(-90,-34,180,36,'#cfe6f2')+''.join(g(x,y,.42,'<path d="M0 30C-14 30-14 12 2 12C4-4 26-6 32 6C44-4 62 4 60 16C76 14 78 30 64 30Z" fill="#fff"/>') for x,y in((-78,-62),(34,-68),(-14,-92),(44,-30),(-66,-26))),kG,'#16233f','#6fae3c',2.6)
_m=''.join(R(a,b,10,10,q.choice([o1,o3,'#f3e8c8','#c0392b','#2f6b8a','#17120c','#3f8f6a',o1,o3]))+(C(a+5,b+5,2.8,q.choice([kK,o3])) if q.random()<.3 else '') for a in range(-88,90,11) for b in range(-110,0,11))
puerta(11,fr(o1)+_m,kK,'#17120c','#c0392b',3)

# ---- escaques: misma medida que i-esc; --c y --b dicen el estado
def esq():
  c,b='var(--c)','var(--b)';S={};q=random.Random(6)
  bl='M7 5Q20-3 36 2T70 0 102 4Q113 14 107 30T108 62Q92 72 74 66T38 69 8 65Q-3 54 3 38T7 5Z'
  S[1]=C(96,66,9,'#1a1712')+C(14,70,7,'#1a1712')+P(bl,b,'#1a1712',3,'transform="translate(2 9)"')+P(bl,c,'#1a1712',3)+''.join(C(x,y,r,k) for x,y,r,k in((9,14,3,'#a92c22'),(3,6,2,'#1a1712'),(103,12,3.4,'#2c6f74'),(108,24,1.8,'#1a1712'),(12,58,2.4,'#d6a22a'),(101,56,2.6,'#a92c22'),(94,63,1.6,'#1a1712'),(-1,70,2.4,'#a92c22'),(111,72,2,'#2c6f74')))
  S[2]=P('M4 9Q54-5 104 5Q113 32 108 54Q110 84 101 84Q93 84 93 64Q70 60 56 65Q50 78 43 77Q37 76 36 66Q18 64 6 63Q-4 34 4 9Z',b,'#6b3f1a',2.4,'transform="translate(0 4)"')+P('M4 7Q54-7 104 3Q113 30 108 50Q110 78 101 78Q93 78 93 62Q70 58 56 64Q50 74 43 73Q37 72 36 63Q18 62 6 61Q-4 32 4 7Z',c,'#6b3f1a',2.4)+P('M12 11Q50 1 92 7','none','#fff',3,'opacity=".6"')
  S[3]=P('M3 56V73Q56 80 109 73V56Z',b,'#23305e',3)+''.join(trazo(9+i*10.4,72,.05,9,'#23305e',3,0,'opacity=".45"') for i in range(10))+P('M4 4Q56-3 107 3Q113 34 108 63Q56 70 3 64Q-3 34 4 4Z',c,'#23305e',3.2)+''.join(trazo(q.uniform(14,98),q.choice([7,10,13,58,61,34]),.04,15,k,3.6,0,f'opacity="{o}"') for k,o in[('#fff',.42)]*20+[('#c98a1e',.2)]*9)
  S[4]=R(0,2,112,70,b,'stroke="#141414" stroke-width="5"')+R(0,0,112,64,c,'stroke="#141414" stroke-width="5"')+R(2,2,16,14,'#d8261c')+P('M20 0V18H0','none','#141414',4)
  S[5]=P('M-1 58q14-12 28 0t28 0 28 0 28 0V76q-14 10-28 0t-28 0-28 0-28 0Z',b,'#17335f',2.2)+P('M2 1H110V62q-13 8-27 0t-27 0-27 0-27 0Z',c,'#17335f',2.6)+P('M9 7H103','none','#c23b22',1.8)
  S[6]=P('M5 58Q56 90 107 58Q102 82 56 83 10 82 5 58Z',b,kB,2)+P('M8 56Q-8 32 7 9Q56-9 105 9Q120 32 104 56Q98 70 56 71Q14 70 8 56Z',c,kB,2)+P('M17 12Q50 1 84 7','none','#fff',4,'opacity=".6"')
  S[7]=P('M4 4L108 1L110 74L3 76Z',b,kL,1.8)+P('M4 2L108-1L110 63L3 66Z',c,kL,1.8)+P('M-3 2H115M-3 66H115M4-4V80M109-4V78','none',kL,.8,'opacity=".6"')+''.join(P(f'M{84+i*5} 63l8-10','none',kL,.9,'opacity=".5"') for i in range(5))
  S[8]=LP([(1,20),(36,8),(110,14),(114,56),(86,80),(6,76)],b)+LP([(-1,12),(34,-3),(108,3),(113,46),(84,69),(4,65)],c)+'<path d="M-1 12L34-3 18 26ZM113 46L84 69 96 44Z" fill="#fff" opacity=".5" stroke="#17130f" stroke-width="1.6"/><path d="M108 3L113 46 100 24ZM4 65L30 67 6 46Z" fill="#17130f" opacity=".14"/>'
  S[9]=R(6,8,107,70,b,'rx="9"')+R(0,0,106,66,c,'rx="9" stroke="#17131a" stroke-width="3.6"')+''.join(C(x,y,1.5,'#17131a','opacity=".22"') for x in range(9,101,7) for y in(6,60))
  S[10]=P('M2 64l8 9H113V7l-8-8V64Z',b,kG,2)+P('M2-1H105V64H2Z',c,kG,2)+P('M7 4H100V59H7Z','none',kG,1.3,'opacity=".45"')
  o=R(-2,-3,116,77,'#17120c','rx="4"');cc=[o1,'#c0392b',o3,'#2f6b8a','#f3e8c8','#3f8f6a',o1,'#7d3f8c',o3]
  for i in range(11):o+=R(-.5+i*10.3,-1.5,9,7,cc[i%9])+R(-.5+i*10.3,65,9,7.5,cc[(i+4)%9])
  for j in range(6):o+=R(-.5,7+j*9.7,6,8.4,cc[(j+2)%9])+R(106.500,7+j*9.7,6,8.4,cc[(j+6)%9])
  S[11]=o+R(7,6,98,58,c)+R(7,58,98,6,b)+R(7,6,98,58,'none',f'stroke="{kK}" stroke-width="1.6"')
  return ''.join(f'<symbol id="i-esc{i}" viewBox="-3 -5 118 90">{v}</symbol>' for i,v in S.items())

# ---- fondos que se repiten sin costura (se dibujan nueve veces corridos y se recorta el centro)
def fondos():
  F={};W=440
  q=random.Random(5);H=680;s=''.join(chorro(q,q.choice(['#c9b792','#b9a37a','#d9c69c']),q.uniform(5,14),6,q.uniform(0,W),q.uniform(0,H),o=.7) for _ in range(20))+''.join(chorro(q,cP[i%9],q.choice([.8,1.2,1.6,2.2,3,4.4]),9,q.uniform(0,W),q.uniform(0,H)) for i in range(84));F['1']=(W,H,'#e6d8b8',s)
  q=random.Random(11);H=520;cen=[(330,120,62,1),(96,190,50,-1),(250,300,34,1),(60,420,58,1),(350,440,48,-1)]
  def mas(a,L):return (a+L/2)%L-L/2
  def ang(x,y):
    vx,vy=1,.3*math.sin(x/W*4*math.pi)
    for a,b,r,k in cen:
      dx,dy=mas(x-a,W),mas(y-b,H);d=math.hypot(dx,dy)+1;f=math.exp(-(d/(r*1.25))**2)*5;vx+=-dy/d*f*k;vy+=dx/d*f*k
    return math.atan2(vy,vx)
  def cielo(x,y):
    for a,b,r,k in cen:
      d=math.hypot(mas(x-a,W),mas(y-b,H))
      if d<r*.36:return q.choice(['#fff3a8','#ffd94a','#fbc02d'])
      if d<r*.85:return q.choice(['#f3d65c','#e6e0a0','#8fc0c4','#fff0a0'])
    return q.choice(['#16356e','#2457a5','#3b7cc4','#76acd8','#1b4a90','#a9cfe0','#2a62ae'])
  s=''
  for _ in range(2500):
    x,y=q.uniform(0,W),q.uniform(0,H);s+=trazo(x,y,ang(x,y)+q.gauss(0,.08),q.uniform(12,24),cielo(x,y),q.uniform(2.6,4.6),q.uniform(-2,2))
  F['3a']=(W,H,'#1d3f7a',s)
  H=520;s=''
  for _ in range(2300):
    x,y=q.uniform(0,W),q.uniform(0,H);s+=trazo(x,y,-1.35+.3*math.sin((x/W+y/H)*2*math.pi),q.uniform(12,26),q.choice(['#f4c430','#e8a317','#c97a12','#ffe27a','#9c7a1e','#f7d65c','#b85f14']),q.uniform(2.6,4.6),q.uniform(-2,2))
  F['3b']=(W,H,'#d99a1e',s)
  H=600;k,r,a,z,b=kM,rM,aM,zM,bM;s=''.join(R(*t) for t in((0,0,70,110,r),(70,0,150,60,b),(220,0,46,60,a),(380,0,60,84,z),(0,230,46,70,a),(384,250,56,100,r),(0,380,34,80,z),(180,470,72,50,r),(400,470,40,130,a),(0,540,60,60,'#e3e1da'),(180,230,34,46,'#dcdad2'),(300,150,80,40,'#dcdad2')))
  L=lambda x1,y1,x2,y2:f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{k}" stroke-width="7"/>'
  s+=''.join(L(*l) for l in((0,0,440,0),(70,0,70,230),(0,110,220,110),(220,0,220,150),(266,0,266,60),(70,60,380,60),(380,0,380,250),(380,84,440,84),(0,230,440,230),(46,230,46,470),(384,230,384,600),(0,300,46,300),(214,230,214,390),(384,350,440,350),(0,380,180,380),(0,460,34,460),(34,380,34,460),(180,380,180,600),(180,470,384,470),(252,470,252,600),(180,520,252,520),(300,150,380,150),(300,190,380,190),(300,150,300,190),(384,470,440,470),(0,540,180,540),(60,540,60,600),(400,470,400,600)));F['4']=(W,H,b,s)
  H=640;q=random.Random(8);s=''.join(f'<ellipse cx="{q.uniform(0,W):.0f}" cy="{q.uniform(0,H):.0f}" rx="{q.uniform(20,80):.0f}" ry="{q.uniform(14,60):.0f}" fill="{q.choice(["#c99a55","#fff3d0","#b98544"])}" opacity=".13"/>' for _ in range(44))+''.join(letra(x,y,w,n) for x,y,w,n in((14,40,70,4),(330,90,90,3),(20,300,60,5),(350,330,76,4),(14,520,84,4),(340,560,84,5)))+''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{kL}" stroke-width=".8" opacity=".35"/>'+ll(f'M{x-r} {y}H{x+r}M{x} {y-r}V{y+r}',.6,.3) for x,y,r in((390,210,40),(50,430,34),(230,120,60),(220,480,54)));F['7']=(W,H,'#e9d5a6',s)
  H=660;q=random.Random(21);J=[[(i*55+q.uniform(-20,20),j*60+q.uniform(-22,22)) for i in range(8)] for j in range(11)];s=''
  pt=lambda i,j:(J[j%11][i%8][0]+(i//8)*W,J[j%11][i%8][1]+(j//11)*H)
  for j in range(11):
    for i in range(8):
      A1,B1,C1,D1=pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1)
      for t in(((A1,B1,C1),(A1,C1,D1)) if q.random()<.5 else ((A1,B1,D1),(B1,C1,D1))):
        s+='<path d="M'+'L'.join(f'{x:.0f} {y:.0f}' for x,y in t)+f'Z" fill="{q.choice(cS)}" stroke="{kP}" stroke-width="1.6"/>'
        if q.random()<.3:
          (x0,y0),(x1,y1),(x2,y2)=t;s+=''.join(f'<path d="M{x0+(x1-x0)*u:.0f} {y0+(y1-y0)*u:.0f}L{x0+(x2-x0)*u:.0f} {y0+(y2-y0)*u:.0f}" stroke="{kP}" stroke-width=".9" opacity=".55"/>' for u in(.3,.45,.6,.75,.9))
  F['8']=(W,H,'#b59c74',s)
  H=660;q=random.Random(4);s=''.join(C(q.uniform(0,W),q.uniform(0,H),q.uniform(.8,3.2),q.choice([o3,'#fff0b0',o2,'#a87418']),'opacity=".8"') for _ in range(900))+''.join(esp(x,y,r,2.7,sg,a,5,'#a87820')+esp(x,y,r-1,2.7,sg,a,1.4,o3) for x,y,r,sg,a in((60,90,40,1,0),(370,170,46,-1,3),(220,300,34,1,1),(50,420,44,-1,2),(380,500,40,1,0),(210,590,46,-1,1),(230,60,26,1,2)))
  F['11']=(W,H,'#dcae44',s)
  return F

if __name__=='__main__':
  D=AQ+'/'
  for f in os.listdir(D):
    if f.endswith('.svg'):os.remove(D+f)
  for n,(w,h,s) in SA.items():
    s=re.sub(r'(\d+\.\d)\d+',r'\1',s);open(D+n+'.svg','w').write(s)
  if '--rapido' not in sys.argv:
    from playwright.sync_api import sync_playwright
    from PIL import Image
    import io
    with sync_playwright() as p:
      b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium')
      for n,(w,h,c,s) in fondos().items():
        t=b.new_page(viewport={'width':w,'height':h},device_scale_factor=1.6);t.set_content(f'<body style="margin:0"><svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="display:block"><defs><g id="a">{s}</g></defs>{R(0,0,w,h,c)}'+''.join(f'<use href="#a" x="{x}" y="{y}"/>' for y in(-h,0,h) for x in(-w,0,w))+'</svg>')
        Image.open(io.BytesIO(t.screenshot())).convert('RGB').save(f'{D}f{n}.webp',quality=62 if n in('1','3a','3b','8','11') else 80,method=6);t.close()
      b.close()
  f=RA+'/index.html';s=open(f).read();e='<g id="ascenso-ini"></g>'+re.sub(r'(\d+\.\d)\d+',r'\1',esq())+'<g id="ascenso-fin"></g>'
  s=re.sub(r'<g id="ascenso-ini"></g>.*?<g id="ascenso-fin"></g>',lambda m:e,s,flags=re.S) if 'ascenso-ini' in s else re.sub(r'<symbol id="i-esc" .*?</symbol>',lambda m:e,s,count=1,flags=re.S)
  open(f,'w').write(s)
  print({n:(w,h) for n,(w,h,_) in SA.items() if n[0] not in 'jp'})
