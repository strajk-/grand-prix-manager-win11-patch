import sys; sys.path.insert(0,'tools')
from relocs import *
tseg=int(sys.argv[1]); toff=int(sys.argv[2],0)
pat=bytes([0x68,toff&255,toff>>8])
sel={}
for s in range(1,16):
    sel[s]=[o for atp,rtp,o,a,b in relocs(s) if (rtp&3)==0 and (a&0xff)==tseg and atp in(2,3)]
for i,off,ln,fl in segs():
    if i>15: continue
    code=d[off:off+ln]; p=0
    while (p:=code.find(pat,p))>=0:
        near=[o for o in sel[i] if -8<=p-o<=8]
        if near: print('seg',i,'off %#x'%p,'file %#x'%(off+p),'selreloc at',[hex(x) for x in near])
        p+=1
