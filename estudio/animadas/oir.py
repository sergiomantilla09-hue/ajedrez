# Oye el audio TERMINADO de una videoclase y lo compara palabra por palabra con el guion: saca lo que se oye y no está escrito (una indicación leída en alto, una palabra repetida) y lo que falta.
# Uso: python oir.py <id>   · lee TRABAJO/salida/<id>.json y .m4a · los cambios sueltos se oyen a mano; algo de MÁS al comienzo de un camino casi siempre es de verdad
import base64,difflib,json,os,re,subprocess,sys
import hacer as H
def main(i):
    D=json.load(open(f'{H.SALIDA}/{i}.json'));V=D['voz'];lim=[0]+[k+1 for k in range(len(V)-1) if V[k+1][0]-V[k][1]>.8]+[len(V)];P=[];n=0
    for a,b in zip(lim,lim[1:]):   # partes de unos 45 s, cortadas en un silencio
        if not P or V[b-1][1]-V[P[-1][0]][0]>45:P.append([a,b])
        else:P[-1][1]=b
    pal=lambda t:[H.plano(w) for w in re.sub(r'\b([a-h])\s*([1-8])\b',lambda m:H.LET[m[1].lower()]+' '+H.NUM[int(m[2])],t,flags=re.I).split() if H.plano(w)]
    for a,b in P:
        t0,t1=max(0,V[a][0]-.6),V[b-1][1]+.6;f=f'/tmp/oir_{os.getpid()}.mp3';subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',str(t0),'-to',str(t1),'-i',f'{H.SALIDA}/{i}.m4a','-b:a','64k',f],check=True)
        d=H.alguno(H.OIDO,{'contents':[{'parts':[{'inlineData':{'mimeType':'audio/mp3','data':base64.b64encode(open(f,'rb').read()).decode()}},{'text':'Transcribe literalmente todo lo que se oye, en el idioma en que se diga, sin corregir ni omitir nada, ni siquiera una palabra suelta o en inglés. Habla de ajedrez: las casillas se dicen letra y número. Devuelve solo la transcripción.'}]}]})
        g=pal(H.habla(' '.join(v[2] for v in V[a:b])));o=pal(H.habla(''.join(p.get('text','') for p in d['candidates'][0]['content']['parts'])))
        for op,x,y,u,w in difflib.SequenceMatcher(None,g,o,autojunk=False).get_opcodes():
            if op!='equal' and ''.join(g[x:y])!=''.join(o[u:w]):n+=1;print(f'{int(t0)//60}:{int(t0)%60:02d}–{int(t1)//60}:{int(t1)%60:02d} tras «{" ".join(g[max(0,x-4):x])}»: guion «{" ".join(g[x:y])}» · se oyó «{" ".join(o[u:w])}»',flush=True)
    print(i,n,'diferencias')
main(sys.argv[1])
