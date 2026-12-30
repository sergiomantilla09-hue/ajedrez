# Fábrica de lecciones animadas (DISENO 5.4q). Uso: python hacer.py [--jugadas] <id> [...]
# Lee guiones/<id>.json y deja <id>.json y <id>.m4a en TRABAJO/salida; publicar.py las pasa a la app.
# --jugadas solo comprueba con Stockfish, sin gastar voz. Necesita: pip install chess numpy soundfile, node y ffmpeg.
# Pasos: 1) Stockfish comprueba las jugadas  2) voz (Gemini TTS, voz Puck)  3) reparte la voz por frases y la vuelve a oír para compararla
#        4) calcula los tiempos  5) mezcla música y efectos. Si algo no cuadra, se detiene y lo dice: nunca deja una lección a medias.
import json,os,re,sys,subprocess,time,wave,base64,difflib,unicodedata,urllib.request,urllib.error
import chess,chess.engine,numpy as np,soundfile as sf
AQUI=os.path.dirname(os.path.abspath(__file__));RAIZ=os.path.dirname(os.path.dirname(AQUI));SFISH=RAIZ+'/stockfish-19-lite-single.js'
TRABAJO=os.environ.get('TRABAJO','/tmp/animadas');VOCES=TRABAJO+'/voces';SALIDA=TRABAJO+'/salida';os.makedirs(VOCES,exist_ok=True);os.makedirs(SALIDA,exist_ok=True);sys.path.insert(0,AQUI)
ES={'K':'R','Q':'D','R':'T','B':'A','N':'C'};NUM='cero uno dos tres cuatro cinco seis siete ocho'.split();LET=dict(a='a',b='be',c='ce',d='de',e='e',f='efe',g='ge',h='hache')
esp=lambda s:s if s[0]=='O' else re.sub('[KQRBN]',lambda m:ES[m[0]],s)
habla=lambda v:re.sub(r'\b([a-h])([1-8])\b',lambda m:LET[m[1]]+' '+NUM[int(m[2])],v)
class Mal(Exception):pass
class Cupo(Mal):pass   # el cupo gratis de hoy de ese modelo se acabó
GUIA='[extremely fast] [excited] '
TTS=['gemini-3.8-flash-tts','gemini-3.1-flash-tts-preview','gemini-2.5-flash-preview-tts'];OIDO=['gemini-3.5-flash-lite','gemini-3.6-flash','gemini-3.7-flash','gemini-3-flash-preview']
def alguno(L,cuerpo):   # cada modelo tiene su cupo diario; se usa el primero que quede
    for m in L:
        try:return pide(m,cuerpo(m) if callable(cuerpo) else cuerpo,4)
        except Cupo:print('sin cupo hoy:',m,flush=True)
    raise Cupo('sin cupo hoy en '+', '.join(L))
def comprueba(G):
    b=chess.Board(G['fen']) if G.get('fen') else chess.Board()
    if not b.is_valid():raise Mal('posición imposible')
    yo=chess.WHITE if G['lado']=='w' else chess.BLACK;e=chess.engine.SimpleEngine.popen_uci(['node',SFISH],timeout=60);mal=[];lim=chess.engine.Limit(depth=18);val=lambda x:x['score'].pov(yo).score(mate_score=10000);top=lambda v:max(-900,min(900,v))
    try:
        for E in G['esc']:
            E['u']=[];E['san']=[];E['cap']=[]
            for f in E.get('f',[]):
                m=chess.Move.from_uci(f)
                if m not in b.legal_moves:mal.append(f'fantasma ilegal {f}')
            E['ft']=[b.piece_at(chess.parse_square(f[:2])).symbol().lower() for f in E.get('f',[])]
            for i,s in enumerate(E.get('m',[])):
                try:m=b.parse_san(s)
                except ValueError:raise Mal(f'jugada ilegal: {s} en {b.fen()}')
                mia=b.turn==yo;san=b.san(m);k=(E.get('k') or ['']*9)[i];pide=E.get('p') and i==0
                if san!=s:mal.append(f'{s} se escribe {san}')
                an=e.analyse(b,lim,multipv=2 if pide else 1);an=an if isinstance(an,list) else [an];mejor=val(an[0]);E['cap'].append(b.is_capture(m));fen=b.fen();b.push(m)
                v=(10000 if mia else -10000) if b.is_checkmate() else val(e.analyse(b,lim)) if an[0]['pv'][0]!=m else mejor
                if mia and top(mejor)-top(v)>90:mal.append(f'tu jugada {s} pierde {mejor-v} (mejor {an[0]["pv"][0]})')
                if mia and mejor>9000 and v<9000:mal.append(f'{s} deja pasar un mate')
                if k=='??' and top(v)-top(mejor)<100:mal.append(f'{s} no es un error grave: {top(v)-top(mejor)}')
                if pide:
                    if not mia:mal.append(f'pregunta en jugada del rival {s}')
                    if len(an)>1:
                        d=val(an[1])
                        if an[0]['pv'][0]!=m or (d>9000 and v>9000 and d>=v) or (v<9000 and v-d<100):mal.append(f'{s} no es la única buena en {fen}: {an[0]["pv"][0]} {mejor} / {an[1]["pv"][0]} {d}')
                E['u'].append(m.uci());E['san'].append(esp(san))
        fin=10000 if b.is_checkmate() else val(e.analyse(b,lim));G['mate']=b.is_checkmate()
        if fin<G.get('final',180):mal.append(f'el final queda en {fin}')
        if not any(E.get('p') for E in G['esc']):mal.append('sin momento para jugar')
        G['apertura']=G.get('apertura') or apertura(G)   # en el guion se puede poner el nombre en español
        for E in G['esc']:
            if ('MATE' in E['v'])!=bool(E.get('gol')):mal.append('escena de mate mal marcada')
    finally:e.quit()
    print(G['id'],'jugadas:',' '.join(s for E in G['esc'] for s in E['san']),'| final',fin)
    if mal:raise Mal('; '.join(mal))
def apertura(G):   # nombre real de la base de datos: la última posición de la lección que tiene nombre
    if G.get('fen'):return ''
    B={}
    for eco,n,l in json.load(open(os.path.join(os.path.dirname(SFISH),'openings.json'))):
        b=chess.Board();[b.push_uci(u) for u in l.split()];B.setdefault(b.epd(),n)
    b=chess.Board();o=''
    for E in G['esc']:
        for u in E['u']:b.push_uci(u);o=B.get(b.epd(),o)
    return o
def pide(modelo,cuerpo,n=7):
    for i in range(n):
        try:return json.load(urllib.request.urlopen(urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent',json.dumps(cuerpo).encode(),{'Content-Type':'application/json'}),timeout=300))
        except (urllib.error.HTTPError,urllib.error.URLError,TimeoutError) as e:
            err=str(e);c=getattr(e,'code',0)
            if c==429:
                cu=e.read().decode()
                if re.search("per.?day",cu,re.I):raise Cupo(modelo)
            if c in(400,401,403,404):raise Mal(f'Gemini {c}: '+e.read().decode()[:200])
            time.sleep(6+5*i)
    raise Mal('Gemini no respondió: '+err)
def tts(txt,out):
    d=alguno(TTS,lambda m:{'contents':[{'parts':[{'text':(GUIA.get(m,'') if isinstance(GUIA,dict) else GUIA)+txt}]}],'generationConfig':{'responseModalities':['AUDIO'],'speechConfig':{'voiceConfig':{'prebuiltVoiceConfig':{'voiceName':'Puck'}}}}})
    try:p=d['candidates'][0]['content']['parts'][0]['inlineData']
    except (KeyError,IndexError):raise Mal('voz vacía')
    a=base64.b64decode(p['data'])
    if a[:4]==b'RIFF':open(out,'wb').write(a)
    else:
        w=wave.open(out,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(a);w.close()
def plano(s):
    s=unicodedata.normalize('NFD',s.lower());s=''.join(c for c in s if c.isalnum() or c==' ');n=dict(zip('012345678',NUM));s=''.join(' '+n[c]+' ' if c in n else c for c in s)
    return ''.join(('be' if w in('b','ve') else 'ce' if w in('c','se') else 'de' if w=='d' else 'efe' if w=='f' else 'ge' if w=='g' else 'hache' if w=='h' else w) for w in s.split())
def trozos(f):   # corta la toma en cada silencio
    x,sr=sf.read(f);x=x if x.ndim==1 else x[:,0];h=int(.01*sr);r=np.sqrt(np.convolve(x**2,np.ones(h*2)/(h*2),'same')[::h]);on=r>max(.012,r.max()*.035);o=[];a=None;ult=None
    for i,v in enumerate(on):
        if v:
            if a is None:a=i
            elif i-ult>9:o.append((a*.01,ult*.01+.01));a=i
            ult=i
    if a is None:raise Mal('toma en silencio')
    o.append((a*.01,ult*.01+.01));q=[]
    for a,b in o:   # un ruidito suelto se une al trozo más cercano
        if q and (b-a<.16 or q[-1][1]-q[-1][0]<.16):q[-1]=(q[-1][0],b)
        else:q.append((a,b))
    return x,sr,q
def oido(x,sr,T):
    if len(T)>18:k=len(T)//2;return oido(x,sr,T[:k])+oido(x,sr,T[k:])   # con listas largas el oído se come trozos y tira tomas buenas
    y=np.concatenate([np.concatenate([x[int(max(0,a-.05)*sr):int((b+.08)*sr)],np.zeros(int(1.0*sr))]) for a,b in T]);t='/tmp/rev_%d.wav'%os.getpid();sf.write(t,y,sr);subprocess.run(['ffmpeg','-loglevel','error','-y','-i',t,'-b:a','64k',t[:-3]+'mp3'],check=True)
    for _ in range(2):
        d=alguno(OIDO,{'contents':[{'parts':[{'inlineData':{'mimeType':'audio/mp3','data':base64.b64encode(open(t[:-3]+'mp3','rb').read()).decode()}},{'text':f'El audio tiene exactamente {len(T)} trozos de voz en español separados por un segundo de silencio. Transcribe literalmente lo que se oye en cada uno, sin corregir, completar ni unir trozos: la lista debe tener {len(T)} elementos. Habla de ajedrez: las casillas se dicen letra y número (por ejemplo "efe siete").'}]}],'generationConfig':{'responseMimeType':'application/json','responseSchema':{'type':'ARRAY','items':{'type':'STRING'},'minItems':len(T),'maxItems':len(T)}}})
        o=json.loads(''.join(p.get('text','') for p in d['candidates'][0]['content']['parts']))
        if len(o)==len(T):return [re.sub(r'^\W*\d+:\d+(?:[:.]\d+)*(?:\s*[-–]\s*\d+:\d+(?:[:.]\d+)*)?\W*','',v) for v in o]   # a veces antepone la hora de cada trozo
    raise Mal(f'se oyeron {len(o)} trozos de {len(T)}')
def reparte(x,sr,L):   # cada frase del guion se queda con los trozos cuyo texto se le parece
    T=x[1];x=x[0];O=[plano(o) for o in oido(x,sr,T)];P=[plano(l) for l in L];n,m=len(P),len(T);C={(0,j):2+3*j if j else 0 for j in range(min(6,m-n+1))};B={}   # la voz a veces lee en alto la indicación del comienzo: esos trozos se saltan
    for k in range(1,n+1):
        for j in range(k,m+1):
            for i in range(k-1,j):
                if (k-1,i) not in C:continue
                t=''.join(O[i:j]);q=difflib.SequenceMatcher(None,P[k-1],t,autojunk=False).ratio();c=C[k-1,i]+(1-q)*max(len(t),len(P[k-1]))
                if c<C.get((k,j),1e9):C[k,j]=c;B[k,j]=(i,q)
    if (n,m) not in C:raise Mal(f'la voz unió frases: {O}')
    j=m;seg=[];mal=[]
    for k in range(n,0,-1):
        i,q=B[k,j];seg.append((float(T[i][0]),float(T[j-1][1])))
        if q<.8:mal.append(f'"{L[k-1]}" se oyó "{"".join(O[i:j])}" ({q:.2f})')
        j=i
    if j:print('se quita del comienzo:',O[:j],flush=True)
    return seg[::-1],mal
def voz(G,intentos=4):
    L=[habla(E['v'].replace('…','!').replace('!!','!').replace('JAQUE MATE!','¡Jaque mate!')) for E in G['esc']];clave=json.dumps(L,ensure_ascii=False);base=f'{VOCES}/{G["id"]}'
    if os.path.exists(base+'.json') and json.load(open(base+'.json')).get('clave')==clave:c=json.load(open(base+'.json'));x,sr=sf.read(base+'.wav');return x,sr,c['seg']
    ult=''
    for i in range(intentos):
        try:
            if not(i==0 and os.path.exists(base+'.wav') and os.path.exists(base+'.txt') and open(base+'.txt').read()==clave):tts(' '.join(L),base+'.wav');open(base+'.txt','w').write(clave)   # una toma ya grabada no se repite
            x,sr,tr=trozos(base+'.wav');seg,m=reparte((x,tr),sr,L)
            if m:seg,m=reparte((x,tr),sr,L)   # antes de tirar una toma se oye otra vez: el oído también se equivoca y cada toma gasta cupo
        except Cupo:raise
        except Mal as e:m=[str(e)]
        if not m:json.dump({'clave':clave,'seg':seg},open(base+'.json','w'),ensure_ascii=False);return x,sr,seg
        ult='; '.join(m);os.path.exists(base+'.wav') and os.replace(base+'.wav',f'{base}_descartada{i+1}.wav');os.path.exists(base+'.txt') and os.remove(base+'.txt');print(G['id'],'toma',i+1,'descartada:',ult[:300],flush=True)
    raise Mal('la voz no quedó bien: '+ult)
def tiempos(G,seg):
    q=lambda t:np.ceil(t*4-.02)/4;T=.35;D={k:G[k] for k in('id','titulo','lado','intro','pagina','apertura','aprende','patron','cierre') if k in G};D.update(audio=G['id']+'.m4a',mov=[],san=[],rayos=[],luz=[],fantasma=[],voz=[],paradas=[]);cor=[];ultk='';tm=0
    if G.get('fen'):D['fen']=G['fen']
    for E,(a,b) in zip(G['esc'],seg):
        L=b-a
        if E.get('gol'):T=max(T,tm+.65)
        if E.get('p'):T=max(T,tm+.55);D['paradas'].append({'t':round(T-.1,3),'va':round(T-.06,3),'u':E['u'][0],'p':E['p']})
        D['voz'].append([round(T,3),round(T+L,3),E['v']]);cor.append((a,b,T));fin=T+L+.3;n=len(E['u']);en=E.get('en')
        for i,u in enumerate(E['u']):
            t=q(T+(en[i] if en else .5 if n==1 else .4+i*.5 if n>2 else .45 if i==0 else max(1.45,L*.62)));t=max(t,tm+.5);k=(E.get('k') or ['']*9)[i];san=E['san'][i]
            if not k:k='#' if '#' in san else '+' if '+' in san else ''
            elif k=='!!' and '#' in san:k='#'
            D['mov'].append([float(t),u,k]);D['san'].append(san);tm=t;fin=max(fin,t+(1.5 if k=='??' else .95 if k else .6))
        r0=tm+.12 if E.get('r') and n else T+.2
        for f,ft in zip(E.get('f',[]),E['ft']):D['fantasma'].append({'t0':round(T+.3,2),'t':round(T+.85,2),'t1':round(max(fin-.25,T+2.2),2),'de':f[:2],'a':f[2:4],'tipo':ft});fin=max(fin,T+2.5)
        if E.get('r'):fin=max(fin,r0+1.4)
        for r in E.get('r',[]):
            de,a2,c=r.split();D['rayos'].append({'t0':round(r0,2),'t1':round(fin,2),'de':de,'a':a2,'c':c})
        for l in E.get('l',[]):s,c=l.split();D['luz'].append([round(T+.1,2),round(max(T+1.8,T+L),2),s,c,1.1])
        T=fin+E.get('pausa',0)
        if E.get('gol'):T=max(T,tm+2.6)
    D['dur']=round(float(np.ceil((T+.7)*4)/4),2);D['mate']=G['mate'];return D,cor
def main(i):
    G=json.load(open(f'{AQUI}/guiones/{i}.json'));comprueba(G);x,sr,seg=voz(G);D,cor=tiempos(G,seg)
    from mezcla import mezcla
    mezcla(D,x,sr,cor,f'{SALIDA}/{i}.m4a',G);json.dump(D,open(f'{SALIDA}/{i}.json','w'),ensure_ascii=False,separators=(',',':'));print(i,'lista:',D['dur'],'s,',os.path.getsize(f'{SALIDA}/{i}.m4a')//1024,'KB',flush=True)
if __name__=='__main__':
    solo='--jugadas' in sys.argv;mal=0
    for i in [a for a in sys.argv[1:] if a[0]!='-']:
        try:comprueba(json.load(open(f'{AQUI}/guiones/{i}.json'))) if solo else main(i)
        except Mal as e:mal=1;print(i,'NO QUEDÓ:',e,flush=True)
    sys.exit(mal)
