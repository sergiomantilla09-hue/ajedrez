# Fábrica del video de un ESTUDIO (DISENO 5.4q): un tema completo, con todos sus caminos, en un solo video con capítulos.
# Uso: python estudio.py [--jugadas] <id>   · lee guiones/<id>.txt y deja <id>.json y <id>.m4a en TRABAJO/salida
# Un ^ dentro de la frase marca el punto exacto en que cae la jugada (si no, cae al nombrar la casilla).
# Formato del guion: "# capítulo" · "= nombre del camino | posición de partida (SAN, fen:... o @base)" · "frase | jugadas con ! ? !! ?? !? (apuesta tuya: buena, pero no la más tranquila; el guion lo dice) | r:de a color, l:casilla color, gol"
import json,os,re,sys,wave,zlib,subprocess,base64,chess,chess.engine,numpy as np,soundfile as sf
from multiprocessing import Pool
import hacer as H
from mezcla import SR,res,pon,filt,knock,whoosh,vidrio,campana,boom,saw
# UNA SOLA VOZ por videoclase (regla de Sergio): todo se graba con 3.8, que mantiene la voz entre tomas; 2.5-flash-preview la cambia. Si se acaba el cupo se espera a mañana, no se mezcla otro modelo.
# 3.8 lee en voz alta las indicaciones escritas como frase: solo entiende etiquetas entre corchetes. Cupo: 10 tomas al día; con 2 capítulos por toma son 5.
GUIA={'gemini-3.8-flash-tts':'[calm] [slow] [warm teacher] '}
H.TTS=list(GUIA);POR=2
def lee(i):
    G={'caps':[]};B={};C=S=None
    for n,l in enumerate(open(f'{H.AQUI}/guiones/{i}.txt'),1):
        l=l.strip()
        if not l:continue
        if l[0]=='@':a,b=l[6:].split(':',1);B[a.strip()]=b.strip()
        elif l[0]=='#':C={'n':l[1:].strip(),'seg':[]};G['caps'].append(C)
        elif l[0]=='=':
            a,b=(l[1:].split('|')+[''])[:2];b=b.strip();S={'n':a.strip(),'base':B.get(b,b),'esc':[]};C['seg'].append(S)
        elif C is None:a,b=l.split(':',1);G[a]=b.strip()
        else:
            v,m,x=([p.strip() for p in l.split('|')]+['',''])[:3];i=[k-n for n,k in enumerate(k for k,c in enumerate(v) if c=='^')];v=v.replace('^','');E={'v':v,'pos':i,'m':[],'k':[],'r':[],'l':[],'n':n}
            for t in m.split():
                q=re.match(r'^([^!?]+)([!?]*)$',t);E['m'].append(q[1]);E['k'].append(q[2])
            for t in filter(None,(t.strip() for t in x.split(','))):
                if t=='gol':E['gol']=1;continue
                if t[:2]in('r:','l:'):tipo=t[0];t=t[2:]
                E[tipo].append(t)
            S['esc'].append(E)
    return G
def tramo(a):   # un camino con su propio motor; así los caminos se comprueban a la vez
    C,S,yo=a;e=chess.engine.SimpleEngine.popen_uci(['node',H.SFISH],timeout=60);lim=chess.engine.Limit(depth=17);hondo=chess.engine.Limit(depth=20);mal=[];V={};top=lambda v:max(-900,min(900,v))
    def val(b):
        f=b.fen()
        if f not in V:V[f]=(-10000 if b.turn else 10000) if b.is_checkmate() else 0 if b.is_stalemate() else e.analyse(b,lim)['score'].white().score(mate_score=10000)
        return V[f]*(1 if yo else -1)
    fen=S['base'][:4]=='fen:';b=chess.Board(S['base'][4:]) if fen else chess.Board();[b.push_san(s) for s in S['base'].split() if not fen];S['fen']=b.fen();o=[];malo=0
    for E in S['esc']:
        E['u']=[];E['san']=[];E['cap']=[]
        for s,k in zip(E['m'],E['k']):
            w=f"línea {E['n']} {s}{k}"
            try:m=b.parse_san(s)
            except ValueError:e.quit();return S,'',[f'{w}: ilegal en {b.fen()}']
            san=b.san(m)
            if san!=s:mal.append(f'{w}: se escribe {san}')
            mia=b.turn==yo;a=val(b);E['cap'].append(b.is_capture(m));f0=b.copy();b.push(m);d=top(val(b))-top(a)
            if 60<abs(d)<200 and not malo:   # en el límite manda una mirada más honda (a profundidad 17 un sacrificio bueno parece un error)
                for q in(f0,b):V.pop(q.fen(),None)
                lim,h0=hondo,lim;a=val(f0);d=top(val(b))-top(a);lim=h0
            if mia and '?' in k and k!='!?':malo=1
            if mia and not malo and d<-(150 if top(a)>550 else 130 if k=='!?' else 95 if '!' not in k else 75):mal.append(f'{w}: pierde {d}')
            if not mia and k=='??' and d<150 and a<9000 or not mia and k=='?' and d<40:mal.append(f'{w}: no es tan malo ({d})')
            if not mia and not k and d>130:mal.append(f'{w}: es un error sin marcar ({d})')
            E['u'].append(m.uci());E['san'].append(H.esp(san));o.append(s+k)
        if bool(E.get('gol'))!=('MATE' in E['v']):mal.append(f"línea {E['n']}: mate mal marcado")
    t=f"{C} / {S['n']}: {' '.join(o)}  → {val(b)/100:+.2f}";e.quit();return S,t,mal
def comprueba(G):   # cada jugada es legal; las tuyas son buenas salvo las marcadas ?; los errores del rival (? y ??) lo son de verdad
    T=[(C['n'],S,G['lado']=='w') for C in G['caps'] for S in C['seg']];mal=[]
    with Pool(4) as p:R=p.map(tramo,T,chunksize=1)
    for (S,t,m),(_,S0,_) in zip(R,T):S0.update(S);mal+=m;print(t)
    if mal:raise H.Mal('\n'.join(mal))
def frases(v):   # trozos cortos para los subtítulos
    o=[]
    for p in re.findall(r'[^,.:;?!]+[,.:;?!…]*\s*',v):
        p=p.strip()
        if o and len(o[-1])+len(p)<34 and not o[-1][-1]in'.?!':o[-1]+=' '+p
        elif len(p)>46:
            w=p.split();k=len(w)//2;o+=[' '.join(w[:k]),' '.join(w[k:])]
        else:o.append(p)
    return o
NOM={'K':'rey','Q':'dama','R':'torre','B':'alfil','N':'caballo'}
def cuando(E,L):   # la jugada cae cuando la voz la nombra
    v=E['v'].lower();t=list(E['pos'][:len(E['m'])]);pos=t[-1]+1 if t else 0   # con ^ en el guion se fija a mano
    for s in E['m'][len(t):]:
        q='enroc' if s[0]=='O' else re.sub('[+#]','',s)[-2:];i=v.find(q,pos)
        if i<0 and s[0]!='O':i=v.find('toma',pos)
        t.append(i if i>=0 else None);pos=i+1 if i>=0 else pos
    n=len(t);o=[]
    for i,x in enumerate(t):
        if x is None:
            a=next((t[j] for j in range(i-1,-1,-1) if t[j] is not None),0);z=next((t[j] for j in range(i+1,n) if t[j] is not None),len(v)*.9);c=sum(1 for j in range(i,n) if t[j] is None and all(t[k] is None for k in range(i,j+1)));x=a+(z-a)/(c+1);t[i]=x
        o.append(x/max(1,len(v))*L+.15);E.setdefault('px',[]).append(int(x))
    return o
def voces(G):   # POR capítulos en cada toma
    for i in range(0,len(G['caps']),POR):
        CC=G['caps'][i:i+POR];N=[sum(len(S['esc']) for S in C['seg']) for C in CC];x,sr,seg=H.voz({'id':f"{G['id']}-t{i//POR+1}",'esc':[E for C in CC for S in C['seg'] for E in S['esc']]})
        for C,n in zip(CC,N):C['voz']=(x,sr,seg[:n]);seg=seg[n:]
        print('toma',i//POR+1,' + '.join(C['n'] for C in CC),round(len(x)/sr),'s',flush=True)
def arma(G):
    D={k:G[k] for k in('id','titulo','lado','intro','patron','cierre')};D.update(audio=G['id']+'.m4a',caps=[],seg=[],rayos=[],luz=[],voz=[],paradas=[]);cor=[];T=.5;tm=0
    for ci,C in enumerate(G['caps']):
        x,sr,seg=C['voz'];seg=iter(seg);D['caps'].append({'t':round(max(0,T-.4),2),'n':C['n']})
        for S in C['seg']:
            t0=round(max(0,T-.4),2);Z={'t':t0,'n':S['n'],'fen':S['fen'],'mov':[],'san':[]};D['seg'].append(Z);tm=t0
            for E in S['esc']:
                a,b=next(seg);L=b-a
                if E.get('gol'):T=max(T,tm+.7)
                y=0;F=frases(E['v']);tot=sum(len(f)+2 for f in F)
                for f in F:D['voz'].append([round(T+L*y/tot,2),round(T+L*(y+len(f)+2)/tot-.02,2),f]);y+=len(f)+2
                cor.append((ci,a,b,T));fin=T+L+.42
                for t,u,k,san in zip(cuando(E,L),E['u'],E['k'],E['san']):
                    t=round(max(T+t,tm+.62),2);k='#' if '#' in san else k or('+' if '+' in san else '');Z['mov'].append([t,u,k if k!='?' else '??']);Z['san'].append(san);tm=t;fin=max(fin,t+.9)
                r0=(tm+.15 if E['u'] else T+.25)
                if E['r']:fin=max(fin,r0+1.5)
                for r in E['r']:de,a2,c=r.split();D['rayos'].append({'t0':round(r0,2),'t1':round(fin,2),'de':de,'a':a2,'c':c})
                for l in E['l']:s,c=l.split();D['luz'].append([round(T+.1,2),round(fin,2),s,c,1.1])
                T=fin
                if E.get('gol'):T=max(T,tm+2.8)
            T+=.75
        T+=.3
    D['dur']=round(T+.4,2);return D,cor
def mezcla(G,D,cor,out):   # voz al frente, piezas de madera y un acorde muy suave de fondo
    import mezcla as M
    M.N=N=int(D['dur']*SR);fx=np.zeros((N,2));mus=np.zeros((N,2));voz=np.zeros(N)
    for ci,a,b,t in cor:
        x,sr,_=G['caps'][ci]['voz'];s=res(x[int(max(0,a-.05)*sr):int((b+.08)*sr)],sr);n=int(.012*SR);s[:n]*=np.linspace(0,1,n);s[-3*n:]*=np.linspace(1,0,3*n);s=s/np.sqrt((s**2).mean()+1e-9)*.15;i=int((t-min(.05,a))*SR);s=s[:N-i];voz[i:i+len(s)]+=s
    voz=np.tanh(voz*1.05);ac=[(1,1.25,1.5),(.8333,1.0417,1.25),(.75,.9375,1.125),(.8333,1.0417,1.25)];tt=np.arange(int(8.5*SR))/SR;env=np.minimum(tt/2.5,1)*np.minimum((8.5-tt)/2.5,1)
    PAD=[sum(np.sin(2*np.pi*f*r*tt+p)*g for r in q for f,g,p in((130.8,.5,0),(131.3,.4,1),(261.6,.18,2)))*env/3 for q in ac]
    for k in range(int(D['dur']//7)+1):pon(mus,k*7,PAD[k%4],.05)
    caps=[c for C in G['caps'] for S in C['seg'] for E in S['esc'] for c in E['cap']];KN=knock();VI=vidrio()
    for (t,u,k),cap in zip([m for S in D['seg'] for m in S['mov']],caps):
        p=('abcdefgh'.index(u[2])-3.5)/7;pon(fx,t,KN,.5,p)
        if cap:pon(fx,t+.02,KN,.3,p)
        if k=='??':pon(fx,t+.4,saw(82,.45,320),.2)
        if k=='!!':pon(fx,t,campana([880,1318.5,1760]),.22,p)
        elif '!' in k:pon(fx,t,campana([987,1480],.7),.07,p)
        if k=='#':pon(fx,t+.7,campana([440,554,659,880],2.2),.32);pon(fx,t+.7,boom(),.35)
    for C in D['caps'][1:]:pon(fx,C['t'],campana([523,659,784],1.1),.12)
    y=mus+fx*.6+voz[:,None];y[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None];y=np.tanh(y*1.1);t='/tmp/mix_%d.wav'%os.getpid();sf.write(t,y*.95/max(1,abs(y).max()),SR);subprocess.run(['ffmpeg','-loglevel','error','-y','-i',t,'-ac','1','-c:a','aac','-b:a','56k','-movflags','+faststart',out],check=True);os.remove(t)
def main(i,solo):
    G=lee(i);comprueba(G);print(sum(len(E['v'].split()) for C in G['caps'] for S in C['seg'] for E in S['esc']),'palabras')
    if solo:return
    H.GUIA=GUIA;voces(G);D,cor=arma(G);mezcla(G,D,cor,f'{H.SALIDA}/{i}.m4a');json.dump(D,open(f'{H.SALIDA}/{i}.json','w'),ensure_ascii=False,separators=(',',':'));print(i,'listo:',D['dur'],'s,',os.path.getsize(f'{H.SALIDA}/{i}.m4a')//1024,'KB')
if __name__=='__main__':
    try:main([a for a in sys.argv[1:] if a[0]!='-'][0],'--jugadas' in sys.argv)
    except H.Mal as e:print('NO QUEDÓ:\n',e);sys.exit(1)
