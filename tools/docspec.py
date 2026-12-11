"""문서 그림 영역 사양. q=네 꼭짓점(좌상,우상,우하,좌하, 4:3판 512x448 좌표). 글은 번역문 기준."""
import math
def rr(cx, cy, L, Hh, ang):
    """중심·길이·높이·각도(도, 화면 기준 시계 반대가 음수 y)로 회전 사각형"""
    a = math.radians(ang); u = (math.cos(a), math.sin(a)); v = (-math.sin(a), math.cos(a))
    return [(cx + sx * L / 2 * u[0] + sy * Hh / 2 * v[0], cy + sx * L / 2 * u[1] + sy * Hh / 2 * v[1]) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
H = dict(font='hand', wobble=1, align='c', valign='m', wrap=False, fit=False)
M = dict(font='marker', wobble=0, fillh=0.75, egrow=1.4, fit=False, align='c', valign='m', wrap=False)
from docs import ko
P = dict(font='hand', wobble=1, align='c', valign='m', wrap=False, lh=1.3, fillh=0.9, egrow=1.02, thr=14)   # 폴라로이드 손글씨
B = dict(font='hand', wobble=1, align='l', valign='t', lh=1.45, maxsize=13)   # 손글씨 본문
T = dict(font='print', align='c', valign='m', wrap=False, fit=False, egrow=1.3)        # 인쇄 제목
D = dict(font='print', align='c', valign='t', lh=1.45, maxsize=10)              # 인쇄 본문(가운데)
DL = dict(font='print', align='l', valign='t', lh=1.45, maxsize=10)             # 인쇄 본문(왼쪽)
TB = dict(T, font='printb'); TL = dict(T, align='l'); DH = dict(DL, font='hand')
TY = dict(font='type', align='l', valign='t', lh=1.45, maxsize=10)              # 타자기
def body(i, skip=1): return ko(i).split('\n', skip)[-1].strip()
_h7 = ko(650).split('\n직원 파티!\n')
SPEC = {
    'HO_6_Note': [
        dict(TB, q=rr(232, 113, 150, 26, -8), text='공지 사항'),
        dict(T, q=rr(240, 151, 195, 24, -8), text='공사 중'),
        dict(D, q=rr(248, 290, 310, 210, -8), text=body(648))],
    'HO_7_Note': [
        dict(TB, q=rr(250, 112, 112, 22, -8), text='직원 공지'),
        dict(T, q=rr(254, 139, 92, 14, -8), text='공사 소식'),
        dict(D, q=rr(282, 228, 255, 112, -8), text=_h7[0].split('\n', 1)[1]),
        dict(TB, q=rr(300, 330, 100, 17, -8), text='직원 파티!'),
        dict(D, q=rr(318, 380, 240, 62, -8), text=_h7[1])],
    'HO_Diagnosis': [dict(B, q=rr(276, 316, 245, 88, -12), text=body(638, 2))],

    'HO_Memo': [
        dict(TB, q=rr(128, 233, 58, 18, 3), text='공지'),
        dict(DL, q=rr(222, 274, 258, 48, 4), text='전 직원에게,\n\n추후 공지가 있을 때까지 동행 없이 내 사무실에 들어오는 것을 금한다.'),
        dict(TL, q=rr(116, 378, 50, 13, 4), text='카우프만 박사.')],
    'HO_Notepad': [dict(B, q=rr(250, 196, 180, 130, -20), text=body(640, 2))],
    'MO_2': [dict(B, q=rr(285, 228, 205, 180, 3), text=ko(695))],
    'MO_3': [dict(B, q=rr(283, 268, 236, 256, -3), text=ko(697))],
    'MO_4': [dict(B, q=rr(288, 244, 236, 345, 6), text=ko(699))],
    'MO_5': [dict(DH, q=rr(262, 180, 150, 62, 22), text=ko(701), fit=False)],
    'MO_6': [dict(B, q=[(88, 120), (400, 92), (420, 432), (108, 447)], text=ko(703), fit=False, thr=8, color=(165, 45, 55))],
    'MO_8': [dict(TY, q=rr(256, 272, 372, 152, 3), text=ko(707), color=(45, 40, 38))],
    'MO_Ritual': [dict(DL, q=rr(272, 250, 335, 210, 8), text=ko(719), color=(50, 40, 30))],
    'RO_Altered_Police_Report': [
        dict(TB, q=rr(182, 140, 122, 14, -13), text='공식 경찰 보고서'),
        dict(TY, q=rr(236, 206, 212, 82, -16), text=ko(737))],
    'RO_Closed_Case': [
        dict(TB, q=rr(210, 270, 160, 14, -13), text='길레스피, 알레사: 민원'),
        dict(DL, q=rr(276, 366, 306, 160, -13), text='그린월드 씨께,\n\n' + ko(735) + '\n\n이만 줄입니다.')],
    'MO_9': [dict(P, q=rr(215, 312, 145, 50, -8), text='사인:\n약물 과다')],
    'MO_10': [dict(P, q=rr(205, 348, 150, 55, 17), text='사인:\n뱀에 물림')],
    'MO_11': [dict(P, q=rr(320, 322, 130, 55, -25), text='사인:\n산탄총')],
    'MO_12': [dict(P, q=rr(232, 312, 130, 55, 28), text='사인:\n상심')],
    'MO_13': [dict(P, q=rr(296, 335, 120, 50, -25), text='사인:\n칼에 찔림')],
    'SA_Childs_Drawing': [
        dict(H, q=rr(270, 192, 56, 22, 60), text='아빠', thr=12, egrow=1.4, size=10),
        dict(H, q=rr(348, 170, 66, 24, -62), text='엄마', thr=12, egrow=1.4, size=10)],
    'HO_4_Note': [dict(B, q=rr(256, 188, 200, 118, -10), text=ko(644))],
    'HO_5_Note': [dict(B, q=rr(246, 284, 255, 175, -22), text=ko(646))],
    'TH_Butcher': [
        dict(H, q=rr(140, 62, 52, 22, -30), text='붉은 피라미드'),
        dict(H, q=rr(222, 76, 52, 34, -62), text='내가 만들었다! 벨 거야'),
        dict(H, q=rr(268, 88, 46, 24, -40), text='보통보다 큼'),
        dict(H, q=rr(360, 175, 120, 22, 68), text='이게 마지막 하나'),
        dict(H, q=rr(270, 280, 85, 26, 48), text='고기 써는 뼈칼'),
        dict(H, q=rr(172, 282, 40, 18, -60), text='지옥?'),
        dict(H, q=rr(366, 336, 80, 40, -58), text='이걸 힘으로 쓸 것')],
    'EG_Yellowed_Page': [
        dict(H, q=rr(268, 265, 100, 40, -12), text='배 밑으로\n끌고 가라!', fillh=0.9),
        dict(H, q=rr(196, 334, 78, 18, 10), text='수확 끝', fillh=0.9)],
    'BS_Note': [dict(M, q=[(198, 250), (362, 222), (368, 310), (206, 338)], text='살려 줘', mode='red', pad=3, egrow=1.3, fillh=0.6, color=(110, 25, 25))],
    'TO_Napkin': [
        dict(H, q=[(143, 218), (327, 118), (340, 143), (156, 243)], text='누가 구멍을 냈어.'),
        dict(H, q=[(165, 282), (305, 200), (318, 225), (178, 307)], text='집에 가, 트래비스.')],
    'TO_Paper_Bag': [
        dict(H, q=[(160, 160), (352, 170), (350, 200), (158, 190)], text='여긴 네', thr=10),
        dict(H, q=[(148, 197), (332, 215), (330, 243), (146, 225)], text='마을이 아니야', thr=10)],
    'TO_Parking_Ticket': [
        dict(M, q=rr(175, 170, 120, 50, -45), text='그 애는', thr=35, pad=2, thick=4),
        dict(M, q=rr(252, 248, 150, 55, -48), text='이제', thr=35, pad=2, thick=4),
        dict(M, q=rr(292, 340, 115, 55, -53), text='잠들었어', thr=35, pad=2, thick=4)],
}

_m = ko(662).split('\n')
def _room(i, lab, med, ang=5):
    t = _m[1 + i].split(': '); return [dict(H, align='l', fit=False, q=rr(*lab, ang), text=t[0] + ':'), dict(H, align='l', fit=False, q=rr(*med, ang), text=t[1].rstrip('.'))]
LB = dict(font='printb', align='l', valign='m', wrap=False, size=7, fit=False, egrow=1.15)   # 양식 항목명
def _memo(pos, ang):
    return [dict(LB, q=rr(*p, ang), text=t) for p, t in zip(pos, ['수신:', '발신:', '시간:', '회신 요망?', '예', '아니요'])]
_s = ko(691).split('\n\n', 1)[1].split('\n\n'); _l3 = ko(689).split('\n\n')
SPEC.update({
    'SA_Duty_Log': [dict(TB, q=rr(110, 110, 58, 13, -8), text='근무 일지'),
                    dict(B, q=rr(250, 290, 310, 300, -12), text=ko(660))],
    'SA_Incident_Report': [dict(TB, q=rr(208, 172, 92, 10, 5), text='앰버 사건 보고서'),
                           dict(DL, q=rr(258, 268, 288, 142, 5), text=body(664))],
    'SA_Lung_Memo': [dict(TB, q=rr(215, 160, 62, 12, 8), text='사용 중지'),
                     dict(DL, q=rr(296, 222, 222, 88, 8), text=ko(1576).split('\n\n', 1)[1]),
                     dict(TL, q=rr(178, 322, 40, 9, 8), text='해리스 박사')],
    'SA_Orderlys_Notes': [dict(H, q=rr(272, 152, 192, 20, 5), text=_m[0])]
        + _room(1, (195, 183, 70, 18), (285, 186, 92, 18)) + _room(2, (198, 218, 72, 18), (262, 222, 58, 18))
        + _room(3, (190, 253, 72, 18), (255, 257, 62, 18)) + _room(4, (200, 290, 72, 18), (270, 293, 72, 18))
        + _room(5, (205, 322, 72, 18), (270, 326, 58, 18))
        + [dict(H, q=rr(250, 368, 225, 24, 10), text=_m[-1], fit=False, egrow=1.35, thr=10), dict(H, q=rr(355, 420, 75, 26, -25), text='봤어!!')],
    'SA_Patient_Notes': [dict(B, q=[(143, 168), (404, 236), (388, 458), (116, 445)], text=ko(652), fit=False)],
    'SA_Police_Letter': [dict(TB, q=rr(185, 125, 142, 12, 3), text='사건 보고서 양식'),
                         dict(TY, q=rr(268, 272, 335, 228, 6), text=ko(654), sgrow=1.0)],
    "SA_Psych's_Notes": [dict(B, q=[(218, 92), (345, 70), (335, 232), (140, 266)], text=ko(666), fit=False)],
    'SA_Status_Report': [dict(LB, q=rr(*p, 6), text=t) for p, t in [((155, 157, 90, 9), '경과 보고서:'), ((132, 176, 48, 9), '환자:'), ((130, 199, 32, 9), '나이:'), ((155, 224, 88, 9), '담당의:'), ((210, 231, 42, 9), '해리스 박사'), ((125, 256, 30, 9), '소견:')]]
        + [dict(DL, q=rr(258, 330, 268, 96, 6), text=ko(656).split('소견: ', 1)[-1])],
    'SA_Status_Report_B': [dict(LB, q=rr(*p, -14), text=t) for p, t in [((210, 185, 70, 8), '경과 보고서:'), ((195, 205, 35, 8), '환자:'), ((190, 223, 22, 8), '나이:'), ((215, 245, 75, 8), '담당의:'), ((268, 240, 35, 8), '해리스 박사'), ((210, 270, 25, 8), '소견:')]]
        + [dict(DL, q=rr(310, 300, 218, 72, -13), text=ko(658).split('소견: ', 1)[-1])],
    'TH_Prod': [dict(B, q=rr(232, 222, 202, 26, -8), text=ko(675).split('\n\n')[0]),
                dict(B, q=rr(300, 385, 122, 112, 15), text='\n'.join(ko(675).split('\n\n')[1:]))],
    'TH_Caliban': [dict(TL, q=rr(238, 85, 52, 12, -3), text='무대 디자인'),
                   dict(DL, q=rr(300, 262, 222, 92, 4), text=ko(683)),
                   dict(DL, q=rr(250, 382, 128, 102, 4), text='두려워 마라, 이 섬은 소리로 가득하니, 기쁨을 줄 뿐 해치지 않는 소리와 달콤한 노래들이다. 때로는 수천의 악기가 귓가에서 울리고, 때로는 목소리들이 들려와 긴 잠에서 깬 나를 다시 잠들게 한다. 꿈속에선 구름이 열려 보물이 쏟아질 듯하여, 깨어나면 다시 꿈꾸고 싶어 울었지.\n— 3막 2장')],
    'TH_Diary': [dict(B, q=rr(255, 222, 298, 162, -10), text=ko(671))],
    'TH_Library_1': [dict(T, q=rr(276, 88, 100, 15, -8), text='제3장:', egrow=1.3), dict(T, q=rr(255, 107, 135, 11, -8), text='망상의 발현', egrow=1.3),
                     dict(DL, q=rr(278, 262, 252, 262, -8), text=ko(685).split('\n\n', 2)[2], color=(55, 45, 35))],
    'TH_Library_2': [dict(T, q=rr(208, 103, 192, 14, -10), text=ko(686)),
                     dict(DL, q=rr(240, 310, 228, 102, -10), text=ko(687), color=(55, 45, 35))],
    'TH_Library_3': [dict(DL, q=rr(300, 90, 182, 92, 12), text='\n\n'.join(_l3[:len(_l3) // 2])),
                     dict(DL, q=rr(225, 295, 242, 112, 12), text='\n\n'.join(_l3[len(_l3) // 2:]))],
    'TH_Library_4': [dict(T, q=rr(290, 105, 98, 13, -4), text='제2장:', egrow=1.3), dict(T, q=rr(286, 126, 152, 14, -4), text='억압과 강요', egrow=1.3),
                     dict(DL, q=rr(275, 165, 202, 56, -4), text='\n\n'.join(_s[:len(_s) // 2])),
                     dict(DL, q=rr(255, 345, 212, 112, -4), text='\n\n'.join(_s[len(_s) // 2:]))],
    'TH_Play': [dict(B, q=rr(237, 215, 278, 128, -20), text=ko(673))],
    'TH_Tech': _memo([(213, 42, 22, 10), (217, 64, 28, 10), (213, 86, 26, 10), (228, 107, 48, 10), (283, 130, 15, 10), (372, 153, 15, 10)], 10)
        + [dict(B, q=rr(255, 285, 248, 262, 12), text=ko(677), color=(150, 45, 45))],
    'TH_Wiring': _memo([(230, 89, 18, 8), (228, 104, 24, 8), (227, 120, 22, 8), (232, 137, 42, 8), (292, 146, 14, 9), (398, 159, 13, 9)], 10)
        + [dict(B, q=[(188, 165), (405, 213), (305, 440), (72, 398)], text=ko(679), fit=False, color=(150, 45, 45))],
    'TO_Newspaper': [dict(TB, q=rr(160, 128, 150, 62, 8), text='카운티\n100주년 기념', color=(30, 28, 25)),
                     dict(q=[(145, 245), (425, 145), (505, 320), (215, 448)], text='', thr=30, pad=3, thick=2),
                     dict(M, q=[(160, 262), (430, 160), (492, 315), (215, 430)], text='왜 그 애를\n돕는 거야, 트래비스?\n그 간호사\n봤어?', wrap=False)],
    'TO_Shop_Note': [dict(B, q=rr(272, 215, 258, 92, 12), text=ko(721))],
    'TO_Till_Receipt': [dict(q=[(85, 80), (265, 15), (415, 395), (240, 460)], text='', thr=30, pad=3, thick=2)] + [dict(M, q=rr(*p, -35), text=t, erase=False) for p, t in [((173, 100, 120, 30), '촛불이 왔네,'), ((216, 142, 125, 30), '잠자리'), ((208, 197, 90, 28), '밝혀 주러'), ((251, 240, 120, 30), '도살자가'), ((256, 282, 90, 28), '왔네,'), ((271, 337, 75, 28), '네 목을'), ((306, 387, 90, 28), '베러.')]],
})
import math as _mt
def _lab(x, y, L, t, ang=12, size=7):
    a = _mt.radians(ang); return dict(LB, q=rr(x + L / 2 * _mt.cos(a), y + L / 2 * _mt.sin(a), L, 9, ang), text=t, size=size)
_K = ['호실:', '성명:', '동숙인:', '방문 목적:', '체크인 날짜:']; _W = [20, 22, 54, 52, 44]
_rows = [[(162, 130), (165, 146), (162, 162), (160, 177), (157, 192)], [(150, 232), (152, 250), (150, 270), (147, 287), (137, 307)],
         [(130, 335), (127, 352), (122, 367), (120, 385), (117, 410)]]
SPEC['MO_1'] = [_lab(x, y, _W[i], _K[i]) for r in _rows for i, (x, y) in enumerate(r)] + [_lab(110, 435, 20, '호실:')]
_leg = ['예비 헹굼', '배수', '고속 탈수', '저속 탈수', '담금', '30도 세탁', '60도 세탁', '90도 세탁']
SPEC['MO_7'] = [
    dict(TB, q=rr(274, 78, 92, 14, 18), text='세탁 건조기 사용법'),
    dict(DL, q=rr(252, 125, 118, 72, 18), text='새 세탁 건조기에서 쓸 수 있는 여러 모드를 잘 알아 두십시오.\n세탁 도중에 절대 배수하지 마십시오. 큰 문제가 생겨 세탁물이 걸릴 수 있습니다.\n이런 일이 생기면 문제 해결 항목을 참고하십시오!', fit=False, egrow=1.1),
    dict(TB, q=rr(308, 214, 202, 18, 15), text='세탁 건조기를 작동하기 전에'),
    dict(DL, q=rr(292, 266, 236, 82, 15), text='세탁기가 올바르게 설치되었는지 확인하십시오. 함께 제공된 설치 안내를 따르십시오. 설치 안내서가 없으면 가까운 부품 센터에 문의하십시오(뒷면 참조).\n운송용 고정 브래킷 두 개를 제거하십시오. 브래킷을 단 채로 세탁기를 작동해서는 절대 안 됩니다.', fit=False, egrow=1.1),
] + [dict(LB, q=rr(355, y, 40, 8, 12), text=t, size=6) for y, t in zip([115, 127, 139, 150, 160, 171, 185, 199], _leg)] + [
    dict(LB, q=rr(365, 364, 52, 14, 8), text='온수 주입구와\n호스(빨강)', size=6, wrap=False),
    dict(LB, q=rr(365, 384, 52, 14, 8), text='냉수 주입구와\n호스(빨강)', size=6, wrap=False),
    dict(LB, q=rr(362, 420, 30, 8, 8), text='전원 케이블', size=6)]

SPEC['HO_Diagnosis'] += [
        dict(LB, q=rr(130, 157, 38, 9, -12), text='환자 이름:'),
        dict(LB, q=rr(128, 181, 26, 9, -12), text='입원:'),
        dict(LB, q=rr(140, 202, 42, 10, -15), text='입원 시각:'),
        dict(LB, q=rr(137, 226, 28, 9, -12), text='주치의:'),
        dict(LB, q=rr(155, 254, 56, 10, -12), text='1차 진단:')]
