# Builds one scene: the globe, a detailed patch of land over it, light, camera, props; renders it.
import sys, time, json, math, os
sys.path.insert(0, '/home/claude/world')
import numpy as np
import geo, land
from scipy import ndimage as ndi

TEX = '/home/claude/world/tex/'


def prepare(name, box, mesh_wh, tex_mult, exag, groove_km, groove_depth_km, seed=3, taper=0.06, dryness_extra=0.0, cache=True):
    """compute and save the patch arrays; returns paths and arrays"""
    p = TEX + name
    fr = geo.Frame(box[0], box[1], box[2], box[3], mesh_wh[0], mesh_wh[1])
    if cache and os.path.exists(p + '_h.npy'):
        r = dict(h_km=np.load(p + '_h.npy'), meta=json.load(open(p + '_meta.json')))
        r['frame'] = fr
        return r
    r = land.build(fr, tex_mult=tex_mult, exag=exag, groove_km=groove_km, groove_depth_km=groove_depth_km, seed=seed, dryness_extra=dryness_extra)
    h = r['h_km']
    H, W = h.shape
    if taper > 0:
        ty = np.minimum(np.arange(H), np.arange(H)[::-1]) / (H * taper)
        tx = np.minimum(np.arange(W), np.arange(W)[::-1]) / (W * taper)
        t = np.clip(np.minimum(ty[:, None], tx[None, :]), 0, 1)
        h = h * (t * t * (3 - 2 * t))
    land.save_rgb(p + '_tex.png', r['tex'])
    land.save_l(p + '_water.png', r['water'])
    np.save(p + '_h.npy', h.astype(np.float32))
    np.save(p + '_ids.npy', r['ids'])
    np.save(p + '_hm.npy', r['h_m'].astype(np.float32))
    np.save(p + '_urban.npy', r['urban'].astype(np.float16))
    meta = dict(names={int(k): v for k, v in r['names'].items()}, box=box, mesh=mesh_wh, tex_mult=tex_mult, exag=exag)
    json.dump(meta, open(p + '_meta.json', 'w'))
    return dict(h_km=h, meta=meta, frame=fr)


class Terrain:
    """height lookup on the patch, in km above the sphere (exaggerated)"""
    def __init__(self, name, box):
        self.h = np.load(TEX + name + '_h.npy'); self.box = box
        self.H, self.W = self.h.shape
    def at(self, lon, lat):
        x = (lon - self.box[0]) / (self.box[2] - self.box[0]) * self.W - 0.5
        y = (self.box[3] - lat) / (self.box[3] - self.box[1]) * self.H - 0.5
        return float(ndi.map_coordinates(self.h, [[y], [x]], order=1, mode='nearest')[0])
