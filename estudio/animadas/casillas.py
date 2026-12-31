# Oye cada capítulo ya grabado y compara, en orden, las casillas que se dicen con las del guion. Uso: TRABAJO=... python casillas.py <id> [capítulo ...]
# hacer.py acepta una frase si se parece en un 80 %: "efe cinco" por "e cinco" se le escapa. Lo que salga aquí se vuelve a oír a mano (el oído también se equivoca).
import sys,re,json,base64,difflib,subprocess
import estudio as e,hacer as H
G=e.lee(sys.argv[1]);solo=[int(a) for a in sys.argv[2:]];N=dict(zip('uno dos tres cuatro cinco seis siete ocho'.split(),'12345678'));LE={'a':'a','be':'b','ve':'b','ce':'c','se':'c','de':'d','e':'e','efe':'f','ge':'g','hache':'h'}
def cas(t):
    t=t.lower();t=re.sub(r'\b(be|ve|ce|se|de|efe|ge|hache|a|e) (uno|dos|tres|cuatro|cinco|seis|siete|ocho)\b',lambda m:LE[m[1]]+N[m[2]],t);return re.findall(r'\b[a-h][1-8]\b',t)
N0=0
for i,C in enumerate(G['caps'],1):
    if (i-1)%e.POR==0:N0=0
    n=sum(len(S['esc']) for S in C['seg']);a0=N0;N0+=n
    if solo and i not in solo:continue
    b=f"{H.VOCES}/{G['id']}-t{(i-1)//e.POR+1}";z=json.load(open(b+'.json'))['seg'][a0:a0+n]
    t='/tmp/cas_%d.mp3'%i;subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',str(max(0,z[0][0]-.2)),'-to',str(z[-1][1]+.3),'-i',b+'.wav','-b:a','64k',t],check=True)
    d=H.alguno(H.OIDO,{'contents':[{'parts':[{'inlineData':{'mimeType':'audio/mp3','data':base64.b64encode(open(t,'rb').read()).decode()}},{'text':'Transcribe literalmente, sin corregir nada aunque suene ilógico. Es una clase de ajedrez: escribe las casillas como letra y número (e5, f7) según la letra que de verdad se pronuncia.'}]}]})
    o=cas(''.join(p.get('text','') for p in d['candidates'][0]['content']['parts']));g=cas(' '.join(E['v'] for S in C['seg'] for E in S['esc']))
    m=[f"{' '.join(g[max(0,a-2):a])} [{' '.join(g[a:b])} → {' '.join(o[c:f])}] {' '.join(g[b:b+2])}" for k,a,b,c,f in difflib.SequenceMatcher(None,g,o,autojunk=False).get_opcodes() if k!='equal']
    print(i,C['n'],len(g),'casillas:',m or 'bien',flush=True)
