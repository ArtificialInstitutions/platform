import sys, time, math, random
sys.path.insert(0, '/home/claude/world')
import events as E, props as Pr, scene as S
frame = sys.argv[1]; samples = int(sys.argv[2]) if len(sys.argv) > 2 else 24
W, H = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (1280, 720)
rnd = random.Random(31)
LIGHT = {
    'before': dict(sun=(200, 50, 4.4, (1.0, 0.97, 0.92)), fill=(0.17, 0.23, 0.32), fs=0.6, haze=dict(dist=45.0, start=20.0, amount=0.28, colour=(0.56, 0.65, 0.76)), variant=None),
    'during': dict(sun=(220, 32, 1.9, (0.95, 0.96, 1.0)), fill=(0.30, 0.31, 0.33), fs=1.0, haze=dict(dist=35.0, start=14.0, amount=0.42, colour=(0.62, 0.64, 0.66)), variant='poverty_dry'),
    'after': dict(sun=(250, 8, 1.4, (0.85, 0.88, 1.0)), fill=(0.24, 0.26, 0.30), fs=1.0, haze=dict(dist=30.0, start=12.0, amount=0.50, colour=(0.55, 0.58, 0.62)), variant='poverty_bare'),
}[frame]
P, T = E.base('poverty', fill=LIGHT['fill'], fill_strength=LIGHT['fs'], haze=LIGHT['haze'], variant=LIGHT['variant'])
az, el, st, col = LIGHT['sun']
S.sun_at(21.75, 38.23, az, el, st, col, angle_deg=2.5 if frame != 'before' else 1.5)
pl = Pr.Placer(T, 140)
HARBOUR = (21.728, 38.245)
empty = {'before': 0.0, 'during': 0.3, 'after': 0.55}[frame]
ruin = {'before': 0.0, 'during': 0.08, 'after': 0.25}[frame]
E.town(pl, 'poverty', rnd, spacing_km=0.26, scale=14, heights=(6, 18), empty=empty, ruin=ruin)
E.villages(pl, 'poverty', random.Random(5), n=34, scale=14, emptied=empty, ruin=ruin)
n_boats = {'before': 14, 'during': 6, 'after': 2}[frame]
for i in range(n_boats):
    lo, la = Pr.offset(HARBOUR[0], HARBOUR[1], rnd.uniform(-1.4, -0.3), rnd.uniform(-0.6, 0.6))
    if E.wet('poverty', lo, la): pl.put(Pr.boat(14), lo, la, rnd.uniform(0, 360), scale=40, lift=0.0)
if frame == 'before':
    for c in [(21.737, 38.246), (21.745, 38.236), (21.734, 38.255)]:
        E.crowd(pl, c, 0.25, 70, 150, rnd, keep=lambda lo, la: not E.wet('poverty', lo, la), sigma=None)
elif frame == 'during':
    for c in [(21.737, 38.246)]:
        E.crowd(pl, c, 0.2, 20, 150, rnd, keep=lambda lo, la: not E.wet('poverty', lo, la), sigma=None)
else:
    # people leaving: along the coast road and down from the villages to the harbour
    for start in [(21.80, 38.19), (21.79, 38.29), (21.86, 38.24)]:
        pts = E.along(E.line_between(start, (HARBOUR[0] + 0.006, HARBOUR[1]), 16, 0.3, rnd), 0.11, 0.0, 1.0)
        for i, (lo, la, hd) in enumerate(pts):
            for k in range(2):
                l2, a2 = Pr.offset(lo, la, rnd.gauss(0, 0.06), rnd.gauss(0, 0.06))
                if not E.wet('poverty', l2, a2): pl.put(Pr.person_bundle(i + k), l2, a2, hd + rnd.uniform(-15, 15), scale=170)
    E.crowd(pl, (HARBOUR[0] + 0.004, HARBOUR[1]), 0.35, 260, 170, rnd, keep=lambda lo, la: not E.wet('poverty', lo, la), bundle=True, sigma=None)
    for (dx, dy, hd) in [(-2.2, 0.1, 280), (-6.5, 0.9, 285)]:
        lo, la = Pr.offset(HARBOUR[0], HARBOUR[1], dx, dy)
        pl.put(Pr.ship(130, 'ferry'), lo, la, hd, scale=12, lift=0.0)
cam = S.camera_orbit(21.752, 38.238, dist_km=17, heading_deg=52, pitch_deg=36, lens=35)
t = time.time(); S.render(S.OUT + f'/poverty_{frame}.png', W, H, samples); print('took', round(time.time() - t, 1), 'objects', pl.n)
