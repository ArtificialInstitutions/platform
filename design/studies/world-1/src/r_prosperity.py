import sys, time, math, random
sys.path.insert(0, '/home/claude/world')
import events as E, props as Pr, scene as S
frame = sys.argv[1]; samples = int(sys.argv[2]) if len(sys.argv) > 2 else 24
W, H = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (1280, 720)
rnd = random.Random(41)
LIGHT = {
    'before': dict(sun=(160, 42, 4.0, (1.0, 0.96, 0.90)), fill=(0.17, 0.23, 0.32), fs=0.6, haze=dict(dist=40.0, start=16.0, amount=0.30, colour=(0.56, 0.64, 0.74)), variant=None),
    'during': dict(sun=(130, 30, 4.6, (1.0, 0.92, 0.80)), fill=(0.18, 0.24, 0.34), fs=0.65, haze=dict(dist=45.0, start=18.0, amount=0.26, colour=(0.60, 0.67, 0.76)), variant=None),
    'after': dict(sun=(262, 3.5, 3.2, (1.0, 0.60, 0.36)), fill=(0.16, 0.19, 0.30), fs=0.55, haze=dict(dist=45.0, start=18.0, amount=0.30, colour=(0.42, 0.42, 0.52)), variant='prosperity_lush'),
}[frame]
P, T = E.base('prosperity', fill=LIGHT['fill'], fill_strength=LIGHT['fs'], haze=LIGHT['haze'], variant=LIGHT['variant'])
az, el, st, col = LIGHT['sun']
S.sun_at(-5.80, 35.77, az, el, st, col, angle_deg=1.5)
pl = Pr.Placer(T, 140)
PORT = (-5.795, 35.792)
lit = frame == 'after'
heights = {'before': (6, 15), 'during': (6, 18), 'after': (6, 21)}[frame]
E.town(pl, 'prosperity', rnd, spacing_km=0.27, scale=14, heights=heights, lit=lit, towers=0.0)
E.villages(pl, 'prosperity', random.Random(6), n=30, scale=14, lit=lit)
# new districts east and south of the old town
NEW = [(-5.755, 35.762), (-5.770, 35.742), (-5.735, 35.775)]
if frame in ('during', 'after'):
    for c in NEW:
        for i in range(70 if frame == 'after' else 34):
            lo, la = Pr.offset(c[0], c[1], rnd.gauss(0, 0.8), rnd.gauss(0, 0.6))
            if E.wet('prosperity', lo, la): continue
            if frame == 'during':
                me = Pr.frame_building(24, 16, rnd.randint(3, 8)) if rnd.random() < 0.6 else Pr.building(22, 14, rnd.choice([9, 12, 15]), rnd.randint(0, 2))
            else:
                me = Pr.tower(rnd.choice([40, 50, 60, 70, 90]), True) if rnd.random() < 0.35 else Pr.building(22, 14, rnd.choice([12, 15, 18, 21]), rnd.randint(0, 2), True)
            pl.put(me, lo, la, rnd.choice([0, 90]) + rnd.uniform(-5, 5), scale=14)
        if frame == 'during':
            for i in range(4):
                lo, la = Pr.offset(c[0], c[1], rnd.gauss(0, 0.7), rnd.gauss(0, 0.5))
                if not E.wet('prosperity', lo, la): pl.put(Pr.crane(60), lo, la, rnd.uniform(0, 360), scale=14)
    # quays with containers
    for i in range(10 if frame == 'after' else 4):
        lo, la = Pr.offset(PORT[0], PORT[1], 0.6 + (i % 5) * 0.95, -0.15 - (i // 5) * 0.55)
        if not E.wet('prosperity', lo, la): pl.put(Pr.containers(i), lo, la, 75, scale=14)
n_ships = {'before': 1, 'during': 3, 'after': 6}[frame]
for i in range(n_ships):
    lo, la = Pr.offset(PORT[0], PORT[1], 1.0 + i * 1.6, 1.3 + (i % 2) * 1.2)
    if E.wet('prosperity', lo, la): pl.put(Pr.ship(150, 'cargo'), lo, la, 80 + rnd.uniform(-10, 10), scale=14, lift=0.0)
if frame == 'after':
    pts = E.along(E.line_between((-5.70, 35.70), (-5.79, 35.772), 12, 0.15, rnd), 1.2, 0.2, 0.6)
    if pts:
        lo, la, hd = pts[len(pts) // 2]
        pl.put(Pr.train(10), lo, la, hd, scale=14)
cam = S.camera_orbit(-5.785, 35.772, dist_km=20, heading_deg=322, pitch_deg=40, lens=35)
t = time.time(); S.render(S.OUT + f'/prosperity_{frame}.png', W, H, samples); print('took', round(time.time() - t, 1), 'objects', pl.n)
