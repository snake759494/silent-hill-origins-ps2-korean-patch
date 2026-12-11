"""PSS 동영상 도구: ISO에서 읽기, 프레임 디코드, 콘택트시트."""
import sys,os,struct,io
sys.path.insert(0,os.path.dirname(__file__))
import isols,pss,av,numpy as np
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ISO=os.path.join(ROOT,isols.ISO)
def listing(iso=ISO):
    f=open(iso,'rb');f.seek(16*2048+156);r=f.read(34)
    return {p.split(';')[0].split('/')[-1][:-4]:(l,s) for p,l,s in isols.walk(f,struct.unpack_from('<I',r,2)[0],struct.unpack_from('<I',r,10)[0]) if p.startswith('MOVIES')}
def read(name,iso=ISO):
    l,s=listing(iso)[name];f=open(iso,'rb');f.seek(l*2048);return f.read(s)
def frames(d,step=1):
    es=pss.video_es(d);c=av.open(io.BytesIO(es),format='mpegvideo');out=[]
    for i,fr in enumerate(c.decode(video=0)):
        if i%step==0: out.append(fr.to_ndarray(format='rgb24'))
    return out,i+1
def sheet(fr,path,cols=8,scale=4,label=None):
    w,h=512//scale,448//scale;rows=(len(fr)+cols-1)//cols
    im=Image.new('RGB',(cols*w,rows*h))
    for i,f in enumerate(fr): im.paste(Image.fromarray(f).resize((w,h)),((i%cols)*w,(i//cols)*h))
    im.save(path)
if __name__=='__main__':
    n=sys.argv[1];step=int(sys.argv[2]);fr,tot=frames(read(n),step)
    print(n,tot,'frames')
    os.makedirs(os.path.join(ROOT,'work/movie'),exist_ok=True)
    for k in range(0,len(fr),64): sheet(fr[k:k+64],os.path.join(ROOT,'work/movie',f'{n}_{k//64}.jpg'))
