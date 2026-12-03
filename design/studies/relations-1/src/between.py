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
    if K.COLOUR:
        st.put(ball('dome' + who, 6.2, G('dome' + who, .5, .35)), x, CY + 9, 0, z=13, sz=.75)
        st.put(cyl('drum', 6.6, 2.2, G('step', .8), 20), x, CY + 9, 0, z=12.4)
        st.put(K.box('square', 34, 12, .06, G('square', .7)), x, CY - 6, 0)
        for i in range(7): tree(st, x - 15 + i * 5, CY - 11.5, who, 1.0)
    for i in range(6 if OVER else 14 if K.COLOUR else 9):
        bx, by = x + rnd.choice([-1, 1]) * rnd.uniform(18, 34), CY + rnd.uniform(-2, 24)
        w, d, h = rnd.uniform(6, 10), rnd.uniform(6, 9), rnd.uniform(4, 11)
        if K.COLOUR: st.put(Pr.building(round(w), round(d), round(h), rnd.randint(0, 5)), bx, by, rnd.choice([0, 90]))
        else: st.put(K.box('blk', w, d, h, G('w%d' % rnd.randint(1, 2), .58)), bx, by, 0)


def land_mat(name, cols, cell, bump=.35):
    """land seen from above: a patchwork of fields, mottled, with a little relief in the light"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .9
    tc = nt.nodes.new('ShaderNodeTexCoord')
    warp = nt.nodes.new('ShaderNodeTexNoise'); warp.inputs['Scale'].default_value = cell * .5; warp.inputs['Detail'].default_value = 2
    mixv = nt.nodes.new('ShaderNodeMixRGB'); mixv.inputs['Fac'].default_value = .12
    nt.links.new(tc.outputs['Object'], warp.inputs['Vector']); nt.links.new(tc.outputs['Object'], mixv.inputs['Color1']); nt.links.new(warp.outputs['Color'], mixv.inputs['Color2'])
    vor = nt.nodes.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = cell
    nt.links.new(mixv.outputs['Color'], vor.inputs['Vector'])
    sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(vor.outputs['Color'], sep.inputs['Color'])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'
    el = ramp.color_ramp.elements
    for i, c in enumerate(cols):
        e = el[i] if i < 2 else el.new(i / len(cols))
        e.position = i / len(cols); e.color = (*S.srgb(c), 1)
    nt.links.new(sep.outputs['Red'], ramp.inputs['Fac'])
    fine = nt.nodes.new('ShaderNodeTexNoise'); fine.inputs['Scale'].default_value = cell * 9; fine.inputs['Detail'].default_value = 6
    big = nt.nodes.new('ShaderNodeTexNoise'); big.inputs['Scale'].default_value = cell * .35; big.inputs['Detail'].default_value = 3
    nt.links.new(tc.outputs['Object'], fine.inputs['Vector']); nt.links.new(tc.outputs['Object'], big.inputs['Vector'])
    m1 = nt.nodes.new('ShaderNodeMixRGB'); m1.blend_type = 'OVERLAY'; m1.inputs['Fac'].default_value = .55
    nt.links.new(ramp.outputs['Color'], m1.inputs['Color1']); nt.links.new(fine.outputs['Fac'], m1.inputs['Color2'])
    m2 = nt.nodes.new('ShaderNodeMixRGB'); m2.blend_type = 'MULTIPLY'; m2.inputs['Fac'].default_value = .5
    nt.links.new(m1.outputs['Color'], m2.inputs['Color1']); nt.links.new(big.outputs['Color'], m2.inputs['Color2'])
    nt.links.new(m2.outputs['Color'], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 1.0
    nt.links.new(fine.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def sea_mat():
    m = bpy.data.materials.get('sea')
    if m: return m
    m = bpy.data.materials.new('sea'); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*S.srgb('#16405E'), 1); b.inputs['Roughness'].default_value = .22
    tc = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .06; n.inputs['Detail'].default_value = 5
    nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .25; bp.inputs['Distance'].default_value = 2.0
    nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


LANDS = dict(A=(['#7E9A52', '#93A85E', '#6C8A48', '#A9B36A', '#587A40', '#B9B273', '#86A057'], .30),
             B=(['#CDB583', '#D6C08F', '#C2A672', '#DCCB9E', '#B79A66', '#C9B078', '#D1B98A'], .20),
             C=(['#A39A8E', '#B0A698', '#958B80', '#9C9F86', '#ABA090', '#8E8880', '#B5AB9B'], .24))


def land(st, who, x, y, w, d):
    if OVER: return
    if not K.COLOUR:
        st.put(K.box('plate' + who, w, d, .8, G('land' + who, dict(A=.30, B=.42, C=.22)[who])), x, y, 0, z=-.8); return
    cols, cell = LANDS[who]
    st.put(K.box('plate' + who, w, d, 1.4, land_mat('land' + who, cols, cell)), x, y, 0, z=-1.4)
    st.put(K.box('beach' + who, w + 2.4, d + 2.4, 1.0, G('beach', .8)), x, y, 0, z=-1.5)
    st.put(K.box('shallow' + who, w + 9, d + 9, .5, G('shallow', .4, .2)), x, y, 0, z=-2.2)


def tree(st, x, y, who, s=1.0):
    if who == 'B':
        st.put(cyl('ptrunk', .22, 3.6, G('trunk', .3)), x, y, 0, s)
        st.put(ball('pcrown', 1.9, G('palm', .3)), x, y, 0, s, z=3.7 * s, sz=.45 * s)
    else:
        st.put(cyl('trunk', .3, 1.6, G('trunk', .3)), x, y, 0, s)
        st.put(ball('crown', 1.7, G('leaf%d' % (int(abs(x * 3 + y * 7)) % 3), .3)), x, y, 0, s, z=2.6 * s, sz=1.25 * s)


def house(st, x, y, rot, who):
    st.put(K.box('hs', 3.4, 2.6, 2.2, G('w%d' % (int(abs(x + y)) % 3 + 1), .6)), x, y, rot)
    st.put(Pr._mesh('hsroof' + who, lambda bm, slot: (slot(0), Pr._cyl(bm, 0, 0, .7, 2.5, 1.4, 'z', 4, .15)), [G('roof' + who, .35)]), x, y, rot + 45, 1.0, z=2.2)


def dress(st, third=False):
    """what makes the board a place: woods, palms, villages, hills at the back, posts along the border"""
    rnd = random.Random(11)
    def free(x, y, who):
        cx = AX if who == 'A' else BX
        if abs(x - cx) < 40 and -8 < y < 36: return False          # the capital
        if -40 < y < 8: return abs(x) > 62                           # where things happen: only the outer edge
        return abs(x) > 2.5
    for who, x0, x1 in (('A', -66, -1.5), ('B', 1.5, 66)):
        y0 = -37 if not (third and who == 'B') else -13
        n = 0
        while n < (230 if who == 'A' else 90):
            if rnd.random() < .7:                                     # woods come in clumps
                gx, gy = rnd.uniform(x0 + 2, x1 - 2), rnd.uniform(y0 + 1, 58); k = rnd.randint(3, 9) if who == 'A' else rnd.randint(1, 3)
            else: gx, gy, k = rnd.uniform(x0 + 2, x1 - 2), rnd.uniform(y0 + 1, 58), 1
            for _ in range(k):
                x, y = gx + rnd.uniform(-4, 4), gy + rnd.uniform(-4, 4)
                if x0 + 1 < x < x1 - 1 and y0 < y < 59 and free(x, y, who): tree(st, x, y, who, rnd.uniform(.8, 1.5))
                n += 1
        for vx, vy in ((x0 + 9, 44), ((x0 + x1) / 2 + 6, 50), (x1 - 10, 40)) + (() if third and who == 'B' else ((x0 + 6 if who == 'A' else x1 - 6, -33),)):
            for _ in range(8): house(st, vx + rnd.uniform(-6, 6), vy + rnd.uniform(-4, 4), rnd.choice([0, 90, 20]), who)
        for i in range(5):                                            # hills along the far edge
            hx = x0 + 8 + i * 12.5 + rnd.uniform(-3, 3); r = rnd.uniform(7, 12)
            st.put(ball('hill', 1.0, land_mat('land' + who, *LANDS[who])), hx, 57 + rnd.uniform(-2, 2), 0, r, z=-.4, sz=r * rnd.uniform(.28, .5))
    for i in range(17):
        y = -36 + i * 6
        if third and y < -14: continue
        st.put(K.box('bpost', .7, .7, 2.2, G('white', .97)), 0, y, 0); st.put(K.box('bpost2', .74, .74, .5, G('flagC', .5)), 0, y, 0, z=2.2)


def trefoil_mesh():
    """the radiation sign: a yellow disc with a black centre and three black blades"""
    import bmesh
    me = bpy.data.meshes.get('trefoil')
    if me: return me
    bm = bmesh.new()
    def sector(r0, r1, a0, a1, z, mi, n=10):
        for i in range(n):
            b0 = math.radians(a0 + (a1 - a0) * i / n); b1 = math.radians(a0 + (a1 - a0) * (i + 1) / n)
            vs = [bm.verts.new((r * math.cos(b), r * math.sin(b), z)) for r, b in ((r0, b0), (r1, b0), (r1, b1), (r0, b1))]
            f = bm.faces.new(vs); f.material_index = mi
    sector(0.001, 1.0, 0, 360, 0.0, 0, 36)
    sector(0.001, .17, 0, 360, .012, 1, 18)
    for k in range(3): sector(.25, .84, 90 + k * 120 - 30, 90 + k * 120 + 30, .012, 1)
    me = bpy.data.meshes.new('trefoil'); bm.to_mesh(me); bm.free()
    me.materials.append(G('nyellow', .9)); me.materials.append(G('ink', .05))
    return me


def trefoil(st, x, y, r, z=.12, stand=False):
    o = st.put(trefoil_mesh(), x, y, 0, r, z=z)
    if stand: o.rotation_euler = (math.radians(80), 0, 0)
    return o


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
    land(st, 'A', -34, 11, 66, 98)
    if not third: land(st, 'B', 34, 11, 66, 98)
    else:
        land(st, 'B', 34, 23, 66, 74); land(st, 'C', 34, -27, 66, 22)
        flag(st, 60, -30, 'C', 15)
    if K.COLOUR and not OVER: dress(st, third)
    if road:
        st.put(K.box('road', 88, 3.6, .05, G('road', .16)), 0, ROAD, 0)
        for cx in (AX, BX): st.put(K.box('road2', 3.6, CY - ROAD, .05, G('road', .16)), cx, (CY + ROAD) / 2, 0)
        if K.COLOUR and not OVER:
            st.put(K.box('verge', 89, 5.0, .03, G('verge', .5)), 0, ROAD, 0)
            for i in range(21): st.put(K.box('dash', 2.0, .22, .02, G('white', .97)), -42 + i * 4.2, ROAD, 0, z=.06)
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
    """A nuclear strike: a launch site marked with the radiation sign; a missile carrying the sign arcs over the border;
    a mushroom cloud stands over the other capital and the sign marks the ground around it"""
    base(st, road=False, b_flat=t >= 1)
    sx, sy = -22, -16
    trefoil(st, sx, sy, 9)                                                   # the pad
    st.put(K.box('silo', 5, 5, 1.6, G('step', .8)), sx, sy, 0)
    for dx in (-13, 13):                                                     # signs on posts beside it
        st.put(K.box('npost', .5, .5, 7, G('lamp', .3)), sx + dx, sy + 2, 0); trefoil(st, sx + dx, sy + 1.6, 3.2, z=8.2, stand=True)
    tx, ty = BX, CY + 2
    def at(u): return sx + (tx - sx) * u, sy + (ty - sy) * u, 2 + 30 * math.sin(math.pi * u)
    if t < .12:
        st.put(cyl('missile', 1.1, 8, G('white', .97), 12), sx, sy, 0, z=1.6); st.put(cyl('mband', 1.16, 1.6, G('nyellow', .9), 12), sx, sy, 0, z=6.2)
    else:
        u1 = min(1.0, (t - .12) / .7)
        n = int(u1 * 40)
        for i in range(n):
            x, y, z = at(i / 40 * 1.0); st.put(ball('trail', 1.0 + .5 * (1 - i / 40), G('white', .97)), x, y, 0, z=z)
        if u1 < 1:
            x, y, z = at(u1); x0, y0, z0 = at(max(0, u1 - .03))
            o = st.put(cyl('missile', 1.1, 8, G('white', .97), 12), x, y, 0, z=z); st.put(cyl('mband', 1.2, 2.2, G('nyellow', .9), 12), x, y, 0, z=z + 2.6)
            pitch = math.atan2(z - z0, math.hypot(x - x0, y - y0) * 1.0)
            o.rotation_euler = (0, math.pi / 2 - pitch, math.atan2(y - y0, x - x0))
    if t >= .82:
        g = min(1.0, (t - .82) / .18) if t < 1 else 1.0
        st.put(ball('flash', 9 * (1.2 - g), G('fire', .98, .5, 6.0)), tx, ty, 0, z=4)
        st.put(cyl('stem', 3.6, 22 * g + .5, G('cloud', .86), 16), tx, ty, 0)
        st.put(ball('cap', 12 * (.4 + .6 * g), G('cloud', .86)), tx, ty, 0, z=25 * g, sz=.62)
        st.put(ball('cap2', 7.5 * (.4 + .6 * g), G('cloud', .86)), tx, ty, 0, z=31 * g, sz=.7)
        st.put(cyl('skirt', 10 * g + 1, 1.8, G('cloud', .86), 20), tx, ty, 0, z=.6)
    if t >= 1:
        for k in range(3):                                                   # the ground is marked
            a = math.radians(210 + k * 60); trefoil(st, tx + 21 * math.cos(a), ty + 14 * math.sin(a) - 8, 5.5, z=.4)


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


def reports(st, t):
    """A government asks for reports on a country: quietly, at home. A board goes up on its own square with the other
    country's flag pinned to it; clerks bring papers and the pile beside it grows. Nothing happens at the border."""
    base(st, road=False)
    bx, by = AX + 2, CY - 20
    if t >= .3:
        for dx in (-7, 7): st.put(K.box('rleg', .6, .6, 9, G('lamp', .3)), bx + dx, by, 0)
        st.put(K.box('rboard', 16, .5, 8, G('white', .97)), bx, by, 0, z=3)
    if t >= .5:
        st.put(K.box('rflag', 5.2, .3, 3.4, G('flagB', .10)), bx - 4, by - .5, 0, z=6.4); st.put(K.box('rflag2', 1.7, .34, 1.7, G('flagBl', .92)), bx - 4, by - .55, 0, z=7.25)
        for i in range(3): st.put(K.box('rline', 5.6, .3, .5, G('ink', .05)), bx + 4, by - .5, 0, z=8.6 - i * 1.5)
    n = int(max(0, t - .4) / .6 * 14)
    for i in range(n): st.put(K.box('rpaper', 3.4, 2.6, .5, G('white', .97)), bx + 13 + (i % 2) * .5, by - 1, (i * 13) % 20, z=i * .5)
    for i in range(min(3, int(t * 4))): st.put(Pr.person(i, True), bx - 9 + i * 8 + (4 if i == 1 else 0), by - 5 - (i % 2) * 2, 90, 2.6)


OVER = False
SIGNS = dict(reports=reports, message=message, pact_offered=pact_offered, pact_agreed=pact_agreed, pact_left=pact_left, pact_broken=pact_broken, ally_attacked=ally_attacked,
             aid=aid, sanctions_on=sanctions_on, sanctions_off=sanctions_off, arming=arming, war_declared=war_declared, ceasefire=ceasefire,
             war_ended=war_ended, nuclear=nuclear, watch=watch)


PALETTE = dict(nyellow='#F2C230', beach='#E4D6AE', shallow='#2E7E96', verge='#B8AE8E', square='#E6DFCF', domeA='#5E9C8A', domeB='#C9A24C', trunk='#5A4634', palm='#4F7A3A', leaf0='#3F6B35', leaf1='#557F3C', leaf2='#2F5A32', roofA='#A65E44', roofB='#D9D2C2', landA='#93A56C', landB='#CDB786', landC='#A39A90', sea='#1D4460', flagA='#F4F1EA', flagAd='#0F1A22', flagB='#0B5E63', flagBl='#F4F1EA',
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
    so = bpy.data.objects.new('sun', sun); bpy.context.scene.collection.objects.link(so); so.rotation_euler = (math.radians(56 if colour else 50), 0, math.radians(38 if colour else 30))
    if colour: sun.color = (1.0, .95, .86)
    if OVER:
        g = bpy.data.objects.new('ground', K.box('ground', 3000, 3000, .1, G('catch', .5), z0=-.1)); bpy.context.scene.collection.objects.link(g)
        g.is_shadow_catcher = True
        bpy.context.scene.render.film_transparent = True; bpy.context.scene.render.image_settings.color_mode = 'RGBA'
    else:
        g = bpy.data.objects.new('ground', K.box('ground', 3000, 3000, .1, sea_mat() if colour else G('sea', .12), z0=-6)); bpy.context.scene.collection.objects.link(g)
    st = K.Stage(2.6)
    SIGNS[staging](st, t)
    p = math.radians(38 if colour else 36); az = math.radians(-8); dist = 600 if colour else 520
    target = Vector((0, 16 if colour else 10, 6))
    pos = target + Vector((math.sin(az) * math.cos(p), -math.cos(az) * math.cos(p), math.sin(p))) * dist
    S.camera_look(pos, target, lens=50, up=Vector((0, 0, 1)))
    if colour:
        for o in bpy.data.objects:                      # round things are shaded round
            n = o.data.name if o.type == 'MESH' else ''
            if n.startswith(('cap', 'stem', 'skirt', 'trail', 'flash', 'missile', 'mband', 'hill', 'crown', 'pcrown', 'dome', 'bfire')) or 'smoke' in n:
                for pl in o.data.polygons: pl.use_smooth = True
        try: bpy.context.scene.view_settings.look = 'AgX - Medium High Contrast'
        except Exception: pass
    S.render(path or OUT + f'{staging}_{int(t * 100):03d}.png', res[0], res[1], samples)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    a = sys.argv
    if a[2] == 'over':                       # python3 between.py <staging> over: the same film with nothing under it, to lay on the globe's own land
        OVER = True
        N = 38; d = f'/home/claude/pov/film/ovr_{a[1]}/'; os.makedirs(d, exist_ok=True)
        for f in ([int(a[3])] if len(a) > 3 else range(N)):
            u = f / (N - 1); t = max(0.0, min(1.0, (u - .10) / .72))
            build(a[1], t, d + f'{f:03d}.png', colour=True, res=(640, 360), samples=10)
    elif a[2] == 'film':                       # python3 between.py <staging> film: 44 frames in colour
        N = 38; d = f'/home/claude/pov/film/btw_{a[1]}/'; os.makedirs(d, exist_ok=True)
        for f in range(N):
            u = f / (N - 1); t = max(0.0, min(1.0, (u - .10) / .72))
            build(a[1], t, d + f'{f:03d}.png', colour=True, res=(768, 432), samples=12)
    else:
        build(a[1], float(a[2]), a[3] if len(a) > 3 and a[3] != '-' else None, colour=len(a) > 4)
