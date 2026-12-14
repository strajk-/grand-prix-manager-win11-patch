"""List all far-call sites (chained fixups followed) targeting seg:off (internal) .
Usage: python tools/callers.py <GPM.EXE> <seg> <off>      or   --imp MODULE ORDINAL"""
import sys,os
os.environ['GPM_EXE']=sys.argv[1]; sys.path.insert(0,'tools')
from relocs import *
if sys.argv[2]=='--imp':
    mod,ordn=sys.argv[3],int(sys.argv[4])
    for s in range(1,16):
        for site,atp,kind,a,b in sites(s):
            if kind=='imp' and mods[a-1]==mod and b==ordn: print('seg %d site %#x'%(s,site-1 if atp==3 else site))
else:
    ts,to=int(sys.argv[2]),int(sys.argv[3],0)
    for s in range(1,16):
        for site,atp,kind,a,b in sites(s):
            if kind=='int' and atp==2 and (a&0xff)==ts:
                off0,_=seg_range(s)
                if d[off0+site-3]==0x9a and struct.unpack_from('<H',d,off0+site-2)[0]==to:
                    print('seg %d far call at %#x'%(s,site-3))
