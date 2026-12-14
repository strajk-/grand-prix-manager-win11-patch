"""Dump CodeView (NB09) subsection directory and public/global symbols of GPM.EXE.
Usage: python tools/cv.py <GPM.EXE> [regex]"""
import struct,sys,re
d=open(sys.argv[1],'rb').read()
pat=re.compile(sys.argv[2],re.I) if len(sys.argv)>2 else None
off=struct.unpack('<I',d[-4:])[0]; base=len(d)-off
lfo=struct.unpack_from('<I',d,base+4)[0]
cbh,cbe,cdir=struct.unpack_from('<HHI',d,base+lfo)
ents=[struct.unpack_from('<HHII',d,base+lfo+cbh+i*cbe) for i in range(cdir)]
names={0x120:'sstModule',0x121:'sstPublic',0x124:'sstSymbols',0x125:'sstAlignSym',0x126:'sstSrcLnSeg',0x127:'sstSrcModule',0x128:'sstLibraries',0x129:'sstGlobalSym',0x12a:'sstGlobalPub',0x12b:'sstGlobalTypes',0x12d:'sstSegMap',0x12e:'sstSegName',0x12f:'sstPreComp',0x130:'sstPreCompMap',0x131:'sstOffsetMap16',0x132:'sstOffsetMap32',0x133:'sstFileIndex',0x134:'sstStaticSym'}
def syms(o,n,hdr):
    p=o+hdr; end=o+n
    while p<end-4:
        ln,ty=struct.unpack_from('<HH',d,p)
        if ln<2: break
        body=d[p+4:p+2+ln]
        yield ty,body,p
        p+=2+ln
if __name__=='__main__':
    from collections import Counter
    print('dir entries',cdir, Counter(names.get(e[0],hex(e[0])) for e in ents))
    out=[]
    for sub,mod,lo,cb in ents:
        if sub in (0x121,0x129,0x12a,0x124,0x125,0x134):
            o=base+lo
            hdr=0
            if sub in (0x124,0x125): hdr=4   # module symbols start with signature
            if sub in (0x129,0x12a,0x134): hdr=16  # sym hash header
            for ty,body,p in syms(o,cb,hdr):
                if ty in (0x103,0x104,0x105,0x100,0x101,0x102,0x0,0x1,0x2,0x3,0x4,0x5,0x6,0x7,0x8,0x9):
                    pass
                # try generic 16-bit public: off(2) seg(2) typ(2) name
                if ty in (0x103,0x203,0x205,0x204,0x201) and len(body)>=7:
                    po,seg,typ=struct.unpack_from('<HHH',body,0); nl=body[6]; nm=body[7:7+nl].decode('latin1')
                    out.append((sub,ty,seg,po,nm))
                elif ty in (0x0105,0x0204,0x0205,0x0200,0x0201,0x0202,0x0203,0x0104,0x0102,0x0100,0x0101,0x0103) and len(body)>=7:
                    pass
    for sub,ty,seg,po,nm in sorted(set(out),key=lambda x:(x[2],x[3])):
        if not pat or pat.search(nm): print('%s ty=%#x %d:%04x %s'%(names.get(sub),ty,seg,po,nm))
    print(len(out),'symbols')
