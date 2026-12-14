import sys; sys.path.insert(0,'tools')
from relocs import *
tseg=int(sys.argv[1]); toff=int(sys.argv[2],0)
for s in range(1,16):
    for atp,rtp,o,a,b in relocs(s):
        if (rtp&3)==0 and (a&0xff)==tseg and b==toff: print('seg',s,'off %#x'%o,'atp',atp)
