"""Find code that loads a DGROUP (seg 26) string offset as an immediate. Usage: python tools/strrefs.py <GPM.EXE> <hexoff> [...]"""
import sys,os,struct
os.environ['GPM_EXE']=sys.argv[1]; sys.path.insert(0,'tools')
from relocs import *
for a in sys.argv[2:]:
    to=int(a,16); pat=struct.pack('<H',to)
    for s in range(1,16):
        so,sl=seg_range(s); sc=d[so:so+sl]; p=0
        while (p:=sc.find(pat,p))>=0:
            if p>=1 and sc[p-1] in (0x68,0xb8,0xba,0xbb,0xb9,0xbe,0xbf): print('%s: seg %d at %#x (opcode %02x)'%(a,s,p-1,sc[p-1]))
            p+=1
