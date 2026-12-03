# What happens between two countries: fifteen rough stagings, one for every row of the table at the end of
# docs/specs/relations.md. Two country plates with a seam between them, a capital on each, seen from country height.
# Each staging is drawn at a progress t from 0 to 1.
# Run: python3 between.py <staging> <t> [out.png] [colour]
import sys, math, random, os
sys.path.insert(0, '/home/claude/world'); sys.path.insert(0, '/home/claude/pov')
import bpy
from mathutils import Vector
import scene as S, props as Pr, sketch as K

OUT = '/home/claude/pov/between/'
G = K.grey
AX, BX, CY = -44, 44, 8           # the two capitals
ROAD = -12                         # the road between them runs along this y


def cyl(name, r, h, mat, seg=12):
    return Pr._mesh(name, lambda bm, slot: (slot(0), Pr._cyl(bm, 0, 0, h / 2, r, h, 'z', seg)), [mat])


def ball(name, r, mat):
    return Pr._mesh(name, lambda bm, slot: (slot(0), Pr._sphere(bm, 0, 0, 0, r, 14, 10)), [mat])


def flag(st, x, y, who, h=13, up=1.0, s=1.0):
    """a tall pole with a country's flag: A is light with a dark bar, B is dark with a light disc, C is striped"""
    st.put(cyl('pole', .22, h, G('pole', .78)), x, y, 0, s)
    z = (h - 4.4) * up * s + (0 if up > .2 else .2)
    if who == 'A':
        st.put(K.box('fa', 6.4, .12, 4.0, G('flagA', .92)), x + 3.4 * s, y, 0, s, z=z); st.put(K.box('fa2', 6.5, .16, 1.1, G('flagAd', .08)), x + 3.4 * s, y, 0, s, z=z + 1.45 * s)
    elif who == 'B':
        st.put(K.box('fb', 6.4, .12, 4.0, G('flagB', .10)), x + 3.4 * s, y, 0, s, z=z); st.put(K.box('fb2', 2.0, .18, 2.0, G('flagBl', .92)), x + 3.4 * s, y, 0, s, z=z + 1.0 * s)
    elif who == 'C':
        st.put(K.box('fc', 6.4, .12, 4.0, G('flagC', .50)), x + 3.4 * s, y, 0, s, z=z)
        for i in (0, 1): st.put(K.box('fc2', 6.5, .16, .7, G('flagCl', .95)), x + 3.4 * s, y, 0, s, z=z + (.6 + 2.0 * i) * s)
    elif who == 'W':
        st.put(K.box('fw', 6.4, .12, 4.0, G('white', .97)), x + 3.4 * s, y, 0, s, z=z)


def capital(st, x, who, guest=None, rnd=None, flat=False):
    rnd = rnd or random.Random(5 if who == 'A' else 6)
    if flat:
        st.put(cyl('ruin', 24, .25, G('scorchd', .05), 28), x, CY + 2, 0)
        for i in range(14): st.put(K.box('rub', rnd.uniform(3, 7), rnd.uniform(3, 6), rnd.uniform(.6, 2.2), G('rubble', .2)), x + rnd.uniform(-20, 20), CY + 2 + rnd.uniform(-16, 16), rnd.uniform(0, 90))
        return
    K.gov(st, x, CY)
    flag(st, x - 17, CY - 2, who, 15)
    if guest: flag(st, x + 17, CY - 2, guest, 15)
    for i in range(9):
        bx, by = x + rnd.choice([-1, 1]) * rnd.uniform(18, 34), CY + rnd.uniform(-2, 22)
        st.put(K.box('blk', rnd.uniform(6, 10), rnd.uniform(6, 9), rnd.uniform(4, 9), G('w%d' % rnd.randint(1, 2), .58)), bx, by, 0)


def tanks(st, pts, rot):
    for x, y in pts: st.put(Pr.tank(), x, y, rot, 1.0)


def column(x0, x1, y, n, rows=2, gap=10):
    """n tanks in rows, the head at x1 side"""
    d = 1 if x1 > x0 else -1
    return [(x1 - d * i * gap, y + r * 6) for r in range(rows) for i in range(n)]


def smoke(st, x, y, size, seed):
    st.put(Pr.smoke_column(seed, 1.0, True), x, y, 60, size)


def envelope(st, x, y, s=2.6, z=5.0):
    st.put(K.box('env', 6.0, .2, 4.0, G('white', .97)), x, y, 0, s, z=z)
    for sg in (-1, 1): st.put(K.box('envv', 3.6, .26, .28, G('ink', .05)), x + sg * 1.45 * s, y, 0, s, z=z + 2.55 * s).rotation_euler[1] = math.radians(34 * sg)


def car(st, x, y, who=None, letter=False):
    st.put(K.box('car', 5.0, 2.2, 1.5, G('dark', .08)), x, y, 0, 1.6)
    st.put(K.box('carc', 2.6, 2.0, 1.0, G('dark', .08)), x - .3, y, 0, 1.6, z=2.4)
    if who: flag(st, x + 3.2, y, who, 9, s=.8)
    if letter: envelope(st, x - 1.5, y)


def table(st, x, y, a=0, b=0, tipped=False):
    """a long table on the border; a and b are how many delegates sit on each side"""
    if tipped: st.put(K.box('tab', 8, 14, .5, G('table', .85)), x + 4, y + 1, 24, z=.2); return
    st.put(K.box('tab', 8, 14, .5, G('table', .85)), x, y, 0, z=2.6)
    for dy in (-5.6, 5.6): st.put(K.box('leg', 6, .6, 2.6, G('lamp', .3)), x, y + dy, 0)
    for i in range(a): st.put(Pr.person(i, True), x - 6.4, y - 4.4 + i * 4.4, 0, 3.0)
    for i in range(b): st.put(Pr.person(i + 3, False), x + 6.4, y - 4.4 + i * 4.4, 180, 3.0)


def gate(st, shut):
    for y in (ROAD - 9, ROAD + 9): st.put(K.box('gpost', 2.4, 2.4, 9, G('white', .95)), 0, y, 0)
    if shut:
        st.put(K.box('gbar', 1.8, 18, 2.4, G('white', .97)), 0, ROAD, 0, z=4.4)
        for i in range(4): st.put(K.box('gbar2', 1.9, 2.25, 2.5, G('ink', .05)), 0, ROAD - 6.75 + i * 4.5, 0, z=4.35)


def trucks(st, xs, y, rot, crates=False):
    for x in xs:
        st.put(Pr.truck(), x, y, rot, 1.0)
        if crates: st.put(K.box('sack', 4.6, 2.3, 1.2, G('white', .95)), x - (1.2 if rot == 0 else -1.2), y, 0, z=3.1)


def beacon(st, x, y, lit):
    st.put(K.box('btow', 4.4, 4.4, 13, G('w3', .7)), x, y, 0); st.put(K.box('btop', 6.4, 6.4, .8, G('step', .8)), x, y, 0, z=13)
    if lit:
        st.put(ball('bfire', 3.4, G('fire', .98, .5, 3.0)), x, y, 0, z=15.6)
        st.put(Pr.smoke_column(3, 1.0, False), x, y, 60, 4, z=17)


def base(st, a_guest=None, b_guest=None, road=True, b_flat=False, third=False):
    st.put(K.box('plateA', 66, 76, .8, G('landA', .30)), -34, 0, 0, z=-.8)
    st.put(K.box('plateB', 66, 76 if not third else 52, .8, G('landB', .42)), 34, 0 if not third else 12, 0, z=-.8)
    if third:
        st.put(K.box('plateC', 66, 22, .8, G('landC', .22)), 34, -27, 0, z=-.8)
        flag(st, 60, -30, 'C', 15)
    if road:
        st.put(K.box('road', 88, 3.6, .05, G('road', .16)), 0, ROAD, 0)
        for cx in (AX, BX): st.put(K.box('road2', 3.6, CY - ROAD, .05, G('road', .16)), cx, (CY + ROAD) / 2, 0)
    capital(st, AX, 'A', a_guest)
    capital(st, BX, 'B', b_guest, flat=b_flat)


# ---------------------------------------------------------------- the fifteen
def message(st, t):
    """A government writes to another: a car with a letter drives from one capital to the other"""
    base(st)
    x = AX + (BX - AX) * t
    car(st, x, ROAD if abs(x) < 40 else ROAD + (CY - 6 - ROAD) * (abs(x) - 40) / 4, 'A', letter=True)
    if t >= 1: st.put(Pr.person(2, False), BX + 4, CY - 3, 180, 1.6)


def pact_offered(st, t):
    """A pact is offered: one side sets a table on the border and sits down; the other side's chairs are empty"""
    base(st, road=False)
    if t >= .5: table(st, 0, -6, a=3 if t >= 1 else 0, b=0)
    if t >= .5: flag(st, -11, 4, 'A', 16)
    if .2 < t < 1: car(st, -22, -6, 'A')
    if t >= 1:
        for i in range(3): st.put(K.box('chair', 2.2, 2.2, 3.0, G('lamp', .3)), 6.4, -10.4 + i * 4.4, 0)


def pact_agreed(st, t):
    """A pact is agreed: both sides at the table, the two flags together, and each capital flies the other's flag"""
    g = t >= 1
    base(st, 'B' if g else None, 'A' if g else None, road=False)
    table(st, 0, -6, a=3, b=3 if t >= .5 else 0)
    flag(st, -11, 4, 'A', 16)
    if t >= .5: flag(st, 5, 4, 'B', 16)
    if .1 < t < .5 or t == 0: car(st, 24 - 16 * t, -6, 'B')
    if g: K.crowd(st, 0, -16, 12, 3, 40, random.Random(4), face=(0, -6), round_=False)


def pact_left(st, t):
    """A pact is left: one side stands up, takes its flag from the table and takes the other's flag down at home"""
    base(st, 'B' if t < .5 else None, 'A', road=False)
    table(st, 0, -6, a=3 if t < .5 else 0, b=3)
    flag(st, 5, 4, 'B', 16)
    if t < .5: flag(st, -11, 4, 'A', 16)
    else:
        car(st, -12 - 22 * (t - .5) * 2, -6, 'A')
        st.put(cyl('pole', .22, 16, G('pole', .78)), -11, 4, 0)
    if t >= 1: st.put(cyl('pole', .22, 15, G('pole', .78)), AX + 17, CY - 2, 0)


def pact_broken(st, t):
    """A pact is broken by a declaration of war: tanks drive over the table where the two flags stood"""
    base(st, 'B' if t < 1 else None, 'A', road=False)
    if t < .5:
        table(st, 0, -6, a=3, b=3); flag(st, -11, 4, 'A', 16); flag(st, 5, 4, 'B', 16)
        tanks(st, column(-60, -30, -8, 4), 0)
    else:
        table(st, 0, -6, tipped=True)
        flag(st, 5, 4, 'B', 16, up=0.0)
        head = -4 if t < 1 else 22
        tanks(st, column(-60, head, -8, 5), 0)
        if t >= 1: smoke(st, 26, 4, 16, 1); smoke(st, 14, -16, 11, 2)


def ally_attacked(st, t):
    """A defence partner is attacked: a third country's tanks cross into the partner; its beacon burns, then the ally's"""
    base(st, 'B', 'A', road=False, third=True)
    beacon(st, 10, 24, t >= .5); beacon(st, -10, 24, t >= 1)
    y = -30 + 24 * t
    tanks(st, [(18 + i * 10, y - r * 7) for i in range(4) for r in range(2)], 90)
    if t >= .5: smoke(st, 26, -8, 7, 1)
    if t >= 1: smoke(st, 52, -4, 9, 2)


def aid(st, t):
    """Aid is given: a camp of tents and people waiting in one country; lorries with white sacks come from the other, one way, and the sacks are handed out"""
    base(st)
    r = random.Random(2)
    for i in range(10): st.put(Pr.tent(), BX - 26 + (i % 5) * 6.5, -24 - (i // 5) * 7, 0, 1.5)
    K.crowd(st, BX - 12, -26, 16, 3, 50, r, round_=False)
    xs = [-40 + 80 * t - i * 11 for i in range(4)]
    trucks(st, [x for x in xs if -42 < x < 36], ROAD, 0, crates=True)
    n = int(t * 36)
    for i in range(n): st.put(K.box('sack', 2.8, 2.0, 1.2, G('white', .95)), BX - 30 + (i % 9) * 3.1, ROAD - 5 - (i // 9 % 2) * 2.3, 0, z=(i // 18) * 1.2)
    if t >= .5: K.queue(st, [(BX - 2 + i * 1.6, ROAD - 6) for i in range(int(22 * t))], r)


def _trade(st, shut):
    gate(st, shut)
    if not shut:
        trucks(st, [-30, -8, 16, 34], ROAD - .9, 0, crates=True); trucks(st, [-22, 4, 26], ROAD + 1.6, 180, crates=True)
    else:
        trucks(st, [-7 - i * 9.5 for i in range(4)], ROAD - .9, 0, crates=True); trucks(st, [7 + i * 9.5 for i in range(2)], ROAD + 1.6, 180, crates=True)


def _market(st, n, full):
    for i in range(6):
        st.put(K.box('stall', 4.6, 3, 2.6, G('awn', .8 if full else .3)), BX - 14 + i * 5.6, CY - 12, 0)
        if full: st.put(K.box('goods', 3.6, 1.2, .9, G('white', .95)), BX - 14 + i * 5.6, CY - 14.4, 0)
    K.crowd(st, BX, CY - 17, 16, 2, n, random.Random(9), round_=False)


def sanctions_on(st, t):
    """Sanctions are imposed: the barrier at the border comes down, lorries queue behind it, the market in the other country empties"""
    base(st); _trade(st, t >= .5); _market(st, 70 if t < .5 else 30 if t < 1 else 4, t < 1)


def sanctions_off(st, t):
    """Sanctions are lifted: the barrier goes up, lorries cross again, the market fills"""
    base(st); _trade(st, t < .5); _market(st, 4 if t < .5 else 30 if t < 1 else 70, t >= .5)


def arming(st, t):
    """Neighbours arm in answer: one country lines up tanks beside its capital; then the other does the same"""
    base(st, road=False)
    def park(x, n, rot):
        tanks(st, [(x + (i % 4) * 9 * (1 if rot == 0 else -1), -8 - (i // 4) * 6) for i in range(n)], rot)
    park(-52, 4 if t == 0 else 16, 0)
    park(52, 4 if t < 1 else 16, 180)


def war_declared(st, t):
    """War is declared: columns drive to the border and cross it; fires start on the other side"""
    base(st, road=False)
    head = -34 + 60 * t
    tanks(st, column(-70, head, -14, 5) + column(-70, head - 4, 6, 4, rows=1), 0)
    if t < 1: tanks(st, column(70, 30, -10, 3), 180)
    if t >= 1: smoke(st, 30, 2, 16, 1); smoke(st, 16, -22, 11, 2); smoke(st, 46, -16, 9, 3)


def ceasefire(st, t):
    """A ceasefire is offered: in the middle of the fighting one side stops and raises a white flag"""
    base(st, road=False)
    tanks(st, column(-40, 22, -14, 5), 0); tanks(st, column(70, 40, -12, 4), 180)
    if t < .5: smoke(st, 30, 2, 16, 1); smoke(st, 34, -22, 11, 2); smoke(st, 46, -4, 9, 3)
    elif t < 1: smoke(st, 30, 2, 8, 1)
    if t >= .5: flag(st, 27, -11, 'W', 12)
    if t >= 1:
        st.put(Pr.person(1, True), 30.5, -11, 0, 1.8); st.put(Pr.person(2, True), 32, -9.5, 0, 1.8)


def war_ended(st, t):
    """A war between countries ends: the tanks drive back over the border, the smoke clears, people come back"""
    base(st, road=False)
    for x, y in ((30, 2), (34, -22)): st.put(cyl('sc', 7, .06, G('scorchd', .07), 20), x, y, 0)
    head = 22 - 62 * t
    tanks(st, column(-90, head, -14, 5), 180)
    if t < .5: smoke(st, 30, 2, 12, 1); smoke(st, 34, -22, 8, 2)
    if t < 1: tanks(st, column(70, 44, -12, 4), 180)
    else: tanks(st, column(70, 50, -30, 4), 0)
    if t >= .5: K.crowd(st, BX, CY - 12, 14, 3, int(70 * t), random.Random(8), round_=False)


def nuclear(st, t):
    """A nuclear strike: a trail rises from one country and arcs over the border; a mushroom cloud stands over the other capital"""
    base(st, road=False, b_flat=t >= 1)
    st.put(K.box('silo', 5, 5, 1.2, G('step', .8)), -20, -18, 0)
    if t >= .5:
        n = 26 if t >= 1 else 13
        for i in range(n):
            u = i / 25; x = -20 + (BX + 20) * u; y = -18 + (CY + 2 + 18) * u; z = 2 + 26 * math.sin(math.pi * u)
            st.put(ball('trail', 1.3, G('white', .97)), x, y, 0, z=z)
        if t < 1: st.put(K.box('missile', 1.4, 1.4, 6, G('ink', .05)), -20 + (BX + 20) * .52, -18 + (CY + 20) * .52, 0, z=2 + 26 * math.sin(math.pi * .52) - 1)
    if t >= 1:
        st.put(cyl('stem', 3.6, 20, G('cloud', .86), 16), BX, CY + 2, 0)
        st.put(ball('cap', 11, G('cloud', .86)), BX, CY + 2, 0, z=23, sz=.62)
        st.put(ball('cap2', 7, G('cloud', .86)), BX, CY + 2, 0, z=28, sz=.7)
        st.put(cyl('skirt', 9, 1.8, G('cloud', .86), 20), BX, CY + 2, 0, z=.6)


def watch(st, t):
    """A government asks for reports on a country: a watchtower goes up on the border and looks across"""
    base(st, road=False)
    if t >= .5:
        for dx, dy in ((-3, -3), (3, -3), (-3, 3), (3, 3)): st.put(K.box('wleg', .9, .9, 20 if t >= 1 else 10, G('lamp', .3)), -8 + dx, -8 + dy, 0)
    if t >= 1:
        st.put(K.box('wcab', 9, 9, 5.5, G('w3', .7)), -8, -8, 0, z=20); st.put(K.box('wroof', 11, 11, .8, G('step', .8)), -8, -8, 0, z=25.5)
        o = st.put(cyl('scope', 1.3, 12, G('ink', .05)), -1, -8, 0, z=22.5); o.rotation_euler[1] = math.radians(80)
        flag(st, -14, -8, 'A', 14)
    elif t >= .5: st.put(Pr.truck(), -16, -8, 0, 1.0)


SIGNS = dict(message=message, pact_offered=pact_offered, pact_agreed=pact_agreed, pact_left=pact_left, pact_broken=pact_broken, ally_attacked=ally_attacked,
             aid=aid, sanctions_on=sanctions_on, sanctions_off=sanctions_off, arming=arming, war_declared=war_declared, ceasefire=ceasefire,
             war_ended=war_ended, nuclear=nuclear, watch=watch)


PALETTE = dict(landA='#93A56C', landB='#CDB786', landC='#A39A90', sea='#1D4460', flagA='#F4F1EA', flagAd='#0F1A22', flagB='#0B5E63', flagBl='#F4F1EA',
               flagC='#A1152B', flagCl='#F4F1EA', white='#F6F3EB', ink='#15191C', table='#EDE6D4', pole='#D8D2C2', cloud='#E6DFD2', scorchd='#1A1715',
               rubble='#4A433C', awn='#B5553A', road='#5A5853', fire='#F2A23A', olive='#4D5A3A', olive_d='#3C472E', tyre='#17191A', w1='#D9CFC0', w2='#CBBBA6', w3='#C7BBA6')


def build(staging, t, path=None, colour=False, res=(640, 360), samples=12):
    K.COLOUR = colour
    if colour: K.PAL.update(PALETTE)
    S.reset(); K.people_mats()
    for n, v in [('olive', .16), ('olive_d', .12), ('tyre', .05), ('concrete', .6), ('steel', .5), ('smoke_light', .88)]: G(n, v)
    if colour: S.world(space=(.10, .16, .22), fill=(.45, .55, .70), fill_strength=.9)
    else: S.world(space=(.5, .5, .5), fill=(.5, .5, .5), fill_strength=.45)
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.2 if colour else 2.2; sun.angle = math.radians(2)
    so = bpy.data.objects.new('sun', sun); bpy.context.scene.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(30))
    g = bpy.data.objects.new('ground', K.box('ground', 3000, 3000, .1, G('sea', .12), z0=-3)); bpy.context.scene.collection.objects.link(g)
    st = K.Stage(2.6)
    SIGNS[staging](st, t)
    p = math.radians(36); az = math.radians(-8); dist = 520
    target = Vector((0, 10, 8))
    pos = target + Vector((math.sin(az) * math.cos(p), -math.cos(az) * math.cos(p), math.sin(p))) * dist
    S.camera_look(pos, target, lens=50, up=Vector((0, 0, 1)))
    S.render(path or OUT + f'{staging}_{int(t * 100):03d}.png', res[0], res[1], samples)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    a = sys.argv
    if a[2] == 'film':                       # python3 between.py <staging> film: 44 frames in colour
        N = 44; d = f'/home/claude/pov/film/btw_{a[1]}/'; os.makedirs(d, exist_ok=True)
        for f in range(N):
            u = f / (N - 1); t = max(0.0, min(1.0, (u - .10) / .72))
            build(a[1], t, d + f'{f:03d}.png', colour=True, samples=14)
    else:
        build(a[1], float(a[2]), a[3] if len(a) > 3 and a[3] != '-' else None, colour=len(a) > 4)
