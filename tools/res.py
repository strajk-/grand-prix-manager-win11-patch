"""List NE resources; decode ACCELERATOR (RT 9) and MENU (RT 4) tables. Usage: python tools/res.py <GPM.EXE>"""
import struct,sys
d=open(sys.argv[1],'rb').read(); ne=0x400
rt=ne+struct.unpack_from('<H',d,ne+0x24)[0]
shift=struct.unpack_from('<H',d,rt)[0]; p=rt+2
TYPES={1:'CURSOR',2:'BITMAP',3:'ICON',4:'MENU',5:'DIALOG',6:'STRING',7:'FONTDIR',8:'FONT',9:'ACCELERATOR',10:'RCDATA',12:'GROUP_CURSOR',14:'GROUP_ICON'}
res=[]
while True:
    t=struct.unpack_from('<H',d,p)[0]
    if t==0: break
    n=struct.unpack_from('<H',d,p+2)[0]; p+=8
    for i in range(n):
        off,ln,fl,rid=struct.unpack_from('<HHHH',d,p); p+=12
        res.append((t&0x7fff,rid&0x7fff if rid&0x8000 else rid,off<<shift,ln<<shift if False else ln<<shift))
from collections import Counter
print(Counter(TYPES.get(t,t) for t,_,_,_ in res))
for t,rid,off,ln in res:
    if t==9:
        # ln is in shift units
        ln_b=ln; q=off; print('ACCELERATOR id',rid,'at',hex(off))
        while True:
            fl,key,cmd=struct.unpack_from('<BHH',d,q); q+=5
            mods=('VIRTKEY ' if fl&1 else 'CHAR ')+('NOINV ' if fl&2 else '')+('SHIFT ' if fl&4 else '')+('CTRL ' if fl&8 else '')+('ALT ' if fl&16 else '')
            print('   %-28s key=%#04x (%s) -> cmd %d'%(mods,key,chr(key) if 32<=key<127 else '',cmd))
            if fl&0x80: break
for t,rid,off,ln in res:
    if t==4:
        print('MENU id',rid,'at',hex(off))
        q=off+4
        # item parse: flags(2); if POPUP: text; else id(2)+text
        def parse(q,depth):
            while True:
                fl=struct.unpack_from('<H',d,q)[0]; q+=2
                if fl&0x10:
                    e=d.index(b'\0',q); txt=d[q:e].decode('latin1'); q=e+1
                    print('  '*depth+'POPUP',repr(txt)); q=parse(q,depth+1)
                else:
                    cid=struct.unpack_from('<H',d,q)[0]; q+=2
                    e=d.index(b'\0',q); txt=d[q:e].decode('latin1'); q=e+1
                    print('  '*depth+'item id=%d %r flags=%#x'%(cid,txt,fl))
                if fl&0x80: return q
        parse(q,1)
