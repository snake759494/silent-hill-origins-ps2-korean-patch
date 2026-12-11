"""문서 그림(…_n4/nw/p4/pw.jpg) 한글화.

4:3판(n4, 512x448)에서 글자 덩어리를 사각형(네 꼭짓점, 종이 기울기·원근 그대로)으로 재고,
 1) 사각형 안 잉크(종이보다 어둡거나 밝은 획)를 검출해 지우고(인페인트)
 2) 사각형을 펴서(호모그래피) 그 안에 한글을 줄바꿈해 원문 글자 크기·색으로 쓴 뒤 다시 종이에 붙인다.
나머지 판은 n4 를 아핀 변환한 것이라(와이드 x*0.75+64, PAL y*8/7) 같은 마스크·글자층을 변환해 쓴다.
"""
import os, sys, io, re, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 3   # 글자층 초표본 배율
VAR = {'n4': (np.float32([[1, 0, 0], [0, 1, 0]]), (512, 448)),
       'nw': (np.float32([[0.75, 0, 64], [0, 1, 0]]), (512, 448)),
       'p4': (np.float32([[1, 0, 0], [0, 8 / 7, 0]]), (512, 512)),
       'pw': (np.float32([[0.75, 0, 64], [0, 8 / 7, 0]]), (512, 512))}
F = {'print': 'SeoulHangangM.ttf', 'printb': 'SeoulHangangB.ttf', 'light': 'SeoulHangangL.ttf',
     'hand': 'NanumSquareNeo-bRg.ttf', 'marker': 'NanumSquareNeo-eHv.ttf', 'bold': 'NanumSquareNeo-dEb.ttf',
     'type': 'SeoulHangangM.ttf'}
_KO = None


def ko(i):
    """게임 번역문(trans/ko_*.txt)에서 문서 본문을 가져와 제어 코드 제거"""
    global _KO
    if _KO is None:
        _KO = {}
        d = os.path.join(ROOT, 'trans')
        for fn in os.listdir(d):
            for ln in open(os.path.join(d, fn), encoding='utf-8'):
                if '\t' in ln:
                    k, v = ln.rstrip('\n').split('\t', 1); _KO[int(k)] = v
    s = _KO[i]
    s = re.sub(r'\{0[34]\}\{[0-9a-f]{2}\}', '', s); s = re.sub(r'\{01\}\{[0-9a-f]{2}\}', '', s); s = re.sub(r'\{[0-9a-f]{2}\}', '', s)
    return s.replace('\\n', '\n').strip()


def font(name, px):
    return ImageFont.truetype(os.path.join(ROOT, F.get(name, name)), max(4, int(round(px))))


def wrap(text, f, width):
    out = []
    for para in text.split('\n'):
        if not para.strip(): out.append(''); continue
        words = para.split(' '); cur = ''
        for w in words:
            t = (cur + ' ' + w) if cur else w
            if f.getlength(t) <= width: cur = t; continue
            if cur: out.append(cur); cur = ''
            while f.getlength(w) > width:   # 아주 긴 낱말은 글자 단위로 자름
                k = len(w)
                while k > 1 and f.getlength(w[:k]) > width: k -= 1
                out.append(w[:k]); w = w[k:]
            cur = w
        out.append(cur)
    while out and out[-1] == '': out.pop()
    return out


def layout(r, Wr, Hr):
    """사각형(Wr x Hr, n4 픽셀)에 들어갈 글자 크기·줄 목록. size 없으면 높이에 맞춰 최대로"""
    size = r.get('size')
    if not size:
        n = len(r['text'].split('\n')) if not r.get('wrap', True) else 1
        size = Hr * r.get('fillh', 0.85) / (1.1 + (n - 1) * r.get('lh', 1.4))
        size = min(size, r.get('maxsize', 99))
    while True:
        f = font(r.get('font', 'print'), size * S); lh = size * r.get('lh', 1.4)
        lines = wrap(r['text'], f, Wr * S * r.get('fillw', 0.98)) if r.get('wrap', True) else r['text'].split('\n')
        h = lh * (len(lines) - 1) + size * 1.1
        if (h <= Hr * r.get('fillh', 1.0) and max((f.getlength(l) for l in lines), default=0) <= Wr * S) or size < 5:
            return size, lines, lh
        size *= 0.95


def render(r, Wr, Hr, seed=0):
    size, lines, lh = layout(r, Wr, Hr)
    f = font(r.get('font', 'print'), size * S)
    bw = r.get('bold', max(0.0, (13 - size) / 25))
    canvas = Image.new('L', (int(Wr * S), int(Hr * S)), 0); d = ImageDraw.Draw(canvas)
    total = lh * (len(lines) - 1) + size * 1.1
    va = r.get('valign', 't')
    y = {'t': 0, 'm': (Hr - total) / 2, 'b': Hr - total}[va] + size * 0.55
    rnd = random.Random(seed); wob = r.get('wobble', 0)
    for ln in lines:
        w = f.getlength(ln)
        x = {'l': 0, 'c': (Wr * S - w) / 2, 'r': Wr * S - w}[r.get('align', 'l')]
        if not wob:
            d.text((x, y * S), ln, font=f, fill=255, anchor='lm',
                   stroke_width=int(round(bw * S)), stroke_fill=255)
        else:   # 손글씨 느낌: 글자마다 살짝 기울이고 흔듦
            for ch in ln:
                cw = f.getlength(ch)
                if ch != ' ':
                    g = Image.new('L', (int(cw + size * S), int(size * S * 2)), 0)
                    ImageDraw.Draw(g).text((size * S / 2, size * S), ch, font=f, fill=255, anchor='lm',
                                           stroke_width=int(round(bw * S)), stroke_fill=255)
                    g = g.rotate(rnd.uniform(-wob, wob) * 3, Image.BICUBIC)
                    canvas.paste(255, (int(x - size * S / 2), int(y * S - size * S + rnd.uniform(-wob, wob) * S * 0.4)), g)
                x += cw * r.get('track', 1.0)
        y += lh
    return canvas


def ink_mask(arr, poly, mode='dark', thr=None, k=21):
    lum = arr.astype(np.float32).mean(-1)
    bg = cv2.medianBlur(np.clip(lum, 0, 255).astype(np.uint8), k).astype(np.float32)
    if mode == 'red':   # 붉은 글씨: 채도(R-max(G,B))가 주변보다 높은 곳
        a = arr.astype(np.float32); ch = a[..., 0] - np.maximum(a[..., 1], a[..., 2])
        cb = cv2.medianBlur(np.clip(ch + 128, 0, 255).astype(np.uint8), k).astype(np.float32) - 128
        s = ch - cb
    else:
        s = (bg - lum) if mode == 'dark' else (lum - bg)
    pm = np.zeros(lum.shape, np.uint8); cv2.fillPoly(pm, [np.int32(np.round(poly))], 1)
    v = s[pm > 0]
    if thr is None: thr = max(10, np.percentile(v, 99) * 0.28)
    m = ((s > thr) & (pm > 0)).astype(np.uint8)
    if mode == 'dark': m &= (cv2.erode((bg > 32).astype(np.uint8), np.ones((7, 7), np.uint8)))   # 종이 밖 검은 배경 제외
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = np.zeros(n, bool); keep[1:] = st[1:, 4] >= 2
    m = keep[lab].astype(np.uint8)
    strong = (s > np.percentile(v[v > thr], 90)) & (m > 0) if (v > thr).any() else m > 0
    col = np.median(arr[strong], 0) if strong.any() else np.array([30, 30, 30])
    if mode == 'dark': col = col * 0.85
    return m, col


def fitquad(arr, r):
    """대략 영역 r['r']=(x0,y0,x1,y1) 안 잉크의 최소 회전 사각형 → 네 꼭짓점(좌상,우상,우하,좌하)"""
    x0, y0, x1, y1 = r['r']
    poly = np.float32([[x0, y0], [x1, y0], [x1, y1], [x0, y1]])
    m, _ = ink_mask(arr, poly, r.get('mode', 'dark'), r.get('thr'))
    pts = cv2.findNonZero(m)
    if pts is None: return poly
    (cx, cy), (w, h), a = cv2.minAreaRect(pts)
    b = cv2.boxPoints(((cx, cy), (w, h), a))
    ang = r.get('ang')   # 글줄 방향 힌트(도). 없으면 수평에 가까운 쪽
    best = None
    for i in range(4):
        q = np.roll(b, -i, 0); d = q[1] - q[0]; t = np.degrees(np.arctan2(d[1], d[0]))
        e = abs(((t - (ang or 0)) + 180) % 360 - 180)
        if best is None or e < best[0]: best = (e, q)
    q = best[1].astype(np.float32)
    g = r.get('grow', 1.0)   # 약간 키움
    c = q.mean(0); q = c + (q - c) * g
    return q


def autofit(arr, q, r):
    """대략 사각형 q 주변 잉크로 글줄 각도(투영 분산 최대)와 실제 범위를 재서 사각형을 다시 잡음"""
    c = q.mean(0); eq = c + (q - c) * r.get('sgrow', 1.1)
    m, _ = ink_mask(arr, eq, r.get('mode', 'dark'), r.get('thr'))
    ys, xs = np.nonzero(m)
    if len(xs) < 20: return q
    P = np.stack([xs, ys], 1).astype(np.float32)
    d = q[1] - q[0]; a0 = np.degrees(np.arctan2(d[1], d[0]))
    best = None
    for a in np.arange(a0 - 20, a0 + 20.01, 0.5):
        t = np.radians(a); v = np.array([-np.sin(t), np.cos(t)])
        h = np.bincount(np.round(P @ v - (P @ v).min()).astype(int))
        sc = float((h.astype(np.float64) ** 2).sum())
        if best is None or sc > best[0]: best = (sc, t)
    t = best[1]; u = np.array([np.cos(t), np.sin(t)]); v = np.array([-np.sin(t), np.cos(t)])
    pu, pv = P @ u, P @ v
    u0, u1 = np.percentile(pu, [0.3, 99.7]); v0, v1 = np.percentile(pv, [0.3, 99.7])
    u0 -= 1; u1 += 1; v0 -= 1; v1 += 1
    return np.float32([u * u0 + v * v0, u * u1 + v * v0, u * u1 + v * v1, u * u0 + v * v1])


def process(name, regions, src):
    """src: {변형: PIL} -> {변형: PIL}"""
    base = np.asarray(src['n4'].convert('RGB'))
    masks = np.zeros(base.shape[:2], np.uint8)
    layers = []   # (n4*S 크기 글자층, 색)
    for i, r in enumerate(regions):
        q = np.float32(r['q']) if 'q' in r else fitquad(base, r)
        if r.get('fit', True): q = autofit(base, q, r)
        r['_q'] = q
        Wr = float(np.linalg.norm(q[1] - q[0])); Hr = float(np.linalg.norm(q[3] - q[0]))
        if r.get('erase', True):
            c = q.mean(0); eq = np.float32(r['eq']) if 'eq' in r else c + (q - c) * r.get('egrow', 1.25)
            m, col = ink_mask(base, eq, r.get('mode', 'dark'), r.get('thr'))
            if r.get('thick'):   # 굵은 마커 획만 (가는 인쇄 글자는 남김)
                k = np.ones((r['thick'],) * 2, np.uint8); core = cv2.morphologyEx(m, cv2.MORPH_OPEN, k)
                m = (cv2.dilate(core, np.ones((5, 5), np.uint8)) & m) | core
            masks |= cv2.dilate(m, np.ones((r.get('pad', 2) * 2 + 1,) * 2, np.uint8))
        else:
            _, col = ink_mask(base, q, r.get('mode', 'dark'), r.get('thr'))
        if 'color' in r: col = np.array(r['color'])
        if not r.get('text'): continue
        cv = render(r, Wr, Hr, i)
        rect = np.float32([[0, 0], [Wr * S, 0], [Wr * S, Hr * S], [0, Hr * S]])
        Hm = cv2.getPerspectiveTransform(rect, q * S)
        lay = cv2.warpPerspective(np.asarray(cv), Hm, (512 * S, 448 * S), flags=cv2.INTER_LINEAR)
        layers.append((lay, col, r.get('alpha', 1.0), r.get('soft', 0)))
    out = {}
    for v, img in src.items():
        A, (w, h) = VAR[v]
        arr = np.asarray(img.convert('RGB')).copy()
        if v == 'n4': mv = masks
        else: mv = cv2.warpAffine(masks, A, (w, h), flags=cv2.INTER_NEAREST); mv = cv2.dilate(mv, np.ones((3, 3), np.uint8))
        if mv.any(): arr = cv2.inpaint(arr, mv, 5, cv2.INPAINT_TELEA)
        acc = arr.astype(np.float32)
        AS = A.copy(); AS[:, 2] *= S
        for lay, col, al, soft in layers:
            L = cv2.warpAffine(lay, AS, (w * S, h * S), flags=cv2.INTER_LINEAR) if v != 'n4' else lay
            L = cv2.resize(L, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 * al
            if soft: L = cv2.GaussianBlur(L, (0, 0), soft)
            acc = acc * (1 - L[..., None]) + np.array(col, np.float32) * L[..., None]
        out[v] = Image.fromarray(np.clip(acc, 0, 255).astype(np.uint8))
    return out


def jpg(im, q=90):
    b = io.BytesIO(); im.save(b, 'JPEG', quality=q); return b.getvalue()


def all_docs(raw):
    """build.py 용: [(이름목록, 데이터)]"""
    from docspec import SPEC
    out = []
    for n, regs in SPEC.items():
        src = {v: Image.open(io.BytesIO(raw(f'{n}_{v}.jpg'))) for v in VAR}
        res = process(n, regs, src)
        for v, im in res.items(): out.append(([f'{n}_{v}.jpg'], jpg(im)))
    return out


if __name__ == '__main__':   # 미리보기: python tools/docs.py 이름...
    from docspec import SPEC
    names = sys.argv[1:] or list(SPEC)
    for n in names:
        src = {v: Image.open(os.path.join(ROOT, 'work', 'docs', f'{n}_{v}.png')) for v in VAR}
        res = process(n, SPEC[n], src)
        x = Image.new('RGB', (1024, 960), (40, 40, 40))
        x.paste(src['n4'].convert('RGB'), (0, 0)); x.paste(res['n4'], (512, 0))
        x.paste(res['nw'].resize((256, 224)), (0, 470)); x.paste(res['p4'].resize((256, 256)), (260, 470)); x.paste(res['pw'].resize((256, 256)), (520, 470))
        d = ImageDraw.Draw(x)
        for r in SPEC[n]:
            d.polygon([tuple(p) for p in r['_q']], outline=(0, 255, 0))
        x.save(os.path.join(ROOT, 'work', 'shots', f'doc_{n}.png'))
