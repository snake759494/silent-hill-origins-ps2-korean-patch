"""동영상 한글화 (간츠 movie_ko 방식 응용)

python tools/movko.py [이름 ...]  -> work/movie/enc/<이름>.PSS (원본과 같은 크기)

- replace: 박힌 영문 흰 글씨를 프레임마다 검출(배경 대비 밝고 채도 낮은 픽셀) → 인페인트 →
  같은 밝기·같은 위치(검출 무게중심 추적)로 한글을 다시 그림.
- overlay: 기준 영역 밝기를 따라 페이드되는 작은 한글 자막(타이틀 로고 밑).
바뀐 프레임이 든 GOP 구간만 닫힌 GOP로 재인코딩, 원본 바이트 이하가 되는 가장 고운 q 선택, 남는 바이트는 0.
"""
import os, sys, io, json, subprocess
import numpy as np, av, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import imageio_ffmpeg
sys.path.insert(0, os.path.dirname(__file__))
import pss, mov

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'work', 'movie', 'enc'); PV = os.path.join(ROOT, 'work', 'movie', 'preview')
W, H = 512, 448
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
FONT = lambda n, s: ImageFont.truetype(os.path.join(ROOT, n), s)
Q_STEPS = [2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 17, 20, 24, 28]

TITLE = '사일런트 힐 오리진'
CREDIT = [  # SCN01 제작진 카드 (영어판 4:3 좌표). center=None 이면 검출 위치 추적
    dict(f=(769, 858), box=(200, 210, 445, 278), lines=['부프로듀서', '톰 헐렛'], size=15, track=True, fit=0.75),
    dict(f=(1255, 1348), box=(60, 130, 400, 178), lines=['개발: 클라이맥스 스튜디오'], size=16, track=True, fit=0.9),
    dict(f=(1736, 1834), box=(95, 180, 315, 270), lines=['음악', '야마오카 아키라'], size=15, track=True, fit=0.8),
    dict(f=(1944, 1992), box=(30, 195, 215, 285), lines=['트래비스 그레이디'], size=16, angle=11, fit=1.05, track=True, font='NanumSquareNeo-dEb.ttf'),
]
SPEC = {
    'LOGO': dict(
        replace=[dict(f=(300, 500), box=(20, 312, 492, 402), lines=['이 게임에는 폭력적이거나 충격적으로', '느껴질 수 있는 장면이 들어 있습니다.'],
                      font='NanumSquareNeo-cBd.ttf', size=18, lh=36, track=False, thr=22, dil=9)],
        overlay=[dict(f=(300, 500), ref=(80, 140, 440, 280), text=TITLE, font='NanumSquareNeo-cBd.ttf', size=15, y=284)]),
    'MENUW': dict(overlay=[dict(f=(0, 99999), ref=(50, 160, 285, 268), text=TITLE, font='NanumSquareNeo-cBd.ttf', size=15, y=None)]),
    'MENU': dict(overlay=[dict(f=(0, 99999), ref=(100, 30, 440, 175), text=TITLE, font='NanumSquareNeo-cBd.ttf', size=15, y=None)]),
    'GOMOVW': dict(replace=[dict(f=(0, 99999), box=(16, 8, 496, 440), lines=['게임 오버'], font='NanumSquareNeo-dEb.ttf', size=36, track=True, word=True, thr=30, dil=9)]),
    'GOMOV': dict(replace=[dict(f=(0, 99999), box=(16, 8, 496, 440), lines=['게임 오버'], font='NanumSquareNeo-dEb.ttf', size=36, track=True, word=True, thr=30, dil=9)]),
    'SCN01': dict(card=CREDIT, alt='FGIS'),
}


def textmask(fr, box, thr=55, lmin=110):
    x0, y0, x1, y1 = box
    reg = fr[y0:y1, x0:x1].astype(np.int16)
    lum = reg.mean(-1); sat = reg.max(-1) - reg.min(-1)
    bg = cv2.medianBlur(lum.astype(np.uint8), 21).astype(np.int16)
    m = ((lum - bg) > thr) & (sat < 90) & (lum > lmin)
    m = m.astype(np.uint8)
    # 작은 잡티 제거
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = np.zeros(n, bool); keep[1:] = st[1:, cv2.CC_STAT_AREA] >= 3
    return keep[lab].astype(np.uint8), lum


SX = 1.0   # 와이드(애너모픽) 변형은 가로 0.75
def hsq(im, cx=W // 2):
    if SX == 1.0: return im
    w2 = int(round(im.width * SX)); sq = im.resize((w2, im.height), Image.LANCZOS)
    out = Image.new(im.mode, im.size, 0); out.paste(sq, (int(round(cx - cx * SX)), 0)); return out
def render_lines(lines, font, size, color, lh=None):
    f = FONT(font, size); lh = lh or int(size * 1.35)
    im = Image.new('L', (W, lh * len(lines) + 8), 0); d = ImageDraw.Draw(im)
    for i, s in enumerate(lines):
        d.text((W // 2, 4 + lh * i + lh // 2), s, font=f, fill=255, anchor='mm')
    return hsq(im)


def apply_replace(frames, idx0, op):
    lay = render_lines(op['lines'], op['font'], op['size'], 255, op.get('lh'))
    la = np.asarray(lay, np.float32) / 255; glow = np.asarray(lay.filter(ImageFilter.GaussianBlur(1.6)), np.float32) / 255
    lh, lw = la.shape
    ys, xs = np.nonzero(la > 0.3); lcy, lcx = (ys.min() + ys.max()) / 2, (xs.min() + xs.max()) / 2
    x0, y0, x1, y1 = op['box']; cnt = 0
    stat = []
    for k in range(len(frames)):
        g = idx0 + k
        if not (op['f'][0] <= g < op['f'][1]): stat.append(None); continue
        m, lum = textmask(frames[k], op['box'], op.get('thr', 55))
        if m.sum() < 25: stat.append(None); continue
        if op.get('word'):   # 글자들을 단어 덩어리로 묶어 가장 큰 것만
            dd = cv2.dilate(m, np.ones(op.get('wd', (5, 15)), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(dd)
            i = 1 + np.argmax(st[1:, 4]); bx, by, bw, bh = st[i, :4]
            if st[i, 4] < 300: stat.append(None); continue
            sel = np.zeros_like(m)
            for j in range(1, n):   # 잔상(겹친 사본)까지 함께 지움
                if st[j, 4] >= 0.2 * st[i, 4]:
                    jx, jy, jw, jh = st[j, :4]; sel[max(0, jy - 4):jy + jh + 4, max(0, jx - 8):jx + jw + 8] = 1
            m2 = cv2.dilate(m, np.ones((3, 3), np.uint8)) * sel
            stat.append((m2, by + bh / 2 + y0, bx + bw / 2 + x0, np.percentile(lum[m > 0], 90))); continue
        yy, xx = np.nonzero(m)
        level = np.percentile(lum[m > 0], 90)
        stat.append((m, (yy.min() + yy.max()) / 2 + y0, (xx.min() + xx.max()) / 2 + x0, level))
    if not op.get('track', True):   # 고정 글씨: 전 프레임 마스크 합집합
        good = [s for s in stat if s]
        if good:
            cy = np.median([s[1] for s in good]); cx = np.median([s[2] for s in good])
            um = cv2.dilate(np.max([s[0] for s in good], 0), np.ones((3, 3), np.uint8))
            st2 = []
            for k in range(len(frames)):
                if not (op['f'][0] <= idx0 + k < op['f'][1]): st2.append(None); continue
                reg = frames[k][y0:y1, x0:x1].mean(-1)
                lv = np.percentile(reg[um > 0], 90); bgv = np.median(reg[um == 0])
                st2.append((um, cy, cx, lv) if lv - bgv > 4 else None)
            stat = st2
    for k, s in enumerate(stat):
        if s is None: continue
        m, cy, cx, level = s
        full = np.zeros((H, W), np.uint8); full[y0:y1, x0:x1] = m
        full = cv2.dilate(full, np.ones((op.get('dil', 7),) * 2, np.uint8))
        fr = cv2.inpaint(frames[k], full, 5, cv2.INPAINT_TELEA)
        oy, ox = int(round(cy - lcy)), int(round(cx - lcx))
        A = np.zeros((H, W), np.float32); G = np.zeros((H, W), np.float32)
        sy0, sy1 = max(0, oy), min(H, oy + lh); sx0, sx1 = max(0, ox), min(W, ox + lw)
        A[sy0:sy1, sx0:sx1] = la[sy0 - oy:sy1 - oy, sx0 - ox:sx1 - ox]
        G[sy0:sy1, sx0:sx1] = glow[sy0 - oy:sy1 - oy, sx0 - ox:sx1 - ox]
        bgl = fr.mean(-1)
        a = np.maximum(A, G * 0.35)[..., None]
        col = np.full(3, level, np.float32)
        frames[k] = np.clip(fr * (1 - a) + col * a, 0, 255).astype(np.uint8); cnt += 1
    return cnt


def shift_fill(fr, mask):
    """가린 띠를 띠 경계에서 거울처럼 접은 위/아래 배경으로 채움 (다른 글자 줄은 피함)"""
    out = fr.copy(); m = mask > 0; done = ~m
    ys = np.nonzero(m.any(1))[0]
    if not len(ys): return out
    bands = []; s0 = ys[0]; p = ys[0]
    for y in ys[1:]:
        if y != p + 1: bands.append((s0, p)); s0 = y
        p = y
    bands.append((s0, p))
    for a, b in bands:
        for y in range(a, b + 1):
            row = m[y] & ~done[y]
            for src in (a - 1 - (y - a), b + 1 + (b - y), a - 1 - 2 * (y - a), b + 1 + 2 * (b - y)):
                if not row.any(): break
                if 0 <= src < H:
                    okc = row & ~m[src]
                    out[y, okc] = fr[src, okc]; done[y, okc] = True; row = row & ~okc
    rest = (~done).astype(np.uint8)
    if rest.any(): out = cv2.inpaint(out, rest, 4, cv2.INPAINT_TELEA)
    soft = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.5)[..., None]
    bl = cv2.GaussianBlur(out, (0, 0), 0.8)
    return np.clip(out * (1 - soft * 0.5) + bl * soft * 0.5, 0, 255).astype(np.uint8)


def apply_card(frames, idx0, op, alts):
    """제작진 카드: 1) 다섯 언어판 중앙값으로 배경 복원(공통 이름은 인페인트)
    2) 글리치로 굵게 번진 프레임은 가장 가까운 정상 프레임의 복원 배경으로 글자 영역 통째 교체 3) 한글 그리기"""
    font = op.get('font', 'NanumSquareNeo-cBd.ttf')
    x0, y0, x1, y1 = [int(round(v)) for v in op['box']]
    lay = render_lines(op['lines'], font, op['size'] * 3, 255, int(op['size'] * 3 * 1.45))
    if op.get('angle'): lay = lay.rotate(op['angle'], Image.BICUBIC, expand=True)
    lay = lay.crop(lay.getbbox())
    info = {}
    for k in range(len(frames)):
        if not (op['f'][0] <= idx0 + k < op['f'][1]): continue
        m, lum = textmask(frames[k], (x0, y0, x1, y1), op.get('thr', 24), 50)
        if m.sum() < 20: continue
        dd = cv2.dilate(m, np.ones((15, 21), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(dd)
        i = 1 + np.argmax(st[1:, 4]); keep = np.zeros(n, bool); keep[1:] = st[1:, 4] >= 0.05 * st[i, 4]
        m = m * keep[lab]
        if m.sum() < 20: continue
        info[k] = (m, lum)
    if not info: return
    areas = {k: v[0].sum() for k, v in info.items()}; ma = np.median(list(areas.values()))
    for k in [k for k, a in areas.items() if a < 0.3 * ma]: del info[k], areas[k]   # 잡음만 잡힌 프레임
    clean = {}; bold = set()
    for k, (m, lum) in info.items():
        full = np.zeros((H, W), np.uint8); full[y0:y1, x0:x1] = m
        dt = cv2.distanceTransform(m, cv2.DIST_L2, 3); wid = np.percentile(dt[m > 0], 95)
        if wid >= 2.6: bold.add(k)   # 페이드 인·아웃 때 굵게 번진 글자
        full = cv2.dilate(full, np.ones((17, 17) if k in bold else (9, 9), np.uint8))
        fr = shift_fill(frames[k], full)
        clean[k] = (fr, full)
    for k, (fr, full) in clean.items():
        m, lum = info[k]; ys, xs = np.nonzero(m)
        level = min(250, np.percentile(lum[m > 0], 90))
        if op.get('track'):
            xa, xb = np.percentile(xs, [2, 98]); ya, yb = np.percentile(ys, [2, 98])
            cy, cx = (ya + yb) / 2 + y0, (xa + xb) / 2 + x0; tw = (xb - xa) * op.get('fit', 1.0)
        else:
            cy, cx = (y0 + y1) / 2, (x0 + x1) / 2; tw = lay.width / 3
        sc = tw / lay.width
        L = lay.resize((max(1, int(lay.width * sc * SX)), max(1, int(lay.height * sc))), Image.LANCZOS)
        la = np.asarray(L, np.float32) / 255; gl = np.asarray(L.filter(ImageFilter.GaussianBlur(1.4)), np.float32) / 255
        if k in bold: la = np.maximum(la, gl * 0.8)   # 원본처럼 굵게 번짐
        oy, ox = int(round(cy - la.shape[0] / 2)), int(round(cx - la.shape[1] / 2))
        A = np.zeros((H, W), np.float32); G = np.zeros((H, W), np.float32)
        sy0, sy1 = max(0, oy), min(H, oy + la.shape[0]); sx0, sx1 = max(0, ox), min(W, ox + la.shape[1])
        A[sy0:sy1, sx0:sx1] = la[sy0 - oy:sy1 - oy, sx0 - ox:sx1 - ox]; G[sy0:sy1, sx0:sx1] = gl[sy0 - oy:sy1 - oy, sx0 - ox:sx1 - ox]
        a = np.maximum(A, G * 0.3)[..., None]
        frames[k] = np.clip(fr * (1 - a) + np.full(3, level, np.float32) * a, 0, 255).astype(np.uint8)


def apply_overlay(frames, idx0, op, refmax):
    f = FONT(op['font'], op['size'])
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    y = op['y'] if op['y'] is not None else op['_y']
    cx = op.get('x', op.get('_x', (op['ref'][0] + op['ref'][2]) // 2))
    d.text((cx, y), op['text'], font=f, fill=255, anchor='mt'); im = hsq(im, cx)
    A = np.asarray(im, np.float32) / 255
    sh = np.asarray(im.filter(ImageFilter.GaussianBlur(2.2)), np.float32) / 255
    x0, y0, x1, y1 = op['ref']; cnt = 0
    for k in range(len(frames)):
        g = idx0 + k
        if not (op['f'][0] <= g < op['f'][1]): continue
        if frames[k].mean() > 90: continue   # 흰 바탕(제작사 로고) 구간 제외
        v = np.percentile(frames[k][y0:y1, x0:x1].mean(-1), 99.5)
        a = float(np.clip((v - 25) / (refmax - 25), 0, 1))
        if a < 0.02: continue
        fr = frames[k].astype(np.float32)
        fr *= (1 - np.clip(sh * 1.6, 0, 0.75) * a)[..., None]
        al = (A * a)[..., None]
        frames[k] = np.clip(fr * (1 - al) + np.array([228, 228, 222]) * al, 0, 255).astype(np.uint8); cnt += 1
    return cnt


def split_gops(es):
    st = []; i = 0
    while True:
        i = es.find(b'\x00\x00\x01\xb3', i)
        if i < 0: break
        st.append(i); i += 4
    st[0] = 0
    end = len(es) - 4 if es.endswith(b'\x00\x00\x01\xb7') else len(es)
    return [(s, st[k + 1] if k + 1 < len(st) else end) for k, s in enumerate(st)]


def units(es):
    """그림 단위 끝 위치(다음 그림 앞 헤더 시작) 목록"""
    ps = []; i = 0
    while (i := es.find(b'\0\0\1\x00', i)) >= 0: ps.append(i); i += 4
    cut = []
    for k in range(1, len(ps)):
        a, b = ps[k - 1], ps[k]
        h = [x for x in (es.find(b'\0\0\1\xb3', a, b), es.find(b'\0\0\1\xb8', a, b)) if x >= 0]
        cut.append(min(h) if h else b)
    return ps, cut + [len(es)]


def spread(enc, orig, budget):
    """0 패딩을 한 곳에 몰지 않고 그림마다 원본 크기에 맞춰 나눠 넣음 (PS2 디코더 버퍼 초과 방지)"""
    pad = budget - len(enc)
    pe, ce = units(enc); po, co = units(orig); assert len(pe) == len(po)
    es_ = [ce[k] - (ce[k - 1] if k else 0) for k in range(len(ce))]
    os_ = [co[k] - (co[k - 1] if k else 0) for k in range(len(co))]
    need = [max(0, o - e) for e, o in zip(es_, os_)]; tot = sum(need)
    add = [n * pad // tot for n in need] if tot >= pad else [n + (pad - tot) // len(need) for n in need]
    add[-1] += pad - sum(add)
    out = bytearray(); prev = 0
    for k, c in enumerate(ce): out += enc[prev:c] + b'\0' * add[k]; prev = c
    assert len(out) == budget
    return bytes(out)


def encode(frames, q, inter, maxrate, dc=9):
    cmd = [FFMPEG, '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
           '-s', '%dx%d' % (W, H), '-r', '30000/1001', '-i', '-',
           '-c:v', 'mpeg2video', '-pix_fmt', 'yuv420p', '-qscale:v', str(q), '-qmin', '1', '-qmax', '28',
           '-g', '15', '-bf', '2', '-sc_threshold', '1000000000', '-intra_vlc', '1', '-non_linear_quant', '1', '-dc', str(dc),
           '-maxrate', str(maxrate), '-bufsize', '1835008', '-seq_disp_ext', 'never']
    cmd += ['-flags', '+cgop+ildct+ilme', '-vf', 'setfield=bff', '-alternate_scan', '1'] if inter else ['-flags', '+cgop']
    cmd += ['-f', 'mpeg2video', '-']
    r = subprocess.run(cmd, input=b''.join(f.tobytes() for f in frames), capture_output=True)
    if r.returncode: raise RuntimeError(r.stderr.decode())
    es = r.stdout
    return es[:-4] if es.endswith(b'\x00\x00\x01\xb7') else es


def process(name):
    global SX
    SX = 0.75 if name.rstrip('FGIS').endswith('W') else 1.0
    key = next(k for k in SPEC if name.startswith(k)); spec = SPEC[key]
    src = mov.read(name); es = pss.video_es(src); gops = split_gops(es)
    nf = [es.count(b'\x00\x00\x01\x00', a, b) for a, b in gops]; first = np.cumsum([0] + nf); total = int(first[-1])
    ops = spec.get('replace', []) + spec.get('overlay', []) + spec.get('card', [])
    want = np.zeros(total, bool)
    for op in ops: want[op['f'][0]:min(total, op['f'][1])] = True
    gneed = [want[first[g]:first[g + 1]].any() for g in range(len(gops))]
    runs, g = [], 0
    while g < len(gops):
        if gneed[g]:
            h = g
            while h + 1 < len(gops) and gneed[h + 1]: h += 1
            runs.append((g, h)); g = h + 1
        else: g += 1
    h = es[es.find(b'\0\0\1\xb3'):][:12]
    maxrate = ((h[8] << 10) | (h[9] << 2) | (h[10] >> 6)) * 400
    import re; pi = re.search(b'\x00\x00\x01\xb5[\x80-\x8f]', es).start(); dc = 8 + ((es[pi + 6] >> 2) & 3)
    xi = es.find(b'\0\0\1\xb5'); inter = not ((es[xi + 5] >> 3) & 1)
    # 필요한 프레임만 디코드
    keep = np.zeros(total, bool)
    for a, b in runs: keep[first[a]:first[b + 1]] = True
    c = av.open(io.BytesIO(es), format='mpegvideo'); fr = {}
    for i, f in enumerate(c.decode(video=0)):
        if keep[i]: fr[i] = f.to_ndarray(format='rgb24')
    altfr = []
    for x in spec.get('alt', ''):   # 다른 언어판 (같은 배경, 다른 글자)
        ca = av.open(io.BytesIO(pss.video_es(mov.read(name + x))), format='mpegvideo'); d2 = {}
        for i, f in enumerate(ca.decode(video=0)):
            if i < total and keep[i]: d2[i] = f.to_ndarray(format='rgb24')
        altfr.append(d2)
    out = bytearray(); prev = 0; log = []
    for a, b in runs:
        i0, i1 = int(first[a]), int(first[b + 1])
        frames = [fr[i].copy() for i in range(i0, i1)]; orig = [fr[i] for i in range(i0, i1)]
        for op in spec.get('replace', []): apply_replace(frames, i0, op)
        for op in spec.get('card', []):
            o2 = dict(op)
            if SX != 1.0: o2['box'] = (W / 2 + (op['box'][0] - W / 2) * SX, op['box'][1], W / 2 + (op['box'][2] - W / 2) * SX, op['box'][3])
            apply_card(frames, i0, o2, [[d[i] for i in range(i0, i1)] for d in altfr])
        for op in spec.get('overlay', []):
            x0, y0, x1, y1 = op['ref']
            vals = [np.percentile(f[y0:y1, x0:x1].mean(-1), 99.5) for f in orig]
            m = np.max([f[y0:y1, x0:x1].mean(-1) for f in orig[::10]], 0) > 150   # 로고 밝은 부분
            cols = np.nonzero(m.any(0))[0]; op['_x'] = x0 + (cols.min() + cols.max()) // 2
            if op['y'] is None: op['_y'] = y0 + int(np.nonzero(m.any(1))[0].max()) + 6
            apply_overlay(frames, i0, op, max(vals))
        changed = [not np.array_equal(x, y) for x, y in zip(frames, orig)]
        # 구간 안에서도 바뀐 GOP 만 다시 인코딩
        sub = []; gg = a
        while gg <= b:
            if any(changed[first[gg] - i0:first[gg + 1] - i0]):
                hh = gg
                while hh + 1 <= b and any(changed[first[hh + 1] - i0:first[hh + 2] - i0]): hh += 1
                sub.append((gg, hh)); gg = hh + 1
            else: gg += 1
        for sa, sb in sub:
            out += es[prev:gops[sa][0]]
            seg = frames[first[sa] - i0:first[sb + 1] - i0]
            budget = gops[sb][1] - gops[sa][0]
            for q in Q_STEPS:
                enc = encode(seg, q, inter, maxrate, dc)
                if len(enc) <= budget: break
            assert len(enc) <= budget, (name, sa, sb, len(enc), budget)
            assert enc.count(b'\x00\x00\x01\x00') == len(seg)
            out += spread(enc, es[gops[sa][0]:gops[sb][1]], budget); prev = gops[sb][1]; log.append((sa, sb, q))
        os.makedirs(PV, exist_ok=True)
        idx = [k for k, cc in enumerate(changed) if cc]
        for k in idx[::max(1, len(idx) // 5)][:5]:
            Image.fromarray(np.concatenate([orig[k], frames[k]], 1)).save(os.path.join(PV, f'{name}_{i0 + k:05d}.png'))
    out += es[prev:]
    assert len(out) == len(es)
    dst = pss.put_video_es(src, bytes(out)); assert len(dst) == len(src)
    os.makedirs(OUT, exist_ok=True); open(os.path.join(OUT, name + '.PSS'), 'wb').write(dst)
    print(name, '재인코딩 구간', log, flush=True)


if __name__ == '__main__':
    for n in sys.argv[1:] or ['LOGON', 'LOGOW', 'MENUN', 'MENUW', 'GOMOVN', 'GOMOVW', 'SCN01N', 'SCN01W']:
        process(n)
