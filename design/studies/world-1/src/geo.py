# Geography for the world studies: heights, land cover, countries, rivers, towns, roads, cut to a box of longitude and latitude.
# Sources (see README of the studies): heights and the coarse cover from MinecraftEarthMap (NASA Visible Earth, ESA GlobCover),
# countries from Natural Earth via world-atlas, rivers, lakes, towns, built-up areas and roads from Natural Earth.
import json, math, functools
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

Image.MAX_IMAGE_PIXELS = None
MC = '/home/claude/demsrc/mc/images/'
NE = '/home/claude/demsrc/ne/'
ATLAS = '/home/claude/ai3d/node_modules/world-atlas/countries-10m.json'
W_SRC, H_SRC = 21504, 10752


def x_src(lon): return (lon + 180) / 360 * 21600 - 48
def y_src(lat): return (90 - lat) / 180 * 10800 - 24


@functools.lru_cache(None)
def _img(name):
    return Image.open(MC + name)


def _crop_src(name, lon0, lat0, lon1, lat1, pad=4):
    x0, x1 = x_src(lon0), x_src(lon1)
    y0, y1 = y_src(lat1), y_src(lat0)
    box = (int(math.floor(x0)) - pad, int(math.floor(y0)) - pad, int(math.ceil(x1)) + pad, int(math.ceil(y1)) + pad)
    return np.asarray(_img(name).crop(box)), box, (x0, y0, x1, y1)


def _resample(arr, box, frac, W, H, order=3):
    """Sample arr (cropped at box) on a W x H grid spanning frac=(x0,y0,x1,y1) in source pixels (pixel centres)."""
    x0, y0, x1, y1 = frac
    xs = x0 + (np.arange(W) + 0.5) / W * (x1 - x0) - box[0] - 0.5
    ys = y0 + (np.arange(H) + 0.5) / H * (y1 - y0) - box[1] - 0.5
    gy, gx = np.meshgrid(ys, xs, indexing='ij')
    return ndi.map_coordinates(arr, [gy, gx], order=order, mode='nearest')


def heights(lon0, lat0, lon1, lat1, W, H):
    raw, box, frac = _crop_src('HeightMap20k.png', lon0, lat0, lon1, lat1)
    lev = raw.astype(np.float32) / 257.0
    m = np.where(lev >= 62, (lev - 62) * 78.0, (lev - 62) * 290.0)
    m = ndi.gaussian_filter(m, 0.8)
    return _resample(m, box, frac, W, H, order=3).astype(np.float32)


COVER = {(0, 148, 255): 0, (255, 255, 0): 1, (0, 255, 0): 2, (150, 150, 150): 3, (255, 127, 0): 4, (127, 0, 0): 5, (0, 127, 127): 6, (255, 255, 255): 7}
# 0 water, 1 desert, 2 vegetated, 3 sparse or rock, 4 forest, 5 other, 6 wetland, 7 ice


def cover(lon0, lat0, lon1, lat1, W, H):
    raw, box, frac = _crop_src('globecover20k.png', lon0, lat0, lon1, lat1)
    cls = np.full(raw.shape[:2], 2, np.uint8)
    for rgb, k in COVER.items():
        cls[(raw[..., 0] == rgb[0]) & (raw[..., 1] == rgb[1]) & (raw[..., 2] == rgb[2])] = k
    # soft weights per class, so the edges blend instead of stepping
    out = {}
    for k, name in [(1, 'desert'), (3, 'sparse'), (4, 'forest'), (7, 'ice')]:
        w = ndi.gaussian_filter((cls == k).astype(np.float32), 1.6)
        out[name] = np.clip(_resample(w, box, frac, W, H, order=1), 0, 1)
    return out


# ---------- vectors
@functools.lru_cache(None)
def _atlas():
    topo = json.load(open(ATLAS))
    sc, tr = topo['transform']['scale'], topo['transform']['translate']
    arcs = []
    for a in topo['arcs']:
        x = y = 0; pts = []
        for dx, dy in a:
            x += dx; y += dy; pts.append((x * sc[0] + tr[0], y * sc[1] + tr[1]))
        arcs.append(pts)
    return topo, arcs


def countries():
    topo, arcs = _atlas()
    def ring(idx):
        out = []
        for i in idx:
            a = arcs[i] if i >= 0 else arcs[~i][::-1]
            out += a if not out else a[1:]
        return out
    res = []
    for g in topo['objects']['countries']['geometries']:
        if g['type'] == 'Polygon': polys = [g['arcs']]
        elif g['type'] == 'MultiPolygon': polys = g['arcs']
        else: continue
        res.append((g['properties'].get('name', g.get('id')), str(g.get('id')), [[ring(r) for r in p] for p in polys]))
    return res


class Frame:
    """A box of longitude and latitude, drawn at W x H cells, equirectangular."""
    def __init__(self, lon0, lat0, lon1, lat1, W, H):
        self.lon0, self.lat0, self.lon1, self.lat1, self.W, self.H = lon0, lat0, lon1, lat1, W, H
    def px(self, lon, lat):
        return ((lon - self.lon0) / (self.lon1 - self.lon0) * self.W, (self.lat1 - lat) / (self.lat1 - self.lat0) * self.H)
    def lonlat(self, x, y):
        return (self.lon0 + x / self.W * (self.lon1 - self.lon0), self.lat1 - y / self.H * (self.lat1 - self.lat0))
    def km_per_cell(self):
        latc = (self.lat0 + self.lat1) / 2
        return ((self.lon1 - self.lon0) / self.W * 111.32 * math.cos(math.radians(latc)), (self.lat1 - self.lat0) / self.H * 110.57)
    def draw_polys(self, polys, value=255, img=None, mode='L'):
        img = img or Image.new(mode, (self.W, self.H), 0)
        d = ImageDraw.Draw(img)
        for p in polys:
            outer = [self.px(*q) for q in p[0]]
            if len(outer) > 2: d.polygon(outer, fill=value)
            for hole in p[1:]:
                h = [self.px(*q) for q in hole]
                if len(h) > 2: d.polygon(h, fill=0)
        return img
    def in_box(self, pts, margin=2.0):
        return any(self.lon0 - margin <= x <= self.lon1 + margin and self.lat0 - margin <= y <= self.lat1 + margin for x, y in pts)


def country_map(fr):
    """id map (0 = sea), names by id, land mask (0..1, antialiased 4x)"""
    names = {}
    ids = Image.new('I', (fr.W, fr.H), 0)
    big = Frame(fr.lon0, fr.lat0, fr.lon1, fr.lat1, fr.W * 4, fr.H * 4)
    land = Image.new('L', (big.W, big.H), 0)
    k = 0
    for name, cid, polys in countries():
        ps = [p for p in polys if fr.in_box(p[0])]
        if not ps: continue
        k += 1; names[k] = name
        fr.draw_polys(ps, k, ids, 'I')
        big.draw_polys(ps, 255, land)
    landm = np.asarray(land.resize((fr.W, fr.H), Image.BOX), np.float32) / 255.0
    return np.asarray(ids, np.int32), names, landm


def border_distance(idmap, km):
    """distance in km to the nearest cell of another country (land borders only)"""
    out = np.full(idmap.shape, 1e9, np.float32)
    ids = [i for i in np.unique(idmap) if i]
    edge = np.zeros(idmap.shape, bool)
    for i in ids:
        m = idmap == i
        other = (idmap != i) & (idmap != 0)
        near = ndi.binary_dilation(other, iterations=1) & m
        edge |= near
    d = ndi.distance_transform_edt(~edge, sampling=(km[1], km[0]))
    return d.astype(np.float32)


@functools.lru_cache(None)
def _geojson(name):
    return json.load(open(NE + name + '.geojson'))


def lines(name, fr, keep=lambda p: True):
    out = []
    for f in _geojson(name)['features']:
        g = f['geometry']
        if not g or not keep(f['properties']): continue
        parts = g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']] if g['type'] == 'LineString' else []
        for p in parts:
            if fr.in_box(p, 0.5): out.append((f['properties'], p))
    return out


def polygons(name, fr, keep=lambda p: True):
    out = []
    for f in _geojson(name)['features']:
        g = f['geometry']
        if not g or not keep(f['properties']): continue
        ps = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']] if g['type'] == 'Polygon' else []
        for p in ps:
            if fr.in_box(p[0], 0.5): out.append((f['properties'], p))
    return out


def places(fr, min_pop=0):
    out = []
    for f in _geojson('ne_10m_populated_places_simple')['features']:
        p = f['properties']; lon, lat = f['geometry']['coordinates']
        if fr.lon0 <= lon <= fr.lon1 and fr.lat0 <= lat <= fr.lat1 and (p.get('pop_max') or 0) >= min_pop:
            out.append((p['name'], lon, lat, p.get('pop_max') or 0, p.get('adm0name')))
    return sorted(out, key=lambda t: -t[3])


def fbm(shape, scales, seed=0, amps=None):
    """sum of smoothed random noise at several scales (in cells)"""
    rng = np.random.default_rng(seed)
    out = np.zeros(shape, np.float32)
    amps = amps or [1.0 / (i + 1) for i in range(len(scales))]
    for s, a in zip(scales, amps):
        small = (max(2, int(shape[0] / s) + 3), max(2, int(shape[1] / s) + 3))
        n = rng.standard_normal(small).astype(np.float32)
        z = ndi.zoom(n, (shape[0] / small[0] * 1.0001, shape[1] / small[1] * 1.0001), order=3)[:shape[0], :shape[1]]
        if z.shape != shape:
            z = np.pad(z, ((0, shape[0] - z.shape[0]), (0, shape[1] - z.shape[1])), mode='edge')
        out += a * z
    return out
