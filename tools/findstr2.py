import sys; sys.path.insert(0,'tools')
from relocs import *
toff=int(sys.argv[1],0)
for op in (0x68,0xB8,0xBB,0xB9,0xBA,0xBE,0xBF):
  pat=bytes([op,toff&255,toff>>8])
  for i,off,ln,fl in segs():
    if i>15: continue
    code=d[off:off+ln]; p=0
    while (p:=code.find(pat,p))>=0:
        print('op %02x seg %d off %#x file %#x'%(op,i,p,off+p)); p+=1
