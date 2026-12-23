"""Paints every image in assets/art plus assets/data/anchors.json and clients.json.
Run: python tool/make_art.py            (needs skia-python, numpy)"""
import json, os, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'art'))
from common import *
import face, hair, wear, stations as st
from clients import CLIENTS, BY_ID

ROOT = os.path.join(os.path.dirname(__file__), '..')
ART, DATA = os.path.join(ROOT, 'assets/art'), os.path.join(ROOT, 'assets/data')
SM = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
GW, GH = 36, 48


def save(img, name, q=86):
    if isinstance(img, np.ndarray): img = skia.Image.fromarray(img.copy(order='C'), colorType=skia.kRGBA_8888_ColorType)
    f = os.path.join(ART, name + '.webp'); os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, 'wb') as o: o.write(bytes(img.encodeToData(skia.kWEBP, q)))


def tint(c, surf, col):
    c.save(); c.resetMatrix(); c.drawImage(surf.makeImageSnapshot(), 0, 0, SM, skia.Paint(ColorFilter=skia.ColorFilters.Blend(rgb(col), BM.kModulate))); c.restore()


def layer(fn, stage='portrait'):
    s = surface(); c = s.getCanvas(); st.zoom(c, stage); fn(c); return s


def hair_layers(name, stage='portrait'):
    b, f = surface(), surface()
    for s in (b, f): st.zoom(s.getCanvas(), stage)
    hair.STYLES[name](b.getCanvas(), f.getCanvas()); return b, f


def treatment(p, stage):
    """Client in a robe with hair pinned back, cropped for a face, eye or lip stage."""
    s = surface(); c = s.getCanvas(); st.zoom(c, stage); wear.b_salon(c)
    b, f = hair_layers('bun', stage)
    tint(c, b, p['hair']); face.draw_face(c, p); wear.o_robe(c); tint(c, f, p['hair']); wear.h_spa(c); return s


def thumb(img, name, box, size=220):
    s = surface(size, size); x, y, w = box; c = s.getCanvas(); c.scale(size/w, size/w); c.drawImage(img, -x, -y, SM); save(s.makeImageSnapshot(), name, 84)


def cells(img):
    a = img.toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, 3].astype(np.float32)
    m = a.reshape(GH, H//GH, GW, W//GW)
    return ''.join('1' if v > 14 else '0' for v in m.mean(axis=(1, 3)).flatten())


def job(j):
    kind, *a = j
    if kind == 'portrait': save(grain(layer(lambda c: face.draw_face(c, BY_ID[a[0]]))), f'client/{a[0]}/portrait', 90)
    elif kind == 'base':
        p = BY_ID[a[0]]
        if a[1] in st.BASES: s = surface(); st.BASES[a[1]](s.getCanvas(), p)
        else: s = treatment(p, a[1])
        save(grain(s), f'client/{a[0]}/{a[1]}', 88)
    elif kind == 'makeup':
        p = BY_ID[a[0]]; fn = dict(lashbase=st.m_lashbase, lip=st.m_lip, shadow=st.m_shadow, blush=st.m_blush, liner=st.LINERS.get(a[2]), lashes=st.LASHES.get(a[2]))[a[1]]
        save(layer(lambda c: fn(c, p)).makeImageSnapshot(), f'client/{a[0]}/{a[1]}' + (f'_{a[2]}' if a[2] else ''))
        if a[0] == 'mira' and a[1] in ('lip', 'shadow', 'blush'): return 'makeup_'+a[1], cells(layer(lambda c: fn(c, p)).makeImageSnapshot())
        if a[0] == 'mira' and a[2]:
            s = surface(); c = s.getCanvas(); face.draw_face(c, p); fn(c, p); thumb(s.makeImageSnapshot(), f'thumb/{a[1]}_{a[2]}', (572, 470, 180))
    elif kind == 'layer':
        fn, stage = st.LAYERS[a[0]]; im = layer(fn, stage).makeImageSnapshot(); save(im, f'layer/{a[0]}'); r = cells(im)
        if stage in ('face', 'eyes', 'lips'): save(layer(fn).makeImageSnapshot(), f'layer/{a[0]}_portrait')
        return a[0], r
    elif kind == 'hair':
        b, f = hair_layers(a[0]); save(b.makeImageSnapshot(), f'hair/{a[0]}_back'); save(f.makeImageSnapshot(), f'hair/{a[0]}_front')
        s = surface(); c = s.getCanvas(); p = BY_ID['mira']; tint(c, b, p['hair']); face.draw_face(c, p); wear.o_tee(c); tint(c, f, p['hair']); thumb(s.makeImageSnapshot(), f'thumb/hair_{a[0]}', (90, 10, 900))
    elif kind == 'wear':
        s = layer(wear.OUTFITS[a[0]] if a[0] != 'robe' else wear.o_robe).makeImageSnapshot(); save(s, f'outfit/{a[0]}')
        if a[0] != 'robe': thumb(s, f'thumb/outfit_{a[0]}', (0, 700, 1080))
    elif kind == 'acc':
        s = layer(wear.ACCESSORIES[a[0]] if a[0] != 'spa' else wear.h_spa).makeImageSnapshot(); save(s, f'accessory/{a[0]}')
        i = list(wear.ACCESSORIES).index(a[0]) if a[0] != 'spa' else -1
        if i >= 0: thumb(s, f'thumb/acc_{a[0]}', (191, 660, 160) if i < 6 else (390, 960, 300) if i < 12 else (240, 270, 600) if i < 16 else (220, 20, 640))
    elif kind == 'bg':
        im = layer(wear.BACKGROUNDS[a[0]]); save(grain(im, 2), f'background/{a[0]}', 84); thumb(im.makeImageSnapshot(), f'thumb/bg_{a[0]}', (0, 180, 1080))
    elif kind == 'sprite':
        s = surface(240, 240); c = s.getCanvas(); c.translate(120, 120); st.TARGETS[a[0]](c); save(s.makeImageSnapshot(), f'sprite/{a[0]}', 90)
    elif kind == 'tool':
        s = surface(420, 420); c = s.getCanvas(); c.translate(66, 60); c.rotate(48); st.TOOLS[a[0]](c); save(s.makeImageSnapshot(), f'tool/{a[0]}', 88)
    elif kind == 'icon': icon()


def icon():
    p = BY_ID['zoya']; s = surface(); c = s.getCanvas(); wear.b_studio(c); b, f = hair_layers('waves')
    tint(c, b, '#6b3a2a'); face.draw_face(c, p); wear.o_wrap(c)
    for fn, col in ((st.m_shadow, '#D9A03A'), (st.m_blush, '#D65A6E'), (st.m_lip, '#BE1E2D')): tint(c, layer(lambda q: fn(q, p)), col)
    st.m_lashbase(c, p); st.LINERS['wing'](c, p); st.LASHES['doll'](c, p); tint(c, f, '#8a4b34'); wear.ACCESSORIES['jhumka'](c)
    im = s.makeImageSnapshot(); os.makedirs(os.path.join(ROOT, 'tool/icon'), exist_ok=True)
    o = skia.Surface.MakeRaster(skia.ImageInfo.Make(1024, 1024, skia.kRGB_888x_ColorType, skia.kOpaque_AlphaType)); q = o.getCanvas(); k = 1024/660; q.scale(k, k); q.drawImage(im, -210, -330, SM)
    o.makeImageSnapshot().save(os.path.join(ROOT, 'tool/icon/icon.png'), skia.kPNG)
    # Android adaptive: subject inside the safe zone, background painted by colour
    o = skia.Surface(1024, 1024); q = o.getCanvas(); k = 1024/1080; q.scale(k, k); q.drawImage(im, 0, -110, SM); o.makeImageSnapshot().save(os.path.join(ROOT, 'tool/icon/foreground.png'), skia.kPNG)
    o = skia.Surface(480, 480); q = o.getCanvas(); q.clear(0); q.clipPath(oval(240, 240, 238, 238), True); k = 480/800; q.scale(k, k); q.drawImage(im, -140, -170, SM); o.makeImageSnapshot().save(os.path.join(ROOT, 'tool/icon/splash.png'), skia.kPNG)


def to_stage(stage, spots):
    x0, y0, w = st.CROPS.get(stage, (0, 0, 1080)); k = 1080/w
    return [dict(sprite=q[0], x=round((q[1]-x0)*k, 1), y=round((q[2]-y0)*k, 1), scale=round(q[3]*k, 3), rot=q[4], flip=len(q) > 5) for q in spots]


if __name__ == '__main__':
    levels = json.load(open(os.path.join(DATA, 'levels.json'))); steps = json.load(open(os.path.join(DATA, 'steps.json')))
    bases = sorted({(l['client'], steps[s]['stage']) for l in levels for s in l['steps']})
    J = [('portrait', p['id']) for p in CLIENTS] + [('base', *b) for b in bases] + [('layer', k) for k in st.LAYERS]
    J += [('makeup', p['id'], k, None) for p in CLIENTS for k in ('lip', 'shadow', 'blush', 'lashbase')]
    J += [('makeup', p['id'], 'liner', k) for p in CLIENTS for k in st.LINERS] + [('makeup', p['id'], 'lashes', k) for p in CLIENTS for k in st.LASHES]
    J += [('hair', k) for k in hair.STYLES] + [('wear', k) for k in [*wear.OUTFITS, 'robe']] + [('acc', k) for k in [*wear.ACCESSORIES, 'spa']]
    J += [('bg', k) for k in wear.BACKGROUNDS] + [('sprite', k) for k in st.TARGETS] + [('tool', k) for k in st.TOOLS] + [('icon',)]
    only = set(sys.argv[1:])      # e.g. `make_art.py icon bg` repaints just those kinds
    if only: J = [j for j in J if j[0] in only]
    with Pool(max(2, os.cpu_count()-2)) as P: res = P.map(job, J, chunksize=2)
    if only: sys.exit(print(len(J), 'jobs'))
    crops = {k: [x, y, w] for k, (x, y, w) in st.CROPS.items()}
    json.dump(dict(grid=[GW, GH], coverage=dict(r for r in res if r), crops=crops, spots={k: dict(stage=v[0], items=to_stage(*v)) for k, v in st.SPOTS.items()}), open(os.path.join(DATA, 'anchors.json'), 'w'))
    json.dump([dict(id=p['id'], hairColor=p['hair'].upper()) for p in CLIENTS], open(os.path.join(DATA, 'clients.json'), 'w'), indent=1)
    print(len(J), 'jobs')
