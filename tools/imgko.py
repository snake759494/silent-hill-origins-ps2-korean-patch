"""그림 속 영문을 측정해 지우고 같은 자리·크기·색으로 한글을 다시 그림.

item = dict(box=(x0,y0,x1,y1) 대략 영역, text='한글' 또는 [줄,...], font=..., align='c'|'l'|'r',
            angle=기울기(도, 반시계), size=None(자동: 원문 글자 높이), color=None(자동: 원문 글자색),
            lh=줄간격(px, 여러 줄일 때), pad=지울 때 여유)
측정: 상자 안에서 배경(큰 중앙값 필터)과 차이 나는 픽셀 = 글자. 밝은 글자/어두운 글자 자동 판별.
지우기: 글자 마스크를 넓혀 인페인트(질감 있는 종이는 주변 질감 복사 후 블러).
"""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_FONT = 'SeoulHangangM.ttf'


def font(name, size):
    return ImageFont.truetype(os.path.join(ROOT, name), max(6, int(round(size))))


def measure(arr, box, thr=None, mode=None):
    x0, y0, x1, y1 = box
    # 상자 바깥 여백까지 넣어 배경을 추정 (글자만 가득한 상자 대비)
    m0 = 12; X0, Y0 = max(0, x0 - m0), max(0, y0 - m0); X1, Y1 = min(arr.shape[1], x1 + m0), min(arr.shape[0], y1 + m0)
    big = arr[Y0:Y1, X0:X1].astype(np.float32).mean(-1)
    bgb = cv2.medianBlur(np.clip(big, 0, 255).astype(np.uint8), 21).astype(np.float32)
    reg = arr[y0:y1, x0:x1].astype(np.float32)
    lum = reg.mean(-1)
    bg = bgb[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0]
    d = lum - bg
    if mode is None: mode = 'light' if d.max() > -d.min() else 'dark'
    s = d if mode == 'light' else -d
    if thr is None: thr = max(12, np.percentile(s, 99) * 0.25)
    m = (s > thr).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = np.zeros(n, bool); keep[1:] = st[1:, 4] >= 2
    m = keep[lab].astype(np.uint8)
    full = np.zeros(arr.shape[:2], np.uint8); full[y0:y1, x0:x1] = m
    if m.sum() == 0: return None
    ys, xs = np.nonzero(full)
    strong = s[m > 0] > np.percentile(s[m > 0], 93)
    col = np.median(reg[m > 0][strong], 0)
    # 글자 높이: 행별 밀도가 큰 행 (내림·올림 획 제외)
    rows = full[y0:y1].sum(1); body = np.nonzero(rows > rows.max() * 0.25)[0]
    return dict(mask=full, bbox=(xs.min(), ys.min(), xs.max() + 1, ys.max() + 1), color=tuple(int(c) for c in col),
                mode=mode, body=(body.min() + y0, body.max() + 1 + y0))


def erase(arr, mask, pad=2):
    m = cv2.dilate(mask, np.ones((2 * pad + 1, 2 * pad + 1), np.uint8))
    out = cv2.inpaint(arr, m, 4, cv2.INPAINT_TELEA)
    return out, m


def draw(arr, it, meas):
    lines = it['text'] if isinstance(it['text'], list) else [it['text']]
    fnt = it.get('font', DEFAULT_FONT)
    x0, y0, x1, y1 = meas['bbox'] if meas else it['box']
    if it.get('size'):
        size = it['size']
    else:   # 원문 본문 높이(소문자 x높이~대문자 높이)에 한글 높이를 맞춤
        bh = (meas['body'][1] - meas['body'][0]) if meas else (y1 - y0)
        nl = len(lines); bh = bh / nl if nl > 1 and not it.get('lh') else bh
        size = bh * it.get('k', 1.25)
    f = font(fnt, size)
    col = it.get('color') or (meas['color'] if meas else (0, 0, 0))
    lh = it.get('lh') or size * 1.3
    sc = 4
    W, H = arr.shape[1], arr.shape[0]
    lay = Image.new('L', (W * sc, H * sc), 0); d = ImageDraw.Draw(lay)
    fb = font(fnt, size * sc)
    align = it.get('align', 'c')
    cx = {'c': (x0 + x1) / 2, 'l': x0, 'r': x1}[align] + it.get('dx', 0)
    cy = (y0 + y1) / 2 + it.get('dy', 0)
    anc = {'c': 'mm', 'l': 'lm', 'r': 'rm'}[align]
    top = cy - lh * (len(lines) - 1) / 2
    for i, s in enumerate(lines):
        d.text((cx * sc, (top + i * lh) * sc), s, font=fb, fill=255, anchor=anc,
               stroke_width=int(it.get('bold', 0) * sc), stroke_fill=255)
    if it.get('maxw'):   # 원문 폭보다 넓으면 가로로 줄임
        bb = lay.getbbox()
        if bb and (bb[2] - bb[0]) / sc > it['maxw']:
            r = it['maxw'] / ((bb[2] - bb[0]) / sc); cw = bb[2] - bb[0]
            part = lay.crop(bb).resize((int(cw * r), bb[3] - bb[1]), Image.LANCZOS)
            lay = Image.new('L', lay.size, 0); nx = int({'c': cx * sc - part.width / 2, 'l': bb[0], 'r': bb[2] - part.width}[align])
            lay.paste(part, (nx, bb[1]))
    if it.get('angle'):
        lay = lay.rotate(it['angle'], Image.BICUBIC, center=(cx * sc, cy * sc))
    lay = lay.resize((W, H), Image.LANCZOS)
    if it.get('blur'): lay = lay.filter(ImageFilter.GaussianBlur(it['blur']))
    a = np.asarray(lay, np.float32)[..., None] / 255 * it.get('alpha', 1.0)
    if it.get('shadow'):
        sh = np.asarray(lay.filter(ImageFilter.GaussianBlur(1.5)), np.float32)[..., None] / 255
        sh = np.roll(sh, (1, 1), (0, 1)) * it['shadow']
        arr = (arr * (1 - sh)).astype(np.float32)
    return np.clip(arr * (1 - a) + np.array(col, np.float32) * a, 0, 255).astype(np.uint8)


def apply(img, items, debug=None):
    arr = np.asarray(img.convert('RGB')).copy()
    ms = []
    for it in items:   # 먼저 모두 지우고
        m = measure(arr, it['box'], it.get('thr'), it.get('mode'))
        ms.append(m)
    for it, m in zip(items, ms):
        if m is not None and not it.get('keep'):
            arr, _ = erase(arr, m['mask'], it.get('pad', 2))
        elif it.get('fill'):   # 측정 불가: 상자를 주변색으로
            x0, y0, x1, y1 = it['box']; mm = np.zeros(arr.shape[:2], np.uint8); mm[y0:y1, x0:x1] = 1
            arr, _ = erase(arr, mm, 1)
    for it, m in zip(items, ms):   # 그다음 그림
        if it.get('text'): arr = draw(arr, it, m)
    return Image.fromarray(arr)
