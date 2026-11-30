# Record of how the data was made, as it ran in the design session. It reads and writes fixed paths on that machine.
# Not a build step. See the README of this prototype.
# Textures for the realistic Earth in the hall.
# The coast is a smooth distance field from vector data, so it stays sharp at any zoom; land and sea
# colours are kept in separate textures so neither bleeds into the other. The Mediterranean, where the
# match is played, gets its own layer at five times the detail.
import json, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
Image.MAX_IMAGE_PIXELS = None
T = '/home/claude/ai3d/dist/tex/'
MC = '/home/claude/demsrc/mc/images/'
GW, GH = 4096, 2048
MED = (-13.0, 45.0, 24.0, 50.0)                     # lon0, lon1, lat0, lat1
PPD = 60                                            # pixels per degree of the regional layer
MW, MH = int((MED[1] - MED[0]) * PPD), int((MED[3] - MED[2]) * PPD)

# ---------- vector data
topo = json.load(open('/home/claude/ai3d/node_modules/world-atlas/land-10m.json'))
sc = topo['transform']['scale']; tr = topo['transform']['translate']; ARCS = []
for a in topo['arcs']:
    x = y = 0; pts = []
    for dx, dy in a:
        x += dx; y += dy; pts.append((x * sc[0] + tr[0], y * sc[1] + tr[1]))
    ARCS.append(pts)
def ring(idx):
    out = []
    for i in idx:
        a = ARCS[i] if i >= 0 else ARCS[~i][::-1]
        out += a if not out else a[1:]
    return out
LAND = []
for g in topo['objects']['land']['geometries']:
    for poly in ([g['arcs']] if g['type'] == 'Polygon' else g['arcs']):
        LAND.append([ring(r) for r in poly])
LAKES = []
for f in json.load(open('/home/claude/demsrc/ne/ne_10m_lakes.geojson'))['features']:
    g = f['geometry']; rank = f['properties'].get('scalerank', 9)
    if g is None: continue
    for poly in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']):
        LAKES.append((rank, [[(c[0], c[1]) for c in r] for r in poly]))

def raster(w, h, lon0, lon1, lat0, lat1, lake_rank):
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im)
    px = lambda p: ((p[0] - lon0) / (lon1 - lon0) * w, (lat1 - p[1]) / (lat1 - lat0) * h)
    def vis(r):
        xs = [p[0] for p in r]; ys = [p[1] for p in r]
        return not (max(xs) < lon0 or min(xs) > lon1 or max(ys) < lat0 or min(ys) > lat1)
    def cont(r):                                     # the map data is stitched across the date line: make each ring continuous in longitude
        out = [r[0]]; prev = r[0][0]
        for q in r[1:]:
            dl = q[0] - prev; dl = dl - 360 if dl > 180 else dl + 360 if dl < -180 else dl
            out.append((out[-1][0] + dl, q[1])); prev = q[0]
        if abs(out[-1][0] - out[0][0]) > 180:        # the ring goes once round a pole: close it over that pole
            pole = -90.0 if sum(q[1] for q in r) < 0 else 90.0
            out += [(out[-1][0], pole), (out[0][0], pole)]
        return out
    for rs0 in LAND:
        rs1 = [cont(r) for r in rs0]
        for sh in (-360, 0, 360):
            rs = [[(q[0] + sh, q[1]) for q in r] for r in rs1]
            if not vis(rs[0]): continue
            d.polygon([px(q) for q in rs[0]], fill=255)
            for hole in rs[1:]: d.polygon([px(q) for q in hole], fill=0)
    for rank, rs in LAKES:
        if rank > lake_rank or not vis(rs[0]): continue
        d.polygon([px(p) for p in rs[0]], fill=0)
        for hole in rs[1:]: d.polygon([px(p) for p in hole], fill=255)
    return np.array(im) > 127
def sdf(mask, ss):                                   # signed distance in output pixels, positive on land
    d = (ndi.distance_transform_edt(mask) - ndi.distance_transform_edt(~mask)) / ss
    d = ndi.gaussian_filter(d.astype(np.float32), 0.8)
    return d[::ss, ::ss] if ss == 1 else d.reshape(d.shape[0] // ss, ss, d.shape[1] // ss, ss).mean((1, 3))

def fill(img, valid):                                # every invalid pixel takes the nearest valid colour
    idx = ndi.distance_transform_edt(~valid, return_distances=False, return_indices=True)
    return img[idx[0], idx[1]]

# ---------- the whole globe
sdG = sdf(raster(GW * 2, GH * 2, -180, 180, -90, 90, 1), 2)
day = np.asarray(Image.open(T + 'day.jpg').convert('RGB')).astype(np.float32)
r, g, b = day[..., 0], day[..., 1], day[..., 2]
bluish = (b > r * 1.25) & (b > g * 1.02) & (r + g + b < 260)
okL = (sdG > 1.2) & ~(bluish & (sdG < 6))
landC = fill(day, okL)
Image.fromarray(landC.astype(np.uint8)).save(T + 'land.jpg', quality=90, subsampling=0)
okS = sdG < -2.5
seaC = fill(day, okS)
seaS = np.asarray(Image.fromarray(seaC.astype(np.uint8)).resize((1024, 512), Image.LANCZOS)).astype(np.float32)
seaS = np.stack([ndi.gaussian_filter(seaS[..., k], 1.2, mode=('nearest', 'wrap')) for k in range(3)], -1)
Image.fromarray(seaS.clip(0, 255).astype(np.uint8)).save(T + 'sea.jpg', quality=92)
night = np.asarray(Image.open(T + 'night.jpg').convert('L'))
hgt = np.asarray(Image.open(T + 'relief-h.png').convert('L').resize((GW, GH), Image.BILINEAR))
pack = np.stack([np.clip(sdG / 16 + 0.5, 0, 1) * 255, night, hgt], -1).round().astype(np.uint8)
Image.fromarray(pack).save(T + 'pack.jpg', quality=92, subsampling=0)
Image.open(T + 'relief-n.jpg').resize((2048, 1024), Image.LANCZOS).save(T + 'nrm.jpg', quality=90, subsampling=0)
print('globe done')

# ---------- the Mediterranean, at 60 pixels per degree
X = lambda lon: int(round((lon + 180) / 360 * 21600 - 48)); Y = lambda lat: int(round((90 - lat) / 180 * 10800 - 24))
box = (X(MED[0]), Y(MED[3]), X(MED[1]), Y(MED[2])); assert (box[2] - box[0], box[3] - box[1]) == (MW, MH), box
sdM = sdf(raster(MW * 2, MH * 2, MED[0], MED[1], MED[2], MED[3], 4), 2)
landM = sdM > 0
lev = np.asarray(Image.open(MC + 'HeightMap20k.png').crop(box)).astype(np.float32) / 257.0
m = np.where(lev >= 62, (lev - 62) * 78.0, 0.0); m[~landM] = 0
m = ndi.gaussian_filter(m, 1.0)
lat = np.linspace(MED[3], MED[2], MH)[:, None]; cell = 111320.0 / PPD
EXG = 7.0
dzdx = (np.roll(m, -1, 1) - np.roll(m, 1, 1)) / (2 * cell * np.cos(np.radians(lat))) * EXG
dzdy = (np.roll(m, 1, 0) - np.roll(m, -1, 0)) / (2 * cell) * EXG          # towards north
n = np.stack([-dzdx, -dzdy, np.ones_like(m)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)

# colour: the satellite picture gives the tone, the land-cover map gives the edges
u0 = (MED[0] + 180) / 360 * GW; v0 = (90 - MED[3]) / 180 * GH; s = GW / 360 / PPD
yy, xx = np.mgrid[0:MH, 0:MW].astype(np.float32)
co = [v0 + (yy + 0.5) * s - 0.5, u0 + (xx + 0.5) * s - 0.5]
base = np.stack([ndi.map_coordinates(landC[..., k], co, order=3, mode='nearest') for k in range(3)], -1)
gc = np.asarray(Image.open(MC + 'globecover20k.png').crop(box)).astype(np.int32)
key = gc[..., 0] * 65536 + gc[..., 1] * 256 + gc[..., 2]
CL = {'bare': 0xFFFF00, 'green': 0x00FF00, 'sparse': 0x969696, 'crop': 0xFF7F00, 'wood': 0x7F0000, 'wet': 0x007F7F, 'ice': 0xFFFFFF}
known = np.isin(key, list(CL.values())) & landM
cls = np.where(known, key, 0); idx = ndi.distance_transform_edt(~known, return_distances=False, return_indices=True); cls = cls[idx[0], idx[1]]
BIG, SMALL = 36.0, 2.6
num = np.zeros_like(base); wsum = np.zeros((MH, MW), np.float32); own = np.zeros_like(base)
for name, kv in CL.items():
    mk = (cls == kv).astype(np.float32)
    if mk.sum() < 50: continue
    den = ndi.gaussian_filter(mk, BIG) + 1e-4
    mean = np.stack([ndi.gaussian_filter(base[..., k] * mk, BIG) / den for k in range(3)], -1)   # local tone of this class
    w = ndi.gaussian_filter(mk, SMALL)
    num += mean * w[..., None]; wsum += w; own += mean * mk[..., None]
detail = own - num / np.maximum(wsum, 1e-4)[..., None]
col = base + 0.85 * detail
snow = np.clip((m - (2650 + (MED[3] - lat) * 30)) / 650, 0, 1)[..., None]      # high peaks; the line rises towards the south
col = col * (1 - snow) + np.array([205, 210, 218], np.float32) * snow
col = fill(col.clip(0, 255), sdM > 0.6)
Image.fromarray(col.astype(np.uint8)).save(T + 'med-a.jpg', quality=90, subsampling=0)
mb = np.stack([np.clip(sdM / 24 + 0.5, 0, 1), n[..., 0] * 0.5 + 0.5, n[..., 1] * 0.5 + 0.5], -1)
Image.fromarray((mb * 255).round().astype(np.uint8)).save(T + 'med-b.jpg', quality=93, subsampling=0)
json.dump({'med': MED, 'ppd': PPD, 'size': [MW, MH]}, open(T + 'earth.json', 'w'))
Image.fromarray(col.astype(np.uint8)).resize((1160, 520), Image.LANCZOS).save('/home/claude/ai3d/med_prev.png')
print('med done', MW, MH)
