"""그림 한글화 사양 (팁·로딩 화면 등). 문서 그림은 docs.py"""
import os, sys, io
sys.path.insert(0, os.path.dirname(__file__)); import imgko
from PIL import Image
B = 'SeoulHangangB.ttf'; M = 'SeoulHangangM.ttf'
TIPS = {   # 좌표는 tools/grid.py 확대 격자로 잰 원문 글자 상자 (256x256)
    'tip_10': [
        dict(box=(92, 174, 164, 190), text='에너지 드링크', font=M, size=12),
        dict(box=(5, 190, 252, 202), text='확 깨게 해 주는 카페인 음료. 장거리 운전을 할 때', font=M, size=10, maxw=241),
        dict(box=(68, 201, 188, 213), text='가끔 마신다. 잠을 쫓아 준다.', font=M, size=10),
    ],
    'tip_12': [
        dict(box=(42, 0, 64, 13), text='지도', font=B, size=11),
        dict(box=(111, 0, 143, 13), text='메모', font=B, size=11),
        dict(box=(179, 0, 221, 13), text='옵션', font=B, size=11),
        dict(box=(112, 39, 142, 55), text='아이템', font=B, size=12),
        dict(box=(87, 149, 103, 162), text='켜짐', font=B, size=10, align='l'),
        dict(box=(103, 172, 150, 189), text='손전등', font=B, size=13),
        dict(box=(23, 209, 58, 221), text='상태', font=B, size=9),
        dict(box=(80, 220, 171, 238), text='낡은 클립식', font=B, size=13, align='l'),
        dict(box=(80, 237, 130, 253), text='손전등.', font=B, size=13, align='l'),
    ],
}
N = 'NanumSquareNeo-bRg.ttf'
SPLASH = [   # splash_n4 (512x448) 로딩 화면: 로고 밑 작은 제목 + 'loading' + 저작권 표기
    dict(box=(224, 252, 290, 280), text='불러오는 중', font='NanumSquareNeo-cBd.ttf', size=15),
    dict(box=(70, 298, 442, 315), text='©2008 Konami Digital Entertainment, Inc. 개발: Climax Ltd.', font=N, size=11, maxw=372),
    dict(box=(76, 317, 434, 334), text='© 1999 Konami Digital Entertainment Co., Ltd. 모든 권리 보유.', font=N, size=11, maxw=358),
    dict(box=(48, 337, 466, 354), text='“Silent Hill”은 Konami Digital Entertainment Co., Ltd.의 등록 상표입니다.', font=N, size=11, maxw=418),
    dict(box=(80, 355, 432, 372), text='KONAMI는 KONAMI CORPORATION의 등록 상표입니다.', font=N, size=11, maxw=352),
    dict(box=(106, 374, 404, 392), text='Climax 및 Climax 로고는 Climax의 상표입니다.', font=N, size=11, maxw=298),
]
def splash(raw, pal=False):
    """pal: splash_p4 (512x512) — 로고·글자가 아래로 내려가 있음(잰 값: loading +37, 저작권 +44, 로고 +31)"""
    sp = [dict(it) for it in SPLASH]
    if pal:
        for i, it in enumerate(sp):
            dy = [37, 44, 45, 47, 50, 53][i]; b = it['box']; it['box'] = (b[0], b[1] + dy, b[2], b[3] + dy)
    for it in sp[1:]:   # 내림 획(g,y,p,쉼표)까지 지우도록 아래로 3px
        b = it['box']; it['box'] = (b[0], b[1], b[2], b[3] + 3)
    im = imgko.apply(Image.open(io.BytesIO(raw)), sp)
    import numpy as np
    from PIL import ImageDraw, ImageFont
    # 로고 밑 작은 한글 제목 (원본 가리지 않게)
    a = np.asarray(im).astype(np.float32); f = ImageFont.truetype(os.path.join(imgko.ROOT, 'NanumSquareNeo-cBd.ttf'), 11 * 4)
    lay = Image.new('L', (im.width * 4, im.height * 4)); ImageDraw.Draw(lay).text((256 * 4, (267 if pal else 236) * 4), '사일런트 힐 오리진', font=f, fill=255, anchor='mm')
    lay = lay.resize(im.size, Image.LANCZOS); al = np.asarray(lay, np.float32)[..., None] / 255
    a = a * (1 - al) + np.array([226, 222, 214], np.float32) * al
    return Image.fromarray(a.clip(0, 255).astype('uint8'))
def jpg(im, q=92):
    b = io.BytesIO(); im.convert('RGB').save(b, 'JPEG', quality=q, subsampling=0 if q >= 95 else 2); return b.getvalue()
def tip(name, raw):
    return jpg(imgko.apply(Image.open(io.BytesIO(raw)), TIPS[name]))
if __name__ == '__main__':
    o = Image.open('work/img/splash_p4.png').convert('RGB'); k = splash(open('work/img/splash_p4.png','rb').read(), True)
    x = Image.new('RGB', (1024, 512)); x.paste(o, (0, 0)); x.paste(k, (512, 0)); x.save('work/shots/splash_ko.png')
    for n in TIPS:
        im = imgko.apply(Image.open(f'work/img/{n}.png'), TIPS[n])
        o = Image.open(f'work/img/{n}.png').convert('RGB')
        x = Image.new('RGB', (1536, 768)); x.paste(o.resize((768, 768), Image.LANCZOS), (0, 0)); x.paste(im.resize((768, 768), Image.LANCZOS), (768, 0))
        x.save(f'work/shots/{n}_ko.png')
