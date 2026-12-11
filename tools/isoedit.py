"""ISO9660 디렉터리 레코드 편집: 파일 LBA/크기 바꾸기"""
import struct
def records(f):
    f.seek(16*2048+156);r=f.read(34);out={}
    def walk(lba,size,path):
        f.seek(lba*2048);d=f.read(size);i=0
        while i<len(d):
            l=d[i]
            if l==0: i=(i//2048+1)*2048;continue
            el=struct.unpack_from('<I',d,i+2)[0];sz=struct.unpack_from('<I',d,i+10)[0];fl=d[i+25];nl=d[i+32]
            nm=d[i+33:i+33+nl].decode('latin1')
            if nm not in('\0','\1'):
                if fl&2: walk(el,sz,path+nm+'/')
                else: out[(path+nm).split(';')[0]]=(lba*2048+i,el,sz)
            i+=l
    walk(struct.unpack_from('<I',r,2)[0],struct.unpack_from('<I',r,10)[0],'')
    return out
def setrec(f,off,lba,size):
    f.seek(off+2);f.write(struct.pack('<I',lba)+struct.pack('>I',lba)+struct.pack('<I',size)+struct.pack('>I',size))
