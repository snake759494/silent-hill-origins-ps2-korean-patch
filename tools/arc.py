"""SH.ARC/IGC.ARC (A2.0) 읽기. 헤더: magic,count,data_start,names_off,names_size; 엔트리 16B (name_off,off,csize,size). csize<size면 zlib."""
import struct,zlib,sys,os
import os
ISO=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','Silent Hill Origins (USA) (En,Fr,De,Es,It).iso')
ARCS={'SH':3422,'IGC':453266}
def read_arc(name,iso=ISO):
    f=open(iso,'rb');base=ARCS[name]*2048;f.seek(base)
    mg,cnt,ds,no,ns=struct.unpack('<4s4I',f.read(20))
    ent=[struct.unpack('<4I',f.read(16)) for i in range(cnt)]
    f.seek(base+no);nm=f.read(ns)
    out=[]
    for e in ent:
        n=nm[e[0]:nm.index(b'\0',e[0])].decode('latin1') if e[0]<ns else '#%d'%len(out)
        out.append((n,)+e[1:])
    return f,base,out
def get(f,base,e):
    f.seek(base+e[1]);d=f.read(e[2])
    return zlib.decompress(d) if e[2]!=e[3] else d
if __name__=='__main__':
    f,base,ents=read_arc(sys.argv[1])
    if sys.argv[2]=='list':
        for e in ents: print(*e)
    else:
        os.makedirs(sys.argv[3],exist_ok=True)
        for e in ents:
            p=os.path.join(sys.argv[3],e[0].replace('/','_').replace('\\\\','_'))
            open(p,'wb').write(get(f,base,e))
