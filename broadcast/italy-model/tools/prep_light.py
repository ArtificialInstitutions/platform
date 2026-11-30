# Record of how the data was made, as it ran in the design session. It reads and writes fixed paths on that machine.
# Not a build step. See the README of this prototype.
# Soft sun shadows and sky openness for the terrain, worked out once from the heights.
# Both are smooth, low-frequency fields, so they stay soft rather than pixelated when zoomed.
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
im = np.array(Image.open('dist/data/height.png')).astype(np.float64)
h = (im[..., 0] * 256 + im[..., 1]) / 65535 * 12000 - 6000        # metres
H, W = h.shape; SX, SZ, EX = 2.079, 2.6, 3.5
K = SZ / (13.2 * 111000) * EX
y = np.maximum(h, 0) * K                                           # world height, sea flat
sun = np.array([-0.55, 0.62, 0.56]); sun /= np.linalg.norm(sun)
hz = np.hypot(sun[0], sun[2]); dx, dz, tan_e = sun[0] / hz, sun[2] / hz, sun[1] / hz
px, pz = SX / W, SZ / H
yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
clear = np.full((H, W), 9.0)
for t in np.arange(0.0010, 0.046, 0.0010):
    s = ndi.map_coordinates(y, [yy + t * dz / pz, xx + t * dx / px], order=1, mode='nearest')
    clear = np.minimum(clear, (y + t * tan_e - s) / t)             # angular clearance of the sun ray
shadow = np.clip(clear / 0.10 + 0.15, 0, 1); shadow = shadow * shadow * (3 - 2 * shadow)
shadow = ndi.gaussian_filter(shadow, 0.9)
ym = np.maximum(h, 0)
ao = 1 - np.clip((ndi.gaussian_filter(ym, 5) - ym) / 520.0, 0, 0.55) - np.clip((ndi.gaussian_filter(ym, 18) - ym) / 1500.0, 0, 0.3)
ao = np.clip(ndi.gaussian_filter(ao, 0.8), 0.25, 1)
out = np.stack([shadow, ao, np.zeros_like(ao)], -1)
Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save('dist/data/light.png', optimize=True)
print('light', W, H, float(shadow.mean()), float(ao.mean()))
