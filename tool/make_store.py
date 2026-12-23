"""Store screenshots with headlines and the Play feature graphic. Needs skia-python.
Render the screens first: SHOTS=<dir>/play SIZE=play flutter test tool/shots/shots_test.dart (also iphone, ipad).
Then: python tool/make_store.py <dir>"""
import os, sys, skia
R = os.path.join(os.path.dirname(__file__), '..'); SRC = sys.argv[1]
F = {w: skia.Typeface.MakeFromFile(f'{R}/assets/fonts/PlusJakartaSans-{w}.ttf') for w in (500, 800)}
LIN = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
CREAM, PLUM, TERRA = 0xFFFBF3E9, 0xFF45182F, 0xFFAF5034
SHOTS = [('reveal', 'See the glow-up'), ('foam', 'Rub on the foam'), ('unmask', 'Peel the mask'), ('makeup', 'Paint the makeup'),
         ('dress', 'Style the look'), ('scale', 'Polish a bright smile'), ('levels', 'Play 20 makeovers'), ('collection', 'Collect 96 styles')]
def text(c, s, x, y, size, w, col, center=False):
    f = skia.Font(F[w], size); f.setSubpixel(True)
    c.drawString(s, x - f.measureText(s)/2 if center else x, y, f, skia.Paint(Color=col, AntiAlias=True))
def save(sf, path):
    os.makedirs(os.path.dirname(path), exist_ok=True); sf.makeImageSnapshot().save(path, skia.kPNG)
def surface(w, h): return skia.Surface.MakeRaster(skia.ImageInfo.Make(w, h, skia.kRGB_888x_ColorType, skia.kOpaque_AlphaType))
for size in ('play', 'iphone', 'ipad'):
    for i, (name, line) in enumerate(SHOTS):
        img = skia.Image.open(f'{SRC}/{size}/{name}.png'); W, H = img.width(), img.height(); sf = surface(W, H); c = sf.getCanvas()
        dark = i % 2 == 0; c.clear(TERRA if dark else CREAM)
        text(c, line, W/2, H*.088, min(W*.088, H*.05), 800, CREAM if dark else PLUM, True)
        top = H*.135; k = (H - top - H*.035) / H; w, h = W*k, H*k; r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH((W-w)/2, top, w, h), W*.05, W*.05)
        c.drawRRect(r, skia.Paint(Color=PLUM, Alphaf=.35, AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, W*.02)))
        c.save(); c.clipRRect(r, True); c.drawImageRect(img, r.rect(), LIN); c.restore()
        save(sf, f'{R}/store/screenshots/{size}/{i+1}_{name}.png')
sf = surface(1024, 500); c = sf.getCanvas(); c.clear(TERRA)
img = skia.Image.open(f'{SRC}/ipad/reveal.png'); top = 130; src = skia.Rect.MakeXYWH(120, top, 1824, 1824*500/560)
c.drawImageRect(img, src, skia.Rect.MakeXYWH(464, 0, 560, 500), LIN)
text(c, 'Velvet', 56, 210, 104, 800, CREAM); text(c, 'Glow', 56, 312, 104, 800, CREAM); text(c, 'Makeover Salon', 60, 372, 38, 500, CREAM)
save(sf, f'{R}/store/feature_graphic_1024x500.png')
