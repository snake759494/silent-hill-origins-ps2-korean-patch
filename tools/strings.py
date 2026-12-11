"""Strings.* : u32 ver(2), u32 count, (u32 hash, u32 charoffset)*count, UTF-16LE 0종료 문자열들.
각 문자열은 01 00 01 00 로 시작(서식 코드). 제어코드 0x01~0x1f 는 {xx} 로 표기, 0x0a=\\n."""
import struct,re
def load(p):
    d=open(p,'rb').read();v,c=struct.unpack_from('<II',d)
    ents=[struct.unpack_from('<II',d,8+8*i) for i in range(c)];ds=8+8*c
    out=[]
    for h,o in ents:
        s=d[ds+2*o:];e=0
        while s[e:e+2]!=b'\0\0':e+=2
        out.append((h,s[:e].decode('utf-16le')))
    return out
def enc(t):
    return ''.join('\\n' if c=='\n' else '{%02x}'%ord(c) if ord(c)<32 else c for c in t)
def dec(t):
    t=t.replace('\\n','\n')
    return re.sub(r'\{([0-9a-f]{2})\}',lambda m:chr(int(m.group(1),16)),t)
def save(p,items):
    c=len(items);hdr=struct.pack('<II',2,c);tab=b'';data=b'';off=0;seen={}
    for h,s in items:
        b=s.encode('utf-16le')+b'\0\0'
        if b in seen: o=seen[b]
        else: o=off;seen[b]=o;data+=b;off+=len(b)//2
        tab+=struct.pack('<II',h,o)
    open(p,'wb').write(hdr+tab+data)
