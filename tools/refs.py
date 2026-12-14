"""Find references to seg:off: near calls (push cs; call rel16) inside the segment, far calls, and address-of
(16-bit immediate == off near a selector fixup that targets seg).
Usage: python tools/refs.py <GPM.EXE> <seg> <off>"""
import sys,os,struct
os.environ['GPM_EXE']=sys.argv[1]; sys.path.insert(0,'tools')
from relocs import *
ts,to=int(sys.argv[2]),int(sys.argv[3],0)
off0,ln=seg_range(ts); code=d[off0:off0+ln]
# near calls: e8 rel16 -> target = ip_after + rel
for p in range(0,ln-3):
    if code[p]==0xe8:
        rel=struct.unpack_from('<h',code,p+1)[0]
        if (p+3+rel)&0xffff==to and p>=1 and code[p-1]==0x0e: print('near call (push cs) in seg %d at %#x'%(ts,p-1))
# far calls and address-of from all code segments
for s in range(1,16):
    so,sl=seg_range(s); sc=d[so:so+sl]
    for site,atp,kind,a,b in sites(s):
        if kind=='int' and atp==2 and (a&0xff)==ts:
            if site>=3 and sc[site-3]==0x9a and struct.unpack_from('<H',sc,site-2)[0]==to: print('far call seg %d at %#x'%(s,site-3))
            else:
                # address-of: immediate == to within 8 bytes before/after
                for q in range(max(0,site-9),min(sl-1,site+9)):
                    if sc[q:q+2]==struct.pack('<H',to) and q!=site and sc[q-1] in (0x68,0xb8,0xba,0xbb,0xb9,0xbe,0xbf,0xc7) :
                        print('addr-of seg %d: imm at %#x near selector fixup %#x'%(s,q,site)); break
