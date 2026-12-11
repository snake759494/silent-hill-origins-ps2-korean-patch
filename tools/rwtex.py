"""RenderWare PS2 텍스처 사전(PAL8, 스위즐) 읽기/쓰기"""
import struct
from PIL import Image
def unswz8(buf,w,h):
    out=bytearray(w*h)
    for y in range(h):
        for x in range(w):
            bl=(y&~0xf)*w+(x&~0xf)*2
            sw=(((y+2)>>2)&1)*4
            py=(((y&~3)>>1)+(y&1))&7
            cl=py*w*2+((x+sw)&7)*4
            bn=((y>>1)&1)+((x>>2)&2)
            out[y*w+x]=buf[bl+cl+bn]
    return out
def swz8(img,w,h):
    out=bytearray(w*h)
    for y in range(h):
        for x in range(w):
            bl=(y&~0xf)*w+(x&~0xf)*2
            sw=(((y+2)>>2)&1)*4
            py=(((y&~3)>>1)+(y&1))&7
            cl=py*w*2+((x+sw)&7)*4
            bn=((y>>1)&1)+((x>>2)&2)
            out[bl+cl+bn]=img[y*w+x]
    return out
def palidx(i): return (i&0xe7)|((i&8)<<1)|((i&0x10)>>1)
def textures(d):
    """[(name, 픽셀오프셋, 팔레트오프셋, w, h)]"""
    r=[];i=0
    while True:
        i=d.find(b'PS2\0',i)
        if i<0:break
        nm=d[i+20:i+52].split(b'\0')[0].decode()
        j=d.find(b'\x01\x00\x00\x00@\x00\x00\x00',i)
        w,h,dep,rf=struct.unpack_from('<4I',d,j+12)
        ds,ps=struct.unpack_from('<II',d,j+12+48)
        px=j+12+0x40+12+0x50
        pal=px+w*h+0x50
        r.append((nm,px,pal,w,h,dep));i+=4
    return r
def read(d,t):
    nm,px,pal,w,h,dep=t
    idx=unswz8(d[px:px+w*h],w,h)
    P=[d[pal+4*palidx(k):pal+4*palidx(k)+4] for k in range(256)]
    im=Image.new('RGBA',(w,h))
    im.putdata([(P[v][0],P[v][1],P[v][2],min(255,P[v][3]*2)) for v in idx])
    return im
def write(d,t,im):
    """im(RGBA, w×h)을 256색으로 줄여 d(bytearray)의 해당 텍스처에 기록"""
    nm,px,pal,w,h,dep=t
    im=im.convert('RGBA').resize((w,h))
    q=im.quantize(256,method=Image.FASTOCTREE)
    P=q.getpalette()[:768];idx=bytes(q.getdata())
    alpha={}
    src=list(im.getdata())
    for k,v in enumerate(idx): alpha.setdefault(v,[]).append(src[k][3])
    d[px:px+w*h]=swz8(idx,w,h)
    for k in range(256):
        a=alpha.get(k,[0]);a=sum(a)//len(a)
        rgb=P[3*k:3*k+3] if 3*k+3<=len(P) else [0,0,0]
        o=pal+4*palidx(k);d[o:o+4]=bytes(rgb+[ (a+1)//2 ])
