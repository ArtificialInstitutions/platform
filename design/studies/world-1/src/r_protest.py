import sys, time, math, random
sys.path.insert(0, '/home/claude/world')
import events as E, props as Pr, scene as S
frame = sys.argv[1]; samples = int(sys.argv[2]) if len(sys.argv) > 2 else 24
W, H = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (1280, 720)
rnd = random.Random(21)
LIGHT = {
    'before': dict(sun=(210, 55, 4.4, (1.0, 0.97, 0.92)), fill=(0.17, 0.23, 0.32), fs=0.6, haze=dict(dist=45.0, start=18.0, amount=0.30, colour=(0.62, 0.62, 0.62))),
    'during': dict(sun=(245, 26, 4.0, (1.0, 0.82, 0.62)), fill=(0.20, 0.19, 0.20), fs=0.6, haze=dict(dist=40.0, start=16.0, amount=0.35, colour=(0.62, 0.55, 0.48))),
    'after': dict(sun=(258, 13, 3.6, (1.0, 0.60, 0.38)), fill=(0.24, 0.19, 0.22), fs=0.85, haze=dict(dist=35.0, start=14.0, amount=0.40, colour=(0.55, 0.42, 0.38))),
}[frame]
P, T = E.base('protest', fill=LIGHT['fill'], fill_strength=LIGHT['fs'], haze=LIGHT['haze'])
az, el, st, col = LIGHT['sun']
S.sun_at(31.24, 30.05, az, el, st, col, angle_deg=1.5)
pl = Pr.Placer(T, 120)
SQ = (31.2357, 30.0444)
APPROACH = [(31.245, 30.090), (31.290, 30.060), (31.228, 30.005), (31.200, 30.046), (31.270, 30.020)]
def dist_km(a, b):
    return math.hypot((a[0] - b[0]) * 111.32 * math.cos(math.radians(a[1])), (a[1] - b[1]) * 110.57)
def seg_dist(p, a, b):
    ax, ay = (a[0] - p[0]) * 96.4, (a[1] - p[1]) * 110.57; bx, by = (b[0] - p[0]) * 96.4, (b[1] - p[1]) * 110.57
    dx, dy = bx - ax, by - ay; t = max(0, min(1, -(ax * dx + ay * dy) / (dx * dx + dy * dy)))
    return math.hypot(ax + t * dx, ay + t * dy)
def open_space(lo, la):
    p = (lo, la)
    if dist_km(p, SQ) < 0.75: return False
    return all(seg_dist(p, a, SQ) > 0.28 for a in APPROACH)
E.town(pl, 'protest', rnd, spacing_km=0.30, scale=11, heights=(10, 34), keep=open_space)
pl.put(Pr.paving(), SQ[0], SQ[1], 0, scale=760, lift=0.0)
for a in APPROACH:
    dx = (a[0] - SQ[0]) * 96.4; dy = (a[1] - SQ[1]) * 110.57; L = math.hypot(dx, dy)
    pl.put(Pr.strip(), SQ[0], SQ[1], math.degrees(math.atan2(dx, dy)), scale=1000, sx=L, sy=0.26, lift=0.0)
n_crowd = {'before': 90, 'during': 1100, 'after': 3600}[frame]
radius = {'before': 0.6, 'during': 0.55, 'after': 0.78}[frame]
E.crowd(pl, SQ, radius, n_crowd, 140, rnd, flags={'before': 0.0, 'during': 0.012, 'after': 0.018}[frame], sigma=None, light=True)
if frame != 'before':
    for a in APPROACH:
        frac = 0.55 if frame == 'during' else 0.95
        pts = E.along(E.line_between(a, SQ, 12, 0.0, rnd), 0.075, 0.0, frac if frame == 'during' else 1.0)
        for i, (lo, la, hd) in enumerate(pts):
            for k in range(3 if frame == 'during' else 5):
                l2, a2 = Pr.offset(lo, la, rnd.gauss(0, 0.045 if frame == 'during' else 0.06), rnd.gauss(0, 0.045 if frame == 'during' else 0.06))
                pl.put(Pr.person(i + k, True), l2, a2, hd + rnd.uniform(-25, 25), scale=140)
                if rnd.random() < 0.01: pl.put(Pr.flag(rnd.choice(['flag', 'banner'])), l2, a2, rnd.uniform(0, 360), scale=120)
if frame == 'after':
    for c in [(31.226, 30.047), (31.244, 30.052)]:
        E.smoke(pl, c[0], c[1], 0.9, rnd, False, 2.0, lean_deg=80, density=4.0)
cam = S.camera_orbit(31.238, 30.050, dist_km=10.5, heading_deg=8, pitch_deg=40, lens=35)
t = time.time(); S.render(S.OUT + f'/protest_{frame}.png', W, H, samples); print('took', round(time.time() - t, 1), 'objects', pl.n)
