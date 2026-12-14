import struct,sys
d=open(sys.argv[1],'rb').read()
ne=struct.unpack_from('<I',d,0x3c)[0]
nseg=struct.unpack_from('<H',d,ne+0x1c)[0]
segtab=ne+struct.unpack_from('<H',d,ne+0x22)[0]
shift=struct.unpack_from('<H',d,ne+0x32)[0]
print('ne',hex(ne),'nseg',nseg,'shift',shift)
for i in range(nseg):
    off,ln,fl,mn=struct.unpack_from('<HHHH',d,segtab+i*8)
    print(i+1,'file=%#x'%(off<<shift),'len=%#x'%(ln or 0x10000),'flags=%#x'%fl,'min=%#x'%(mn or 0x10000),'CODE' if not fl&1 else 'DATA')
