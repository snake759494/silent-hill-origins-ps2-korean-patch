"""완성 ISO 의 실행 파일 CRC 에 맞춘 PCSX2 와이드 패치(pnach) 생성. 빌드할 때마다 CRC 가 바뀌므로 릴리즈 전에 실행.
python tools/widescreen.py  -> SLUS-21731_<CRC>.pnach  (패치 원작: nemesis2000, PCSX2 공식 패치 모음)"""
import glob, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import isols
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXT = '''gametitle=Silent Hill Origins (Korean) (SLUS-21731)

[Widescreen 16:9]
gsaspectratio=16:9
author=nemesis2000
description=Widescreen fix (select 16:9 in game)
patch=1,EE,001da9b4,word,3c013fe3
patch=1,EE,001da9b8,word,34218e39
'''
def crc(iso):
    with open(iso, 'rb') as f:
        f.seek(16 * 2048 + 156); r = f.read(34)
        for p, l, s in isols.walk(f, struct.unpack_from('<I', r, 2)[0], struct.unpack_from('<I', r, 10)[0]):
            if 'SLUS_217.31' in p:
                f.seek(l * 2048); d = f.read(s); x = 0
                for w in struct.unpack('<%dI' % (s // 4), d[:s // 4 * 4]): x ^= w
                return '%08X' % x
    raise RuntimeError('SLUS_217.31 없음')
if __name__ == '__main__':
    n = 'SLUS-21731_%s.pnach' % crc(os.path.join(ROOT, 'Silent Hill Origins (Korean).iso'))
    for o in glob.glob(os.path.join(ROOT, 'SLUS-21731_*.pnach')): os.remove(o)
    open(os.path.join(ROOT, n), 'w', newline='\n').write(TEXT); print(n)
