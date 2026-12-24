
import numpy as np,struct,sys
d=np.load(sys.argv[1]);o=struct.pack('<I',10)
for i in range(1,6):
    w=d[f'w{i}'].ravel();sc=float(np.abs(w).max()/127);q=np.round(w/sc).astype(np.int8).tobytes()
    o+=struct.pack('<IIf',0,len(w),sc)+q+b'\0'*((4-len(w)%4)%4)
    b=d[f'b{i}'].astype('<f4');o+=struct.pack('<IIf',1,len(b),1)+b.tobytes()
open('/home/claude/repo/foto-modelo.bin','wb').write(o);print(len(o))
