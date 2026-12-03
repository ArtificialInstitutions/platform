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


def ball(name, r, mat, seg=12):
    return Pr._mesh(name, lambda bm, slot: (slot(0), Pr._sphere(bm, 0, 0, 0, r, seg, 8)), [mat])


def cyl(name, r, h, mat, seg=14):
    return Pr._mesh(name, lambda bm, slot: (slot(0), Pr._cyl(bm, 0, 0, h / 2, r, h, 'z', seg)), [mat])


def power(st, rnd, t):
    """a factory at full power: one chimney after another starts to steam, lorries stream out loaded, the yard fills with goods, the car park is full"""
    for i, x in enumerate((-40, -4, 32)):
        st.put(K.box('shed', 32, 22, 12, K.grey('shed', .5)), x, 22, 0)
        for j in range(4): st.put(K.box('shedroof', 7.6, 22, 2.4, K.grey('w3', .70)), x - 12 + j * 8, 22, 0, z=12)
        st.put(K.box('door', 8, .4, 7, K.grey('dark', .08)), x, 10.9, 0)
        if t > .25 + i * .15: st.put(K.box('glowdoor', 7.4, .3, 6.4, K.grey('furnace', .9, .5, 2.5)), x, 10.8, 0)
    for i, x in enumerate((-52, -24, -16, 12, 20, 48)):
        st.put(K.box('chim', 3, 3, 32, K.grey('chimney', .4)), x, 30, 0)
        on = (t - i * .12) / .25
        if on > 0: steam(st, x, 30, 31, 12 + 26 * min(1, on) + 6 * math.sin(t * 40 + i), 10 + i)
    st.put(K.box('froad', 150, 7, .05, K.grey('road', .16)), 0, -6, 0)
    n = int(1 + 9 * t)
    for i in range(n):
        x = ((i * 16.5 + t * 190) % 150) - 75
        st.put(Pr.truck(), x, -4.4, 0, 1.0); st.put(K.box('load', 4.6, 2.3, 2.2, K.grey('crate', .6)), x - 1.2, -4.4, 0, z=3.1)
    cells = [(a, b, c) for c in range(3) for a in range(12) for b in range(3)]
    for k, (a, b, c) in enumerate(cells):
        if k < len(cells) * t: st.put(K.box('goods', 4.2, 2.4, 2.3, K.grey('crate', .6)), -30 + a * 5, 2 + b * 2.9, 0, z=c * 2.35)
    for i in range(22):
        for j in range(3):
            if rnd.random() < .1 + t * .9: car(st, -40 + i * 3.6, -24 + j * 5.2, 90)
    K.crowd(st, 44, 2, 16, 3, int(6 + 60 * t), random.Random(22), light=False, round_=False)
    return 66


def data(st, rnd, t):
    """data centres: long white halls go up one after another, their light strips come on, the coolers steam, a field of solar panels spreads beside them"""
    halls = [(-34, 26), (-34, 4), (-34, -18), (22, 26), (22, 4), (22, -18)]
    for i, (x, y) in enumerate(halls):
        u = (t - i * .1) / .16
        if u <= 0: continue
        if u < 1: st.put(Pr.frame_building(46, 15, 2), x, y, 0); continue
        st.put(K.box('hall', 46, 15, 8, K.grey('hallw', .93)), x, y, 0)
        st.put(K.box('strip', 44, .3, 1.1, K.grey('cyan', .9, .4, 2.2)), x, y - 7.6, 0, z=5.6)
        st.put(K.box('strip2', 44, .3, .5, K.grey('cyan', .9, .4, 2.2)), x, y - 7.6, 0, z=2.2)
        for j in range(8):
            st.put(K.box('cool', 3.2, 3.2, 1.6, K.grey('lamp', .3)), x - 19 + j * 5.4, y + 2, 0, z=8)
            if (j + i) % 3 == 0: steam(st, x - 19 + j * 5.4, y + 2, 9.4, 5 + 2 * math.sin(t * 30 + j), 40 + i * 8 + j)
    rows = int(max(0, t - .35) / .65 * 9)
    for r in range(rows):
        for c in range(7):
            o = st.put(K.box('panel', 5.2, 3.2, .25, K.grey('solar', .12, .25)), 60 + r * 4.6, -24 + c * 7.4, 0, z=1.2); o.rotation_euler[1] = math.radians(-24)
    if t > .5:
        for i, (x, y) in enumerate(((-64, 30), (-64, 14))):
            st.put(cyl('dpost', .7, 5, K.grey('lamp', .3)), x, y, 0); o = st.put(ball('dish', 4.2, K.grey('hallw', .93), 16), x, y, 0, z=6.4, sz=.35); o.rotation_euler[1] = math.radians(35)
    for i in range(5):
        px = -70 + i * 34
        st.put(K.box('pyl', 1.0, 1.0, 20, K.grey('lamp', .3)), px, 42, 0); st.put(K.box('pylarm', .8, 9, .8, K.grey('lamp', .3)), px, 42, 0, z=18)
        if i < 4:
            for dy in (-4, 4): st.put(K.box('wire', 34, .16, .16, K.grey('dark', .08)), px + 17, 42 + dy, 0, z=18.6)
    return 78


def space(st, rnd, t):
    """a rocket is launched: a crowd watches a rocket on its pad; flame and smoke; it climbs out of sight"""
    st.put(cyl('pad', 16, .8, K.grey('step', .8), 28), 0, 16, 0)
    for dx, dy in ((-3, -3), (3, -3), (-3, 3), (3, 3)): st.put(K.box('gleg', .8, .8, 44, K.grey('gantry', .7)), -10 + dx, 16 + dy, 0)
    for z in range(6, 44, 6): st.put(K.box('gdeck', 7, 7, .5, K.grey('gantry', .7)), -10, 16, 0, z=z)
    st.put(K.box('hangar', 30, 20, 16, K.grey('hallw', .93)), -52, 30, 0); st.put(K.box('hdoor', 12, .4, 13, K.grey('dark', .08)), -52, 19.9, 0)
    st.put(K.box('ctrl', 16, 10, 6, K.grey('w3', .7)), 48, 28, 0)
    for i in range(4): st.put(K.box('mast', .5, .5, 34, K.grey('lamp', .3)), -22 + i * 15, 34 - (i % 2) * 34, 0)
    lift = 0 if t < .5 else ((t - .5) / .5) ** 2 * 520
    ign = max(0.0, min(1.0, (t - .34) / .14))
    z0 = .8 + lift
    st.put(cyl('rocket', 2.3, 34, K.grey('hallw', .93), 18), 0, 16, 0, z=z0)
    st.put(cyl('rband', 2.36, 2.2, K.grey('pump', .5), 18), 0, 16, 0, z=z0 + 22)
    st.put(ball('nose', 2.3, K.grey('hallw', .93), 16), 0, 16, 0, z=z0 + 34, sz=2.2)
    for dx in (-3.4, 3.4):
        st.put(cyl('boost', 1.2, 18, K.grey('hallw', .93), 12), dx, 16, 0, z=z0); st.put(ball('bnose', 1.2, K.grey('pump', .5), 12), dx, 16, 0, z=z0 + 18, sz=1.8)
    if ign > 0:
        st.put(ball('flame', 3.4 * ign, K.grey('furnace', .98, .5, 4.0), 14), 0, 16, 0, z=z0 - 4 * ign, sz=2.6)
        r2 = random.Random(5)
        n = int(26 * ign) + (0 if t < .5 else int(30 * (t - .5) * 2))
        for i in range(n):
            a = r2.uniform(0, 6.283); d = r2.uniform(2, 10 + 26 * min(1.0, (t - .34) * 2.2))
            st.put(ball('lsmoke', r2.uniform(3.5, 7.5), K.grey('steamw', .93), 10), d * math.cos(a), 16 + d * math.sin(a) * .7, 0, z=r2.uniform(1, 5))
        if lift > 0:
            m = int(min(70, lift / 3.2))
            for i in range(m): st.put(ball('ltrail', 2.6 + i * .09, K.grey('steamw', .93), 10), r2.uniform(-.9, .9), 16 + r2.uniform(-.9, .9), 0, z=max(4, z0 - 7 - i * 3.2))
    K.crowd(st, 0, -22, 40, 5, 260, random.Random(31), face=(0, 16), round_=False)
    for i in range(7): st.put(K.box('rail', 12, .3, 1.2, K.grey('fence', .8)), -36 + i * 12, -14, 0)
    return 70


def glow(st, rnd, t):
    """light as a sign of plenty, in its own way: at dusk the street lamps come on avenue by avenue outward from the centre,
    coloured signs light up on the roofs, searchlights turn, and fireworks open over the skyline"""
    r2 = random.Random(12)
    blocks = [(i, j) for i in range(-3, 4) for j in range(-2, 3)]
    for (i, j) in blocks:
        x, y = i * 22, j * 22 + 6
        h = r2.choice([10, 14, 18, 22, 30, 38]) if abs(i) + abs(j) > 1 else r2.choice([40, 50, 60])
        st.put(K.box('nb', 15, 15, h, K.grey('nightb', .2)), x, y, 0)
        for fl in range(int(h / 4)):
            if r2.random() < .5: st.put(K.box('nwin', r2.choice([4, 7, 10]), .25, 1.4, K.grey('nwinl', .9, .4, .9)), x + r2.uniform(-2.5, 2.5), y - 7.6, 0, z=2 + fl * 4)
        d = math.hypot(i, j) / 3.7
        if r2.random() < .55 and t > .25 + d * .45:
            c = r2.choice(['neon1', 'neon2', 'neon3'])
            st.put(K.box('sign' + c, r2.uniform(6, 11), .5, r2.uniform(2.4, 4), K.grey(c, .9, .4, 2.6)), x, y - 7.9, 0, z=h + .6)
        if h > 36 and t > .2 + d * .4: st.put(K.box('crown', 15.6, 15.6, 1.2, K.grey('neon2', .9, .4, 1.2)), x, y, 0, z=h)
    for j in range(-3, 3):                                     # avenues
        y = j * 22 + 17
        for i in range(-10, 11):
            x = i * 8
            st.put(K.box('lpost', .3, .3, 5, K.grey('lamp', .3)), x, y, 0)
            if t > math.hypot(x / 80, (y - 6) / 55) * .62 + .04: st.put(ball('lampon', .9, K.grey('lampw', .98, .4, 5.0), 8), x, y, 0, z=5.3)
    if t > .5:
        for k, x in enumerate((-50, 50)):
            a = math.radians(20 * math.sin(t * 9 + k * 2))
            o = st.put(cyl('beam', .8, 120, K.grey('beam', .9, .5, .9), 10), x, 44, 0, z=30); o.rotation_euler = (math.radians(-12), a, 0)
    bursts = [(.66, -44, 10, 58, 'neon1'), (.74, 34, 6, 64, 'neon3'), (.82, -8, 14, 72, 'neon2'), (.88, 58, 10, 54, 'neon1'), (.92, -70, 6, 50, 'neon3')]
    for (t0, x, y, z, c) in bursts:
        u = (t - t0) / .14
        if 0 < u <= 1.9:
            rr = 26 * min(1.0, u) ** .6; fade = 1.0 if u < 1 else max(.15, 1.9 - u)
            r3 = random.Random(int(t0 * 100))
            for i in range(46):
                a = r3.uniform(0, 6.283); b = r3.uniform(-1.2, 1.4)
                st.put(ball('fw' + c, 1.5 * fade, K.grey(c, .9, .4, 3.2), 6), x + rr * math.cos(a) * math.cos(b), y, 0, z=z + rr * math.sin(b) - (6 * (u - 1) if u > 1 else 0) + rr * 0 + 0 * i + (rr * math.sin(a) * math.cos(b)) * .0)
            st.put(ball('fwc' + c, 2.4 * fade, K.grey(c, .9, .4, 4.0), 8), x, y, 0, z=z)
    return 84


NIGHT = False
SIGNS = dict(power=power, data=data, space=space, glow=glow, sky=sky, shop=shop, fact=fact, road=road, home=home, port=port)
STREET = dict(power=2, data=2, space=2, glow=2, sky=4.6, shop=0.9, fact=2.2, road=1.9, home=2.2, port=2.4)
WHAT = dict(sky='a skyline goes up', shop='a shop street comes to life', fact='a factory starts up', road='a road fills with traffic', home='new homes spread over a field', port='a port fills')


ZOOM = 1.0; TILT = 0; GREYDAY = False
FZOOM = dict(power=1.75, data=1.9, space=2.1, glow=2.3, sky=2.0, shop=1.0, fact=1.6, road=1.3, home=1.35, port=1.5); FTILT = dict(power=-6, data=0, space=-14, glow=-12, sky=-8, shop=4, fact=-4, road=0, home=0, port=-6)
FILM = dict(power='district', data='district', space='district', glow='district', sky='district', shop='street', fact='district', road='district', home='district', port='district')


def build(staging, height, t, path=None, colour=False, res=(480, 270), samples=12, reverse=False):
    K.COLOUR = colour
    if colour: K.PAL['ground'] = '#8C887C'; K.PAL['ground2'] = '#9A8468'; K.PAL['shed'] = '#9A9488'; K.PAL['steamw'] = '#F6F3EB'; K.PAL['garden2'] = '#8E9A5C'; K.PAL.update(furnace='#FF9A3C', hallw='#F1EEE6', cyan='#59D8F0', solar='#1B2F55', nightb='#232B36', nwinl='#F3D9A0', neon1='#FF4FA3', neon2='#59D8F0', neon3='#F2C230', lampw='#FFE2A8', beam='#DCEBFF')
    dist, k, kt = K.HEIGHTS[height]
    rnd = random.Random(7)
    S.reset(); K.people_mats()
    for n, v in [('olive', .3), ('olive_d', .22), ('tyre', .08), ('concrete', .6), ('crane', .75), ('steel', .5), ('glass', .16), ('smoke_light', .88)]: K.grey(n, v)
    if colour and NIGHT: S.world(space=(.02, .035, .08), fill=(.10, .14, .26), fill_strength=.55)
    elif colour and GREYDAY: S.world(space=(.62, .64, .67), fill=(.55, .57, .60), fill_strength=1.1)
    elif colour: S.world(space=(.55, .70, .86), fill=(.45, .55, .70), fill_strength=.9)
    else: S.world(space=(.5, .5, .5), fill=(.5, .5, .5), fill_strength=.45)
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = (.12 if NIGHT else 1.0 if GREYDAY else 3.4) if colour else 2.2; sun.angle = math.radians(2)
    so = bpy.data.objects.new('sun', sun); bpy.context.scene.collection.objects.link(so); so.rotation_euler = (math.radians(52), 0, math.radians(35))
    g = bpy.data.objects.new('ground', K.box('ground', dist * 40, dist * 40, .1, K.grey('ground', .22), z0=-.1)); bpy.context.scene.collection.objects.link(g)
    st = K.Stage(k)
    r = SIGNS[staging](st, rnd, t)
    if staging == 'home': st.put(K.box('field', r * 2.2, r * 1.5, .03, K.grey('garden2', .30)), 0, -2, 0)
    elif staging in ('space', 'data'): pass
    elif staging != 'road' or t > .3: st.put(K.box('paved', r * 2.2, r * 1.5, .03, K.grey('paved', .33)), 0, -2, 0)
    skip = None
    if staging == 'port':
        st.put(K.box('water', dist * 6, dist * 3, .05, K.grey('water', .12, .15)), 0, -dist * 1.5 / k - 6, 0)
        skip = lambda x, y: y * kt < 30 * k
    if staging in ('space', 'data'):
        st.put(K.box('field2', r * 6, r * 5, .03, K.grey('garden2', .30)), 0, 0, 0); st.put(K.box('apron', r * 2.3, r * 1.5, .03, K.grey('paved', .33)), 0, 2, 0, z=.04)
    else: K.town(kt, dist * 1.3, (r + 6) * k, random.Random(3), front_clear=(height == 'street'), skip=skip)
    pitch = {'street': 14, 'district': 36, 'city': 42, 'country': 46}[height]
    if height == 'street': dist = dist * STREET[staging]
    elif staging == 'sky': dist = dist * 1.9
    dist *= ZOOM; pitch += TILT
    p = math.radians(pitch); az = math.radians(-18)
    target = Vector((0, 0, {'sky': 36, 'fact': 16, 'power': 18, 'data': 6, 'space': 20, 'glow': 26}.get(staging, 1.5) * k))
    pos = target + Vector((math.sin(az) * math.cos(p), -math.cos(az) * math.cos(p), math.sin(p))) * dist
    S.camera_look(pos, target, lens=35, up=Vector((0, 0, 1)))
    if colour:
        for n in ('cyan', 'neon1', 'neon2', 'neon3', 'beam'):          # these glow in their own colour
            m = bpy.data.materials.get(n)
            if m: m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (*S.srgb(K.PAL[n]), 1)
        for o in bpy.data.objects:
            nm = o.data.name if o.type == 'MESH' else ''
            if nm.startswith(('steam', 'lsmoke', 'ltrail', 'nose', 'bnose', 'rocket', 'boost', 'flame', 'dish', 'fw', 'lampon')):
                for pl in o.data.polygons: pl.use_smooth = True
    path = path or OUT + f'{staging}_{height}_{int(t * 100):03d}.png'
    S.render(path, res[0], res[1], samples)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    a = sys.argv
    if a[2] == 'film':                       # python3 rise.py <staging> film [frame]: 66 frames in colour
        ZOOM = FZOOM[a[1]]; TILT = FTILT[a[1]]; NIGHT = a[1] == 'glow'
        if a[1] == 'space': K.PAL['paved'] = '#8E8B84'
        fall = a[-1] == 'fall'                 # the same staging backwards, in flat grey light: a sign of decline
        if fall: a = a[:-1]; GREYDAY = True
        N = 66; d = f'/home/claude/pov/film/{"fall" if fall else "rise"}_{a[1]}/'; os.makedirs(d, exist_ok=True)
        for f in ([int(a[3])] if len(a) > 3 else range(N)):
            u = f / (N - 1); t = max(0.0, min(1.0, (u - .08) / .82))
            if fall: t = 1 - t
            build(a[1], FILM[a[1]], t, d + f'{f:03d}.png', colour=True, res=(768, 432) if a[1] in ('power', 'data', 'space', 'glow') else (640, 360), samples=14)
            if a[1] in ('space', 'power', 'data', 'glow'): pass
    else:
        build(a[1], a[2], float(a[3]), a[4] if len(a) > 4 and a[4] != '-' else None, colour=len(a) > 5)
