"""Writes launcher icons and splash images from tool/icon/*.png (made by make_art.py). Needs skia-python."""
import json, os, skia
R = os.path.join(os.path.dirname(__file__), '..'); I = os.path.join(R, 'tool/icon')
SM = skia.SamplingOptions(skia.CubicResampler.Mitchell()); LIN = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
icon, fore, splash = (skia.Image.open(os.path.join(I, n+'.png')) for n in ('icon', 'foreground', 'splash'))
def put(img, size, dst, opaque=False, circle=False):
    info = skia.ImageInfo.Make(size, size, skia.kRGB_888x_ColorType if opaque else skia.kRGBA_8888_ColorType, skia.kOpaque_AlphaType if opaque else skia.kPremul_AlphaType)
    s = skia.Surface.MakeRaster(info); c = s.getCanvas(); c.clear(0xffc9785c if opaque else 0)
    if circle: p = skia.Path(); p.addCircle(size/2, size/2, size/2); c.clipPath(p, True)
    c.drawImageRect(img, skia.Rect.MakeWH(size, size), LIN); os.makedirs(os.path.dirname(dst), exist_ok=True); s.makeImageSnapshot().save(dst, skia.kPNG)
A = os.path.join(R, 'ios/Runner/Assets.xcassets')
for i in json.load(open(f'{A}/AppIcon.appiconset/Contents.json'))['images']:
    if 'filename' in i: put(icon, round(float(i['size'].split('x')[0])*int(i['scale'][0])), f"{A}/AppIcon.appiconset/{i['filename']}", True)
for k in (1, 2, 3): put(splash, 160*k, f"{A}/LaunchImage.imageset/LaunchImage{'' if k == 1 else f'@{k}x'}.png")
for d, k in dict(mdpi=1, hdpi=1.5, xhdpi=2, xxhdpi=3, xxxhdpi=4).items():
    m = f'{R}/android/app/src/main/res/mipmap-{d}'
    put(icon, round(48*k), f'{m}/ic_launcher.png'); put(icon, round(48*k), f'{m}/ic_launcher_round.png', circle=True); put(fore, round(108*k), f'{m}/ic_launcher_foreground.png')
    put(splash, round(160*k), f'{R}/android/app/src/main/res/drawable-{d}/splash.png')
os.makedirs(os.path.join(R, 'store'), exist_ok=True); put(icon, 512, os.path.join(R, 'store/play_icon_512.png'))
