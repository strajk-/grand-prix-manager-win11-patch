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

def seg_range(seg):
    for i,off,ln,fl in segs():
        if i==seg: return off,ln

def sites(seg):
    """Yield every fixup site (following NE chains): (site_offset, atp, kind, a, b)
    kind: 'int' (a=target seg, b=offset), 'imp' (a=module idx, b=ordinal), 'impname'. Additive fixups are single-site."""
    off,ln=seg_range(seg)
    for atp,rtp,o,a,b in relocs(seg):
        kind={0:'int',1:'imp',2:'impname',3:'os'}[rtp&3]
        additive=bool(rtp&4)
        if additive or atp not in (2,3,5,11,13):
            yield o,atp,kind,a,b; continue
        site=o; seen=0
        while site<ln and seen<70000:
            yield site,atp,kind,a,b
            nxt=struct.unpack_from('<H',d,off+site)[0]
            if nxt==0xFFFF: break
            site=nxt; seen+=1
