# The world texture for the globe seen from orbit: same colour model as the patches, without field detail.
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import geo, land

Image.MAX_IMAGE_PIXELS = None
TW, TH = 4096, 2048
OUT = '/home/claude/world/tex/'
import os; os.makedirs(OUT, exist_ok=True)


def full(name, mode):
    im = Image.open(geo.MC + name)
    a = np.asarray(im)
    a = np.pad(a, ((24, 24), (48, 48)) + (((0, 0),) if a.ndim == 3 else ()), mode='wrap' if False else 'edge')
    a[:, :48] = a[:, -96:-48]; a[:, -48:] = a[:, 48:96]
    return a


h16 = full('HeightMap20k.png', 'I').astype(np.float32)
lev = h16 / 257.0
m = np.where(lev >= 62, (lev - 62) * 78.0, (lev - 62) * 290.0)
del h16, lev
h = np.asarray(Image.fromarray(m.astype(np.float32), 'F').resize((TW, TH), Image.BOX), np.float32)
del m
print('heights', h.shape, h.min(), h.max())

cov_raw = full('globecover20k.png', 'RGB')
cls = np.full(cov_raw.shape[:2], 2, np.uint8)
for rgb, k in geo.COVER.items():
    cls[(cov_raw[..., 0] == rgb[0]) & (cov_raw[..., 1] == rgb[1]) & (cov_raw[..., 2] == rgb[2])] = k
del cov_raw
cov = {}
for k, name in [(1, 'desert'), (3, 'sparse'), (4, 'forest'), (7, 'ice')]:
    w = Image.fromarray(((cls == k) * 255).astype(np.uint8), 'L').resize((TW, TH), Image.BOX)
    cov[name] = ndi.gaussian_filter(np.asarray(w, np.float32) / 255, 0.7)
del cls
print('cover done')

fr = geo.Frame(-180, -90, 180, 90, TW, TH)
big = geo.Frame(-180, -90, 180, 90, TW * 2, TH * 2)
landimg = Image.new('L', (big.W, big.H), 0)
lines = Image.new('L', (big.W, big.H), 0); dl = ImageDraw.Draw(lines)
def unwrap(polys):
    out = []
    for p in polys:
        lons = [q[0] for q in p[0]]
        if max(lons) - min(lons) > 180:
            q2 = [[((x + 360) if x < 0 else x, y) for x, y in r] for r in p]
            out.append(q2); out.append([[(x - 360, y) for x, y in r] for r in q2])
        else:
            out.append(p)
    return out
for name, cid, polys in geo.countries():
    polys = unwrap(polys)
    big.draw_polys(polys, 255, landimg)
    for p in polys:
        pts = [big.px(*q) for q in p[0]]
        # skip segments that jump across the date line
        seg = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            if abs(a[0] - b[0]) > big.W / 2:
                if len(seg) > 1: dl.line(seg, fill=255, width=2)
                seg = [b]
            else:
                seg.append(b)
        if len(seg) > 1: dl.line(seg, fill=255, width=2)
landm = np.asarray(landimg.resize((TW, TH), Image.BOX), np.float32) / 255
outline = np.asarray(lines.resize((TW, TH), Image.BOX), np.float32) / 255
# keep only land borders: outline cells on land with land on both sides (not coasts)
coastish = ndi.minimum_filter(landm, 3) < 0.5
border = outline * (~coastish)

lat = np.linspace(90, -90, TH)[:, None] * np.ones((1, TW), np.float32)
kc = (40075 / TW, 20004 / TH)
sl = land.slope_of(h, (kc[0] * np.cos(np.radians(np.clip(lat, -85, 85))).mean(), kc[1]))
cov['ice'] = np.clip(cov['ice'] * (((lat > 58) & (h > 700)) | (lat > 76)) + (lat < -62), 0, 1)
col, _, _ = land.land_colour(h, sl, lat, cov, fr, 6.0, seed=3, detail=False)
# polar ice: Antarctica and Greenland by the cover, and anything above 70 degrees with ice
wcol = land.water_colour(h, 6.0)
img = land.mix(wcol, col, landm)
img = land.mix(img, land.hexrgb('#E9EEF0'), np.clip(cov['ice'], 0, 1) * landm)
img = land.mix(img, land.hexrgb('#16202A'), border * 0.85)
land.save_rgb(OUT + 'globe.png', img)
land.save_l(OUT + 'globe_water.png', 1 - landm)
hn = np.clip(h, 0, 6000) / 6000.0
Image.fromarray((np.sqrt(hn) * 65535).astype(np.uint16)).save(OUT + 'globe_height.png')
print('written', img.shape)
