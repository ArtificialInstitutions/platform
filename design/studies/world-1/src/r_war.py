import sys, time, math, random
sys.path.insert(0, '/home/claude/world')
import events as E, props as Pr, scene as S
frame = sys.argv[1]; samples = int(sys.argv[2]) if len(sys.argv) > 2 else 24
W, H = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (1280, 720)
rnd = random.Random(11)
LIGHT = {
    'before': dict(sun=(225, 48, 4.4, (1.0, 0.97, 0.92)), fill=(0.17, 0.23, 0.32), fs=0.6, haze=dict(dist=110.0, start=45.0, amount=0.30, colour=(0.52, 0.61, 0.72))),
    'during': dict(sun=(215, 22, 4.0, (1.0, 0.80, 0.60)), fill=(0.19, 0.18, 0.18), fs=0.6, haze=dict(dist=80.0, start=35.0, amount=0.35, colour=(0.52, 0.49, 0.46))),
    'after': dict(sun=(240, 15, 3.0, (1.0, 0.72, 0.52)), fill=(0.18, 0.18, 0.20), fs=0.7, haze=dict(dist=70.0, start=30.0, amount=0.40, colour=(0.50, 0.50, 0.52))),
}[frame]
P, T = E.base('war', fill=LIGHT['fill'], fill_strength=LIGHT['fs'], haze=LIGHT['haze'])
az, el, st, col = LIGHT['sun']
S.sun_at(37.1, 36.6, az, el, st, col, angle_deg=1.5)
pl = Pr.Placer(T, 150)
KILIS, AZAZ, ALEPPO = (37.12, 36.718), (37.044, 36.587), (37.168, 36.232)
syria = lambda lo, la: E.country_at('war', lo, la) == 'Syria'
turkey = lambda lo, la: E.country_at('war', lo, la) == 'Turkey'
ruin = {'before': 0.0, 'during': 0.15, 'after': 0.55}[frame]
E.town(pl, 'war', rnd, spacing_km=0.42, scale=24, heights=(7, 19), ruin=0.0, keep=turkey)
E.town(pl, 'war', rnd, spacing_km=0.42, scale=24, heights=(7, 19), ruin=ruin, keep=lambda lo, la: not turkey(lo, la))
E.villages(pl, 'war', random.Random(3), n=55, scale=22, ruin=ruin * 0.5, avoid=lambda lo, la: False)
# the road from Kilis over the border to Azaz and on toward Aleppo
road = E.line_between(KILIS, AZAZ, 30, 0.25, random.Random(4)) + E.line_between(AZAZ, (37.11, 36.42), 30, 0.3, random.Random(5))[1:]
road2 = E.line_between((37.30, 36.80), (37.26, 36.66), 20, 0.3, random.Random(6)) + E.line_between((37.26, 36.66), (37.24, 36.47), 20, 0.4, random.Random(7))[1:]
def vehicles(pts, rnd):
    out = []
    for i, (lo, la, hd) in enumerate(pts):
        me = Pr.tank() if i % 3 else Pr.truck()
        out.append(pl.put(me, lo, la, hd + rnd.uniform(-5, 5), scale=150))
    return out
if frame == 'before':
    # staging in rows north of the border
    for k, c in enumerate([(37.06, 36.79), (37.24, 36.84), (37.36, 36.80)]):
        for i in range(5):
            for j in range(4):
                lo, la = Pr.offset(c[0], c[1], i * 1.5 - 3, j * 1.3 - 2)
                pl.put(Pr.tank() if (i + j) % 3 else Pr.truck(), lo, la, 180 + rnd.uniform(-4, 4), scale=150)
elif frame == 'during':
    vehicles(E.along(road, 1.6, 0.05, 0.62), rnd)
    vehicles(E.along(road2, 1.6, 0.0, 0.85), rnd)
    for c in [AZAZ, (37.02, 36.60), (37.08, 36.575), (37.19, 36.62), (37.24, 36.55), (36.98, 36.66)]:
        E.smoke(pl, c[0], c[1], rnd.uniform(2.4, 3.6), rnd, True, 2.6, lean_deg=40)
        for _ in range(3):
            lo, la = Pr.offset(c[0], c[1], rnd.uniform(-1.5, 1.5), rnd.uniform(-1.5, 1.5)); E.scorch(pl, lo, la, rnd.uniform(0.5, 1.1), rnd)
else:
    vehicles(E.along(road, 1.6, 0.55, 1.0), rnd)
    vehicles(E.along(road2, 1.6, 0.55, 1.0), rnd)
    for c in [AZAZ, (37.02, 36.60), (37.19, 36.62), (37.08, 36.575), (37.24, 36.55), (36.98, 36.66), (37.13, 36.50), (37.20, 36.48)]:
        for _ in range(5):
            lo, la = Pr.offset(c[0], c[1], rnd.uniform(-2.0, 2.0), rnd.uniform(-2.0, 2.0)); E.scorch(pl, lo, la, rnd.uniform(0.5, 1.2), rnd)
    for c in [AZAZ, (37.13, 36.50)]:
        E.smoke(pl, c[0], c[1], 2.2, rnd, False, 2.2, lean_deg=40, density=0.5)
    # people leaving, east and south, away from the front
    for start, end in [((37.05, 36.56), (37.42, 36.40)), ((37.0, 36.62), (37.10, 36.30)), ((37.15, 36.55), (37.50, 36.52))]:
        pts = E.along(E.line_between(start, end, 20, 0.4, rnd), 0.22, 0.05, 0.95)
        for i, (lo, la, hd) in enumerate(pts):
            for k in range(3):
                l2, a2 = Pr.offset(lo, la, rnd.gauss(0, 0.18), rnd.gauss(0, 0.18))
                pl.put(Pr.person_bundle(i + k), l2, a2, hd + rnd.uniform(-20, 20), scale=260)
cam = S.camera_orbit(37.11, 36.60, dist_km=60, heading_deg=196, pitch_deg=40, lens=35)
t = time.time(); S.render(S.OUT + f'/war_{frame}.png', W, H, samples); print('took', round(time.time() - t, 1), 'objects', pl.n)
