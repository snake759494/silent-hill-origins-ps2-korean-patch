"""메인 메뉴 버튼(LocaleUIEng)과 팁 그림 한글화"""
import os,sys,io
sys.path.insert(0,os.path.dirname(__file__));import rwtex
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
F=os.path.join(ROOT,'NanumSquareNeo-dEb.ttf')
def button(txt,w,h,size=21):
    """원본처럼 그림자 있는 흰 글씨, 텍스처 가운데 정렬 (메뉴 XML 좌표를 함께 옮김)"""
    big=4;W,H=w*big,h*big
    f=ImageFont.truetype(F,int(size*big))
    sh=Image.new('L',(W,H));ImageDraw.Draw(sh).text((W//2+3*big,H//2+2*big),txt,font=f,fill=255,anchor='mm')
    sh=sh.filter(ImageFilter.GaussianBlur(2*big))
    fg=Image.new('L',(W,H));ImageDraw.Draw(fg).text((W//2,H//2),txt,font=f,fill=255,anchor='mm')
    im=Image.new('RGBA',(W,H),(0,0,0,0))
    im.paste((0,0,0,200),mask=sh);im.paste((235,235,230,255),mask=fg)
    return im.resize((w,h),Image.LANCZOS)
def locale(src):
    d=bytearray(open(src,'rb').read())
    names={'main_menu_but_1':'이어하기','main_menu_but_2':'불러오기','main_menu_but_3':'새 게임','main_menu_but_4':'도움말'}
    for t in rwtex.textures(d):
        rwtex.write(d,t,button(names[t[0]],t[3],t[4],19 if t[3]==64 else 21))
    return bytes(d)
def menuxml(x):
    """버튼 글자 중심을 원본 영문 글자 중심(4:3 x≈455)에 맞춤. 와이드는 128폭 상자 가운데(702)에."""
    import re
    s=x.decode('latin1')
    def fix(m):
        b=m.group(0);w=int(re.search(r'width="(\d+)"',b).group(1))
        b=re.sub(r'xpos4x3="[\d.]+"','xpos4x3="%d"'%(455-w//2),b)
        b=re.sub(r'xpos="[\d.]+"','xpos="%d"'%(702-w//2),b)
        return b
    s=re.sub(r'<BUTTON id="main_menu_[^>]*>',fix,s,flags=re.S)
    return s.encode('latin1')
def tip(src,lines):
    im=Image.open(io.BytesIO(src)).convert('RGB');w,h=im.size
    dr=ImageDraw.Draw(im)
    return im,dr
if __name__=='__main__':
    open(sys.argv[2],'wb').write(locale(sys.argv[1]))
    import rwtex as r
    d=open(sys.argv[2],'rb').read();sheet=Image.new('RGBA',(300,160),(60,60,60,255))
    for k,t in enumerate(r.textures(d)): sheet.alpha_composite(r.read(d,t),(0,40*k))
    sheet.resize((600,320)).save(sys.argv[3])

def _txt(dr,xy,s,size,fill,anchor='mm',font='SeoulHangangB.ttf'):
    dr.text(xy,s,font=ImageFont.truetype(os.path.join(ROOT,font),size),fill=fill,anchor=anchor)
def _patch(im,box):
    import statistics
    reg=im.crop(box);px=list(reg.getdata())
    c=tuple(int(statistics.median(p[i] for p in px)) for i in range(3))
    ImageDraw.Draw(im).rectangle(box,fill=c);return c
def tips(t10,t12):
    a=Image.open(io.BytesIO(t10)).convert('RGB');dr=ImageDraw.Draw(a)
    dr.rectangle((0,172,255,255),fill=(0,0,0))
    _txt(dr,(128,184),'에너지 드링크',13,(235,235,225))
    _txt(dr,(128,204),'확 깨게 해 주는 카페인 음료. 장거리 운전을',11,(215,215,205))
    _txt(dr,(128,219),'할 때 가끔 마신다. 잠을 쫓아 준다.',11,(215,215,205))
    b=Image.open(io.BytesIO(t12)).convert('RGB')
    for box,s,sz in (((32,0,72,14),'지도',12),((100,0,160,14),'메모',12),((170,0,235,14),'옵션',12),
                     ((100,38,150,56),'아이템',12),((86,148,104,162),'켜짐',11),((100,170,170,188),'손전등',12),
                     ((6,206,60,222),'상태',11)):
        c=_patch(b,box);dr=ImageDraw.Draw(b)
        _txt(dr,((box[0]+box[2])//2,(box[1]+box[3])//2),s,sz,(240,235,225) if sum(c)<300 else (30,25,20))
    c=_patch(b,(76,216,255,255));dr=ImageDraw.Draw(b)
    _txt(dr,(80,226),'낡은 클립식 손전등.',12,(30,25,20),'lm')
    out=[]
    for im in (a,b):
        bio=io.BytesIO();im.save(bio,'JPEG',quality=92);out.append(bio.getvalue())
    return out
