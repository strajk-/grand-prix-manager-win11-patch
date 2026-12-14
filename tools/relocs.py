import struct,sys,collections
d=open(__import__('os').environ.get('GPM_EXE','orig/GPM.EXE'),'rb').read()
ne=0x400
nseg=struct.unpack_from('<H',d,ne+0x1c)[0]
segtab=ne+struct.unpack_from('<H',d,ne+0x22)[0]
modtab=ne+struct.unpack_from('<H',d,ne+0x28)[0]
impt=ne+struct.unpack_from('<H',d,ne+0x2a)[0]
nmod=struct.unpack_from('<H',d,ne+0x1e)[0]
mods=[]
for i in range(nmod):
    o=struct.unpack_from('<H',d,modtab+2*i)[0]; n=d[impt+o]; mods.append(d[impt+o+1:impt+o+1+n].decode())
def segs():
    for i in range(nseg):
        off,ln,fl,mn=struct.unpack_from('<HHHH',d,segtab+i*8)
        yield i+1,off<<4,(ln or 0x10000),fl
def relocs(seg):
    for i,off,ln,fl in segs():
        if i!=seg: continue
        if not fl&0x100: return
        base=off+ln; n=struct.unpack_from('<H',d,base)[0]
        for k in range(n):
            atp,rtp,o=struct.unpack_from('<BBH',d,base+2+k*8)
            a,b=struct.unpack_from('<HH',d,base+2+k*8+4)
            yield atp,rtp,o,a,b
def impname(m,nameoff):
    n=d[impt+nameoff]; return d[impt+nameoff+1:impt+nameoff+1+n].decode()
if __name__=='__main__':
    print(mods)
