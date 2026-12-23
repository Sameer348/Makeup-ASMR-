"""Hairstyles as greyscale layers; the app multiplies them by the client's hair colour."""
from common import *


def g(v):
    v = int(max(0, min(1, v)) * 255)
    return '#%02x%02x%02x' % (v, v, v)


def resample(P, m=26):
    out = []
    n = len(P)
    for j in range(m):
        u = j/(m-1)*(n-1); i = min(n-2, int(u)); t = u-i
        p0, p1, p2, p3 = P[max(0, i-1)], P[i], P[i+1], P[min(n-1, i+2)]
        out.append(tuple(.5*(2*p1[k]+(p2[k]-p0[k])*t+(2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*t*t+(3*p1[k]-p0[k]-3*p2[k]+p3[k])*t**3) for k in (0, 1)))
    return out


def lock(c, A, B, n=160, seed=1, lum=.62, wave=0, freq=3, width=2.6, fill=True, shine=.3):
    """Strands swept between two guide curves (same number of points)."""
    rnd = random.Random(seed)
    lum *= 1.3
    A, B = resample(A), resample(B)
    if wave:
        w = lambda P, q: [(x+wave*math.sin(freq*math.tau*k/25+q)*min(1, max(0, k/25-.2)*2), y) for k, (x, y) in enumerate(P)]
        A, B = w(A, 0), w(B, .8)
    if fill:
        c.drawPath(smooth_loop(A[:-1], B[:-1]), paint(g(lum*.5), 1, .8))
    ys = [p[1] for p in A+B]; xs = [p[0] for p in A+B]
    y0, y1 = min(ys), max(ys)
    order = list(range(n)); rnd.shuffle(order)
    for i in order:
        t = min(1, max(0, (i+.5)/n + rnd.uniform(-.5, .5)/n))
        m = len(A)
        jx, jy = rnd.uniform(-2.5, 2.5), rnd.uniform(-2, 2)
        if rnd.random() < .5: m -= rnd.choice((1, 1, 2))
        pts = []
        for k in range(m):
            x, y = lerp(A[k], B[k], t)
            pts.append((x+jx, y+jy))
        body = .74 + .36*math.sin(math.pi*min(1, max(0, t)))
        v = lum * body * rnd.uniform(.72, 1.2)
        s = shine * rnd.uniform(.5, 1.2)
        sh = lin(0, y0, 0, y1, [(0, g(v*.8), 1), (.16, g(v+s*.6), 1), (.26, g(v+s), 1), (.42, g(v), 1), (.7, g(v+s*.3), 1), (1, g(v*.72), 1)])
        c.drawPath(smooth(pts, False), paint('#000000', rnd.uniform(.5, .95), stroke=rnd.uniform(.6, 1)*width, shader=sh))


def smooth_loop(A, B):
    p = smooth(A, False)
    q = smooth(list(reversed(B)), False)
    out = skia.Path(p)
    out.addPath(q, 0, 0, skia.Path.kExtend_AddPathMode)
    out.close()
    return out


def hairline(t, drop=0):
    """Natural hairline from left temple (0) over the forehead to the right (1)."""
    a = math.pi * (1 - t)
    return (540 + 236*math.cos(a)*(1 if abs(math.cos(a)) < .9 else 1.0), 462 - 150*math.sin(a)**.62 + drop)


def outline(t, grow=16):
    a = math.pi * (1 - t)
    return (540 + (264+grow)*math.cos(a), 474 - (278+grow)*math.sin(a)**.9)


def cap(c, seed=2, grow=16, crown=(540, 176), lum=.6, n=800):
    """Hair combed back from the hairline."""
    lum *= 1.25
    A = [hairline(i/24) for i in range(25)]
    B = [outline(i/24, grow) for i in range(25)]
    A = [(268, 580)] + A + [(812, 580)]
    B = [(258, 590)] + B + [(822, 590)]
    c.drawPath(smooth_loop(A, B), paint(g(lum*.55), 1, 1.5))
    rnd = random.Random(seed)
    for i in range(n):
        t = rnd.random()
        h, o = hairline(t), outline(t, grow)
        o = lerp(o, crown, .30*rnd.random())
        mid = lerp(h, o, .5); mid = (mid[0] + (mid[0]-540)*.05, mid[1]-6)
        light = .75 + .45*math.exp(-((t-.36)/.2)**2)
        v = lum*light*rnd.uniform(.7, 1.15)
        sh = lin(h[0], h[1], o[0], o[1], [(0, g(v*.75), .0), (.12, g(v*.8), .9), (.45, g(v+.24), 1), (.65, g(v), 1), (1, g(v*.55), 1)])
        c.drawPath(path(f'M{h[0]:.1f} {h[1]+rnd.uniform(-3,7):.1f} Q{mid[0]:.1f} {mid[1]:.1f} {o[0]:.1f} {o[1]:.1f}'), paint('#000000', .85, stroke=rnd.uniform(1.2, 2.8), shader=sh))
    for s in (-1, 1):     # side hair tucked behind the ears
        X = lambda v: 540+s*v
        lock(c, [(X(236), 440), (X(262), 510), (X(262), 590)], [(X(272), 430), (X(274), 510), (X(262), 590)], 50, 5, lum*.8, width=2)


def bun(c, x, y, r, seed=3, lum=.76):
    c.drawCircle(x, y, r, paint(g(lum*.5), 1, 1))
    rnd = random.Random(seed)
    for i in range(330):
        a = rnd.random()*math.tau
        q = rnd.uniform(.18, .97)
        sweep = rnd.uniform(.7, 1.5)
        pts = [(x+math.cos(a+sweep*k/5)*r*(q+.1*math.sin(k)), y+math.sin(a+sweep*k/5)*r*(q+.06*math.sin(k))*.94) for k in range(6)]
        mx, my = pts[3]
        light = .7 + .5*max(0, -((mx-x)*.5+(my-y)*.85)/r)
        c.drawPath(smooth(pts, False), paint(g(lum*light*rnd.uniform(.72, 1.25)), .8, stroke=rnd.uniform(1.2, 3)))
    with Clip(c, oval(x, y, r, r)):
        c.drawCircle(x, y, r, paint(g(.1), .4, 9, stroke=12))


def curls(c, inside, n, size, seed=4, lum=.56, cx=540, cy=380, R=380):
    lum *= 1.35
    rnd = random.Random(seed)
    pts = []
    while len(pts) < n:
        x, y = rnd.uniform(60, 1020), rnd.uniform(20, 1240)
        if inside(x, y):
            pts.append((x, y))
    for x, y in pts:
        c.drawCircle(x, y, size, paint(g(lum*.42), 1, .8))
    for x, y in pts:
        r = size*rnd.uniform(.6, 1.15); a = rnd.random()*math.tau; d = rnd.choice((-1, 1))
        light = .72 + .5*max(-.4, min(1, -((x-cx)*.45+(y-cy)*.8)/R))
        for k in range(3):
            rr = r*(1-.26*k)
            arc = [(x+math.cos(a+d*q*.75)*rr*(1-q*.07), y+math.sin(a+d*q*.75)*rr*(1-q*.07)) for q in range(6)]
            v = lum*light*rnd.uniform(.7, 1.05)*(1+.22*k)
            c.drawPath(smooth(arc, False), paint(g(v), .9, stroke=size*.2))
            c.drawPath(smooth(arc[1:4], False), paint(g(v+.25), .6, .6, stroke=size*.07))


def mirror(pts):
    return [(1080-x, y) for x, y in pts]


def curtains(c, px, end, inner, outer, wave=0, seed=7, lum=.62, n=230, freq=2.4):
    """Two front panels from a parting at x=px."""
    cap(c, lum=.5)
    L_out = [(px, 172), (410, 150), (284, 262), (242, 430), (232, 600), (outer, end*.72), (outer+6, end)]
    L_in = [(px+2, 262), (478, 292), (372, 352), (314, 470), (304, 620), (inner, end*.74), (inner-10, end+8)]
    R_out = [(px, 172), (672, 150), (796, 262), (838, 430), (848, 600), (1080-outer, end*.72), (1074-outer, end)]
    R_in = [(px-2, 262), (606, 292), (708, 352), (766, 470), (776, 620), (1080-inner, end*.74), (1090-inner, end+8)]
    lock(c, L_out, L_in, n, seed, lum, wave, freq)
    lock(c, R_in, R_out, n, seed+1, lum*.95, -wave, freq)


def backmass(c, end, half, lum=.36, wave=0):
    A = [(300, 300), (250, 500), (540-half, 760), (540-half+6, end)]
    B = [(780, 300), (830, 500), (540+half, 760), (540+half-6, end)]
    lock(c, A, B, 420, 11, lum, wave, 2.4, 3.4, shine=.08)


def braid(c, x, y, n, w, lum=.6):
    for i in range(n):
        s = -1 if i % 2 else 1
        yy = y+i*34; ww = w*(1-.045*i)
        xx = x - i*2
        lock(c, [(xx+s*ww*.95, yy-16), (xx+s*ww, yy+18), (xx+s*ww*.2, yy+48), (xx-s*ww*.35, yy+58)],
             [(xx+s*ww*.1, yy-20), (xx+s*ww*.12, yy+4), (xx-s*ww*.3, yy+22), (xx-s*ww*.62, yy+40)], 46, 30+i, lum, width=2.2, shine=.28)
    ye = y+n*34+18; xe = x-n*2
    c.drawRoundRect(skia.Rect.MakeXYWH(xe-15, ye-8, 30, 20), 8, 8, paint(g(.95)))
    lock(c, [(xe-14, ye+10), (xe-26, ye+50), (xe-12, ye+96)], [(xe+14, ye+10), (xe+22, ye+50), (xe+2, ye+98)], 50, 60, lum)


# --- styles: name -> (back, front) ---------------------------------------
def s_bun(b, f): bun(b, 540, 122, 92); cap(f)
def s_straight(b, f): backmass(b, 1150, 262); curtains(f, 540, 1176, 318, 214)
def s_waves(b, f): backmass(b, 1130, 280, wave=16); curtains(f, 610, 1150, 322, 196, wave=22, seed=9, lum=.66)

def s_bob(b, f):
    backmass(b, 900, 236); curtains(f, 540, 884, 330, 236, seed=13)
    lock(f, [(500, 186), (372, 226), (306, 340), (300, 484)], [(580, 186), (708, 226), (774, 340), (780, 484)], 480, 15, .62, shine=.34)

def s_pixie(b, f):
    cap(f, lum=.56, grow=30)
    lock(f, [(680, 190), (500, 140), (330, 214), (262, 400), (272, 540)], [(700, 200), (600, 236), (470, 320), (360, 410), (306, 500)], 330, 18, .64)
    lock(f, [(670, 184), (770, 226), (818, 340), (816, 540)], [(660, 250), (716, 300), (770, 390), (792, 520)], 150, 19, .56)

def s_pony(b, f):
    cap(f)
    bun(b, 540, 158, 62)
    lock(b, [(560, 110), (800, 120), (900, 420), (884, 800), (846, 1160)], [(540, 150), (700, 230), (800, 480), (760, 820), (770, 1190)], 330, 21, .6, 12, 1.6)

def s_afro(b, f):
    curls(b, lambda x, y: (x-540)**2/372**2+(y-430)**2/392**2 < 1, 1500, 19)
    def front(x, y):
        dx = (x-540)/250; out = (x-540)**2/330**2+(y-420)**2/330**2 < 1
        return out and y < 462-176*max(0, 1-dx*dx)**.5 + (abs(dx) > 1)*170
    curls(f, front, 620, 17, 5, .6)

def s_braid(b, f):
    cap(f)
    lock(f, [(650, 194), (480, 160), (318, 250), (262, 440), (272, 620)], [(690, 232), (590, 290), (440, 350), (330, 450), (300, 610)], 300, 23, .62)
    lock(b, [(300, 560), (270, 760), (290, 930)], [(420, 600), (400, 760), (372, 930)], 120, 25, .5)
    braid(f, 330, 900, 10, 46)

def s_crop(b, f):
    cap(f, lum=.42, grow=4)
    rnd = random.Random(6)
    for i in range(1500):
        t = rnd.uniform(.17, .83); q = rnd.random()
        h, o = hairline(t, -4), outline(t, 26)
        x, y = lerp(h, o, q)
        L = rnd.uniform(14, 30); a = -math.pi/2 + (t-.5)*1.5 + rnd.uniform(-.5, .5)
        light = .75+.5*math.exp(-((t-.38)/.18)**2)*(1-abs(q-.55))
        c2 = g(.58*light*rnd.uniform(.6, 1.2))
        f.drawPath(path(f'M{x} {y} Q{x+math.cos(a)*L*.5+4} {y+math.sin(a)*L*.5} {x+math.cos(a)*L+9} {y+math.sin(a)*L*.8}'), paint(c2, .9, stroke=rnd.uniform(1.6, 3)))

def s_quiff(b, f):
    cap(f, lum=.44, grow=6)
    lock(f, [(326, 380), (312, 240), (420, 112), (620, 90), (770, 160), (812, 330)], [(700, 330), (640, 312), (640, 262), (690, 232), (756, 262), (800, 352)], 460, 27, .66, shine=.36)
    lock(f, [(336, 366), (300, 300), (330, 200), (440, 130)], [(372, 340), (360, 270), (400, 190), (500, 130)], 120, 28, .55)

def s_space(b, f):
    for s in (-1, 1): bun(f, 540+s*196, 158, 80, 31+s)
    cap(f, crown=(540, 200))
    f.drawPath(path('M540 312 Q538 250 540 190'), paint(g(.12), .55, 2, stroke=5))
    for s in (-1, 1):
        X = lambda v: 540+s*v
        lock(f, [(X(206), 356), (X(262), 470), (X(258), 640), (X(236), 800)], [(X(226), 356), (X(280), 470), (X(280), 640), (X(246), 806)], 40, 35+s, .62, 7, 1.4, fill=False)

def s_curls(b, f):
    curls(b, lambda x, y: y < 1060 and (abs(x-540) < 250+80*math.sin(min(1, max(0, (y-120)/900))*math.pi)) and (y > 420 or (x-540)**2/330**2+(y-430)**2/340**2 < 1), 1500, 23, 8, .56, cy=560, R=560)
    def front(x, y):
        dx = abs(x-540)
        top = (x-540)**2/322**2+(y-430)**2/300**2 < 1 and y < 456-150*max(0, 1-(dx/250)**2)**.5
        return top or (246 < dx < 330 and 400 < y < 900)
    curls(f, front, 640, 21, 9, .6, cy=560, R=560)

STYLES = dict(bun=s_bun, straight=s_straight, waves=s_waves, bob=s_bob, pixie=s_pixie, pony=s_pony, afro=s_afro,
              braid=s_braid, crop=s_crop, quiff=s_quiff, space=s_space, curls=s_curls)
