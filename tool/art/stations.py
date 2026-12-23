"""Close-up stages, treatment layers, target sprites and makeup."""
from common import *
import face, hair
from face import EX, EY, MY

# Crop of the portrait used by the zoomed stages: x, y, width (3:4)
CROPS = dict(portrait=(0, 0, 1080), face=(165, 150, 750), eyes=(312, 282, 456), lips=(372, 610, 336))


def zoom(c, stage):
    if stage in CROPS:
        x, y, w = CROPS[stage]; k = W/w; c.scale(k, k); c.translate(-x, -y)

# ---- ear ------------------------------------------------------------------
EAR = path('M660 372 C600 190 330 176 262 392 C206 580 262 780 326 912 C370 1010 372 1140 462 1190 C556 1234 640 1150 652 1050 C660 970 712 930 716 850 L716 520 C710 470 690 420 660 372 Z')
CONCHA = path('M470 560 C560 520 672 560 676 640 C680 690 704 720 690 780 C676 850 640 880 590 890 C500 900 440 820 430 730 C424 660 430 590 470 560 Z')

def b_ear(c, p):
    T = face.tones(p)
    c.drawPaint(paint(T['base'], shader=lin(0, 0, 1080, 1440, [(0, mix(T['base'], T['sh'], .4), 1), (.6, T['base'], 1), (1, mix(T['base'], T['hi'], .4), 1)])))
    blob(c, 930, 900, 170, 260, T['hi'], .35, 70); blob(c, 900, 1330, 260, 120, T['deep'], .4, 60)
    col = p['hair']
    s = surface(); h = s.getCanvas()
    hair.lock(h, [(1120, 60), (760, 20), (420, 60), (120, 330), (-60, 760)], [(1120, 330), (850, 250), (640, 180), (290, 420), (150, 900)], 900, 3, .62, width=3.4)
    hair.lock(h, [(1120, -200), (600, -200), (100, -60), (-160, 300), (-200, 900)], [(1120, 90), (760, 40), (420, 80), (120, 350), (-40, 860)], 700, 4, .5, width=3.4)
    hair.lock(h, [(-120, 500), (-100, 800), (-60, 1200), (-60, 1460)], [(180, 560), (190, 860), (150, 1160), (60, 1460)], 420, 5, .5, width=3.2)
    c.drawImage(s.makeImageSnapshot(), 0, 0, skia.SamplingOptions(), skia.Paint(ColorFilter=skia.ColorFilters.Blend(rgb(col), BM.kModulate)))
    c.drawPath(EAR, paint(T['dark'], .6, 34))
    c.drawPath(EAR, paint(mix(T['base'], T['red'], .3), shader=lin(260, 300, 720, 1180, [(0, mix(T['base'], T['hi'], .3), 1), (.5, mix(T['base'], T['red'], .34), 1), (1, mix(T['base'], T['red'], .55), 1)])))
    with Clip(c, EAR):
        c.drawPath(EAR, paint(T['deep'], .5, 26, stroke=46))
        # groove inside the outer rim, then the rim highlight
        g = 'M650 470 C590 300 400 280 350 430 C306 570 340 740 392 860'
        c.drawPath(path(g), paint(T['deep'], .95, 17, stroke=46)); c.drawPath(path(g), paint(T['dark'], .45, 9, stroke=16))
        c.drawPath(path('M640 372 C560 236 352 230 300 404 C258 560 296 730 350 870'), paint(T['hi'], .75, 11, stroke=22))
        # inner fold
        c.drawPath(path('M600 420 C520 400 440 440 420 540 C390 680 410 800 470 880'), paint(T['hi'], .55, 15, stroke=44))
        c.drawPath(path('M640 520 C570 470 500 500 470 545'), paint(T['hi'], .4, 11, stroke=26))
        c.drawPath(path('M620 470 C570 440 510 452 484 500'), paint(T['deep'], .6, 11, stroke=22))
        c.drawPath(CONCHA, paint(T['deep'], .95, 22)); 
        with Clip(c, CONCHA):
            c.drawPath(CONCHA, paint(T['dark'], .55, 26, stroke=44)); blob(c, 520, 730, 60, 110, T['sh'], .8, 34); blob(c, 505, 840, 60, 26, T['red'], .5, 20)
            c.drawPath(path('M446 676 C520 650 600 660 680 640'), paint(T['base'], .6, 13, stroke=22))
        blob(c, 628, 758, 48, 56, mix(T['dark'], '#180606', .6), .95, 15)
        c.drawPath(path('M722 640 C660 660 636 720 660 790 C680 836 716 850 730 850 Z'), paint(T['dark'], .35, 12)); c.drawPath(path('M730 640 C684 660 660 714 678 776 C692 820 724 836 740 836 Z'), paint(mix(T['base'], T['red'], .3), 1, 5)); blob(c, 700, 726, 13, 44, T['hi'], .7, 10)
        blob(c, 560, 910, 70, 24, T['hi'], .55, 15); blob(c, 505, 1080, 62, 74, T['hi'], .5, 28); blob(c, 600, 1130, 30, 60, T['deep'], .4, 20)
        blob(c, 640, 1010, 22, 80, T['deep'], .4, 16)

# ---- mouth ----------------------------------------------------------------
OPEN = path('M176 700 C250 520 420 470 540 484 C660 470 830 520 904 700 C850 940 690 1040 540 1040 C390 1040 230 940 176 700 Z')
TEETH = []
def _teeth():
    ws = [94, 80, 78, 64, 46]
    for s in (-1, 1):
        x = 0
        for i, w in enumerate(ws):
            cx = 540+s*(x+w/2); d = abs(cx-540)
            top = 538+d*d*.00062; h = [178, 160, 170, 134, 104][i]-d*.03
            TEETH.append((cx, top, w-5, h, 1, s*d*.018)); x += w
    ws = [66, 68, 74, 74, 56]
    for s in (-1, 1):
        x = 0
        for i, w in enumerate(ws):
            cx = 540+s*(x+w/2); d = abs(cx-540)
            bot = 980-d*d*.00105; h = [142, 144, 150, 128, 96][i]
            TEETH.append((cx, bot-h, w-4, h, 0, -s*d*.02)); x += w
_teeth()

def tooth(cx, y, w, h, up, _=0):
    a, b = cx-w/2, cx+w/2
    if up: return path(f'M{a+6} {y+20} C{a+10} {y-8} {b-10} {y-8} {b-6} {y+20} C{b+1} {y+h*.5} {b} {y+h*.8} {b-3} {y+h-14} C{b-8} {y+h+2} {a+8} {y+h+2} {a+3} {y+h-14} C{a} {y+h*.8} {a-1} {y+h*.5} {a+6} {y+20} Z')
    return path(f'M{a+3} {y+14} C{a+8} {y-3} {b-8} {y-3} {b-3} {y+14} C{b} {y+h*.4} {b-3} {y+h*.7} {b-8} {y+h-14} C{b-14} {y+h+6} {a+14} {y+h+6} {a+8} {y+h-14} C{a+3} {y+h*.7} {a} {y+h*.4} {a+3} {y+14} Z')

ALL_TEETH = skia.Path()
for q in TEETH: ALL_TEETH.addPath(tooth(*q))

def b_teeth(c, p):
    T = face.tones(p)
    c.drawPaint(paint(T['base'], shader=lin(200, 0, 900, 1440, [(0, mix(T['base'], T['hi'], .4), 1), (.5, T['base'], 1), (1, mix(T['base'], T['sh'], .7), 1)])))
    # nose above
    for s in (-1, 1):
        blob(c, 540+s*230, 330, 50, 130, T['sh'], .6, 50, rot=s*-30); blob(c, 540+s*98, 146, 40, 26, mix(T['dark'], '#200a08', .5), .9, 11, rot=s*-14); c.drawPath(path(f'M{540+s*150} 30 C{540+s*200} 80 {540+s*190} 160 {540+s*130} 178'), paint(T['deep'], .8, 12, stroke=20)); c.drawPath(path(f'M{540+s*30} 210 L{540+s*52} 380'), paint(T['deep'], .4, 18, stroke=26))
    blob(c, 540, 60, 90, 80, T['hi'], .5, 34); blob(c, 540, 186, 110, 18, T['deep'], .6, 14); blob(c, 540, 300, 20, 90, T['hi'], .35, 16)
    blob(c, 540, 1230, 230, 34, T['deep'], .7, 30); blob(c, 540, 1360, 180, 60, T['hi'], .4, 40)
    col = p['lip']
    lip = path('M112 700 C200 470 360 384 470 380 C510 378 520 402 540 402 C560 402 570 378 610 380 C720 384 880 470 968 700 C900 1010 720 1150 540 1150 C360 1150 180 1010 112 700 Z')
    c.drawPath(lip, paint(T['dark'], .4, 20)); c.drawPath(lip, paint(col, 1, 2, shader=lin(0, 380, 0, 1150, [(0, mix(col, T['deep'], .15), 1), (.3, mix(col, '#5a1a20', .3), 1), (.75, mix(col, '#ffffff', .1), 1), (1, mix(col, '#5a1a20', .3), 1)])))
    with Clip(c, lip):
        rnd = random.Random(2)
        for i in range(90):
            a = rnd.random()*math.tau; x, y = 540+math.cos(a)*400, 760+math.sin(a)*330
            c.drawLine(x, y, 540+math.cos(a)*460, 760+math.sin(a)*400, paint('#4a1218', .16, 2, stroke=4))
        c.drawPath(path('M330 1086 Q520 1134 700 1090'), paint('#ffffff', .5, 10, stroke=20)); c.drawPath(path('M300 470 Q400 408 480 410'), paint('#ffffff', .3, 9, stroke=14))
    c.drawPath(OPEN, paint('#4a1218', .8, 9, stroke=14)); c.drawPath(OPEN, paint('#2a0a0e'))
    with Clip(c, OPEN):
        c.drawPath(path('M100 470 L980 470 L980 660 C800 560 660 556 540 566 C420 556 280 560 100 660 Z'), paint('#d8837f', shader=lin(0, 480, 0, 650, [(0, '#a34e50', 1), (.6, '#e29a92', 1), (1, '#c97370', 1)])))
        blob(c, 540, 850, 190, 90, '#b9555b', 1, 14); blob(c, 540, 820, 120, 40, '#dc8584', .6, 24)
        c.drawPath(path('M100 860 C300 930 420 950 540 950 C660 950 780 930 980 860 L980 1100 L100 1100 Z'), paint('#d8837f', shader=lin(0, 900, 0, 1050, [(0, '#e29a92', 1), (1, '#9a4649', 1)])))
        for q in TEETH:
            t = tooth(*q); cx, y, w, h, up, _ = q; d = abs(cx-540)/400
            c.drawPath(t, paint('#3a0f12', .55, 5)); c.drawPath(t, paint('#fbf8f1', shader=lin(0, y, 0, y+h, [(0, mix('#efe2cb', '#8a6a5c', d*.6), 1), (.4, mix('#fffdf8', '#8a6a5c', d*.6), 1), (1, mix('#e9eef2', '#8a6a5c', d*.6), 1)])))
            with Clip(c, t): c.drawPath(t, paint('#a98b78', .5, 6, stroke=8)); blob(c, cx-w*.18, y+h*.45, w*.11, h*.22, '#ffffff', .9, 5)
        c.drawPath(OPEN, paint('#1a0406', .6, 24, stroke=50))

# ---- foot -----------------------------------------------------------------
TOES = [(352, 1170, 88, 128, 2), (504, 1192, 56, 104, 0), (614, 1164, 51, 94, -4), (710, 1118, 46, 84, -9), (794, 1052, 43, 72, -16)]
def capsule(x, y, rx, ry, rot):
    p = skia.Path(); p.addRoundRect(skia.Rect.MakeLTRB(-rx, -ry, rx, ry), rx, rx*1.05); m = skia.Matrix(); m.setTranslate(x, y); m.preRotate(rot); p.transform(m); return p
def nail(i, grow=0):
    x, y, rx, ry, rot = TOES[i]; nx, ny = rx*.62, rx*.70
    a = math.radians(rot); oy = ry-ny*1.15
    p = path(f'M{-nx} {-ny*.6} C{-nx*.9} {-ny*1.15} {nx*.9} {-ny*1.15} {nx} {-ny*.6} L{nx*.96} {ny*.7+grow} C{nx*.7} {ny*1.1+grow} {-nx*.7} {ny*1.1+grow} {-nx*.96} {ny*.7+grow} Z')
    m = skia.Matrix(); m.setTranslate(x-math.sin(a)*oy, y+math.cos(a)*oy); m.preRotate(rot); p.transform(m); return p
FOOT = path('M408 -20 L700 -20 C700 200 716 330 760 480 C810 650 850 800 838 960 C826 1040 780 1090 700 1110 C600 1140 420 1170 330 1150 C256 1130 250 1040 268 940 C300 760 390 640 404 460 C412 320 408 160 408 -20 Z')
FOOT_ALL = skia.Path(FOOT)
for t in TOES: FOOT_ALL.addPath(capsule(*t))
NAILS = skia.Path()
for i in range(5): NAILS.addPath(nail(i))

def b_feet(c, p):
    T = face.tones(p)
    c.drawPaint(paint('#cfe3e0', shader=lin(0, 0, 1080, 1440, [(0, '#e7ded2', 1), (1, '#d2bfae', 1)])))
    rnd = random.Random(1)      # soft towel
    for _ in range(9000): x, y = rnd.uniform(0, W), rnd.uniform(0, H); c.drawLine(x, y, x+rnd.uniform(-7, 7), y+rnd.uniform(4, 10), paint(rnd.choice(['#ffffff', '#b8a28d']), .22, .8, stroke=3))
    for y in (120, 1376): c.drawRect(skia.Rect.MakeLTRB(0, y-16, W, y+16), paint('#b45d45', .55, 3))
    c.save(); c.translate(26, 30); c.drawPath(FOOT_ALL, paint('#4a2a1c', .5, 34)); c.restore()
    c.drawPath(FOOT, paint(T['base'], shader=lin(250, 0, 860, 1100, [(0, mix(T['base'], T['hi'], .3), 1), (.5, T['base'], 1), (1, mix(T['base'], T['sh'], .7), 1)])))
    with Clip(c, FOOT):
        c.drawPath(FOOT, paint(T['deep'], .7, 34, stroke=70)); blob(c, 520, 560, 70, 330, T['hi'], .5, 50, rot=6)
        for x0, x1 in ((500, 380), (540, 505), (580, 612), (610, 700), (640, 780)): c.drawPath(path(f'M{x0} 500 Q{(x0+x1)/2} 760 {x1} 1060'), paint(T['hi'], .32, 12, stroke=18)); c.drawPath(path(f'M{x0+24} 520 Q{(x0+x1)/2+26} 760 {x1+34} 1050'), paint(T['sh'], .55, 13, stroke=16))
        blob(c, 420, 230, 50, 70, T['hi'], .5, 26); blob(c, 690, 250, 44, 66, T['hi'], .35, 26); blob(c, 300, 1010, 50, 100, T['red'], .4, 34)
    for i in reversed(range(5)):
        q = TOES[i]; t = capsule(*q); x, y, rx, ry, rot = q
        c.drawPath(t, paint(T['dark'], .4, 9)); c.drawPath(t, paint(T['base'], 1, 2, shader=rad(x-rx*.25, y, ry*1.5, [(0, mix(T['base'], T['hi'], .5), 1), (.5, T['base'], 1), (1, mix(T['base'], T['deep'], .8), 1)])))
        with Clip(c, t): blob(c, x, y+ry*.6, rx, ry*.5, T['red'], .4, 16); [c.drawPath(path(f'M{x-rx*.6} {y-ry*.2+k} Q{x} {y-ry*.2+k+9} {x+rx*.6} {y-ry*.2+k}'), paint(T['deep'], .6, 3, stroke=4)) for k in (-8, 6)]
        blob(c, x, y-ry*.86, rx*1.1, ry*.4, T['base'], 1, 14)
        n = nail(i); c.drawPath(n, paint(T['dark'], .6, 5)); c.drawPath(n, paint('#f1c3b4', shader=lin(x-rx, y, x+rx, y+ry, [(0, mix('#fbe0d6', T['base'], .25), 1), (.5, mix('#eeb6a6', T['base'], .3), 1), (1, mix('#d99a8a', T['base'], .3), 1)])))
        with Clip(c, n): blob(c, x-rx*.2, y+ry*.5, rx*.12, rx*.4, '#ffffff', .8, 5)

BASES = dict(ear=b_ear, teeth=b_teeth, feet=b_feet)

# ---- treatment layers (shared by all clients) -----------------------------
def face_region(inset=0):
    p = face.head(dict(jaw=198-inset, chin=74, len=-10-inset))
    hole = skia.Path()
    for s in (-1, 1): hole.addOval(skia.Rect.MakeLTRB(540+s*EX-90, EY-86, 540+s*EX+90, EY+44))
    hole.addOval(skia.Rect.MakeLTRB(540-108, MY-44, 540+108, MY+62))
    top = skia.Path(); top.addRect(skia.Rect.MakeLTRB(0, 0, W, 286))
    return skia.Op(skia.Op(p, hole, skia.PathOp.kDifference_PathOp), top, skia.PathOp.kDifference_PathOp)

def lip_region(g=0):
    w = 86+g; return path(f'M{540-w} {MY-4} C{540-w*.6} {MY-24-g} {540-w*.3} {MY-36-g} 540 {MY-24-g} C{540+w*.3} {MY-36-g} {540+w*.6} {MY-24-g} {540+w} {MY-4} C{540+w*.7} {MY+30+g} {540+w*.3} {MY+42+g} 540 {MY+42+g} C{540-w*.3} {MY+42+g} {540-w*.7} {MY+30+g} {540-w} {MY-4} Z')

def scatter(region, n, rnd):
    b = region.getBounds(); out = []
    while len(out) < n:
        x, y = rnd.uniform(b.left(), b.right()), rnd.uniform(b.top(), b.bottom())
        if region.contains(x, y): out.append((x, y))
    return out

def foam(c, region, n, r, seed=1, tint='#ffffff'):
    rnd = random.Random(seed); c.drawPath(region, paint('#8da5b2', .35, r*.6)); c.drawPath(region, paint(mix(tint, '#dfeaf0', .25), .93, r*.3))
    for x, y in scatter(region, n, rnd):
        q = r*rnd.uniform(.25, 1)
        c.drawCircle(x+q*.1, y+q*.18, q, paint('#7f9bab', .26, q*.16)); c.drawCircle(x, y, q*.95, paint(tint, .8, shader=rad(x-q*.3, y-q*.35, q*1.4, [(0, '#ffffff', 1), (.6, tint, .86), (1, '#b4cbd6', .75)]))); c.drawCircle(x-q*.32, y-q*.36, q*.2, paint('#ffffff', .95))

def cream(c, region, col, seed=1, k=1.0):
    c.drawPath(region, paint(mix(col, '#200a10', .7), .4, 9*k)); c.drawPath(region, paint(col, .97, 1.5*k))
    with Clip(c, region):
        rnd = random.Random(seed)
        for x, y in scatter(region, 130, rnd):
            a = rnd.uniform(-.7, .7); L = rnd.uniform(30, 90)*k; d = f'M{x-L} {y-math.sin(a)*L} Q{x} {y+rnd.uniform(-14, 14)*k} {x+L} {y+math.sin(a)*L}'
            c.save(); c.translate(0, 4*k); c.drawPath(path(d), paint(mix(col, '#200a10', .5), .22, 3*k, stroke=6*k)); c.restore(); c.drawPath(path(d), paint(mix(col, '#ffffff', .6), .34, 3*k, stroke=6*k))
        c.drawPath(region, paint(mix(col, '#ffffff', .7), .8, 4*k, stroke=9*k)); c.drawPath(region, paint(mix(col, '#200a10', .4), .5, 2*k, stroke=3*k))

def specks(c, region, n, r0, r1, cols, a, seed=1, blur=.8):
    rnd = random.Random(seed)
    for x, y in scatter(region, n, rnd): blob(c, x, y, rnd.uniform(r0, r1), rnd.uniform(r0, r1)*.7, rnd.choice(cols), a*rnd.uniform(.5, 1), blur, rot=rnd.uniform(0, 180))

NOSE = path('M500 640 C520 600 560 600 580 640 C600 680 610 730 580 738 L500 738 C470 730 480 680 500 640 Z')

def l_grime(c):
    r = face_region(8)
    with Clip(c, r):
        for x, y, a, b, q in ((400, 420, 90, 40, 10), (690, 640, 80, 60, -30), (390, 700, 70, 80, 20), (600, 900, 90, 34, 5), (560, 360, 100, 30, -8)): blob(c, x, y, a, b, '#5c4630', .36, 26, rot=q)
        specks(c, r, 260, 2, 7, ['#4a3522', '#6b5238', '#3b2a1e'], .5, 2, 1.5)
def l_dull(c): r = face_region(6); c.drawPath(r, paint('#7f7a70', .30, 22)); specks(c, r, 150, 5, 14, ['#e9e2d6', '#c7bcae'], .22, 3, 3)
def l_red(c):
    with Clip(c, face_region(6)):
        for x, y, a, b in ((396, 706, 84, 66), (686, 706, 84, 66), (540, 400, 110, 40), (540, 896, 60, 36)): blob(c, x, y, a, b, '#c6322f', .42, 24)
        specks(c, face_region(20), 180, 2, 6, ['#b3231f', '#d8534a'], .32, 4, 2)
def l_blackheads(c): specks(c, NOSE, 74, 1.6, 3.4, ['#22120c', '#3b2417'], .85, 5, .5); specks(c, NOSE, 40, 3, 5, ['#e8d9a8'], .4, 6, 1)
def l_circles(c):
    for s in (-1, 1):
        x = 540+s*(EX-2); blob(c, x, EY+46, 62, 21, '#4c2f5c', .52, 10, rot=s*4); blob(c, x-s*20, EY+38, 36, 12, '#2f1c40', .4, 7); c.drawPath(path(f'M{x-56} {EY+48} Q{x} {EY+78} {x+58} {EY+44}'), paint('#3a2146', .4, 4, stroke=6))
def l_smudge(c):
    rnd = random.Random(7)
    for s in (-1, 1):
        x = 540+s*EX
        for _ in range(16): blob(c, x+rnd.uniform(-64, 66), EY+30+rnd.uniform(-2, 26), rnd.uniform(8, 20), rnd.uniform(4, 10), '#17101a', rnd.uniform(.2, .5), 5, rot=rnd.uniform(-30, 30))
        for k in (-34, 6, 40): c.drawPath(path(f'M{x+k} {EY+30} Q{x+k+4} {EY+60} {x+k+rnd.uniform(-6, 6)} {EY+rnd.uniform(74, 108)}'), paint('#17101a', .5, 2.4, stroke=5))
        specks(c, oval(x, EY+40, 74, 26), 40, 1.5, 4, ['#e9d8a8', '#17101a'], .75, 8+s, .5)
def l_chapped(c):
    r = lip_region(-5); rnd = random.Random(9)
    with Clip(c, r):
        c.drawPath(r, paint('#efe0d4', .34, 6))
        for x, y in scatter(r, 70, rnd): c.drawPath(path(f'M{x} {y-5} L{x+rnd.uniform(-3, 3)} {y} L{x+rnd.uniform(-3, 3)} {y+rnd.uniform(4, 9)}'), paint(rnd.choice(['#6b1f22', '#8a2c2c', '#fff3e8']), .6, .4, stroke=1.4))
def l_lipscrub(c):
    r = lip_region(8); cream(c, r, '#e9c79a', 3, .3); rnd = random.Random(4)
    for x, y in scatter(r, 420, rnd): q = rnd.uniform(.8, 2.4); c.drawCircle(x+.4, y+.7, q, paint('#7a4a22', .5, .4)); c.drawCircle(x, y, q, paint(rnd.choice(['#fff8ea', '#f1d9ab', '#d19a5c']), .95))
def l_gloss(c):
    r = lip_region(-6)
    with Clip(c, r): c.drawPath(r, paint('#ffd9d2', .16)); c.drawPath(path(f'M490 {MY+20} Q530 {MY+28} 580 {MY+19}'), paint('#ffffff', .85, 2.5, stroke=6)); c.drawPath(path(f'M500 {MY-19} Q512 {MY-24} 526 {MY-18}'), paint('#ffffff', .7, 1.6, stroke=3)); specks(c, r, 60, .5, 1.4, ['#ffffff'], .7, 3, .2)
def l_foam(c): foam(c, face_region(), 1500, 24, 1)
def l_clay(c): cream(c, face_region(2), '#7d9c8c', 2)
def l_glow(c):
    for x, y, a, b, q in ((370, 660, 46, 26, 24), (710, 660, 46, 26, -24), (528, 372, 90, 34, 0), (538, 650, 8, 50, 0), (540, 902, 26, 14, 0)): blob(c, x, y, a, b, '#fff6e4', .34, 14, rot=q)
def l_dew(c):
    rnd = random.Random(3)
    for x, y in scatter(face_region(10), 150, rnd): q = rnd.uniform(2, 6); c.drawCircle(x, y+1, q, paint('#6b4334', .3, 1)); c.drawCircle(x, y, q, paint('#ffffff', .35)); c.drawCircle(x-q*.3, y-q*.3, q*.35, paint('#ffffff', .95))

def l_eargrime(c):
    for x, y, a, b, q in ((420, 470, 30, 100, 20), (500, 800, 70, 40, 30), (440, 700, 24, 90, 0), (560, 610, 80, 18, -6), (500, 1130, 60, 26, 0)): blob(c, x, y, a, b, '#7a5320', .5, 14, rot=q)
    specks(c, skia.Op(EAR, path('M720 0 L1080 0 L1080 1440 L720 1440 Z'), skia.PathOp.kDifference_PathOp), 200, 3, 9, ['#8a5f24', '#c99a45', '#5d3d18'], .6, 4, 1.4)
def l_bubbles(c): foam(c, CONCHA, 330, 24, 5, '#f1f9fb')
def l_yellow(c):
    with Clip(c, OPEN):
        c.drawPath(ALL_TEETH, paint('#d9a93a', .62, 2, mode=BM.kSrcOver))
        for q in TEETH: cx, y, w, h, up, _ = q; blob(c, cx, y+(10 if up else h-14), w*.5, 26, '#8a5a18', .5, 10)
def l_tartar(c):
    rnd = random.Random(6)
    with Clip(c, OPEN):
        for q in TEETH:
            cx, y, w, h, up, _ = q; yy = y+(24 if up else h-24)
            for _k in range(26): x = cx+rnd.uniform(-w*.44, w*.44); v = yy+rnd.uniform(-20, 20); r = rnd.uniform(4, 11); c.drawCircle(x+1, v+2, r, paint('#3a220c', .45, 2)); c.drawCircle(x, v, r, paint(rnd.choice(['#b98b3c', '#d9b566', '#8c6426']), .95, .8)); c.drawCircle(x-r*.3, v-r*.3, r*.28, paint('#fff3cf', .6, .6))
def l_toothfoam(c):
    with Clip(c, OPEN): foam(c, ALL_TEETH, 1100, 22, 8, '#eefaf7')
def l_feetgrime(c):
    with Clip(c, FOOT_ALL):
        for x, y, a, b in ((330, 980, 80, 110), (780, 900, 60, 130), (560, 1080, 200, 40), (520, 420, 90, 120), (600, 760, 70, 120)): blob(c, x, y, a, b, '#54402b', .42, 32)
        specks(c, FOOT_ALL, 420, 3, 10, ['#4a3522', '#6b5238', '#8a7355'], .55, 7, 1.6)
def l_callus(c):
    rnd = random.Random(8); r = skia.Path(); 
    for x, y, a, b in ((322, 1040, 58, 90), (790, 960, 44, 90), (350, 1130, 74, 44), (560, 930, 100, 46)): r.addOval(skia.Rect.MakeLTRB(x-a, y-b, x+a, y+b))
    with Clip(c, FOOT_ALL):
        c.drawPath(r, paint('#efdcb8', .8, 12))
        for x, y in scatter(r, 260, rnd): L = rnd.uniform(8, 24); c.drawPath(path(f'M{x-L} {y} Q{x} {y+rnd.uniform(-9, 9)} {x+L} {y+rnd.uniform(-6, 6)}'), paint(rnd.choice(['#8f6f46', '#fff6e2']), .5, .7, stroke=2.6))
def l_footfoam(c): foam(c, FOOT_ALL, 1700, 34, 9)
def l_roughnail(c):
    rnd = random.Random(10)
    with Clip(c, NAILS):
        c.drawPath(NAILS, paint('#d8bd84', .72, 2))
        for x, y in scatter(NAILS, 260, rnd): c.drawLine(x, y-9, x+rnd.uniform(-4, 4), y+9, paint(rnd.choice(['#8a6a36', '#fff1cf']), .5, .6, stroke=2.4))
def l_polish(c):
    c.drawPath(NAILS, paint('#4a0f14', .5, 4)); c.drawPath(NAILS, paint('#c04a3c'))
    for i in range(5):
        n = nail(i); b = n.getBounds()
        with Clip(c, n): c.drawPath(n, paint('#6e1a18', .6, 7, stroke=10)); blob(c, b.centerX()-b.width()*.2, b.centerY(), b.width()*.09, b.height()*.3, '#ffffff', .85, 3)

# name -> (painter, native stage). Portrait stages are also rendered for "face".
LAYERS = dict(grime=(l_grime, 'face'), dull=(l_dull, 'face'), redness=(l_red, 'face'), blackheads=(l_blackheads, 'face'), foam=(l_foam, 'face'), clay=(l_clay, 'face'), glow=(l_glow, 'face'), dew=(l_dew, 'face'),
    circles=(l_circles, 'eyes'), smudge=(l_smudge, 'eyes'), chapped=(l_chapped, 'lips'), lipscrub=(l_lipscrub, 'lips'), gloss=(l_gloss, 'lips'),
    eargrime=(l_eargrime, 'ear'), bubbles=(l_bubbles, 'ear'), yellow=(l_yellow, 'teeth'), tartar=(l_tartar, 'teeth'), toothfoam=(l_toothfoam, 'teeth'),
    feetgrime=(l_feetgrime, 'feet'), callus=(l_callus, 'feet'), footfoam=(l_footfoam, 'feet'), roughnail=(l_roughnail, 'feet'), polish=(l_polish, 'feet'))

# ---- target sprites (240x240, centred) and their positions ----------------
def t_pimple(c):
    blob(c, 0, 0, 74, 70, '#c2322c', .55, 18); blob(c, 0, 0, 44, 42, '#cf4a40', .95, 8); c.drawCircle(0, -2, 22, paint('#fff3cf', 1, 2, shader=rad(-6, -9, 28, [(0, '#fffdf2', 1), (.6, '#f8e6b2', 1), (1, '#d79a72', 1)]))); c.drawCircle(-8, -10, 5, paint('#ffffff', .95, 1))
def t_wax(c):
    rnd = random.Random(3); p = smooth([(math.cos(i*math.tau/11)*rnd.uniform(50, 84), math.sin(i*math.tau/11)*rnd.uniform(44, 70)) for i in range(11)])
    c.drawPath(p, paint('#2c1505', .5, 10)); c.drawPath(p, paint('#c98a2c', shader=rad(-24, -26, 120, [(0, '#f7d684', 1), (.5, '#cf8f30', 1), (1, '#75430f', 1)])))
    with Clip(c, p): [blob(c, x, y, 15, 9, '#ffeeb8' if i % 2 else '#7a470f', .5, 4) for i, (x, y) in enumerate(scatter(p, 12, rnd))]
def t_leaf(c):
    p = path('M-86 20 C-60 -60 30 -76 88 -30 C60 50 -20 74 -86 20 Z'); c.drawPath(p, paint('#0f200a', .5, 8)); c.drawPath(p, paint('#5d8f3a', shader=lin(-80, -60, 80, 60, [(0, '#a3c765', 1), (1, '#386322', 1)]))); c.drawPath(path('M-80 18 Q0 -10 80 -28'), paint('#d8e8a4', .8, 1, stroke=5)); [c.drawPath(path(f'M{x} {4-x*.22} l0 0 L{x+20} {-28-x*.22}'.replace(' l0 0', '')), paint('#d8e8a4', .5, 1, stroke=3)) for x in (-40, -6, 28)]
def t_seed(c): blob(c, 3, 8, 52, 36, '#200c04', .5, 9); c.drawOval(skia.Rect.MakeLTRB(-52, -36, 52, 36), paint('#7a4420', shader=rad(-18, -16, 80, [(0, '#e3a869', 1), (.5, '#8b4f25', 1), (1, '#42200c', 1)])))
def t_flake(c):
    p = path('M-90 -10 C-70 -44 -20 -30 10 -40 C50 -50 84 -30 92 4 C60 40 20 24 -16 36 C-50 44 -86 26 -90 -10 Z'); c.drawPath(p, paint('#4a1414', .5, 7)); c.drawPath(p, paint('#f0d3c4', .95, shader=lin(-90, -40, 90, 40, [(0, '#fff3ea', 1), (.5, '#ecc6b4', 1), (1, '#d39c8a', 1)]))); c.drawPath(p, paint('#ffffff', .7, 1, stroke=3))
def t_brow(c): c.drawPath(path('M-12 74 Q-34 0 22 -74 Q-14 0 -4 76 Z'), paint('#1d110d', .95, .6)); blob(c, -8, 78, 7, 5, '#a8483c', .5, 3)
def t_strip(c):
    c.save(); c.scale(.72, .72); b = [(-140, 34), (-70, -22), (20, -34), (100, -10), (150, 30)]; q = hair.resample(b, 34); rnd = random.Random(4)
    for x, y in q: L = rnd.uniform(40, 78); a = -math.pi/2+(x/150)*.8+rnd.uniform(-.35, .35); c.drawPath(path(f'M{x-3} {y} Q{x+math.cos(a)*L*.5+8} {y+math.sin(a)*L*.5} {x+math.cos(a)*L} {y+math.sin(a)*L} Q{x+math.cos(a)*L*.5} {y+math.sin(a)*L*.5} {x+3} {y} Z'), paint('#150b0c'))
    p = smooth(q, False); c.drawPath(p, paint('#150b0c', stroke=9)); [c.drawCircle(x, y+4, rnd.uniform(2, 6), paint('#efe6cf', .8, 1)) for x, y in q[::3]]; c.restore()
def t_nailtip(c):
    p = path('M-78 -36 L78 -36 C80 0 74 34 50 50 L28 38 L6 58 L-18 40 L-44 54 C-70 36 -80 4 -78 -36 Z'); c.drawPath(p, paint('#2c1a0a', .45, 7)); c.drawPath(p, paint('#e9d39c', shader=lin(0, -40, 0, 56, [(0, '#f7ebc9', 1), (1, '#bf9a52', 1)]))); [c.drawLine(x, -30, x+rnd, 34, paint('#8a6a30', .4, 1, stroke=3)) for x, rnd in ((-50, 4), (-16, -3), (22, 3), (54, -4))]
def t_gem(c):
    import wear; blob(c, 4, 12, 54, 50, '#200808', .45, 12); c.save(); c.scale(5, 5); wear.gem(c, 0, 0, 9, '#8fd3e8'); c.restore()
def t_ring(c):
    import wear; r = skia.Rect.MakeLTRB(-62, -70, 62, 82); c.drawOval(r, paint('#200808', .4, 8, stroke=20)); c.drawOval(r, paint('#d9a848', stroke=17, shader=wear.metal(0, 0, 80)))
TARGETS = dict(pimple=t_pimple, wax=t_wax, leaf=t_leaf, seed=t_seed, flake=t_flake, brow=t_brow, strip=t_strip, nailtip=t_nailtip, gem=t_gem, ring=t_ring)

def _nailtips():
    out = []
    for i, (x, y, rx, ry, rot) in enumerate(TOES):
        a = math.radians(rot); oy = ry+rx*.1
        out.append(['nailtip', x-math.sin(a)*oy, y+math.cos(a)*oy, rx*.62/78, rot])
    return out
# [sprite, x, y, scale, rotation]; eyes/lips/face use portrait coordinates
SPOTS = dict(
    pimples=['face', [['pimple', 452, 392, .30, 0], ['pimple', 640, 420, .24, 0], ['pimple', 384, 690, .32, 0], ['pimple', 702, 726, .30, 0], ['pimple', 612, 894, .28, 0], ['pimple', 668, 660, .2, 0]]],
    strips=['eyes', [['strip', 540-EX, 524, .72, 0, 1], ['strip', 540+EX, 524, .72, 0]]],
    strays=['eyes', [['brow', 520, 492, .17, 10], ['brow', 548, 478, .19, -14], ['brow', 566, 500, .16, 20], ['brow', 468, 512, .15, -30], ['brow', 618, 510, .15, 34], ['brow', 392, 506, .15, -50], ['brow', 690, 506, .15, 52]]],
    flakes=['lips', [['flake', 496, 790, .20, -8], ['flake', 584, 792, .19, 12], ['flake', 508, 828, .22, 6], ['flake', 572, 830, .21, -10]]],
    wax=['ear', [['wax', 610, 770, 1.0, 0], ['wax', 520, 810, .8, 70], ['wax', 500, 640, .62, 140], ['wax', 384, 560, .56, 20], ['wax', 410, 780, .5, 220]]],
    jewels=['ear', [['gem', 480, 1090, .72, 0], ['ring', 352, 930, .62, 24], ['gem', 288, 590, .5, 0], ['ring', 430, 262, .56, -20]]],
    food=['teeth', [['leaf', 494, 700, .5, 20], ['seed', 640, 690, .42, -30], ['leaf', 352, 640, .42, 100], ['seed', 470, 900, .4, 40], ['leaf', 640, 880, .46, -60]]],
    nailtips=['feet', _nailtips()])

# ---- tools: 420x420, tip at (60,60), handle to the lower right ------------
def steel(x0, x1): return lin(0, x0, 0, x1, [(0, '#8c949c', 1), (.3, '#ffffff', 1), (.6, '#aab2ba', 1), (1, '#636b74', 1)])
def handle(c, x0, x1, w, col):
    r = skia.Rect.MakeLTRB(x0, -w, x1, w); c.drawRoundRect(r, w, w, paint(col, shader=lin(0, -w, 0, w, [(0, mix(col, '#20060a', .25), 1), (.3, mix(col, '#ffffff', .6), 1), (.55, col, 1), (1, mix(col, '#20060a', .5), 1)])))
def ferrule(c, x0, x1, w): c.drawRoundRect(skia.Rect.MakeLTRB(x0, -w, x1, w), 4, 4, paint('#d9a848', shader=lin(0, -w, 0, w, [(0, '#a56a1f', 1), (.3, '#fff1c0', 1), (.6, '#d9a848', 1), (1, '#7c4a12', 1)])))
def bristles(c, x0, x1, w0, w1, col, seed=1, n=170):
    rnd = random.Random(seed)
    for _ in range(n): t = rnd.uniform(-1, 1); c.drawPath(path(f'M{x1} {t*w1} Q{(x0+x1)/2} {t*(w0+w1)*.56} {x0+abs(t)**2*26} {t*w0*.8}'), paint(mix(col, rnd.choice(['#ffffff', '#20060a']), rnd.uniform(0, .45)), .95, stroke=3.4))
def tool_brush(col, br, w=44): return lambda c: (bristles(c, 0, 110, w*.8, w*.62, br), ferrule(c, 104, 160, w*.62), handle(c, 154, 470, w*.46, col))
def tool_nozzle(c):
    handle(c, 60, 470, 36, '#5f9aa6'); ferrule(c, 34, 74, 25); c.drawRoundRect(skia.Rect.MakeLTRB(0, -15, 44, 15), 6, 6, paint('#eef3f5', shader=steel(-15, 15)))
def tool_tweezers(c):
    for s in (-1, 1): p = path(f'M0 {s*3} C120 {s*30} 260 {s*34} 460 {s*6} L460 {s*16} C260 {s*52} 120 {s*46} 0 {s*8} Z'); c.drawPath(p, paint('#c65b45', shader=lin(0, -40, 0, 40, [(0, '#f0a78e', 1), (.5, '#c65b45', 1), (1, '#7c2f20', 1)])))
    c.drawPath(path('M0 4 L70 24'), paint('#e8edf0', stroke=7)); c.drawPath(path('M0 -4 L70 -24'), paint('#c4ccd2', stroke=7))
def tool_loop(c): handle(c, 130, 470, 17, '#7a2d4b'); c.drawLine(50, 0, 140, 0, paint('#c4ccd2', stroke=13)); c.drawOval(skia.Rect.MakeLTRB(-6, -24, 62, 24), paint('#d5dbe0', stroke=10, shader=steel(-24, 24)))
def tool_swab(c): handle(c, 60, 480, 10, '#e9cfa4'); c.drawOval(skia.Rect.MakeLTRB(-12, -28, 110, 28), paint('#ffffff', shader=lin(0, -28, 0, 28, [(0, '#e7e2dc', 1), (.35, '#ffffff', 1), (1, '#c9bfb6', 1)])))
def tool_dropper(c): handle(c, 0, 210, 12, '#e8eef0'); c.drawRoundRect(skia.Rect.MakeLTRB(16, -8, 180, 8), 8, 8, paint('#e6a24c', .8)); ferrule(c, 200, 262, 30); handle(c, 254, 420, 34, '#5d2540'); c.drawCircle(-4, 0, 10, paint('#e6a24c', .95))
def tool_roller(c):
    c.drawPath(path('M40 0 C120 -64 130 0 190 0'), paint('#d9a848', stroke=10)); handle(c, 180, 470, 22, '#8fb7a4'); c.save(); c.rotate(-60); c.drawOval(skia.Rect.MakeLTRB(-66, -34, 66, 34), paint('#8fb7a4', shader=rad(-18, -14, 90, [(0, '#f0fbf4', 1), (.5, '#9cc4b0', 1), (1, '#4f7d69', 1)]))); c.restore()
def tool_pad(c): c.drawCircle(70, 4, 92, paint('#3a1a10', .35, 9)); c.drawCircle(66, 0, 90, paint('#fbf6ef', shader=rad(40, -30, 130, [(0, '#ffffff', 1), (.7, '#f3eae0', 1), (1, '#cbb9a8', 1)]))); c.drawCircle(66, 0, 72, paint('#d5c4b3', .7, 1.5, stroke=4)); [c.drawLine(66+math.cos(a)*20, math.sin(a)*20, 66+math.cos(a)*66, math.sin(a)*66, paint('#d5c4b3', .5, 1.5, stroke=3)) for a in [i*math.pi/4 for i in range(8)]]
def tool_balm(c): c.drawPath(path('M0 -8 L70 -30 L70 30 L0 26 C-10 16 -10 0 0 -8 Z'), paint('#e08a86', shader=lin(0, -30, 0, 30, [(0, '#f7c1b6', 1), (.5, '#dd827c', 1), (1, '#a04a4a', 1)]))); ferrule(c, 66, 150, 34); handle(c, 146, 400, 38, '#5d2540')
def tool_tooth(c): handle(c, 100, 480, 17, '#3f8f8a'); c.drawRoundRect(skia.Rect.MakeLTRB(-20, -14, 130, 14), 13, 13, paint('#3f8f8a')); [c.drawRoundRect(skia.Rect.MakeLTRB(-12+i*17, -46, 1+i*17, -10), 4, 4, paint(['#ffffff', '#f0a78e'][i % 2], shader=lin(0, -46, 0, -8, [(0, '#ffffff', 1), (1, ['#c9dde0', '#e58c70'][i % 2], 1)]))) for i in range(7)]
def tool_scaler(c): c.drawPath(path('M0 0 C30 -50 70 -26 90 0 L190 0'), paint('#dfe5e9', stroke=9)); handle(c, 170, 480, 19, '#c4ccd2'); [c.drawLine(x, -18, x, 18, paint('#5a636b', .6, stroke=3)) for x in range(210, 330, 12)]
def tool_light(c): c.drawRoundRect(skia.Rect.MakeLTRB(-16, -40, 96, 40), 24, 24, paint('#f7fbff')); c.drawRoundRect(skia.Rect.MakeLTRB(-4, -28, 84, 28), 18, 18, paint('#7db8ff', 1, 3)); c.drawRoundRect(skia.Rect.MakeLTRB(8, -16, 70, 14), 12, 12, paint('#e4f2ff', 1, 4)); handle(c, 88, 460, 28, '#eef0f4')
def tool_pumice(c):
    p = smooth([(-30, -20), (20, -78), (130, -86), (210, -30), (196, 60), (90, 92), (0, 66)]); c.drawPath(p, paint('#2c1a10', .4, 9)); c.drawPath(p, paint('#a79a90', shader=rad(60, -40, 210, [(0, '#dcd2c8', 1), (1, '#7c6f66', 1)]))); specks(c, p, 120, 3, 8, ['#5f544c', '#efe7de'], .6, 3, 1)
def tool_file(c): c.drawRoundRect(skia.Rect.MakeLTRB(-10, -24, 460, 24), 24, 24, paint('#2c1a10', .3, 6)); c.drawRoundRect(skia.Rect.MakeLTRB(-10, -24, 460, 20), 22, 22, paint('#d9788c', shader=lin(0, -24, 0, 22, [(0, '#f1a9b5', 1), (1, '#b1546b', 1)]))); r = skia.Path(); r.addRoundRect(skia.Rect.MakeLTRB(-10, -24, 460, 20), 22, 22); specks(c, r, 600, 1, 2, ['#ffffff', '#7a2d4b'], .5, 2, .2)
def tool_clip(c):
    for s in (-1, 1): c.drawPath(path(f'M0 {s*4} C40 {s*36} 90 {s*32} 150 {s*22} L460 {s*30} L460 {s*48} L140 {s*44} C80 {s*56} 20 {s*44} 0 {s*4} Z'), paint('#c4ccd2', shader=lin(0, -56, 0, 56, [(0, '#8c949c', 1), (.3, '#ffffff', 1), (.6, '#aab2ba', 1), (1, '#636b74', 1)])))
    c.drawCircle(150, 0, 15, paint('#d9a848', shader=lin(0, -15, 0, 15, [(0, '#fff1c0', 1), (1, '#a56a1f', 1)])))
def tool_polish(c): bristles(c, 0, 90, 13, 9, '#c04a3c', 2, 60); c.drawLine(86, 0, 170, 0, paint('#2a1418', stroke=9)); handle(c, 160, 440, 34, '#2a1418')
def tool_steam(c): handle(c, 90, 470, 40, '#e8b7a0'); c.drawPath(path('M0 -44 L110 -34 L110 34 L0 44 Z'), paint('#f7efe6', shader=lin(0, -44, 0, 44, [(0, '#cbb9a8', 1), (.35, '#ffffff', 1), (1, '#a89686', 1)]))); c.drawOval(skia.Rect.MakeLTRB(-13, -44, 13, 44), paint('#7c685a'))
TOOLS = dict(foambrush=tool_brush('#c65b45', '#f7e6d3', 60), nozzle=tool_nozzle, steamer=tool_steam, loop=tool_loop, porebrush=tool_brush('#8fb7a4', '#f3f0ea', 36), maskbrush=tool_brush('#5d2540', '#7d9c8c', 48), tweezers=tool_tweezers, dropper=tool_dropper, swab=tool_swab, roller=tool_roller,
    spoon=tool_brush('#d9a848', '#e9c79a', 26), pad=tool_pad, balm=tool_balm, toothbrush=tool_tooth, scaler=tool_scaler, light=tool_light, footbrush=tool_brush('#b98a5c', '#f0dfc4', 74), pumice=tool_pumice, file=tool_file, clipper=tool_clip, polish=tool_polish)

# ---- makeup, per client ---------------------------------------------------
def m_lip(c, p):
    up, lo = face.lips(p); w, u, l = p['mouth'], p['ulip'], p['llip']
    c.drawPath(up, paint('#c4c4c4', .92, 1)); c.drawPath(lo, paint('#e6e6e6', .92, 1))
    with Clip(c, up): blob(c, 540, MY+4, w, 9, '#3c3c3c', .6, 6)
    with Clip(c, lo): blob(c, 540, MY+l, w*.8, 10, '#5a5a5a', .5, 7); blob(c, 522, MY+l*.48, w*.34, l*.15, '#ffffff', .9, 4)
    c.drawPath(path(f'M{540-w} {MY-7} C{540-w*.6} {MY+3} {540-w*.3} {MY-1} 540 {MY+5} C{540+w*.3} {MY-1} {540+w*.6} {MY+3} {540+w} {MY-7}'), paint('#141414', .75, 1.1, stroke=3.2))
def m_shadow(c, p):
    for s in (-1, 1):
        E = face.eye(p, s); c.save(); c.clipPath(E, skia.ClipOp.kDifference, True)
        c.drawPath(face.lid(p, s), paint('#ffffff', .62, 7)); c.drawPath(face.lid(p, s, .45), paint('#ffffff', .6, 5)); blob(c, 540+s*(EX+58), EY-22, 26, 16, '#c8c8c8', .5, 9, rot=s*-30); c.restore()
def m_lashbase(c, p):
    """The client's own lashes, redrawn above tinted shadow."""
    for s in (-1, 1): face.lashline(c, p, s, 3.2, '#241311', .9); face.lashes(c, p, s, 46, 13+p['lash'], '#1d0f0d', .9, seed=s+5)
def m_blush(c, p):
    for s in (-1, 1): blob(c, 540+s*166, 692, 66, 34, '#ffffff', .5, 21, rot=s*-24); blob(c, 540+s*158, 696, 34, 18, '#ffffff', .22, 14, rot=s*-24)
def _wing(c, p, s, L, up, w):
    t = p['tilt']; X = lambda v: 540+s*(EX+v); c.drawPath(path(f'M{X(38)} {EY-p["eyeh"]*.84-t} Q{X(66)} {EY-10-t} {X(66+L)} {EY-t-up} Q{X(76)} {EY+1-t} {X(62)} {EY+3-t} Z'), paint('#120a0c', .97, .5))
def liner(kind):
    def d(c, p):
        for s in (-1, 1):
            if kind == 'soft': face.lashline(c, p, s, 9, '#2a1512', .55); blob(c, 540+s*(EX+62), EY-4, 16, 8, '#2a1512', .5, 5); continue
            face.lashline(c, p, s, dict(classic=6, wing=7, bold=11, double=6, graphic=6)[kind], '#120a0c', .97)
            if kind in ('wing', 'double'): _wing(c, p, s, 30, 24, 6)
            if kind == 'bold': _wing(c, p, s, 40, 30, 9)
            X = lambda v: 540+s*(EX+v); t = p['tilt']; h = p['eyeh']
            if kind == 'double': c.drawPath(path(f'M{X(58)} {EY+12-t} Q{X(78)} {EY+8-t} {X(94)} {EY-4-t}'), paint('#120a0c', .95, .5, stroke=4))
            if kind == 'graphic': c.drawPath(path(f'M{X(-30)} {EY-h-20} C{X(10)} {EY-h-36} {X(60)} {EY-h-18} {X(98)} {EY-28-t}'), paint('#120a0c', .95, .5, stroke=5)); c.drawPath(path(f'M{X(60)} {EY-2-t} L{X(98)} {EY-28-t}'), paint('#120a0c', .95, .5, stroke=5))
    return d
def lash(n, L, **k):
    def d(c, p):
        for s in (-1, 1): face.lashes(c, p, s, n, L, '#0e0708', .96, seed=s+9, **k)
    return d
LINERS = {k: liner(k) for k in ('classic', 'wing', 'bold', 'double', 'graphic', 'soft')}
LASHES = dict(natural=lash(44, 27), volume=lash(74, 32, width=2.6), cat=lash(50, 34, shape=lambda q: .35+1.0*q*q), doll=lash(44, 36, shape=lambda q: .55+.6*math.sin(math.pi*q)), wispy=lash(46, 26, spike=5), glam=lash(80, 43, width=3))
