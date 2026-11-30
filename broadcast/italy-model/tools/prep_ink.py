# Record of how the data was made, as it ran in the design session. It reads and writes fixed paths on that machine.
# Not a build step. See the README of this prototype.
# Fields for the inked map: signed distances to coast, to Italy's border and to inland water.
# The shader thresholds these smooth fields per screen pixel, so lines stay sharp at any zoom.
import json, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
Image.MAX_IMAGE_PIXELS = None
BOX = (11081, 2484, 11928, 3276)
def lon_of(x): return (x + 48) / 21600 * 360 - 180
def lat_of(y): return 90 - (y + 24) / 10800 * 180
LON0, LON1 = lon_of(BOX[0]), lon_of(BOX[2]); LAT1, LAT0 = lat_of(BOX[1]), lat_of(BOX[3])
W, H = (BOX[2] - BOX[0]) * 3, (BOX[3] - BOX[1]) * 3          # 2541 x 2376
SS = 2; RW, RH = W * SS, H * SS
RANGE = 12.0                                                  # pixels of W either side of a line
topo = json.load(open('/home/claude/ai3d/node_modules/world-atlas/countries-10m.json'))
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
def polys(g): return [g['arcs']] if g['type'] == 'Polygon' else g['arcs'] if g['type'] == 'MultiPolygon' else []
def px(lon, lat): return ((lon - LON0) / (LON1 - LON0) * RW, (LAT1 - lat) / (LAT1 - LAT0) * RH)
def inbox(pts, pad=1.0):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return not (max(xs) < LON0 - pad or min(xs) > LON1 + pad or max(ys) < LAT0 - pad or min(ys) > LAT1 + pad)
def raster(ids=None):
    im = Image.new('L', (RW, RH), 0); d = ImageDraw.Draw(im)
    for g in topo['objects']['countries']['geometries']:
        if ids is not None and g.get('id') not in ids: continue
        for poly in polys(g):
            rs = [ring(r) for r in poly]
            if not inbox(rs[0]): continue
            d.polygon([px(*p) for p in rs[0]], fill=255)
            for hole in rs[1:]: d.polygon([px(*p) for p in hole], fill=0)
    return np.array(im) > 127
def sdf(mask):   # signed distance in W pixels, positive inside
    d = (ndi.distance_transform_edt(mask) - ndi.distance_transform_edt(~mask)) / SS
    d = ndi.gaussian_filter(d, 0.8)
    return np.array(Image.fromarray(d.astype(np.float32)).resize((W, H), Image.BILINEAR))
land = raster(); italy = raster({'380', '674', '336'})
sd_land = sdf(land); sd_it = sdf(italy)
# inland water: rivers as lines, lakes as areas
wim = Image.new('L', (RW, RH), 0); wd = ImageDraw.Draw(wim); minor = Image.new('L', (RW, RH), 0); md = ImageDraw.Draw(minor)
def lines(geom):
    if geom is None: return []
    return [geom['coordinates']] if geom['type'] == 'LineString' else geom['coordinates'] if geom['type'] == 'MultiLineString' else []
n_major = n_minor = 0
for fn, base in (('ne_10m_rivers_lake_centerlines', 0), ('ne_10m_rivers_europe', 1)):
    for f in json.load(open(f'/home/claude/demsrc/ne/{fn}.geojson'))['features']:
        p = f['properties']; rank = p.get('scalerank') or 9
        for ln in lines(f['geometry']):
            ln = [(c[0], c[1]) for c in ln]
            if len(ln) < 2 or not inbox(ln, 0.2): continue
            big = base == 0 and rank <= 7
            (wd if big else md).line([px(*c) for c in ln], fill=255, width=1)
            n_major += big; n_minor += not big
for fn in ('ne_10m_lakes', 'ne_10m_lakes_europe'):
    for f in json.load(open(f'/home/claude/demsrc/ne/{fn}.geojson'))['features']:
        g = f['geometry']
        if g is None: continue
        for poly in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']):
            outer = [(c[0], c[1]) for c in poly[0]]
            if not inbox(outer, 0.1): continue
            wd.polygon([px(*c) for c in outer], fill=255)
print('rivers', n_major, n_minor)
dmaj = ndi.distance_transform_edt(np.array(wim) < 128) / SS
dmin = ndi.distance_transform_edt(np.array(minor) < 128) / SS + 0.9      # minor rivers read thinner
dw = np.minimum(dmaj, dmin)
dw = np.array(Image.fromarray(ndi.gaussian_filter(dw, 0.7).astype(np.float32)).resize((W, H), Image.BILINEAR))
dw = np.where(sd_land < 1.5, RANGE, dw)                                   # no rivers in the sea or on the shoreline
enc = lambda d: np.clip(d / (2 * RANGE) + 0.5, 0, 1)
out = np.stack([enc(sd_land), enc(sd_it), np.clip(1 - dw / RANGE, 0, 1)], -1)
Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save('dist/data/fields.png', optimize=True)
print('fields', W, H)
