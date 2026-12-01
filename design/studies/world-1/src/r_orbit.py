import sys, math, time
sys.path.insert(0, '/home/claude/world')
import scene as S
from mathutils import Vector
sc = S.reset()
S.HAZE.update(amount=0.0)
S.world(space=S.srgb('#0B1218'), fill=(0.16, 0.22, 0.32), fill_strength=0.5)
g = S.globe('/home/claude/world/tex/globe.png', '/home/claude/world/tex/globe_water.png', segs=(720, 360), height_path='/home/claude/world/tex/globe_height.png', bump_strength=float(sys.argv[2]) if len(sys.argv) > 2 else 0.6)
S.sun_subsolar(-42, 8, strength=4.8)
e, n, u = S.enu(20, 34)
pos = S.xyz(20, 34, 0) + u * 28500
cam = S.camera_look(pos, Vector((0, 0, 0)), lens=50, up=n)
# shift the globe left in the frame: offset the camera sideways
cam.data.shift_x = 0.17
t = time.time()
S.render(S.OUT + '/orbit.png', 1600, 900, samples=int(sys.argv[1]) if len(sys.argv) > 1 else 32)
print('took', time.time() - t)
