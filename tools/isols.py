import struct,sys
ISO='Silent Hill Origins (USA) (En,Fr,De,Es,It).iso'
def walk(f,lba,size,path=''):
    f.seek(lba*2048);d=f.read(size);i=0;out=[]
    while i<len(d):
        l=d[i]
        if l==0: i=(i//2048+1)*2048;continue
        el=struct.unpack_from('<I',d,i+2)[0];sz=struct.unpack_from('<I',d,i+10)[0];fl=d[i+25];nl=d[i+32]
        nm=d[i+33:i+33+nl].decode('latin1')
        if nm not in('\0','\1'):
            if fl&2: out+=walk(f,el,sz,path+nm+'/')
            else: out.append((path+nm,el,sz))
        i+=l
    return out
if __name__=='__main__':
    f=open(sys.argv[1] if len(sys.argv)>1 else ISO,'rb');f.seek(16*2048+156);r=f.read(34)
    for x in walk(f,struct.unpack_from('<I',r,2)[0],struct.unpack_from('<I',r,10)[0]): print(*x)
