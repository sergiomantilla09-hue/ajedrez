# Mide si todos los capítulos suenan a la misma persona (REGLA: una sola voz por videoclase). Necesita: pip install resemblyzer 'setuptools<80'
# Uso: TRABAJO=... python unavoz.py <id>   · compara la huella de voz de cada capítulo con las demás; por debajo de 0,92 se vuelve a grabar esa toma
import sys,json,numpy as np,soundfile as sf,librosa,torch
_l=torch.load;torch.load=lambda *a,**k:_l(*a,**{**k,'weights_only':False})
from resemblyzer import VoiceEncoder
import estudio as e,hacer as H
G=e.lee(sys.argv[1]);E=VoiceEncoder('cpu',verbose=False);M=[]
Z=0
for i,C in enumerate(G['caps']):
    if i%e.POR==0:b=f"{H.VOCES}/{G['id']}-t{i//e.POR+1}";x,sr=sf.read(b+'.wav');x=x if x.ndim==1 else x[:,0];Z=0
    k=sum(len(S['esc']) for S in C['seg']);A=[]
    for a,c in json.load(open(b+'.json'))['seg'][Z:Z+k]:
        if c-a>1.6:y=librosa.resample(x[int(a*sr):int(c*sr)].astype('float32'),orig_sr=sr,target_sr=16000);A.append(E.embed_utterance(y/max(.01,abs(y).max())*.7))
    Z+=k
    v=np.mean(A,0);M.append(v/np.linalg.norm(v))
M=np.array(M);S=M@M.T;n=len(M);mal=0
for i in range(n):
    m=(S[i].sum()-1)/(n-1);mal+=m<.92;print(i+1,G['caps'][i]['n'],f'{m:.3f}','' if m>=.92 else '← OTRA VOZ')
print('peor par',round(float(S.min()),3));sys.exit(bool(mal))
