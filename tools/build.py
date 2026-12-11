"""한글판 ISO 빌드: 원본 ISO 복사 → ELF 내장 ARC / SH.ARC 의 Strings.*·Font* 교체."""
import struct,zlib,os,sys,shutil
sys.path.insert(0,os.path.dirname(__file__));import arc,strings,mkfont
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
SRC=arc.ISO;OUT=os.path.join(ROOT,'Silent Hill Origins (Korean).iso')
ELF_LBA=469
LANGS=['Strings.Eng','Strings.Fre','Strings.Ger','Strings.Ita','Strings.Jap','Strings.Spa']
def z(b): return zlib.compress(b,9)
def patch_arc(iso,base,names_in,blobs,region_start,region_end,elf=False):
    """blobs: [(이름목록, 데이터)] 를 region 에 차례로 배치하고 엔트리 수정."""
    iso.seek(base);mg,cnt,ds,no,ns=struct.unpack('<4s4I',iso.read(20))
    ents=[list(struct.unpack('<4I',iso.read(16))) for _ in range(cnt)]
    iso.seek(base+no);nm=iso.read(ns)
    names=[nm[e[0]:nm.index(b'\0',e[0])].decode() for e in ents]
    pos=region_start
    for nl,raw in blobs:
        c=z(raw)
        assert pos+len(c)<=region_end,('공간 부족',nl,pos+len(c)-region_end)
        iso.seek(base+pos);iso.write(c)
        for n in nl:
            i=names.index(n);ents[i][1:4]=[pos,len(c),len(raw)]
        pos=(pos+len(c)+31)&~31
    iso.seek(base+20)
    for e in ents: iso.write(struct.pack('<4I',*e))
    return region_end-pos
MOVIE_BASE=['LOGON','LOGOW','GOMOVN','GOMOVW','SCN01N','SCN01W']
FAR=('MOVIES/G/GOMOVWG.PSS','MOVIES/G/GOMOVN.PSS')  # 영어판으로 돌린 뒤 비는 GOMOVWG~WS 연속 구간 → SH.ARC 추가 데이터 (오프셋 2GB 미만이어야 함)
def build(strfile,fontfile,out=OUT,extra=(),far=(),movies={}):
    import isoedit
    S=open(strfile,'rb').read();F=open(fontfile,'rb').read()
    shutil.copyfile(SRC,out)
    f0,base,E=arc.read_arc('SH');D={e[0]:e for e in E}
    with open(out,'r+b') as iso:
        # ELF 내장 ARC
        elf=ELF_LBA*2048;iso.seek(elf);e=iso.read(6046756);eo=elf+e.find(b'A2.0\x0a')
        st=0x120;en=0x4bfa0
        free1=patch_arc(iso,eo,None,[(LANGS,S)],st,en)
        # ELF 고정 UTF-16 문자열 (언어명·컨트롤러 안내)
        def put(o,txt,size):
            b=txt.encode('utf-16le');assert len(b)+2<=size,(txt,len(b),size)
            iso.seek(elf+o);iso.write(b+b'\0'*(size-len(b)))
        for o,n in ((0x5a3030,16),(0x5a3120,14),(0x5a3220,16),(0x5a3320,14),(0x5a3440,16)): put(o,'한국어',n)
        put(0x5a3050,'컨트롤러가 감지되지 않습니다.\n컨트롤러 단자 1에 컨트롤러를 꽂고\n\x03\x01을 눌러 계속하십시오.',0x5a3118-0x5a3050)
        # SH.ARC
        rs=D['Strings.Eng'][1];re_=D['Strings.Spa'][1]+D['Strings.Spa'][2]
        X=extra
        free2=patch_arc(iso,base,None,[(LANGS,S),(['FontEUR','FontJAP'],F)]+list(X),rs,re_)
        R=isoedit.records(iso)
        for b in MOVIE_BASE:
            o=R['MOVIES/%s/%s.PSS'%(b[0],b)]
            for x in 'FGIS':
                k='MOVIES/%s/%s%s.PSS'%(b[0],b,x)
                isoedit.setrec(iso,R[k][0],o[1],o[2])
        fl=R[FAR[0]][1];fs=(R[FAR[1]][1]-fl)*2048;fst=(fl-arc.ARCS['SH'])*2048;assert fst+fs<2**31
        free3=patch_arc(iso,base,None,list(far),fst,fst+fs) if far else fs
        if far:  # SH.ARC 파일 범위를 추가 영역 끝까지 늘림 (겹침 무해)
            sh=R['SH.ARC'];isoedit.setrec(iso,sh[0],sh[1],fst+fs)
        for k,data in movies.items():
            o=R[k];assert len(data)==o[2],k;iso.seek(o[1]*2048);iso.write(data)
    print('빌드 완료',out,'여유',free1,free2,free3)
def full():
    import mkstr,mktex
    W=os.path.join(ROOT,'work');os.makedirs(W,exist_ok=True)
    f0,base,E=arc.read_arc('SH');D={e[0]:e for e in E}
    raw=lambda n:arc.get(f0,base,D[n])
    open(os.path.join(W,'Strings.Eng'),'wb').write(raw('Strings.Eng'))
    open(os.path.join(W,'FontEUR'),'wb').write(raw('FontEUR'))
    chars,bad,n=mkstr.build(os.path.join(W,'Strings.Eng'),os.path.join(W,'Strings.KO'));assert not bad,bad
    font,_=mkfont.build(''.join(chars),os.path.join(W,'FontEUR'));open(os.path.join(W,'FontKO'),'wb').write(font)
    open(os.path.join(W,'LocaleUIFre'),'wb').write(raw('LocaleUIFre'))   # 버튼 텍스처가 더 넓은 프랑스어판을 바탕으로
    lui=mktex.locale(os.path.join(W,'LocaleUIFre'))
    mx=mktex.menuxml(raw('mainmenuFRE.xml'))
    import mkimg
    t10=mkimg.tip('tip_10',raw('tip_10.jpg'));t12=mkimg.tip('tip_12',raw('tip_12.jpg'))
    spn=mkimg.jpg(mkimg.splash(raw('splash_n4.jpg')));spp=mkimg.jpg(mkimg.splash(raw('splash_p4.jpg'),True))
    L=['Eng','Fre','Ger','Ita','Jap','Spa'];sf=['','FRE','GER','ITA','JAP','SPA']
    extra=[(['LocaleUI'+x for x in L],lui),(['mainmenu%s.xml'%x for x in sf],mx)]
    far=[(['tip_10%s.jpg'%x for x in sf],t10),(['tip_12%s.jpg'%x for x in sf],t12),(['splash_n4.jpg'],spn),(['splash_p4.jpg'],spp)]
    import docs; far+=docs.all_docs(raw)
    MV=os.path.join(W,'movie','enc')
    movies={'MOVIES/%s/%s.PSS'%(n[0],n):open(os.path.join(MV,n+'.PSS'),'rb').read() for n in MOVIE_BASE+['MENUN','MENUW'] if os.path.exists(os.path.join(MV,n+'.PSS'))}
    build(os.path.join(W,'Strings.KO'),os.path.join(W,'FontKO'),extra=extra,far=far,movies=movies)
if __name__=='__main__': full()
