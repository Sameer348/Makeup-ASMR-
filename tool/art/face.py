"""Face, eyes, lips and neck. `p` is a client dict from clients.py."""
from common import *

EY, EX, MY = 566, 122, 806        # eye line, eye offset, mouth line


def tones(p):
    s = p['skin']
    return dict(base=s, sh=mix(s, p['shade'], .62), deep=mix(s, p['shade'], .9), dark=mix(p['shade'], '#1a0806', .45),
                hi=mix(s, '#fff1df', .62), red=mix(s, '#c23b33', .42))


def head(p):
    jw, cw, ch = p['jaw'], p['chin'], p['len']
    s = ''
    return path(f'M540 196 C702 196 804 306 804 478 C804 602 {540+jw+26} 700 {540+jw} 784 C{540+jw-34} 878 {540+cw} {948+ch} 540 {948+ch}'
                f' C{540-cw} {948+ch} {540-jw+34} 878 {540-jw} 784 C{540-jw-26} 700 276 602 276 478 C276 306 378 196 540 196 Z')


def ear(side):
    x = lambda v: 540 + side * v
    return path(f'M{x(250)} 560 C{x(262)} 520 {x(316)} 520 {x(312)} 584 C{x(310)} 630 {x(292)} 640 {x(286)} 672 C{x(280)} 706 {x(252)} 700 {x(246)} 668 Z')


def body():
    return path('M446 860 L446 1010 C442 1072 380 1092 292 1118 C170 1154 92 1206 60 1330 L40 1450 L1040 1450 L1020 1330 C988 1206 910 1154 788 1118 C700 1092 638 1072 634 1010 L634 860 Z')


def eye(p, side):
    """Open-eye outline; side -1 is the viewer's left."""
    h, t = p['eyeh'], p['tilt']
    X = lambda v: 540 + side * (EX + v)
    return path(f'M{X(-60)} {EY+10} C{X(-42)} {EY-h*.62} {X(-20)} {EY-h} {X(6)} {EY-h} C{X(34)} {EY-h} {X(52)} {EY-h*.5-t} {X(66)} {EY-t}'
                f' C{X(50)} {EY+16-t*.4} {X(28)} {EY+24} {X(2)} {EY+24} C{X(-24)} {EY+24} {X(-44)} {EY+18} {X(-60)} {EY+10} Z')


def lid(p, side, grow=1.0):
    """Area between lash line and brow, for shadow."""
    h, t = p['eyeh'], p['tilt']
    X = lambda v: 540 + side * (EX + v)
    g = grow
    return path(f'M{X(-60)} {EY+8} C{X(-44)} {EY-h*.62} {X(-20)} {EY-h} {X(6)} {EY-h} C{X(34)} {EY-h} {X(52)} {EY-h*.5-t} {X(68)} {EY-t}'
                f' C{X(92)} {EY-22*g-t} {X(78)} {EY-h-30*g} {X(20)} {EY-h-34*g} C{X(-24)} {EY-h-32*g} {X(-58)} {EY-24*g} {X(-60)} {EY+8} Z')


def upper_line(p, side):
    h, t = p['eyeh'], p['tilt']
    X = lambda v: 540 + side * (EX + v)
    return [((X(-60), EY+10), (X(-42), EY-h*.62), (X(-20), EY-h), (X(6), EY-h)),
            ((X(6), EY-h), (X(34), EY-h), (X(52), EY-h*.5-t), (X(66), EY-t))]


def lips(p):
    w, u, l = p['mouth'], p['ulip'], p['llip']
    Y = MY - 7
    up = path(f'M{540-w} {Y} C{540-w*.62} {MY-u*.55} {540-w*.34} {MY-u*1.12} {540-w*.17} {MY-u} C{540-w*.08} {MY-u*.92} 532 {MY-u*.72} 540 {MY-u*.72}'
              f' C548 {MY-u*.72} {540+w*.08} {MY-u*.92} {540+w*.17} {MY-u} C{540+w*.34} {MY-u*1.12} {540+w*.62} {MY-u*.55} {540+w} {Y}'
              f' C{540+w*.6} {MY+3} {540+w*.3} {MY-1} 540 {MY+5} C{540-w*.3} {MY-1} {540-w*.6} {MY+3} {540-w} {Y} Z')
    lo = path(f'M{540-w} {Y} C{540-w*.6} {MY+3} {540-w*.3} {MY-1} 540 {MY+5} C{540+w*.3} {MY-1} {540+w*.6} {MY+3} {540+w} {Y}'
              f' C{540+w*.72} {MY+l*.72} {540+w*.36} {MY+l} 540 {MY+l} C{540-w*.36} {MY+l} {540-w*.72} {MY+l*.72} {540-w} {Y} Z')
    return up, lo


def brow_hairs(p, side, rnd, n=150, spread=1.0):
    """Yields (start, control, end) for each brow hair."""
    th, arch = p['brow'], p['arch']
    for i in range(n):
        t = rnd.random()
        x = -66 + 150 * t
        cy = EY - p['eyeh'] - 50 - arch * math.sin(min(1, t * 1.35) * math.pi * .5) * (1 if t < .74 else 1 - (t-.74) * 2.6)
        half = th * (.55 + .5 * math.sin(math.pi * min(1, t+.18))) * (1 - max(0, t-.55) * 1.7)
        v = rnd.uniform(-1, 1)
        y = cy + v * half * .5 * spread
        ang = math.radians(-74 + 72 * t + v * 20)
        L = rnd.uniform(13, 22) * (.8 + th / 60)
        X = lambda q: 540 + side * (EX + q)
        ex, ey = x + math.cos(ang) * L, y + math.sin(ang) * L * .8
        yield (X(x), y), (X((x+ex)/2 + 1), (y+ey)/2 - 3), (X(ex), ey)


def hair_stroke(c, s, m, e, color, a, w):
    c.drawPath(path(f'M{s[0]:.1f} {s[1]:.1f} Q{m[0]:.1f} {m[1]:.1f} {e[0]:.1f} {e[1]:.1f}'), paint(color, a, stroke=w))


def draw_eye(c, p, side, T):
    E = eye(p, side)
    x0 = 540 + side * EX
    ix, iy, r = x0 + side * 3, EY - 5, 30
    # socket
    blob(c, x0 - side*44, EY-34, 34, 30, T['deep'], .38, 15)
    blob(c, x0 + side*16, EY-p['eyeh']-14, 62, 15, T['deep'], .34, 9, rot=side*4)
    blob(c, x0 + side*10, EY+44, 56, 9, T['deep'], .22, 7)
    blob(c, x0 + side*20, EY-p['eyeh']-38, 50, 9, T['hi'], .35, 9)
    with Clip(c, E):
        c.drawPaint(paint('#f5efeb'))
        blob(c, x0-side*58, EY+8, 13, 10, '#d98d84', .75, 4)
        blob(c, x0+side*62, EY, 14, 16, '#c9a69c', .5, 8)
        c.drawCircle(ix, iy, r, paint(mix(p['iris'], '#120806', .66)))
        c.drawCircle(ix, iy, r-2.5, paint(p['iris'], shader=rad(ix, iy+7, r, [(0, mix(p['iris'], '#ffe9b8', .5), 1), (.55, p['iris'], 1), (1, mix(p['iris'], '#120806', .55), 1)])))
        rnd = random.Random(3)
        for i in range(70):
            a = rnd.random() * math.tau
            r0, r1 = rnd.uniform(12, 16), rnd.uniform(20, 28)
            c.drawLine(ix+math.cos(a)*r0, iy+math.sin(a)*r0, ix+math.cos(a)*r1, iy+math.sin(a)*r1,
                       paint(rnd.choice(['#fff0cf', '#150a08']), .2, stroke=1))
        c.drawCircle(ix, iy, 12.5, paint('#0c0606'))
        blob(c, x0, EY-p['eyeh']-2, 70, 17, '#2b1210', .55, 8)
        c.drawOval(skia.Rect.MakeXYWH(ix-15, iy-17, 12, 14), paint('#ffffff', .95, .7))
        c.drawCircle(ix+11, iy+11, 3.6, paint('#ffffff', .6, .8))
        c.drawPath(E, paint('#c98d80', .55, 1.5, stroke=5))
    c.drawPath(E, paint(T['dark'], .4, 1, stroke=2))
    # crease
    h, t = p['eyeh'], p['tilt']
    X = lambda v: 540 + side*(EX+v)
    c.drawPath(path(f'M{X(-54)} {EY-12} C{X(-34)} {EY-h-10} {X(-10)} {EY-h-17} {X(12)} {EY-h-17} C{X(40)} {EY-h-16} {X(60)} {EY-h*.6-14-t} {X(74)} {EY-12-t}'),
               paint(T['dark'], .55, 1.6, stroke=3))
    lashline(c, p, side, 3.2, '#241311', .9)
    lashes(c, p, side, 46, 13 + p['lash'], '#1d0f0d', .85, seed=side+5)
    for i in range(20):      # lower lashes
        q = i / 19
        lx, ly = bez(((X(62), EY+4-t), (X(46), EY+21), (X(18), EY+25), (X(-34), EY+20)), q)
        c.drawLine(lx, ly, lx+side*(5-9*q), ly+6+3*math.sin(q*3), paint('#1d0f0d', .5, stroke=1.1))


def lashline(c, p, side, w, color, a):
    (a0, a1, a2, a3), (_, b1, b2, b3) = upper_line(p, side)
    c.drawPath(path('M%f %f C%f %f %f %f %f %f C%f %f %f %f %f %f' % (*a0, *a1, *a2, *a3, *b1, *b2, *b3)), paint(color, a, .5, stroke=w))


def lash_dir(q):
    return math.radians(-128 + 104 * q)


def lashes(c, p, side, n, length, color, a, seed=1, spike=0, width=1.9, shape=None):
    rnd = random.Random(seed)
    segs = upper_line(p, side)
    for i in range(n):
        q = .06 + .94 * i / (n-1)
        x, y = bez(segs[0], q*2) if q < .5 else bez(segs[1], q*2-1)
        L = length * (shape(q) if shape else .5 + .65 * q) * rnd.uniform(.86, 1.12)
        if spike and i % spike == 0:
            L *= 1.45
        d = lash_dir(q) + rnd.uniform(-.09, .09)
        dx, dy = math.cos(d) * side, math.sin(d)
        ex, ey = x + dx*L, y + dy*L - L*.18
        mx, my = x + dx*L*.6 + side*L*.06, y + dy*L*.36
        nx, ny = -(ey-y)/max(L, 1), (ex-x)/max(L, 1)
        w = width/2
        c.drawPath(path(f'M{x-nx*w} {y-ny*w} Q{mx-nx*w} {my-ny*w} {ex} {ey} Q{mx+nx*w} {my+ny*w} {x+nx*w} {y+ny*w} Z'), paint(color, a))


def draw_nose(c, p, T):
    w, y = p['nose'], 706
    for s in (-1, 1):
        blob(c, 540+s*34, 612, 11, 74, T['sh'], .42, 13, rot=s*-4)
        blob(c, 540+s*(w+13), y+4, 10, 22, T['deep'], .40, 8)
        blob(c, 540+s*(w-6), y+2, 17, 18, T['hi'], .2, 8)
        c.drawPath(path(f'M{540+s*(w-2)} {y-18} C{540+s*(w+13)} {y-8} {540+s*(w+13)} {y+16} {540+s*(w-4)} {y+20}'), paint(T['dark'], .5, 2.2, stroke=3.5))
        c.drawPath(path(f'M{540+s*(w-10)} {y+18} C{540+s*(w-16)} {y+7} {540+s*(w-31)} {y+10} {540+s*13} {y+24} C{540+s*20} {y+26} {540+s*(w-20)} {y+25} {540+s*(w-10)} {y+18} Z'), paint(mix(T['dark'], '#200a08', .4), .82, 2))
    blob(c, 540, y+30, 36, 8, T['deep'], .55, 7)
    c.drawRoundRect(skia.Rect.MakeLTRB(530, 540, 550, 684), 10, 10, paint(T['hi'], .42, 9))
    blob(c, 540, y-14, 28, 24, T['red'], .2, 12)
    blob(c, 535, y-18, 11, 9, '#ffffff', .42, 5)


def draw_lips(c, p, T, color=None):
    up, lo = lips(p)
    col = color or p['lip']
    w, u, l = p['mouth'], p['ulip'], p['llip']
    blob(c, 540, MY+l+17, w*.55, 9, T['deep'], .5, 8)
    for s in (-1, 1):
        blob(c, 540+s*(w+5), MY+1, 9, 8, T['deep'], .5, 5)
        c.drawPath(path(f'M{540+s*7} {MY-u-44} L{540+s*12} {MY-u-5}'), paint(T['deep'], .22, 5, stroke=8))
    c.drawPath(up, paint(mix(col, T['deep'], .28), 1, 1.1))
    c.drawPath(lo, paint(col, 1, 1.1))
    with Clip(c, up):
        blob(c, 540, MY+4, w, 9, mix(col, '#3a0e10', .6), .6, 6)
        blob(c, 540, MY-u*.75, w*.5, 5, '#ffffff', .18, 4)
    with Clip(c, lo):
        blob(c, 540, MY+l, w*.8, 10, mix(col, '#3a0e10', .5), .5, 7)
        blob(c, 522, MY+l*.48, w*.34, l*.16, '#ffffff', .4, 5)
        rnd = random.Random(8)
        for i in range(34):
            x = 540 + (i-16.5)/17*w*.86
            c.drawPath(path(f'M{x} {MY+6} Q{x+(x-540)*.05} {MY+l*.5} {540+(x-540)*.88} {MY+l*rnd.uniform(.6,.92)}'), paint(mix(col, '#3a0e10', .6), rnd.uniform(.1, .26), .7, stroke=1.3))
    c.drawPath(path(f'M{540-w} {MY-7} C{540-w*.6} {MY+3} {540-w*.3} {MY-1} 540 {MY+5} C{540+w*.3} {MY-1} {540+w*.6} {MY+3} {540+w} {MY-7}'), paint('#45141a', .82, 1.1, stroke=3.4))


def draw_ear(c, side, T):
    e = ear(side)
    x = lambda v: 540 + side*v
    c.drawPath(e, paint(mix(T['base'], T['red'], .35)))
    with Clip(c, e):
        blob(c, x(256), 620, 20, 70, T['deep'], .75, 12)
        c.drawPath(path(f'M{x(262)} 566 C{x(280)} 540 {x(302)} 552 {x(298)} 590 C{x(294)} 624 {x(276)} 620 {x(274)} 650'), paint(T['deep'], .7, 3, stroke=7))
        c.drawPath(path(f'M{x(268)} 548 C{x(290)} 532 {x(308)} 548 {x(306)} 580'), paint(T['hi'], .6, 2.5, stroke=5))
        blob(c, x(270), 678, 9, 12, T['hi'], .5, 5)


def draw_body(c, T):
    b = body()
    c.drawPath(b, paint(T['base']))
    with Clip(c, b):
        blob(c, 540, 950, 170, 74, T['deep'], .95, 28)
        blob(c, 540, 1030, 60, 60, T['sh'], .3, 26)
        for s in (-1, 1):
            blob(c, 540+s*92, 1000, 16, 110, T['deep'], .5, 15)
            blob(c, 540+s*46, 1050, 9, 74, T['hi'], .3, 10, rot=s*13)
            c.drawPath(path(f'M{540+s*34} 1134 C{540+s*120} 1112 {540+s*230} 1130 {540+s*330} 1150'), paint(T['hi'], .5, 9, stroke=16))
            c.drawPath(path(f'M{540+s*40} 1156 C{540+s*130} 1138 {540+s*230} 1156 {540+s*320} 1180'), paint(T['deep'], .4, 11, stroke=16))
            blob(c, 540+s*450, 1330, 70, 170, T['deep'], .4, 34)
        blob(c, 540, 1130, 20, 14, T['deep'], .5, 9)


def draw_face(c, p, brows=True):
    """Clean client from the neck up, no hair."""
    T = tones(p)
    draw_body(c, T)
    for s in (-1, 1):
        draw_ear(c, s, T)
    hd = head(p)
    c.drawPath(hd, paint(T['base'], shader=lin(330, 260, 800, 960, [(0, mix(T['base'], T['hi'], .34), 1), (.45, T['base'], 1), (1, mix(T['base'], T['sh'], .75), 1)])))
    with Clip(c, hd):
        c.drawPath(hd, paint(T['deep'], .55, 24, stroke=44))
        blob(c, 520, 372, 150, 78, T['hi'], .42, 44)
        for s in (-1, 1):
            blob(c, 540+s*222, 740, 48, 120, T['sh'], .62, 28, rot=s*18)     # hollow of the cheek
            blob(c, 540+s*165, 668, 62, 34, T['hi'], .46 if s < 0 else .28, 22, rot=s*-18)
            blob(c, 540+s*156, 706, 64, 44, T['red'], .30, 26)
            c.drawPath(path(f'M{540+s*70} 722 C{540+s*98} 752 {540+s*108} 772 {540+s*110} 800'), paint(T['sh'], .3 + p['age']*.5, 6, stroke=8))
        blob(c, 540, 896, 46, 24, T['hi'], .34, 14)
        blob(c, 540, 860, 60, 9, T['sh'], .5, 8)
        if p['age']:
            for k, y in enumerate((388, 420, 450)):
                c.drawPath(path(f'M{420+k*8} {y} Q540 {y-12} {660-k*8} {y}'), paint(T['deep'], .4*p['age'], 2.5, stroke=3))
            for s in (-1, 1):
                for k in range(3):
                    c.drawPath(path(f'M{540+s*198} {EY-6+k*9} L{540+s*(222+k)} {EY-16+k*15}'), paint(T['deep'], .55*p['age'], 1.6, stroke=2.4))
    draw_nose(c, p, T)
    draw_lips(c, p, T)
    for s in (-1, 1):
        draw_eye(c, p, s, T)
        if brows:
            draw_brow(c, p, s)
    if p.get('stubble'):
        rnd = random.Random(4)
        with Clip(c, hd):
            blob(c, 540, 890, 180, 60, p['hair'], .16, 34)
            for _ in range(15000):
                x, y = rnd.uniform(300, 780), rnd.uniform(700, 970)
                d = abs(x-540)
                edge = min(1, max(0, (y - (846 - max(0, d-92) * 1.15)) / 46))          # beard line
                if d < 100 and MY-46 < y < MY-20: edge = .8 * min(1, (100-d)/30)       # moustache
                if d < p['mouth']+10 and MY-20 <= y < MY+p['llip']+12: edge = 0
                if rnd.random() < edge:
                    c.drawLine(x, y, x+(x-540)*.012, y+rnd.uniform(3, 6), paint(mix(p['hair'], '#140a08', .5), rnd.uniform(.14, .4), stroke=1.1))


def draw_brow(c, p, s, n=420):
    rnd = random.Random(21)
    col = mix(p['hair'], '#160b08', .55)
    for a, m, e in brow_hairs(p, s, rnd, n):
        hair_stroke(c, a, m, e, col, rnd.uniform(.3, .72), rnd.uniform(.9, 1.9))
