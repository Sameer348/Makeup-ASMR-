"""Outfits, accessories and backgrounds."""
from common import *
import face

BODY = face.body()
def torso(neck):
    """Body outline (slightly larger) below a neckline given as points left->right."""
    p = path('M' + ' L'.join('%f %f' % q for q in resample(neck)) + ' L668 1062 C722 1084 772 1102 800 1108 C926 1144 1004 1200 1034 1326 L1056 1460 L24 1460 L46 1326 C76 1200 154 1144 280 1108 C308 1102 358 1084 412 1062 Z')
    return p

from hair import resample

NECK = dict(crew=[(408, 1062), (440, 1112), (540, 1144), (640, 1112), (672, 1062)],
            wide=[(330, 1092), (390, 1140), (540, 1170), (690, 1140), (750, 1092)],
            vee=[(404, 1064), (460, 1130), (540, 1216), (620, 1130), (676, 1064)],
            high=[(440, 1000), (470, 1018), (540, 1026), (610, 1018), (640, 1000)])


def cloth(c, neck, col, seed=1, fold=1.0):
    t = torso(NECK[neck]) if neck != 'high' else _high()
    dk, lt = mix(col, '#1a0c14', .55), mix(col, '#fff4e6', .45)
    c.drawPath(t, paint(col, shader=lin(200, 1080, 860, 1440, [(0, mix(col, lt, .4), 1), (.5, col, 1), (1, mix(col, dk, .45), 1)])))
    with Clip(c, t):
        rnd = random.Random(seed)
        for s in (-1, 1):
            X = lambda v: 540+s*v
            c.drawPath(path(f'M{X(284)} 1112 C{X(262)} 1200 {X(286)} 1320 {X(306)} 1450'), paint(dk, .55, 7, stroke=9))
            for k in range(6):
                a = rnd.uniform(60, 230); y = rnd.uniform(1180, 1300)
                c.drawPath(path(f'M{X(a+80)} {y} Q{X(a)} {y+50} {X(a-50)} {y+170}'), paint(dk, .22*fold, 10, stroke=16))
                c.drawPath(path(f'M{X(a+92)} {y+12} Q{X(a+16)} {y+60} {X(a-32)} {y+180}'), paint(lt, .28*fold, 9, stroke=10))
            blob(c, X(470), 1350, 34, 150, dk, .5, 24)
            blob(c, X(230), 1130, 100, 16, lt, .4, 12, rot=s*16)
        n = resample(NECK[neck])
        c.drawPath(path('M' + ' L'.join('%f %f' % q for q in n)), paint(dk, .4, 7, stroke=16))
    return t, dk, lt


def _high():
    return path('M446 950 L446 1010 C442 1072 380 1092 280 1108 C154 1144 76 1200 46 1326 L24 1460 L1056 1460 L1034 1326 C1004 1200 926 1144 800 1108 C700 1092 638 1072 634 1010 L634 950 C600 976 480 976 446 950 Z')


def neckband(c, neck, col, w=20, a=1):
    d = path('M' + ' L'.join('%f %f' % q for q in resample(NECK[neck])))
    c.drawPath(d, paint(mix(col, '#1a0c14', .35), a, .8, stroke=w))
    c.drawPath(d, paint(col, a, .8, stroke=w-5))


def pattern(c, t, fn):
    with Clip(c, t):
        fn()


def o_tee(c): cloth(c, 'crew', '#e9e2d8'); neckband(c, 'crew', '#e2d9cc')
def o_robe(c):
    t, dk, lt = cloth(c, 'vee', '#f7f1ea')
    for s in (-1, 1):
        q = path(f'M{540+s*138} 1058 C{540+s*110} 1130 {540+s*50} 1190 {540-s*14} 1250 L{540-s*60} 1460 L{540+s*24} 1460 C{540+s*60} 1260 {540+s*150} 1180 {540+s*188} 1074 Z')
        c.drawPath(q, paint('#b9a99a', .5, 9)); c.drawPath(q, paint('#fffaf4'))
        c.drawPath(q, paint('#b45d45', 1, .5, stroke=3))

def o_turtle(c):
    t, dk, lt = cloth(c, 'high', '#5d2540')
    with Clip(c, t):
        for i in range(-60, 61):
            c.drawPath(path(f'M{540+i*3.4} 950 L{540+i*3.6} 1040'), paint(dk if i % 2 else lt, .35, .6, stroke=1.6))
            c.drawPath(path(f'M{540+i*4.4} 1080 L{540+i*9} 1460'), paint(dk, .16, 1, stroke=2))
        c.drawPath(path('M440 1040 Q540 1076 640 1040'), paint(dk, .8, 5, stroke=9))

def o_blazer(c):
    cloth(c, 'crew', '#f6ede1', fold=.6)
    for s in (-1, 1):
        X = lambda v: 540+s*v
        b = path(f'M{X(132)} 1062 C{X(200)} 1100 {X(330)} 1112 {X(400)} 1150 C{X(480)} 1210 {X(500)} 1330 {X(520)} 1460 L{X(4)} 1460 L{X(20)} 1420 C{X(80)} 1300 {X(120)} 1180 {X(132)} 1062 Z')
        c.drawPath(b, paint('#201016', .4, 10)); c.drawPath(b, paint('#b65f45', shader=lin(200, 1080, 880, 1440, [(0, '#cd7a5d', 1), (1, '#96452f', 1)])))
        l = path(f'M{X(128)} 1062 L{X(214)} 1150 L{X(186)} 1190 L{X(228)} 1204 L{X(34)} 1420 C{X(90)} 1290 {X(118)} 1170 {X(128)} 1062 Z')
        c.drawPath(l, paint('#4c1e12', .5, 6)); c.drawPath(l, paint('#c5694d')); c.drawPath(l, paint('#8a3d29', .7, .5, stroke=2.5))
        c.drawPath(path(f'M{X(290)} 1122 C{X(268)} 1220 {X(290)} 1340 {X(310)} 1450'), paint('#5f2415', .5, 5, stroke=7))

def o_shirt(c):
    cloth(c, 'vee', '#dfe8ec')
    c.drawPath(path('M540 1216 L540 1450'), paint('#8ba0aa', .8, 1, stroke=4))
    for y in (1262, 1340, 1418):
        c.drawCircle(553, y, 7, paint('#fdfdfb')); c.drawCircle(553, y, 7, paint('#8ba0aa', 1, stroke=1.5))
    for s in (-1, 1):
        q = path(f'M{540+s*128} 1046 L{540+s*150} 1090 L{540+s*96} 1224 L{540+s*2} 1212 C{540+s*60} 1160 {540+s*104} 1100 {540+s*128} 1046 Z')
        c.drawPath(q, paint('#34454e', .4, 7)); c.drawPath(q, paint('#f0f5f6')); c.drawPath(q, paint('#9fb1b9', 1, stroke=2))

def _motif(c, x, y, r, a, b):
    for k in range(8):
        q = k*math.pi/4
        blob(c, x+math.cos(q)*r, y+math.sin(q)*r, r*.55, r*.24, a, 1, .5, rot=math.degrees(q))
    c.drawCircle(x, y, r*.42, paint(b))

def o_kurta(c):
    t, dk, lt = cloth(c, 'crew', '#1f6a68')
    neckband(c, 'crew', '#d7a84f', 26)
    c.drawRoundRect(skia.Rect.MakeLTRB(506, 1146, 574, 1460), 8, 8, paint('#d7a84f')); c.drawRoundRect(skia.Rect.MakeLTRB(514, 1150, 566, 1460), 6, 6, paint('#175250'))
    for i in range(6): _motif(c, 540, 1180+i*52, 15, '#f0cd80', '#c65b45')
    for i in range(15):
        a = math.pi*(1.0-(i+.5)/15); _motif(c, 540+math.cos(a)*166, 1068+math.sin(a)*112, 10, '#f0cd80', '#c65b45')

def o_hoodie(c):
    q = path('M388 1060 C360 960 420 930 460 960 L620 960 C660 930 720 960 692 1060 C680 1150 400 1150 388 1060 Z')
    cloth(c, 'crew', '#a9b59b')
    d = [(352, 1080), (420, 1170), (540, 1206), (660, 1170), (728, 1080)]
    p = smooth_open(d)
    c.drawPath(p, paint('#38422f', .5, 9, stroke=70)); c.drawPath(p, paint('#b7c2a9', stroke=60)); c.drawPath(p, paint('#7c8a6c', .6, 6, stroke=14))
    for s in (-1, 1):
        c.drawPath(path(f'M{540+s*40} 1200 C{540+s*50} 1270 {540+s*36} 1310 {540+s*44} 1360'), paint('#f3eee2', stroke=8)); c.drawCircle(540+s*44, 1362, 7, paint('#cbb48a'))

def smooth_open(d): return smooth(d, False)

def o_knit(c):
    t, dk, lt = cloth(c, 'wide', '#e7b7a0')
    with Clip(c, t):
        for r in range(17):
            for k in range(-22, 23):
                x, y = 540+k*25, 1080+r*24+abs(k)*1.2
                c.drawPath(path(f'M{x-10} {y} Q{x-4} {y+13} {x} {y+19} Q{x+4} {y+13} {x+10} {y}'), paint(dk, .28, 1.2, stroke=4)); c.drawPath(path(f'M{x-8} {y-3} L{x-1} {y+13}'), paint(lt, .5, 1, stroke=3))
    neckband(c, 'wide', '#e3ad95', 32)

def o_denim(c):
    cloth(c, 'crew', '#faf5ee', fold=.5)
    for s in (-1, 1):
        X = lambda v: 540+s*v
        b = path(f'M{X(134)} 1058 C{X(200)} 1096 {X(330)} 1110 {X(400)} 1148 C{X(480)} 1210 {X(500)} 1330 {X(520)} 1460 L{X(64)} 1460 C{X(84)} 1300 {X(110)} 1180 {X(134)} 1058 Z')
        c.drawPath(b, paint('#1b2430', .45, 9)); c.drawPath(b, paint('#54789c', shader=lin(200, 1080, 880, 1440, [(0, '#7598b8', 1), (.5, '#54789c', 1), (1, '#3c5b7c', 1)])))
        with Clip(c, b):
            rnd = random.Random(s+3)
            for _ in range(900):
                x, y = rnd.uniform(0, 1080), rnd.uniform(1050, 1440); c.drawLine(x, y, x+5, y+9, paint('#dfe9f2', .13, stroke=1))
            for d in (f'M{X(110)} 1130 L{X(80)} 1460', f'M{X(280)} 1120 C{X(262)} 1220 {X(284)} 1340 {X(300)} 1450', f'M{X(120)} 1240 L{X(284)} 1244'):
                c.drawPath(path(d), paint('#26405c', .6, 2, stroke=5)); e = skia.Paint(paint('#e6b268', 1, stroke=2.4)); e.setPathEffect(skia.DashPathEffect.Make([9, 5], 0)); c.drawPath(path(d), e)
        k = path(f'M{X(128)} 1048 L{X(204)} 1086 L{X(178)} 1176 L{X(98)} 1190 Z'); c.drawPath(k, paint('#1b2430', .5, 6)); c.drawPath(k, paint('#6388aa')); c.drawPath(k, paint('#e6b268', .8, stroke=2))

def o_silk(c):
    t, dk, lt = cloth(c, 'vee', '#c89a4a', fold=1.9)
    neckband(c, 'vee', '#d9b064', 16)
    with Clip(c, t):
        for x, y, r in ((330, 1190, 30), (720, 1240, -24), (450, 1370, 14)): blob(c, x, y, 26, 90, '#fff3cf', .5, 16, rot=r)

def o_floral(c):
    t, dk, lt = cloth(c, 'wide', '#f1dcc8')
    rnd = random.Random(12)
    with Clip(c, t):
        pts = []
        while len(pts) < 46:
            q = (rnd.uniform(40, 1040), rnd.uniform(1100, 1440))
            if all((q[0]-r[0])**2+(q[1]-r[1])**2 > 62**2 for r in pts): pts.append(q)
        for x, y in pts:
            for a in (0.6, 3.4): blob(c, x+math.cos(a)*24, y+math.sin(a)*24, 13, 6, '#6d8260', .9, .6, rot=math.degrees(a))
            _motif(c, x, y, rnd.uniform(9, 15), rnd.choice(['#b4513f', '#7a2d4b', '#d98a5c']), '#f3c667')
    neckband(c, 'wide', '#7a2d4b', 14)

def o_wrap(c):
    cloth(c, 'vee', '#7a2d4b', fold=1.3)
    q = path('M404 1060 C450 1140 560 1240 760 1330 L800 1460 L20 1460 L48 1326 C76 1200 154 1144 280 1108 Z')
    c.drawPath(q, paint('#2c0a18', .5, 9)); c.drawPath(q, paint('#8a3656', shader=lin(150, 1100, 760, 1440, [(0, '#a44a6c', 1), (1, '#6c2440', 1)])))
    c.drawPath(path('M404 1060 C450 1140 560 1240 760 1330'), paint('#d7a84f', 1, .5, stroke=6))

def o_starry(c):
    t, dk, lt = cloth(c, 'crew', '#20284a'); rnd = random.Random(5)
    with Clip(c, t):
        for _ in range(330):
            x, y = rnd.uniform(20, 1060), 1070+370*rnd.random()**1.4; r = rnd.uniform(1, 4)
            c.drawCircle(x, y, r*2.4, paint('#f7dc9a', .2, 3)); c.drawCircle(x, y, r, paint('#ffeec2', rnd.uniform(.5, 1)))
    neckband(c, 'crew', '#d7b469', 12)

OUTFITS = dict(tee=o_tee, turtle=o_turtle, blazer=o_blazer, shirt=o_shirt, kurta=o_kurta, hoodie=o_hoodie, knit=o_knit, denim=o_denim, silk=o_silk, floral=o_floral, wrap=o_wrap, starry=o_starry)

# --- accessories -----------------------------------------------------------
GOLD = [(0, '#fff1c0', 1), (.35, '#dba848', 1), (.7, '#a56a1f', 1), (1, '#f0cc78', 1)]
SILV = [(0, '#ffffff', 1), (.4, '#b9c0c8', 1), (.7, '#77818c', 1), (1, '#eef2f5', 1)]
def metal(x, y, r, st=GOLD): return lin(x-r, y-r, x+r, y+r, st)

def gem(c, x, y, r, col):
    c.drawCircle(x, y, r+3, paint('#000000', shader=metal(x, y, r+3)))
    c.drawCircle(x, y, r, paint(col, shader=rad(x-r*.3, y-r*.4, r*1.5, [(0, mix(col, '#ffffff', .8), 1), (.4, col, 1), (1, mix(col, '#12060c', .6), 1)])))
    for k in range(6):
        a = k*math.pi/3; c.drawLine(x, y, x+math.cos(a)*r, y+math.sin(a)*r, paint('#ffffff', .25, stroke=1))
    c.drawCircle(x-r*.35, y-r*.4, r*.22, paint('#ffffff', .95))

def pearl(c, x, y, r):
    c.drawCircle(x, y, r, paint('#f3e9df', shader=rad(x-r*.35, y-r*.4, r*1.5, [(0, '#ffffff', 1), (.5, '#efe3da', 1), (1, '#a8958f', 1)])))

def ears(fn):
    def d(c):
        for s in (-1, 1): fn(c, 540+s*269, 686, s)
    return d

def e_stud(c, x, y, s): gem(c, x, y, 9, '#bfe3f2')
def e_hoop(c, x, y, s): c.drawOval(skia.Rect.MakeLTRB(x-30, y-4, x+30, y+72), paint('#000000', 1, stroke=7, shader=metal(x, y+34, 36)))
def e_drop(c, x, y, s):
    c.drawLine(x, y, x, y+30, paint('#d9a848', stroke=3)); gem(c, x, y, 5, '#fff3d0')
    c.drawPath(path(f'M{x} {y+24} C{x+24} {y+56} {x+15} {y+82} {x} {y+82} C{x-15} {y+82} {x-24} {y+56} {x} {y+24} Z'), paint('#c13b46', 1, shader=rad(x-6, y+50, 36, [(0, '#ffd9cf', 1), (.4, '#c13b46', 1), (1, '#4d0c1c', 1)])))
def e_pearl(c, x, y, s): pearl(c, x, y, 7); c.drawLine(x, y+6, x, y+22, paint('#d9a848', stroke=2.5)); pearl(c, x, y+36, 15)
def e_jhumka(c, x, y, s):
    gem(c, x, y, 8, '#2b8a7e')
    b = path(f'M{x} {y+14} C{x+16} {y+18} {x+30} {y+34} {x+32} {y+58} L{x-32} {y+58} C{x-30} {y+34} {x-16} {y+18} {x} {y+14} Z')
    c.drawPath(b, paint('#d9a848', shader=metal(x, y+36, 34)))
    for k in range(-2, 3): c.drawLine(x, y+16, x+k*12, y+56, paint('#7c4a12', .5, stroke=1.6))
    for k in range(-3, 4): pearl(c, x+k*9.5, y+65, 5)
def e_star(c, x, y, s):
    c.drawLine(x, y, x, y+34, paint('#c6ccd3', stroke=2.4)); q = []
    for k in range(10): a = -math.pi/2+k*math.pi/5; r = 22 if k % 2 == 0 else 9; q.append('%f %f' % (x+math.cos(a)*r, y+52+math.sin(a)*r))
    c.drawPath(path('M' + ' L'.join(q) + ' Z'), paint('#c6ccd3', shader=metal(x, y+52, 20, SILV)))

def arc_pts(w, drop, n, y=1052):
    return [(540-math.cos(math.pi*i/(n-1))*w, y+math.sin(math.pi*i/(n-1))*drop) for i in range(n)]
def chain(c, w, drop, col='#d9a848', sw=4):
    p = smooth_open(arc_pts(w, drop, 25)); c.drawPath(p, paint('#3a120c', .35, 5, stroke=7))
    e = paint(mix(col, '#3a1c04', .35), stroke=sw+1.5); c.drawPath(p, e)
    f = paint(mix(col, '#fff6d8', .55), stroke=sw-1); f.setPathEffect(skia.DashPathEffect.Make([5, 5], 0)); c.drawPath(p, f)
def n_pendant(c): chain(c, 112, 116); gem(c, 540, 1184, 16, '#2d6fb0')
def n_pearls(c):
    for x, y in arc_pts(112, 82, 25): blob(c, x, y+6, 9, 8, '#3a120c', .4, 4)
    for x, y in arc_pts(112, 82, 25): pearl(c, x, y, 10)
def n_choker(c):
    p = smooth_open([(443, 1000), (490, 1026), (540, 1032), (590, 1026), (637, 1000)]); c.drawPath(p, paint('#1f0f14', stroke=20)); c.drawPath(p, paint('#5b3a44', .6, 2, stroke=4)); gem(c, 540, 1040, 11, '#c13b46')
def n_layers(c): chain(c, 108, 66, sw=3); chain(c, 118, 116, sw=4); chain(c, 126, 170, sw=3); pearl(c, 540, 1230, 12)
def n_statement(c):
    chain(c, 120, 90)
    for i, (x, y) in enumerate(arc_pts(120, 96, 11)):
        if 1 < i < 9: gem(c, x, y+12, 10+6*math.sin(math.pi*i/10), ['#1f8a78', '#c65b45', '#e0b050'][i % 3])
def n_beads(c):
    for i, (x, y) in enumerate(arc_pts(118, 130, 31)):
        k = ['#c65b45', '#2c7d78', '#efcf8f'][i % 3]; blob(c, x, y+5, 9, 8, '#3a120c', .35, 4); c.drawCircle(x, y, 10, paint(k, shader=rad(x-3, y-4, 14, [(0, mix(k, '#ffffff', .7), 1), (.5, k, 1), (1, mix(k, '#200808', .5), 1)])))

def glasses(c, shape, frame, lens, a, sw=9):
    for s in (-1, 1):
        x = 540+s*face.EX
        r = skia.Rect.MakeLTRB(x-84, 508, x+84, 640)
        if shape == 'round': p = oval(x, 574, 80, 76)
        elif shape == 'cat': p = path(f'M{x-s*80} 540 C{x-s*30} 510 {x+s*50} 510 {x+s*104} 494 C{x+s*100} 600 {x+s*50} 640 {x} 638 C{x-s*60} 636 {x-s*86} 590 {x-s*80} 540 Z')
        else: p = skia.Path(); p.addRoundRect(r, 30, 30)
        c.drawPath(p, paint(lens, a, shader=lin(x, 500, x, 650, [(0, lens, a), (1, lens, a*.45)])))
        with Clip(c, p): c.drawPath(path(f'M{x-60} 640 L{x-10} 500 L{x+18} 500 L{x-32} 640 Z'), paint('#ffffff', .16))
        c.drawPath(p, paint('#1a0808', .3, 5, stroke=sw+3)); c.drawPath(p, paint(frame, stroke=sw)); c.drawPath(p, paint('#ffffff', .3, 1, stroke=2))
        c.drawLine(x+s*84, 552, 540+s*276, 560, paint(frame, stroke=sw))
    c.drawPath(path('M%d 560 Q540 540 %d 560' % (540-face.EX+78, 540+face.EX-78)), paint(frame, stroke=sw))
def g_round(c): glasses(c, 'round', '#b98a3a', '#ffffff', .08, 6)
def g_square(c): glasses(c, 'sq', '#2a191c', '#ffffff', .08, 12)
def g_cat(c): glasses(c, 'cat', '#7a2340', '#f7d6de', .16, 11)
def g_sun(c): glasses(c, 'sq', '#1d1417', '#2b1a1d', .88, 10)

def band(top, bot): return [(262, top+170), (330, top+60), (430, top+8), (540, top-6), (650, top+8), (750, top+60), (818, top+170)]
def h_band(c):
    d = [(258, 430), (318, 318), (420, 250), (540, 230), (660, 250), (762, 318), (822, 430)]
    p = smooth_open(d); c.drawPath(p, paint('#1a0808', .4, 7, stroke=54)); c.drawPath(p, paint('#c65b45', stroke=48)); c.drawPath(p, paint('#e79a80', .6, 6, stroke=12))
    for s in (-1, 1): c.drawPath(path(f'M540 222 C{540+s*30} 170 {540+s*96} 160 {540+s*100} 210 C{540+s*100} 250 {540+s*40} 250 540 226 Z'), paint('#b04d39')); c.drawPath(path(f'M540 222 C{540+s*40} 200 {540+s*70} 196 {540+s*92} 208'), paint('#e79a80', .8, 2, stroke=5))
    c.drawRoundRect(skia.Rect.MakeLTRB(520, 204, 560, 244), 10, 10, paint('#d0664e'))
def h_spa(c):
    d = [(252, 440), (312, 312), (420, 244), (540, 226), (660, 244), (768, 312), (828, 440)]
    p = smooth_open(d); c.drawPath(p, paint('#1a0808', .3, 8, stroke=90)); c.drawPath(p, paint('#f6efe6', stroke=84))
    rnd = random.Random(1); q = resample(d, 60)
    for x, y in q:
        for _ in range(16): u, v = x+rnd.uniform(-40, 40), y+rnd.uniform(-34, 34); c.drawCircle(u, v, 3, paint(rnd.choice(['#ffffff', '#d9cab9']), .4, 1))
    c.drawPath(p, paint('#cdbba8', .5, 3, stroke=3))
    c.drawPath(smooth_open([(x, y+34) for x, y in d]), paint('#b9a48f', .5, 6, stroke=8))
def h_tiara(c):
    pts = resample([(352, 292), (440, 236), (540, 218), (640, 236), (728, 292)], 13)
    c.drawPath(smooth_open(pts), paint('#d9a848', stroke=8, shader=metal(540, 250, 190)))
    for i, (x, y) in enumerate(pts):
        h = 20+58*math.sin(math.pi*i/12)
        c.drawPath(path(f'M{x-13} {y} Q{x} {y-h*.5} {x} {y-h} Q{x} {y-h*.5} {x+13} {y} Z'), paint('#e5bd66', shader=metal(x, y-h/2, h/2+6))); gem(c, x, y-h, 5+4*math.sin(math.pi*i/12), '#cfeaf5' if i % 2 else '#e08a9a')
def h_beret(c):
    p = path('M268 372 C200 260 300 120 520 100 C740 80 900 170 850 300 C838 340 812 356 800 366 C640 270 430 270 268 372 Z')
    c.drawPath(p, paint('#1a0808', .4, 9)); c.drawPath(p, paint('#7a2340', shader=rad(430, 170, 460, [(0, '#b04a6a', 1), (.6, '#7a2340', 1), (1, '#4b1024', 1)])))
    c.drawPath(path('M274 372 C430 276 640 276 798 368'), paint('#4b1024', stroke=20)); c.drawPath(path('M540 100 L548 70'), paint('#7a2340', stroke=10))
def h_flowers(c):
    pts = resample([(290, 372), (360, 280), (450, 236), (540, 222), (630, 236), (720, 280), (790, 372)], 13)
    for x, y in pts:
        for a in (.5, 2.6, 4): blob(c, x+math.cos(a)*30, y+math.sin(a)*30, 20, 9, '#5f7a55', 1, .7, rot=math.degrees(a))
    for i, (x, y) in enumerate(pts):
        k = ['#e6967d', '#f4e3cf', '#a63f57'][i % 3]; r = 30 if i % 2 == 0 else 21
        blob(c, x, y+6, r, r, '#1a0808', .3, 6)
        for ring, n in ((1, 7), (.62, 6), (.3, 4)):
            for j in range(n):
                a = j*math.tau/n+ring*3; c.drawCircle(x+math.cos(a)*r*ring*.62, y+math.sin(a)*r*ring*.62, r*.44*(.5+ring*.5), paint(mix(k, '#40101a', .12+.3*(1-ring)))); c.drawCircle(x+math.cos(a)*r*ring*.66-1, y+math.sin(a)*r*ring*.66-2, r*.34*(.5+ring*.5), paint(mix(k, '#ffffff', .18)))

ACCESSORIES = dict(stud=ears(e_stud), hoop=ears(e_hoop), drop=ears(e_drop), pearl=ears(e_pearl), jhumka=ears(e_jhumka), star=ears(e_star),
    pendant=n_pendant, pearls=n_pearls, choker=n_choker, layers=n_layers, statement=n_statement, beads=n_beads,
    round=g_round, square=g_square, cat=g_cat, sun=g_sun, band=h_band, tiara=h_tiara, beret=h_beret, flowers=h_flowers)

# --- backgrounds -----------------------------------------------------------
def bokeh(c, cols, n, seed, y0=0, y1=H, r0=20, r1=70):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y, r, k, a = rnd.uniform(0, W), rnd.uniform(y0, y1), rnd.uniform(r0, r1), rnd.choice(cols), rnd.uniform(.12, .5)
        c.drawCircle(x, y, r, paint(k, a*.55, 3)); c.drawCircle(x, y, r, paint(k, a*.6, 2, stroke=3))
def sky(c, stops): c.drawPaint(paint('#000000', shader=lin(0, 0, 0, H, stops)))

def b_salon(c):
    sky(c, [(0, '#f3dfca', 1), (.6, '#e3bfa2', 1), (1, '#b9806a', 1)])
    c.drawRoundRect(skia.Rect.MakeLTRB(120, 60, 960, 1000), 420, 420, paint('#8e4a35', .9, 7, stroke=34)); c.drawRoundRect(skia.Rect.MakeLTRB(130, 70, 950, 990), 420, 420, paint('#fbf1e4', .75, 8))
    for i in range(18):
        a = math.pi*(1+i/17); x, y = 540+math.cos(a)*422, 482+math.sin(a)*424
        blob(c, x, y, 60, 60, '#ffe9bd', .55, 24); c.drawCircle(x, y, 20, paint('#fffaf0', 1, 3))
    c.drawRect(skia.Rect.MakeLTRB(0, 1090, W, H), paint('#7c3b33', .85, 12))
    for x, h, k in ((70, 130, '#5d2540'), (160, 90, '#d7a84f'), (930, 150, '#b45d45'), (1020, 100, '#f4e3cf')): c.drawRoundRect(skia.Rect.MakeLTRB(x-32, 1100-h, x+32, 1100), 12, 12, paint(k, .9, 7))
def b_garden(c):
    sky(c, [(0, '#f7ecc6', 1), (.5, '#a9bd8a', 1), (1, '#4d6b4a', 1)]); rnd = random.Random(2)
    for _ in range(150): blob(c, rnd.uniform(0, W), rnd.uniform(200, H), rnd.uniform(30, 90), rnd.uniform(14, 34), rnd.choice(['#6f8f59', '#8aa86c', '#456643', '#b9cc8c']), .5, 12, rot=rnd.uniform(-80, 80))
    bokeh(c, ['#fff6cf', '#f1a58f', '#fbe3e0'], 46, 3)
def b_dusk(c):
    sky(c, [(0, '#3f2452', 1), (.45, '#c25f5c', 1), (.7, '#f0a868', 1), (1, '#5a2b43', 1)]); blob(c, 760, 860, 100, 100, '#fff0c4', .95, 10); rnd = random.Random(4); x = -20
    while x < W: w, h = rnd.uniform(60, 130), rnd.uniform(140, 420); c.drawRect(skia.Rect.MakeLTRB(x, 1180-h, x+w, H), paint('#3a1c35', .85, 5)); [c.drawRect(skia.Rect.MakeXYWH(x+rnd.uniform(8, w-16), 1190-rnd.uniform(0, h-20), 9, 12), paint('#ffd68a', .8, 2)) for _ in range(9)]; x += w
def b_beach(c):
    sky(c, [(0, '#8fc3cf', 1), (.5, '#e4efe6', 1), (.55, '#5fa6ab', 1), (.72, '#9bd0c8', 1), (.76, '#f3e2c0', 1), (1, '#d9b88a', 1)]); rnd = random.Random(5)
    for _ in range(60): x, y = rnd.uniform(0, W), rnd.uniform(800, 1060); c.drawLine(x, y, x+rnd.uniform(40, 160), y, paint('#ffffff', .4, 4, stroke=5))
    for x, y, r in ((200, 260, 90), (320, 290, 70), (860, 180, 80)): blob(c, x, y, r*1.7, r*.5, '#ffffff', .7, 22)
def b_studio(c): sky(c, [(0, '#c9785c', 1), (1, '#8f4532', 1)]); blob(c, 540, 560, 460, 520, '#f0b08e', .75, 120)
def b_library(c):
    sky(c, [(0, '#4a2a20', 1), (1, '#2a1512', 1)]); rnd = random.Random(6)
    for y in range(40, 1440, 236):
        x = 10
        while x < W: w, h = rnd.uniform(24, 56), rnd.uniform(130, 196); c.drawRoundRect(skia.Rect.MakeLTRB(x, y+206-h, x+w, y+206), 5, 5, paint(rnd.choice(['#8c3b2f', '#3c5b57', '#c08a42', '#5d2540', '#d8c19a', '#2f3f5c']), .9, 5)); x += w+4
        c.drawRect(skia.Rect.MakeLTRB(0, y+206, W, y+232), paint('#7a4a2f', 1, 4))
    bokeh(c, ['#ffdc98'], 14, 7, 0, 700, 24, 60)
def b_night(c): sky(c, [(0, '#141a38', 1), (.6, '#33295a', 1), (1, '#1a1230', 1)]); bokeh(c, ['#ffcf7a', '#f08a6e', '#8fb3ff', '#fbe6b8'], 80, 8, 300, H, 22, 64); [c.drawCircle(*q, paint('#ffffff', .8, .8)) for q in [(random.Random(i).uniform(0, W), random.Random(i+99).uniform(0, 420), 2) for i in range(60)]]
def b_festival(c):
    sky(c, [(0, '#5d1f3c', 1), (.6, '#a03a3a', 1), (1, '#d9863f', 1)]); bokeh(c, ['#ffd98a', '#ffb15e'], 36, 9)
    for x, y, r, k in ((130, 330, 60, '#f3a640'), (300, 190, 44, '#e2583e'), (800, 170, 50, '#f6c65a'), (960, 360, 66, '#d9455a'), (60, 640, 40, '#f6c65a'), (1010, 700, 44, '#f3a640')):
        c.drawLine(x, 0, x, y-r, paint('#3a1018', .7, 1, stroke=3)); blob(c, x, y, r*2, r*2, '#ffd98a', .4, 40); blob(c, x, y, r, r*1.15, k, 1, 3); blob(c, x, y, r*.5, r, '#fff1c0', .6, 10)
BACKGROUNDS = dict(salon=b_salon, garden=b_garden, dusk=b_dusk, beach=b_beach, studio=b_studio, library=b_library, night=b_night, festival=b_festival)
