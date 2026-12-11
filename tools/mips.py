import struct,sys
from capstone import *
md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS64|CS_MODE_LITTLE_ENDIAN);md.skipdata=True
import os
d=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','work','SLUS_217.31'),'rb').read()
ph=struct.unpack_from('<I',d,0x1c)[0];n=struct.unpack_from('<H',d,0x2c)[0]
SEG=[struct.unpack_from('<8I',d,ph+32*i) for i in range(n)]
def off(v):
    for t,o,va,pa,fs,ms,fl,al in SEG:
        if va<=v<va+fs: return v-va+o
def va(o):
    for t,oo,v,pa,fs,ms,fl,al in SEG:
        if oo<=o<oo+fs: return o-oo+v
def dis(a,n):
    b=d[off(a):off(a)+n*4]
    for i in md.disasm(b,a): print('%06x %08x %-7s %s'%(i.address,struct.unpack('<I',i.bytes)[0],i.mnemonic,i.op_str))
def xref(target):
    t,o,v0,pa,fs,ms,fl,al=SEG[0];r=[];hi={}
    for a in range(v0,v0+fs,4):
        w=struct.unpack_from('<I',d,off(a))[0];op=w>>26;rs=w>>21&31;rt=w>>16&31;im=w&0xffff
        if op==15: hi[rt]=(im<<16,a)
        elif rs in hi and a-hi[rs][1]<0x80 and op in(9,35,43,32,36,33,37,40,41,55,63,13):
            vv=(hi[rs][0]+(im-0x10000 if im>=0x8000 and op!=13 else im))&0xffffffff
            if vv==target: r.append(a)
    return r
if __name__=='__main__':
    print([tuple(hex(x) for x in s) for s in SEG])
