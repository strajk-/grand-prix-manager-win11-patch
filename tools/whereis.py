"""Nearest preceding public symbol for NE seg:off.  Usage: python tools/whereis.py <GPM.EXE> seg:off [seg:off ...]"""
import struct,sys
exe=sys.argv[1]; qs=sys.argv[2:]
sys.argv=['x',exe]; sys.path.insert(0,'tools')
import cv
d,base,ents=cv.d,cv.base,cv.ents
frame={};start={}
for sub,mod,lo,cb in ents:
    if sub==0x12d:
        o=base+lo; n,nl=struct.unpack_from('<HH',d,o)
        for i in range(n):
            fl,ovl,grp,frm,isn,icn,offs,cbs=struct.unpack_from('<HHHHHHII',d,o+4+i*20); frame[i+1]=frm; start[i+1]=offs
pub=[]
for sub,mod,lo,cb in ents:
    if sub in (0x129,0x12a,0x134):
        for ty,body,p in cv.syms(base+lo,cb,16):
            if ty==0x103 and len(body)>=7:
                po,seg,typ=struct.unpack_from('<HHH',body,0); nl=body[6]
                pub.append((frame.get(seg),po+start.get(seg,0),body[7:7+nl].decode('latin1')))
pub=[p for p in pub if p[0] is not None]; pub.sort()
for q in qs:
    s,o=q.split(':'); s=int(s); o=int(o,16)
    c=[(f,po,n) for f,po,n in pub if f==s and po<=o]
    if c:
        f,po,n=c[-1]; nxt=[x for x in pub if x[0]==s and x[1]>po]
        print('%s -> %s +%#x  (next: %s)'%(q,n,o-po, nxt[0][2]+'@%#x'%nxt[0][1] if nxt else '-'))
    else: print(q,'-> ?')
