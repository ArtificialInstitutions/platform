# Prosperity, second round: six stagings that change over time, with no lights in them.
# Each is drawn at a progress t from 0 (before) to 1 (after), at four camera heights.
# Run: python3 rise.py <staging> <height> <t> [out.png] [colour]      stagings: sky shop fact road home port
import sys, math, random, os
sys.path.insert(0, '/home/claude/world'); sys.path.insert(0, '/home/claude/pov')
import bpy
from mathutils import Vector
import scene as S, props as Pr, sketch as K

OUT = '/home/claude/pov/rise/'


def car(st, x, y, rot, rnd=None):
    st.put(K.box('carb', 4.3, 1.8, 1.3, K.grey('body%d' % (int(abs(x * 7.3 + y * 3.1)) % 4 + 1), .5)), x, y, rot)


def old_block(st, x, y, h=9):
    st.put(K.box('oldb', 16, 16, h, K.grey('w2', .52)), x, y, 0)
    for fl in range(int(h / 3)): st.put(K.box('oldw', 13, 16.2, 1.3, K.grey('win', .16, .3)), x, y, 0, z=1.2 + fl * 3)


def steam(st, x, y, z, size, seed):
    r = random.Random(seed)
    def b(bm, slot):
        slot(0); px = 0.0
        for i in range(9):
            u = i / 8; px += .06 + r.uniform(0, .05)
            Pr._sphere(bm, px, r.uniform(-.03, .03), .1 + u, .14 + .3 * u, 10, 6, .8)
    st.put(Pr._mesh('steam%d' % seed, b, [K.grey('steamw', .93)]), x, y, 20, size, z=z)


def sky(st, rnd, t):
    """a skyline goes up: low old blocks, then frames and cranes, then finished glass towers"""
    sites = [(-34, 18), (-12, 22), (10, 20), (32, 16), (-24, -4), (-2, 0), (20, -2), (-36, -22), (-14, -24), (8, -22), (30, -20), (42, -4)]
    order = list(range(len(sites))); rnd.shuffle(order)
    for n, i in enumerate(order):
        x, y = sites[i]; r1 = random.Random(100 + i); h = r1.choice([48, 60, 72, 84, 96]); rnd = r1
        a = n / len(sites) * 0.72
        u = (t - a) / 0.26
        if u <= 0: old_block(st, x, y, r1.choice([9, 12]))
        elif u < 1:
            fl = max(2, int(u * h / 3.4))
            st.put(Pr.frame_building(16, 16, fl), x, y, 0)
            st.put(Pr.crane(fl * 3.4 + 16), x + 10, y + 10, rnd.uniform(0, 360))
        else: K.glass_tower(st, x, y, h, rnd)
    return 54


def shop(st, rnd, t):
    """a shop street comes to life: shutters go up, awnings and tables come out, the street fills"""
    opened = [rnd.random() for _ in range(9)]
    for i in range(9):
        x = -32 + i * 8
        is_open = opened[i] < t * 1.02 + .0
        K.shopfront(st, x, 2, 8, shut=not is_open, rnd=rnd)
        if is_open:
            st.put(K.box('ctab', .9, .9, .75, K.grey('table', .7)), x, -3.2, 0)
            for d in (-.8, .8): st.put(Pr.person(i, True), x + d, -3.2, 90 - 90 * d, 1.0, sz=.62)
    K.crowd(st, 0, -4, 34, 4.5, int(6 + 250 * t ** 1.3), random.Random(21), round_=False)
    return 38


def fact(st, rnd, t):
    """a factory starts up: a cold shed and an empty yard, then steam from the chimney, lorries, a full car park, a second shed"""
    st.put(K.box('shed', 46, 24, 11, K.grey('shed', .5)), -14, 18, 0)
    for i in range(5): st.put(K.box('shedroof', 8.6, 24, 2.2, K.grey('w3', .70)), -32.5 + i * 9.2, 18, 0, z=11)
    st.put(K.box('chim', 3, 3, 30, K.grey('chimney', .4)), 16, 22, 0)
    if t > .15:
        steam(st, 16, 22, 29, 14 + 30 * t, 4)
    if t > .75: st.put(K.box('shed', 30, 22, 11, K.grey('shed', .5)), 40, 18, 0); st.put(K.box('chim', 3, 3, 30, K.grey('chimney', .4)), 58, 24, 0); steam(st, 58, 24, 29, 30, 7)
    elif t > .4: st.put(Pr.frame_building(30, 22, 3), 40, 18, 0); st.put(Pr.crane(34), 54, 4, 120)
    for i in range(int(t * 8.4)): st.put(Pr.truck(), -38 + i * 10, 0, 90, 1.0)
    n = 0
    for i in range(20):
        for j in range(3):
            n += 1
            if rnd.random() < .04 + t * .92: car(st, -36 + i * 3.4, -22 + j * 5.4, 90, rnd)
    K.crowd(st, -10, -8, 30, 2.5, int(2 + 50 * t), random.Random(22), light=False, round_=False)
    return 58


def road(st, rnd, t):
    """a road fills: a narrow track with three cars, then a wide marked road full both ways and a full car park at a big store"""
    w = 6 + 12 * t
    st.put(K.box('road', 130, w, .04, K.grey('road' if t > .3 else 'ground2', .3 if t > .3 else .26)), 0, -14, 0)
    lanes = [(-14 - w / 4, 0), (-14 + w / 4, 180)] if t < .6 else [(-18.6, 0), (-15.6, 0), (-12.4, 180), (-9.4, 180)]
    if t > .3:
        for i in range(22): st.put(K.box('mark', 3, .25, .02, K.grey('paper', .92)), -63 + i * 6, -14, 0, z=.05)
    for lane, rot in lanes:
        x = -60 + rnd.uniform(0, 6)
        while x < 60:
            a, b, c = rnd.random(), rnd.random(), rnd.uniform(7, 10)
            if a < .02 + t * .9:
                if b < .16: st.put(Pr.truck(), x, lane, rot, .8)
                else: car(st, x, lane, 0, rnd)
            x += c
    if t > .75:
        st.put(K.box('store', 50, 22, 9, K.grey('w3', .70)), 0, 26, 0); st.put(K.box('sgl', 30, .3, 4, K.grey('glass2', .3, .2)), 0, 14.9, 0)
        K.crowd(st, 0, 12, 20, 2, 40, random.Random(23), round_=False)
    elif t > .35: st.put(Pr.frame_building(50, 22, 2), 0, 26, 0); st.put(Pr.crane(30), 30, 12, 200)
    for i in range(16):
        for j in range(3):
            if rnd.random() < (t - .7) * 3.2: car(st, -24 + i * 3.2, -1 + j * 5.2, 90, rnd)
    return 56


def home(st, rnd, t):
    """new homes spread over a field: five houses, then rows of them with gardens, trees and a car at each"""
    lots = [(i, j) for i in range(-4, 5) for j in range(-2, 3)]
    when = {l: rnd.random() for l in lots}
    for l in [(-4, 2), (-3, 2), (-4, 1), (0, 0), (3, -2)]: when[l] = -1
    for (i, j) in lots:
        x, y = i * 13, j * 15
        u = (t * 1.06 - when[(i, j)]) / .18
        if when[(i, j)] >= 0 and u <= 0: continue
        if 0 < u < 1 and when[(i, j)] >= 0:
            st.put(Pr.frame_building(7, 6, 1), x, y + 2, 0); continue
        st.put(K.box('gard', 11, 12, .06, K.grey('garden', .4)), x, y, 0)
        st.put(K.box('hse', 7, 6, 5, K.grey('w1', .62)), x, y + 2, 0)
        st.put(Pr._mesh('hroof', lambda bm, slot: (slot(0), Pr._cyl(bm, 0, 0, 1.3, 5.6, 2.6, 'z', 4, .2)), [K.grey('roofh', .35)]), x, y + 2, 45, 1.0, z=5)
        car(st, x - 2, y - 4, 0, rnd)
        st.put(Pr._mesh('tree', lambda bm, slot: (slot(0), Pr._sphere(bm, 0, 0, 3.2, 1.7, 8, 6)), [K.grey('treec', .25)]), x + 4, y - 3.5, 0, 1.0)
    return 62


def port(st, rnd, t):
    """a port fills: a few containers and one ship, then full stacks, four cranes and four ships"""
    st.put(K.box('quay', 120, 32, 1.2, K.grey('quay', .6)), 0, 8, 0)
    cells = [(lvl * .45 + rnd.random(), lvl, i, j) for lvl in range(3) for i in range(9) for j in range(8)]
    cells.sort()
    for n, (_, lvl, i, j) in enumerate(cells):
        if n < 24 or n / len(cells) < t * 1.02:
            st.put(K.box('cont', 11.6, 2.4, 2.5, K.grey('body%d' % ((i * 7 + j * 3 + lvl) % 3 + 1), .5) if not K.COLOUR else Pr.M('container%d' % ((i * 7 + j * 3 + lvl) % 3 + 1))), -52 + i * 12.6, 1.5 + j * 2.9 + (j // 2) * 1.6, 0, z=1.2 + lvl * 2.55)
    for n, x in enumerate((-8, 20, -36, 46)):
        if n < 1 + int(t * 3.2):
            for d in (-5, 5): st.put(K.box('gl', 1.4, 1.4, 26, K.grey('gantry', .7)), x + d, -4, 0, z=1.2)
            st.put(K.box('gb', 3, 34, 2, K.grey('gantry', .7)), x, -13, 0, z=27)
    for n, (x, y, r) in enumerate(((-22, -24, 0), (48, -24, 0), (10, -56, 15), (-70, -64, -10))):
        if n < 1 + int(t * 3.2): st.put(Pr.ship(150, 'cargo'), x, y, r, .42)
    return 62


SIGNS = dict(sky=sky, shop=shop, fact=fact, road=road, home=home, port=port)
STREET = dict(sky=4.6, shop=0.9, fact=2.2, road=1.9, home=2.2, port=2.4)
WHAT = dict(sky='a skyline goes up', shop='a shop street comes to life', fact='a factory starts up', road='a road fills with traffic', home='new homes spread over a field', port='a port fills')


ZOOM = 1.0; TILT = 0; GREYDAY = False
FZOOM = dict(sky=2.0, shop=1.0, fact=1.6, road=1.3, home=1.35, port=1.5); FTILT = dict(sky=-8, shop=4, fact=-4, road=0, home=0, port=-6)
FILM = dict(sky='district', shop='street', fact='district', road='district', home='district', port='district')


def build(staging, height, t, path=None, colour=False, res=(480, 270), samples=12, reverse=False):
    K.COLOUR = colour
    if colour: K.PAL['ground'] = '#8C887C'; K.PAL['ground2'] = '#9A8468'; K.PAL['shed'] = '#9A9488'; K.PAL['steamw'] = '#F6F3EB'; K.PAL['garden2'] = '#8E9A5C'
    dist, k, kt = K.HEIGHTS[height]
    rnd = random.Random(7)
    S.reset(); K.people_mats()
    for n, v in [('olive', .3), ('olive_d', .22), ('tyre', .08), ('concrete', .6), ('crane', .75), ('steel', .5), ('glass', .16), ('smoke_light', .88)]: K.grey(n, v)
    if colour and GREYDAY: S.world(space=(.62, .64, .67), fill=(.55, .57, .60), fill_strength=1.1)
    elif colour: S.world(space=(.55, .70, .86), fill=(.45, .55, .70), fill_strength=.9)
    else: S.world(space=(.5, .5, .5), fill=(.5, .5, .5), fill_strength=.45)
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = (1.0 if GREYDAY else 3.4) if colour else 2.2; sun.angle = math.radians(2)
    so = bpy.data.objects.new('sun', sun); bpy.context.scene.collection.objects.link(so); so.rotation_euler = (math.radians(52), 0, math.radians(35))
    g = bpy.data.objects.new('ground', K.box('ground', dist * 40, dist * 40, .1, K.grey('ground', .22), z0=-.1)); bpy.context.scene.collection.objects.link(g)
    st = K.Stage(k)
    r = SIGNS[staging](st, rnd, t)
    if staging == 'home': st.put(K.box('field', r * 2.2, r * 1.5, .03, K.grey('garden2', .30)), 0, -2, 0)
    elif staging != 'road' or t > .3: st.put(K.box('paved', r * 2.2, r * 1.5, .03, K.grey('paved', .33)), 0, -2, 0)
    skip = None
    if staging == 'port':
        st.put(K.box('water', dist * 6, dist * 3, .05, K.grey('water', .12, .15)), 0, -dist * 1.5 / k - 6, 0)
        skip = lambda x, y: y * kt < 30 * k
    K.town(kt, dist * 1.3, (r + 6) * k, random.Random(3), front_clear=(height == 'street'), skip=skip)
    pitch = {'street': 14, 'district': 36, 'city': 42, 'country': 46}[height]
    if height == 'street': dist = dist * STREET[staging]
    elif staging == 'sky': dist = dist * 1.9
    dist *= ZOOM; pitch += TILT
    p = math.radians(pitch); az = math.radians(-18)
    target = Vector((0, 0, {'sky': 36, 'fact': 16}.get(staging, 1.5) * k))
    pos = target + Vector((math.sin(az) * math.cos(p), -math.cos(az) * math.cos(p), math.sin(p))) * dist
    S.camera_look(pos, target, lens=35, up=Vector((0, 0, 1)))
    path = path or OUT + f'{staging}_{height}_{int(t * 100):03d}.png'
    S.render(path, res[0], res[1], samples)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    a = sys.argv
    if a[2] == 'film':                       # python3 rise.py <staging> film [frame]: 66 frames in colour
        ZOOM = FZOOM[a[1]]; TILT = FTILT[a[1]]
        fall = a[-1] == 'fall'                 # the same staging backwards, in flat grey light: a sign of decline
        if fall: a = a[:-1]; GREYDAY = True
        N = 66; d = f'/home/claude/pov/film/{"fall" if fall else "rise"}_{a[1]}/'; os.makedirs(d, exist_ok=True)
        for f in ([int(a[3])] if len(a) > 3 else range(N)):
            u = f / (N - 1); t = max(0.0, min(1.0, (u - .08) / .82))
            if fall: t = 1 - t
            build(a[1], FILM[a[1]], t, d + f'{f:03d}.png', colour=True, res=(640, 360), samples=14)
    else:
        build(a[1], a[2], float(a[3]), a[4] if len(a) > 4 and a[4] != '-' else None, colour=len(a) > 5)
