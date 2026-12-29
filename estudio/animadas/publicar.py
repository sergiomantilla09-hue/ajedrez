# Pasa las lecciones hechas a la app. Uso: python publicar.py AAAA-MM-DD <id> [...]
# El resumen del contenido va en el nombre: si una lección cambia, cambia el archivo (el audio se guarda en caché por un año).
import json,os,sys,glob,hashlib
from hacer import RAIZ,SALIDA,AQUI
fecha=sys.argv[1];I=RAIZ+'/animadas/indice.json';D=json.load(open(I)) if os.path.exists(I) else []
os.makedirs(RAIZ+'/animadas',exist_ok=True);os.makedirs(RAIZ+'/voz/lecciones',exist_ok=True)
for i in sys.argv[2:]:
    j=json.load(open(f'{SALIDA}/{i}.json'));a=open(f'{SALIDA}/{i}.m4a','rb').read();j.pop('audio',None);t=json.dumps(j,ensure_ascii=False,separators=(',',':'));h=hashlib.sha256(a+t.encode()).hexdigest()[:10]
    for f in glob.glob(f'{RAIZ}/animadas/{i}-??????????.json')+glob.glob(f'{RAIZ}/voz/lecciones/{i}-??????????.m4a'):os.remove(f)
    open(f'{RAIZ}/animadas/{i}-{h}.json','w').write(t);open(f'{RAIZ}/voz/lecciones/{i}-{h}.m4a','wb').write(a)
    n={'id':i,'n':j['titulo'],'f':fecha,'s':round(j['dur']),'o':j.get('apertura',''),'p':j.get('pagina'),'q':j.get('aprende',''),'h':h,**({'e':1} if j.get('caps') else {})};k=next((k for k,x in enumerate(D) if x['id']==i),None)
    if k is None:D.append(n)
    else:n['f']=D[k]['f'];D[k]=n
open(I,'w').write('[\n'+',\n'.join(json.dumps(x,ensure_ascii=False,separators=(',',':')) for x in D)+'\n]\n');print(len(D),'lecciones en el índice')
