import sys; sys.path.insert(0,'tools')
from relocs import *
from capstone import *
seg=int(sys.argv[1]); a=int(sys.argv[2],0); b=int(sys.argv[3],0)
for i,off,ln,fl in segs():
    if i==seg: base=off
rl={}
for atp,rtp,o,x,y in relocs(seg):
    if rtp&3==1: rl[o]=('imp',mods[x-1],y)
    elif rtp&3==2: rl[o]=('impname',mods[x-1],impname(x,y))
    else: rl[o]=('int',x,y)
md=Cs(CS_ARCH_X86,CS_MODE_16); md.skipdata=True
code=d[base+a:base+b]
for ins in md.disasm(code,a):
    extra=[rl[o] for o in range(ins.address,ins.address+ins.size) if o in rl]
    print('%04x  %-24s %s %s %s'%(ins.address,ins.bytes.hex(),ins.mnemonic,ins.op_str,extra if extra else ''))
