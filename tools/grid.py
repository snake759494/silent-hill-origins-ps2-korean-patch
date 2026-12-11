"""측정용: 그림을 확대하고 10px 격자·좌표를 그림.  python tools/grid.py in.png out.png [배율] [x0 y0 x1 y1]"""
import sys
from PIL import Image, ImageDraw
im = Image.open(sys.argv[1]).convert('RGB'); s = int(sys.argv[3]) if len(sys.argv) > 3 else 4
if len(sys.argv) > 7: x0, y0, x1, y1 = map(int, sys.argv[4:8]); im = im.crop((x0, y0, x1, y1))
else: x0 = y0 = 0
big = im.resize((im.width * s, im.height * s), Image.NEAREST); d = ImageDraw.Draw(big)
for x in range(0, im.width, 10):
    d.line([(x * s, 0), (x * s, big.height)], fill=(0, 255, 255) if (x + x0) % 50 == 0 else (0, 120, 120), width=1)
    if (x + x0) % 50 == 0: d.text((x * s + 2, 2), str(x + x0), fill=(255, 255, 0))
for y in range(0, im.height, 10):
    d.line([(0, y * s), (big.width, y * s)], fill=(0, 255, 255) if (y + y0) % 50 == 0 else (0, 120, 120), width=1)
    if (y + y0) % 50 == 0: d.text((2, y * s + 2), str(y + y0), fill=(255, 255, 0))
big.save(sys.argv[2])
