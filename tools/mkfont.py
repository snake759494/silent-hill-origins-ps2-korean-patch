"""FontEUR 에 한글 글리프를 추가한 KFONT 생성. 사용: mkfont(chars) -> bytes"""
import struct,sys,os
sys.path.insert(0,os.path.dirname(__file__));import kfont
from PIL import Image,ImageDraw,ImageFont
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
TTF=os.path.join(ROOT,'SeoulHangangM.ttf')
PX=17          # 렌더 크기 (한글 높이 약 15px)
ADV_PAD=1
def render(ch,font,asc):
    S=4;f=ImageFont.truetype(TTF,PX*S)
    im=Image.new('L',(PX*S*2,PX*S*2),0);dr=ImageDraw.Draw(im)
    # 기준선: 원본 asc(17)에 맞춤. 영문 대문자 상단 -13 근처, 한글은 -14~+1
    dr.text((S*2,asc*S),ch,font=f,fill=255,anchor='ls')
    im=im.resize((PX*2,PX*2),Image.LANCZOS)
    bb=im.point(lambda v:255 if v>20 else 0).getbbox()
    if not bb: return None
    x0,y0,x1,y1=bb
    g=im.crop(bb);w,h=g.size
    px=[[min(15,(g.getpixel((x,y))+8)//17) for x in range(w)] for y in range(h)]
    return px,x0-2,y0-asc,w,h
def build(chars,src=os.path.join(ROOT,'work','FontEUR')):
    d=bytearray(open(src,'rb').read());f=kfont.parse(d)
    glyphs={}
    for r in f['recs']:
        raw=bytes(d[f['blob']+r[6]:f['blob']+r[6]+r[7]])
        glyphs[r[0]]=(r[1],r[2],r[3],r[4],r[5],raw)
    for ch in sorted(set(chars)):
        c=ord(ch)
        if c in glyphs or c<0x80: continue
        res=render(ch,None,f['asc'])
        if not res: continue
        px,xo,yo,w,h=res
        if w&1: px=[row+[0] for row in px];w+=1   # 엔진은 짝수 폭만 지원
        st=w//2;raw=bytearray(st*h)
        for y in range(h):
            for x in range(w): raw[y*st+x//2]|=px[y][x]<<(4*(x&1))
        adv=w+max(0,xo)+(ADV_PAD if not (res[3]&1) else 0)
        glyphs[c]=(adv,max(0,xo) if xo>0 else 0,yo,w,h,kfont.rle(bytes(raw)))
    recs=b'';blob=b''
    for c in sorted(glyphs):
        adv,b0,yo,w,h,raw=glyphs[c]
        recs+=struct.pack('<HHbbBBIH',c,adv,b0,yo,w,h,len(blob) if raw else 0,len(raw))+b'\x64\xff'
        blob+=raw
    o=f['o'];oldsz=f['size']
    sec=struct.pack('<4H',len(glyphs),f['lh'],f['asc'],0)+recs+blob
    newsz=len(sec);delta=newsz-oldsz
    out=d[:o]+struct.pack('<HHI',4,1,newsz)+sec+d[f['end']:]
    for p in (0x4670,0x4764,0x476c):
        v=struct.unpack_from('<I',out,p)[0];struct.pack_into('<I',out,p,v+delta)
    return bytes(out),len(glyphs)
if __name__=='__main__':
    data,n=build(open(sys.argv[1],encoding='utf-8').read());open(sys.argv[2],'wb').write(data);print(n,len(data))
