# The colour model of the land: natural colours drawn by rule from height, slope, latitude and the coarse cover,
# with field parcels, forest canopy and towns as detail. Writes the textures and height grids the scenes use.
import math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
import geo


def hexrgb(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


P = {k: hexrgb(v) for k, v in dict(
    wheat='#B9A85E', wheat_g='#8F9B4E', meadow='#9FAA62', plough='#9A7C58', olive='#7A7D4A', green='#6F8646', fallow='#A99A72',
    forest='#3F5C37', conifer='#304A34', maquis='#666A40', pasture='#8C9757', alpine='#8E9062',
    dry='#B09A68', steppe='#B7A47A', sand='#D7C095', sand2='#E2CCA0', hamada='#9C8566', rockd='#B49B76',
    rock='#8C857B', snow='#EEF1F2', urban='#A49C92', urban_d='#7F786F',
    shallow='#3B7C8B', mid='#235876', deep='#16344D', lake='#2C6274', river='#336C7C',
    seam='#16202A').items()}


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def mix(a, b, t):
    t = t[..., None] if np.ndim(t) == 2 else t
    return a * (1 - t) + b * t


def _parcels_dir(H, W, sp, theta, stretch, rng):
    c, s_ = math.cos(theta), math.sin(theta)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = (xx * c + yy * s_) / stretch
    v = (-xx * s_ + yy * c) * 1.0
    umin, vmin = u.min(), v.min()
    nx, ny = int((u.max() - umin) / sp) + 3, int((v.max() - vmin) / sp) + 3
    gx, gy = np.meshgrid(np.arange(nx) * sp + umin - sp, np.arange(ny) * sp + vmin - sp)
    pts = np.stack([gx.ravel() + rng.uniform(-.3, .3, gx.size) * sp, gy.ravel() + rng.uniform(-.3, .3, gy.size) * sp], 1)
    tree = cKDTree(pts)
    d, idx = tree.query(np.stack([u.ravel(), v.ravel()], 1), k=2, workers=2)
    return idx[:, 0].reshape(H, W), ((d[:, 1] - d[:, 0]) * 1.0).reshape(H, W)


def parcels(shape, cell_km, seed=1, size_km=0.9):
    """field parcels, longer than wide, in two orientations that change from district to district"""
    H, W = shape
    sp = max(1.5, size_km / cell_km)
    rng = np.random.default_rng(seed)
    i1, e1 = _parcels_dir(H, W, sp, rng.uniform(0, math.pi), 2.2, rng)
    i2, e2 = _parcels_dir(H, W, sp, rng.uniform(0, math.pi), 1.8, rng)
    zone = geo.fbm((H, W), [max(4, 14 / cell_km)], seed + 99) > 0
    idx = np.where(zone, i1, i2 + i1.max() + 1)
    edge = np.where(zone, e1, e2)
    return idx, edge


HUMID = ['#7F9349', '#93A458', '#ABA45E', '#977E5C', '#73893F', '#A0A06A', '#889A50']
DRY = ['#BDA46A', '#A88E66', '#B5A57A', '#8F8C58', '#9E9A62', '#C4B289', '#AF9868']


def land_colour(h, slope, lat, cov, fr, cell_km, seed=3, detail=True, dryness_extra=0.0):
    """h metres, slope (metres per km), lat grid, cover weights; returns RGB 0..1 (sRGB), forest weight, farmland weight"""
    H, W = h.shape
    n1 = geo.fbm((H, W), [max(3, 40 / cell_km), max(2, 12 / cell_km)], seed, [1.0, 0.4])
    n2 = geo.fbm((H, W), [max(3, 25 / cell_km), max(2, 8 / cell_km)], seed + 7, [1.0, 0.3])
    snowline = 2750 + np.where(lat < 46, (46 - lat) * 190, (46 - lat) * 110) + n1 * 120
    treeline = snowline - 700
    near_desert = ndi.gaussian_filter(cov['desert'], max(1, 50 / cell_km))
    dry = np.clip((42.5 - lat) / 8, 0, 1) * 0.5 + near_desert * 0.9 + cov['sparse'] * 0.25 + dryness_extra
    dry = np.clip(dry + n2 * 0.05, 0, 1)
    desert = np.clip(cov['desert'] * 1.15 - 0.05, 0, 1)
    # farmland: gentle ground below the mountains, wherever it is not desert
    flat = 1 - smoothstep(35, 110, slope)
    crop_w = np.clip(flat * (1 - smoothstep(1100, 1700, h)) * (1 - desert) * (1 - cov['forest'] * 0.8) * (1 - cov['ice']), 0, 1)
    rng = np.random.default_rng(seed + 11)
    if detail and cell_km < 0.25:
        idx, edge = parcels((H, W), cell_km, seed, size_km=0.55 + 0.25 * float(dry.mean()))
        n = idx.max() + 1
        hum = np.stack([hexrgb(c) for c in HUMID]); dr = np.stack([hexrgb(c) for c in DRY])
        pick = rng.integers(0, len(HUMID), n)
        flat_i = idx.ravel()
        d_at = np.zeros(n, np.float32); np.maximum.at(d_at, flat_i, dry.ravel())
        pc = hum[pick] * (1 - d_at[:, None]) + dr[pick] * d_at[:, None]
        pc *= (1 + rng.uniform(-.04, .04, n))[:, None]
        pc = pc * 0.75 + pc.mean(0, keepdims=True) * 0.25
        fields = pc[idx]
        orchard = (rng.random(n) < 0.12 + 0.25 * d_at)[idx]
        dots = (geo.fbm((H, W), [1.0], seed + 31) > 0.9).astype(np.float32)
        fields = mix(fields, hexrgb('#55603A'), dots * orchard * 0.8)
        hedge = smoothstep(0.0, 1.0, edge)
        fields = mix(mix(hexrgb('#66733F'), hexrgb('#94875C'), dry), fields, 0.78 + 0.22 * hedge)
    else:
        t = np.clip(n1 * 0.5 + 0.5, 0, 1)
        fh = mix(hexrgb('#7E9448'), hexrgb('#A3A56A'), t)
        fd = mix(hexrgb('#B9A879'), hexrgb('#A88C61'), t)
        fields = mix(fh, fd, dry)
    # forest: where the cover says so, and on humid slopes and hills
    humid = 1 - dry
    nf = 0.6 if cell_km < 0.6 else (0.35 if cell_km < 2 else 0.12)
    forest_w = np.clip(cov['forest'] * 0.9 + humid * (smoothstep(0.15, 0.6, n1 * nf + slope / 220 + smoothstep(450, 1100, h) * 0.5 + (0.12 if cell_km >= 2 else 0))), 0, 1)
    if cell_km >= 2: forest_w = ndi.gaussian_filter(forest_w, 1.5) * 0.75
    forest_w *= (1 - smoothstep(treeline - 150, treeline + 150, h)) * (1 - desert)
    canopy = mix(hexrgb('#456238'), hexrgb('#2F4A33'), smoothstep(800, 1500, h))
    canopy = mix(canopy, hexrgb('#6A6C42'), np.clip(dry * 1.2, 0, 1))
    if detail and cell_km < 0.6:
        speck = geo.fbm((H, W), [1.6, 1.0], seed + 21)
        canopy = canopy * (1 + 0.12 * np.clip(speck, -1.5, 1.5)[..., None])
    pasture = mix(hexrgb('#8C9A57'), hexrgb('#8E9062'), smoothstep(1300, 2100, h))
    pasture = mix(pasture, hexrgb('#B3A06E'), dry * 0.85)
    c = mix(pasture, canopy, forest_w)
    c = mix(c, fields, crop_w * (1 - forest_w * 0.7))
    # steppe, then desert
    st = mix(hexrgb('#B9A67B'), hexrgb('#A8936A'), np.clip(n2 * 0.4 + 0.5, 0, 1))
    c = mix(c, st, np.clip(cov['sparse'] * 0.7 * (1 - crop_w * 0.6), 0, 1))
    ds = mix(hexrgb('#D9C297'), hexrgb('#E3CDA2'), np.clip(n1 * 0.35 + 0.5, 0, 1))
    ds = mix(ds, hexrgb('#A98F6C'), np.clip(smoothstep(450, 1300, h) * 0.6, 0, 0.7))
    ds = mix(ds, hexrgb('#B49A75'), np.clip(slope / 140, 0, 0.6))
    c = mix(c, ds, desert)
    # rock, then snow
    rock_w = np.clip(smoothstep(treeline, treeline + 450, h) + smoothstep(170, 380, slope) * 0.55, 0, 1) * (1 - desert * 0.6)
    c = mix(c, hexrgb('#8B857C'), rock_w)
    snow_w = np.clip(smoothstep(snowline - 100, snowline + 250, h) * (1 - smoothstep(420, 750, slope) * 0.6) + cov['ice'] * 0.3 * smoothstep(1800, 2600, h), 0, 1)
    c = mix(c, hexrgb('#EDF0F1'), snow_w)
    return np.clip(c, 0, 1), forest_w * (1 - crop_w), crop_w


def water_colour(h, cell_km, seed=5):
    depth = np.clip(-h, 0, 6000)
    t1 = smoothstep(0, 120, depth); t2 = smoothstep(150, 2500, depth)
    c = mix(P['shallow'], P['mid'], t1)
    c = mix(c, P['deep'], t2)
    return c


def slope_of(h_m, cell_km):
    gy, gx = np.gradient(h_m, cell_km[1], cell_km[0])
    return np.hypot(gx, gy) / 1.0  # metres per km


def build(fr, tex_mult=2, exag=3.0, groove_km=0.0, groove_depth_km=0.0, seed=3, detail=True, rivers=True, urban=True,
          height_detail=True, dryness_extra=0.0):
    """Returns mesh grid heights (km, exaggerated, sea at 0), and texture arrays at tex_mult x the mesh grid."""
    W, H = fr.W, fr.H
    TW, TH = W * tex_mult, H * tex_mult
    tf = geo.Frame(fr.lon0, fr.lat0, fr.lon1, fr.lat1, TW, TH)
    kc = tf.km_per_cell(); cell = (kc[0] + kc[1]) / 2
    h = geo.heights(fr.lon0, fr.lat0, fr.lon1, fr.lat1, TW, TH)
    ids, names, landm = geo.country_map(tf)
    # land is where the vector outline says; heights follow
    if height_detail:
        relief = ndi.uniform_filter(np.abs(h - ndi.gaussian_filter(h, 6)), 9)
        amp = 5 + relief * 0.55 + np.clip(h, 0, None) * 0.025
        d = geo.fbm(h.shape, [max(2, 1.5 / cell), max(2, 4 / cell), max(2, 10 / cell)], seed + 40, [0.25, 0.45, 0.6])
        ridge = 1 - np.abs(geo.fbm(h.shape, [max(2, 3 / cell), max(2, 8 / cell)], seed + 41))
        h = h + (d * amp + (ridge - 0.5) * amp * 0.5) * (h > 0)
    coast = ndi.distance_transform_edt(landm < 0.5, sampling=(kc[1], kc[0]))
    h_land = np.maximum(h, 4 + coast * 6)            # keep coasts above water where the outline says land
    h = np.where(landm >= 0.5, h_land, np.minimum(h, -2))
    lat = np.linspace(fr.lat1, fr.lat0, TH)[:, None] * np.ones((1, TW), np.float32)
    cov = geo.cover(fr.lon0, fr.lat0, fr.lon1, fr.lat1, TW, TH)
    sl = slope_of(h, kc)
    col, forest_w, crop_w = land_colour(h, sl, lat, cov, tf, cell, seed, detail, dryness_extra)
    wcol = water_colour(h, cell)
    img = mix(wcol, col, landm)
    water = 1 - landm
    # lakes and rivers
    if rivers:
        lk = Image.new('L', (TW, TH), 0)
        for name in ('ne_10m_lakes', 'ne_10m_lakes_europe'):
            for props, poly in geo.polygons(name, tf):
                tf.draw_polys([poly], 255, lk)
        lkm = np.asarray(lk, np.float32) / 255
        rv = Image.new('L', (TW, TH), 0); dr = ImageDraw.Draw(rv)
        for name in ('ne_10m_rivers_lake_centerlines', 'ne_10m_rivers_europe'):
            for props, line in geo.lines(name, tf):
                sr = props.get('scalerank', 6) or 6
                wkm = max(0.12, 0.9 - 0.08 * sr)
                wpx = max(1, int(round(wkm / cell)))
                dr.line([tf.px(*q) for q in line], fill=255, width=wpx, joint='curve')
        rvm = np.asarray(rv, np.float32) / 255 * (landm > 0.5)
        img = mix(img, P['lake'], lkm * landm)
        img = mix(img, P['river'], rvm)
        water = np.clip(water + lkm * landm + rvm * 0.7, 0, 1)
        h = np.where((lkm > 0.5) & (landm > 0.5), np.minimum(h, ndi.minimum_filter(h, 5)), h)
    urb = np.zeros((TH, TW), np.float32)
    if urban:
        u = Image.new('L', (TW, TH), 0)
        for props, poly in geo.polygons('ne_10m_urban_areas', tf):
            tf.draw_polys([poly], 255, u)
        urb = ndi.gaussian_filter(np.asarray(u, np.float32) / 255, 0.6) * (landm > 0.5)
        if detail and cell < 0.25:
            blocks = (geo.fbm((TH, TW), [1.3, 2.5], seed + 61) > 0).astype(np.float32)
            uc = mix(P['urban'], P['urban_d'], blocks * 0.6)
        else:
            uc = mix(P['urban'], P['urban_d'], 0.3) * np.ones((TH, TW, 1), np.float32)
        img = mix(img, uc, urb * 0.9)
    # seams: land borders as a narrow cut
    bd = None
    if groove_km > 0:
        bd = geo.border_distance(ids, kc)
        g = 1 - smoothstep(groove_km * 0.5, groove_km * 0.5 + cell * 1.2, bd)
        img = mix(img, img * 0.38 + P['seam'] * 0.12, g * (landm > 0.5))
        h = h - g * groove_depth_km * 1000 / exag * (landm > 0.5)
    # mesh heights at the mesh grid
    hk = ndi.zoom(h, (H / TH, W / TW), order=1) if tex_mult != 1 else h
    hk = np.where(hk > 0, hk, 0.0) / 1000.0 * exag
    return dict(h_km=hk.astype(np.float32), tex=np.clip(img, 0, 1), water=np.clip(water, 0, 1), urban=urb, ids=ids, names=names,
                land=landm, forest=forest_w, crop=crop_w, h_m=h, frame=fr, tframe=tf, border=bd)


def save_rgb(path, a):
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path)


def save_l(path, a):
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), 'L').save(path)
