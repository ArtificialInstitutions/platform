import sys, time, math
sys.path.insert(0, '/home/claude/world')
import scene as S, shots
samples = int(sys.argv[1]) if len(sys.argv) > 1 else 24
W, H = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1280, 720)
seal = '--seal' in sys.argv
S.reset()
S.HAZE.update(dist=1500.0, start=900.0, amount=0.40)
S.world(space=S.srgb('#0B1218'), fill=(0.16, 0.22, 0.32), fill_strength=0.55)
S.globe(shots.TEX + 'globe.png', shots.TEX + 'globe_water.png', radius_drop=0.6, segs=(1440, 720), height_path=shots.TEX + 'globe_height.png', bump_strength=0.12)
box = (4.5, 35.2, 20.5, 47.8)
P = shots.prepare('italy', box, (1150, 1150), 3, 4.0, 1.6, 1.0)
S.patch(P['frame'], P['h_km'], shots.TEX + 'italy_tex.png', shots.TEX + 'italy_water.png', 'italy')
S.sun_subsolar(-30, 14, strength=4.6)
if seal:
    S.ring_seal(12.9, 42.3, 26.0, r_out=165, width=20, thick=5.0)
cam = S.camera_orbit(13.3, 41.1, dist_km=1200, heading_deg=356, pitch_deg=49, lens=35)
t = time.time(); S.render(S.OUT + ('/italy_seal.png' if seal else '/italy.png'), W, H, samples); print('took', round(time.time() - t, 1))
