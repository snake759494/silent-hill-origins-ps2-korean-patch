"""SH Origins KFONT(Font*). 0x4974: 섹션3 커닝(쌍 6B), 그 뒤 섹션4: hdr(type4,ver1,size) + count,lineh,ascent,0 + 레코드16B
레코드 (char,adv,0,yoff,w,h,off,len) + 64ff, 그 뒤 비트맵: 4bpp 하위니블 먼저, 행당 ceil(w/2)B, RLE(c<0x80: c바이트 복사, 아니면 다음바이트 256-c회)."""
import struct
def parse(d):
    kc=struct.unpack_from('<I',d,0x4974+8)[0];o=0x4974+12+kc*6
    t,v,sz=struct.unpack_from('<HHI',d,o);cnt,lh,asc,z=struct.unpack_from('<4H',d,o+8)
    recs=[struct.unpack_from('<HHbbBBIH',d,o+16+16*i) for i in range(cnt)]
    blob=o+16+16*cnt
    return dict(o=o,size=sz,cnt=cnt,lh=lh,asc=asc,recs=recs,blob=blob,end=o+8+sz)
def unrle(b,n):
    out=bytearray();i=0
    while len(out)<n:
        c=b[i];i+=1
        if c<0x80: out+=b[i:i+c];i+=c
        else: out+=bytes([b[i]])*(256-c);i+=1
    return bytes(out),i
def rle(raw):
    out=bytearray();i=0;n=len(raw)
    while i<n:
        j=i
        while j<n and j-i<127 and raw[j]==raw[i]: j+=1
        if j-i>=3: out+=bytes([256-(j-i),raw[i]]);i=j;continue
        k=i;lit=bytearray()
        while k<n and len(lit)<127:
            j=k
            while j<n and j-k<3 and raw[j]==raw[k]: j+=1
            if j-k>=3: break
            lit.append(raw[k]);k+=1
        out+=bytes([len(lit)])+lit;i=k
    return bytes(out)
def glyph(d,f,r):
    w,h=r[4],r[5];st=(w+1)//2
    raw,_=unrle(d[f['blob']+r[6]:],st*h)
    px=[[ (raw[y*st+x//2]>>(4*(x&1)))&15 for x in range(w)] for y in range(h)]
    return px
