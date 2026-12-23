"""Shared painting helpers. Every layer is 1080x1440 with the same anchors."""
import math, random, re
import numpy as np
import skia

W, H = 1080, 1440
CX = 540
BM = skia.BlendMode


def rgb(h, a=1.0):
    h = h.lstrip('#')
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(255 * a))


def mix(a, b, t):
    a, b = a.lstrip('#'), b.lstrip('#')
    return '#' + ''.join('%02x' % round(int(a[i:i+2], 16) * (1-t) + int(b[i:i+2], 16) * t) for i in (0, 2, 4))


def paint(color, a=1.0, blur=0, stroke=0, mode=None, shader=None):
    p = skia.Paint(AntiAlias=True, Color=rgb(color, a))
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    if mode is not None:
        p.setBlendMode(mode)
    if shader is not None:
        p.setShader(shader)
    return p


_TOK = re.compile(r'[MLCQZ]|-?[0-9]*[.]?[0-9]+(?:e-?[0-9]+)?')
def path(d):
    """Absolute M L C Q Z path data to a skia path."""
    p, cmd, i, t = skia.Path(), None, 0, _TOK.findall(d)
    n = {'M': 2, 'L': 2, 'Q': 4, 'C': 6}
    f = {'M': p.moveTo, 'L': p.lineTo, 'Q': p.quadTo, 'C': p.cubicTo}
    while i < len(t):
        if t[i] == 'Z':
            p.close(); i += 1; continue
        if t[i] in n:
            cmd = t[i]; i += 1
        f[cmd](*map(float, t[i:i+n[cmd]])); i += n[cmd]
    return p


def smooth(pts, closed=True):
    """Catmull-Rom through points, as SVG data."""
    n = len(pts)
    d = 'M%.1f %.1f' % tuple(pts[0])
    for i in range(n if closed else n - 1):
        g = (lambda k: pts[k % n]) if closed else (lambda k: pts[max(0, min(n - 1, k))])
        p0, p1, p2, p3 = g(i-1), g(i), g(i+1), g(i+2)
        d += ' C%.1f %.1f %.1f %.1f %.1f %.1f' % (
            p1[0] + (p2[0]-p0[0]) / 6, p1[1] + (p2[1]-p0[1]) / 6,
            p2[0] - (p3[0]-p1[0]) / 6, p2[1] - (p3[1]-p1[1]) / 6, p2[0], p2[1])
    return path(d + (' Z' if closed else ''))


def oval(x, y, rx, ry):
    p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(x-rx, y-ry, x+rx, y+ry)); return p


def lin(x0, y0, x1, y1, stops):
    return skia.GradientShader.MakeLinear([(x0, y0), (x1, y1)], [rgb(c, a) for _, c, a in stops], [s for s, _, _ in stops])


def rad(x, y, r, stops):
    return skia.GradientShader.MakeRadial((x, y), r, [rgb(c, a) for _, c, a in stops], [s for s, _, _ in stops])


def blob(c, x, y, rx, ry, color, a, blur, mode=None, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot)
    c.drawOval(skia.Rect.MakeLTRB(-rx, -ry, rx, ry), paint(color, a, blur, mode=mode))
    c.restore()


class Clip:
    def __init__(self, c, p):
        self.c, self.p = c, p
    def __enter__(self):
        self.c.save(); self.c.clipPath(self.p, True)
    def __exit__(self, *_):
        self.c.restore()


def surface(w=W, h=H):
    s = skia.Surface(w, h)
    s.getCanvas().clear(0)
    return s


def bez(p, t):
    a, b, c, d = p
    u = 1 - t
    return (u**3*a[0]+3*u*u*t*b[0]+3*u*t*t*c[0]+t**3*d[0], u**3*a[1]+3*u*u*t*b[1]+3*u*t*t*c[1]+t**3*d[1])


def lerp(a, b, t):
    return (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)


_noise = {}
def noise(seed=1):
    """Soft skin grain: fine pores plus gentle mottling, mean 0, about +-1."""
    if seed not in _noise:
        r = np.random.default_rng(seed)
        out = np.zeros((H, W), np.float32)
        for step, amp in ((2, .45), (5, .35), (40, .5)):
            g = r.normal(size=(H // step + 2, W // step + 2)).astype(np.float32)
            im = skia.Image.fromarray(np.dstack([np.uint8(np.clip(g*40+128, 0, 255))]*3 + [np.full(g.shape, 255, np.uint8)]).copy(order='C'))
            a = im.resize(W, H, skia.SamplingOptions(skia.CubicResampler.Mitchell())).toarray()[:, :, 0].astype(np.float32)
            out += amp * (a - 128) / 40
        _noise[seed] = out
    return _noise[seed]


def grain(surf, amount=2.6, seed=1):
    arr = surf.toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32)
    n = noise(seed)[:arr.shape[0], :arr.shape[1], None] * amount
    al = arr[:, :, 3:]
    arr[:, :, :3] = np.clip(arr[:, :, :3] + n * al / 255, 0, al)
    return arr.astype(np.uint8)
