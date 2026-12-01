# The four events as stills: war, protest, poverty, prosperity. Three frames each: before, during, after.
import sys, math, random, time, json
sys.path.insert(0, '/home/claude/world')
import numpy as np
from PIL import Image, ImageDraw
import geo, shots
import scene as S
import props as Pr
from mathutils import Vector

EVENTS = {
    'war': dict(box=(36.55, 36.05, 37.75, 37.10), mesh=(1050, 920), tex=3, exag=2.5, groove=0.45, gdepth=0.35, seed=5),
    'protest': dict(box=(30.95, 29.86, 31.55, 30.26), mesh=(1000, 720), tex=3, exag=2.5, groove=0.3, gdepth=0.2, seed=6),
    'poverty': dict(box=(21.35, 37.95, 22.15, 38.45), mesh=(1000, 760), tex=3, exag=2.5, groove=0.3, gdepth=0.2, seed=7),
    'prosperity': dict(box=(-6.15, 35.55, -5.45, 35.95), mesh=(1000, 700), tex=3, exag=2.5, groove=0.3, gdepth=0.2, seed=8),
}


def prepare(name, variant=None, **kw):
    e = EVENTS[name]
    return shots.prepare(variant or name, e['box'], e['mesh'], e['tex'], e['exag'], e['groove'], e['gdepth'], seed=e['seed'], taper=0.03, **kw)


def base(name, sun=None, fill=(0.17, 0.23, 0.32), fill_strength=0.6, haze=None, sky_space='#0B1218', variant=None):
    S.reset()
    e = EVENTS[name]
    S.HAZE.update(haze or dict(dist=120.0, start=40.0, amount=0.35, colour=(0.50, 0.60, 0.72)))
    S.world(space=S.srgb(sky_space), fill=fill, fill_strength=fill_strength)
    P = prepare(name)
    S.globe(shots.TEX + 'globe.png', shots.TEX + 'globe_water.png', radius_drop=0.3, segs=(1440, 720), height_path=None)
    tex = shots.TEX + (variant or name) + '_tex.png'
    S.patch(P['frame'], P['h_km'], tex, shots.TEX + name + '_water.png', name)
    T = shots.Terrain(name, e['box'])
    return P, T


# ---------- geography helpers
def is_land(name, lon, lat):
    e = EVENTS[name]; b = e['box']
    ids = _ids(name)
    H, W = ids.shape
    x = int((lon - b[0]) / (b[2] - b[0]) * W); y = int((b[3] - lat) / (b[3] - b[1]) * H)
    if not (0 <= x < W and 0 <= y < H): return False
    return ids[y, x] != 0


_cache = {}
def _ids(name):
    if name not in _cache: _cache[name] = np.load(shots.TEX + name + '_ids.npy')
    return _cache[name]


def country_at(name, lon, lat):
    e = EVENTS[name]; b = e['box']; ids = _ids(name); H, W = ids.shape
    x = int((lon - b[0]) / (b[2] - b[0]) * W); y = int((b[3] - lat) / (b[3] - b[1]) * H)
    if not (0 <= x < W and 0 <= y < H): return None
    meta = json.load(open(shots.TEX + name + '_meta.json'))
    return meta['names'].get(str(int(ids[y, x])))


def urban_points(name, spacing_km, rnd, box_only=None):
    """points inside built-up areas, on a jittered grid"""
    e = EVENTS[name]; b = e['box']
    u = np.load(shots.TEX + name + '_urban.npy').astype(np.float32)
    H, W = u.shape
    fr = geo.Frame(b[0], b[1], b[2], b[3], W, H)
    kx, ky = fr.km_per_cell()
    step = max(1, int(spacing_km / ((kx + ky) / 2)))
    pts = []
    for y in range(0, H, step):
        for x in range(0, W, step):
            xx = min(W - 1, x + rnd.randint(0, step - 1)); yy = min(H - 1, y + rnd.randint(0, step - 1))
            if u[yy, xx] > 0.5:
                lon, lat = fr.lonlat(xx + 0.5, yy + 0.5)
                if box_only and not (box_only[0] <= lon <= box_only[2] and box_only[1] <= lat <= box_only[3]): continue
                pts.append((lon, lat, float(u[yy, xx])))
    return pts


def road_lines(name, min_len_pts=2):
    e = EVENTS[name]; b = e['box']
    fr = geo.Frame(*b, 10, 10)
    return [l for p, l in geo.lines('ne_10m_roads', fr) if len(l) >= min_len_pts]


def along(line, spacing_km, start=0.0, end=1.0):
    """points every spacing along a polyline (lon, lat), with heading"""
    pts = [np.array(p, float) for p in line]
    seg = []
    total = 0
    for a, c in zip(pts[:-1], pts[1:]):
        lat = (a[1] + c[1]) / 2
        d = math.hypot((c[0] - a[0]) * 111.32 * math.cos(math.radians(lat)), (c[1] - a[1]) * 110.57)
        seg.append((a, c, d)); total += d
    out = []
    s = start * total
    while s <= end * total:
        acc = 0
        for a, c, d in seg:
            if acc + d >= s and d > 0:
                t = (s - acc) / d; p = a + (c - a) * t
                lat = p[1]
                hd = math.degrees(math.atan2((c[0] - a[0]) * math.cos(math.radians(lat)), (c[1] - a[1])))
                out.append((p[0], p[1], hd)); break
            acc += d
        s += spacing_km
    return out


def line_between(a, b, n=20, wobble_km=0.0, rnd=None):
    pts = []
    for i in range(n + 1):
        t = i / n
        lon = a[0] + (b[0] - a[0]) * t; lat = a[1] + (b[1] - a[1]) * t
        if wobble_km and rnd:
            dx, dy = Pr.km_to_deg(lat, rnd.uniform(-wobble_km, wobble_km), rnd.uniform(-wobble_km, wobble_km))
            if 0 < i < n: lon += dx; lat += dy
        pts.append((lon, lat))
    return pts


# ---------- towns and villages
_water = {}
def wet(name, lon, lat):
    if name not in _water:
        _water[name] = np.asarray(Image.open(shots.TEX + name + '_water.png'), np.float32) / 255
    w = _water[name]; b = EVENTS[name]['box']; H, W = w.shape
    x = int((lon - b[0]) / (b[2] - b[0]) * W); y = int((b[3] - lat) / (b[3] - b[1]) * H)
    if not (0 <= x < W and 0 <= y < H): return True
    return w[max(0, y - 2):y + 3, max(0, x - 2):x + 3].max() > 0.3


def town(pl, name, rnd, spacing_km=0.32, scale=12.0, heights=(8, 22), lit=False, ruin=0.0, box_only=None, towers=0, tower_h=(60, 110), keep=None, empty=0.0):
    pts = [p for p in urban_points(name, spacing_km, rnd, box_only) if not wet(name, p[0], p[1])]
    objs = []
    for lon, lat, w in pts:
        if keep and not keep(lon, lat): continue
        if rnd.random() < empty: continue
        if rnd.random() < ruin:
            me = Pr.building(rnd.choice([14, 18, 22]), rnd.choice([10, 12, 14]), 3, rnd.randint(0, 2))
        elif towers and rnd.random() < towers:
            me = Pr.tower(rnd.choice(range(tower_h[0], tower_h[1] + 1, 10)), lit)
        else:
            h = rnd.choice(range(heights[0], heights[1] + 1, 3))
            me = Pr.building(rnd.choice([14, 18, 22, 26]), rnd.choice([10, 12, 14, 16]), h, rnd.randint(0, 2), lit)
        objs.append(pl.put(me, lon, lat, rnd.choice([0, 90]) + rnd.uniform(-8, 8), scale=scale))
    return objs


def villages(pl, name, rnd, n=40, scale=12.0, avoid=None, lit=False, ruin=0.0, emptied=0.0):
    e = EVENTS[name]; b = e['box']
    hm = np.load(shots.TEX + name + '_hm.npy'); H, W = hm.shape
    fr = geo.Frame(*b, W, H)
    made = 0; tries = 0; spots = []
    while made < n and tries < n * 40:
        tries += 1
        lon = rnd.uniform(b[0] + 0.03, b[2] - 0.03); lat = rnd.uniform(b[1] + 0.03, b[3] - 0.03)
        x, y = fr.px(lon, lat); x, y = int(x), int(y)
        if hm[y, x] < 5 or hm[y, x] > 1100: continue
        if not is_land(name, lon, lat): continue
        if avoid and avoid(lon, lat): continue
        made += 1; spots.append((lon, lat))
        k = rnd.randint(5, 12)
        for i in range(k):
            dx, dy = rnd.gauss(0, 0.35), rnd.gauss(0, 0.35)
            lo, la = Pr.offset(lon, lat, dx, dy)
            if rnd.random() < emptied: continue
            if rnd.random() < ruin:
                me = Pr.building(12, 10, 2, rnd.randint(0, 2))
            else:
                me = Pr.building(rnd.choice([10, 12, 14]), rnd.choice([8, 10]), rnd.choice([5, 7, 9]), rnd.randint(0, 2), lit)
            pl.put(me, lo, la, rnd.uniform(0, 90), scale=scale)
    return spots


def column(pl, me_fn, pts, scale, rnd, jitter_km=0.0, every=1, n_types=1):
    out = []
    for i, (lon, lat, hd) in enumerate(pts):
        if i % every: continue
        if jitter_km:
            lon, lat = Pr.offset(lon, lat, rnd.gauss(0, jitter_km), rnd.gauss(0, jitter_km))
        me = me_fn(i % n_types) if n_types > 1 else me_fn()
        out.append(pl.put(me, lon, lat, hd + rnd.uniform(-6, 6), scale=scale))
    return out


def crowd(pl, centre, radius_km, n, scale, rnd, keep=None, bundle=False, flags=0.0, heading=None, sigma=0.5, light=False):
    out = []
    for i in range(n):
        r = radius_km * math.sqrt(rnd.random()) if sigma is None else abs(rnd.gauss(0, radius_km * sigma))
        a = rnd.uniform(0, 2 * math.pi)
        lon, lat = Pr.offset(centre[0], centre[1], r * math.cos(a), r * math.sin(a))
        if keep and not keep(lon, lat): continue
        me = Pr.person_bundle(i) if bundle else Pr.person(i, light)
        hd = heading if heading is not None else math.degrees(math.atan2(-math.cos(a), -math.sin(a)))
        out.append(pl.put(me, lon, lat, hd + rnd.uniform(-30, 30), scale=scale))
        if flags and rnd.random() < flags:
            pl.put(Pr.flag(rnd.choice(['flag', 'banner'])), lon, lat, rnd.uniform(0, 360), scale=scale * 0.7)
    return out


def smoke(pl, lon, lat, size_km, rnd, dark=True, height=2.2, lean_deg=60, density=5.0):
    """a plume size_km wide at the top, height times that tall, drifting toward lean_deg; a fire at its foot"""
    me = Pr.plume(rnd.randint(0, 9999), height, 0.5, dark, density)
    s = size_km * 1000.0
    o = pl.put(me, lon, lat, lean_deg + rnd.uniform(-10, 10), scale=s, lift=-0.05)
    f = pl.put(Pr.smoke_column(1, 0.2, True), lon, lat, 0, scale=size_km * 1000 * 0.35, lift=-0.02)
    return o


def scorch(pl, lon, lat, size_km, rnd):
    return pl.put(Pr.scorch(), lon, lat, rnd.uniform(0, 360), scale=size_km * 1000.0, lift=0.01, sx=rnd.uniform(0.7, 1.3))
