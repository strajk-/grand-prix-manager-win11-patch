import sys; sys.path.insert(0,'tools')
from relocs import *
mod=sys.argv[1]; ordn=int(sys.argv[2])
for s in range(1,16):
    for atp,rtp,o,a,b in relocs(s):
        if rtp&3==1 and mods[a-1]==mod and b==ordn: print('seg',s,'off %#x'%o)
