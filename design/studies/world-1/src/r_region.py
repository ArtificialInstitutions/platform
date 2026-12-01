import sys, time, math
sys.path.insert(0, '/home/claude/world')
import scene as S, shots
from mathutils import Vector
samples = int(sys.argv[1]) if len(sys.argv) > 1 else 24
W, H = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1280, 720)
S.reset()
S.HAZE.update(dist=2600.0, start=1900.0, amount=0.42)
S.world(space=S.srgb('#0B1218'), fill=(0.16, 0.22, 0.32), fill_strength=0.55)
S.globe(shots.TEX + 'globe.png', shots.TEX + 'globe_water.png', radius_drop=0.6, segs=(1440, 720), height_path=shots.TEX + 'globe_height.png', bump_strength=0.5)
fr = shots.prepare('med', (-9, 27, 43, 49), (1560, 660), 3, 7.0, 3.0, 1.5)['frame']
S.patch(fr, shots.prepare('med', (-9, 27, 43, 49), (1560, 660), 3, 7.0, 3.0, 1.5)['h_km'], shots.TEX + 'med_tex.png', shots.TEX + 'med_water.png', 'med')
S.sun_subsolar(-35, 12, strength=4.6)
cam = S.camera_orbit(15.5, 38.5, dist_km=2300, heading_deg=-12, pitch_deg=34, lens=32)
cam.data.shift_y = -0.06
t = time.time(); S.render(S.OUT + '/region.png', W, H, samples); print('took', round(time.time() - t, 1))
