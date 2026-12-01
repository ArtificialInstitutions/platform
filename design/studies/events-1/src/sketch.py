# Grey sketches of six stagings of poverty, each at four camera heights. Rough on purpose: grey boxes, no polish.
# Run: python3 sketch.py <staging> <height>      staging: bank bread shut sell halt dark    height: street district city country
import sys, math, random
sys.path.insert(0, '/home/claude/world')
import bpy
from mathutils import Vector, Matrix
import scene as S, props as Pr

# camera distance (m), board scale of the sign, board scale of the town
HEIGHTS = {'street': (45, 1, 1), 'district': (240, 3, 1), 'city': (1500, 13, 3), 'country': (10000, 60, 14)}
OUT = '/home/claude/pov/sk/'


COLOUR = False
PAL = dict(w1='#D9CFC0', w2='#CBBBA6', w3='#C2B6A2', win='#4C6170', ground='#9C9A78', paved='#B4AC9C', road='#77746E', step='#E3DCCB', shutter='#A7AEB1',
           slat='#56616A', dark='#1B2228', awning='#B5553A', awning2='#0B5E63', awning3='#E9B23B', crate='#A9876A', sack='#EFE8D8', table='#B9A27E', fence='#D8D2C2',
           canopy='#F6F3EB', pump='#A1152B', body1='#C9D1D6', body2='#8794A0', body3='#27333D', body4='#F6F3EB', cab='#1B2228', paper='#F6F3EB', wall='#BDB09A',
           police='#1F2E3A', shield='#C9D1D6', water='#2A6480', quay='#A8A49C', gantry='#E4631B', roofh='#A65E44', garden='#7F9349', treec='#3F5C37', glass2='#6E8FA3',
           tower='#C9D1D6', shed='#9A9488', chimney='#8B6F5E', tyrep='#1E2123', lamp='#56616A', stage='#56616A')


def grey(name, v, rough=0.8, emit=0.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    col = (v, v, v)
    if COLOUR:
        key = name.rstrip('0123456789') if name.startswith('winlit') else name
        col = S.srgb(PAL[key]) if key in PAL else (v ** 2.2 * 1.05, v ** 2.2, v ** 2.2 * .92)
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = (1.0, .78, .45, 1) if COLOUR else (1, 1, 1, 1); b.inputs['Emission Strength'].default_value = emit
    return m


def box(name, sx, sy, sz, mat, z0=0.0):
    key = f'{name}_{sx}_{sy}_{sz}_{mat.name}_{z0}'
    if key in bpy.data.meshes: return bpy.data.meshes[key]
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz + sz / 2 + z0))
    me = bpy.data.meshes.new(key); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    return me


class Stage:
    def __init__(self, k):
        self.k = k; self.n = 0
    def put(self, me, x, y, rot=0.0, s=1.0, z=0.0, k=None, sz=None):
        k = self.k if k is None else k
        o = bpy.data.objects.new('o%d' % self.n, me); self.n += 1
        o.location = (x * k, y * k, z * k); o.rotation_euler = (0, 0, math.radians(rot))
        o.scale = (s * k, s * k, (sz if sz is not None else s) * k)
        bpy.context.scene.collection.objects.link(o); return o


def people_mats():
    if COLOUR: return
    for n, v in [('cloth1', .30), ('cloth2', .22), ('cloth3', .70), ('cloth4', .12), ('cloth5', .40), ('cloth6', .55), ('skin', .45), ('banner', .8), ('flag', .25), ('tent', .75)]:
        grey(n, v)


def person(st, x, y, rot, i, seated=False, bag=False):
    me = Pr.person_bundle(i) if bag else Pr.person(i, True)
    st.put(me, x, y, rot, 1.0, sz=0.62 if seated else 1.0)


def queue(st, pts, rnd, gap=0.75, bag=False, double=False):
    """people standing in line along a polyline, facing its end"""
    i = 0
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0); n = int(L / gap); rot = math.degrees(math.atan2(y1 - y0, x1 - x0))
        for j in range(n):
            t = j / n
            for d in ((-0.3, 0.3) if double else (0,)):
                nx, ny = -(y1 - y0) / L, (x1 - x0) / L
                person(st, x0 + (x1 - x0) * t + nx * d + rnd.gauss(0, .08), y0 + (y1 - y0) * t + ny * d + rnd.gauss(0, .08), rot + rnd.uniform(-12, 12), i, bag=bag and rnd.random() < .5); i += 1


def town(kt, extent, clear_r, rnd, lit=0.0, front_clear=False, groups=0, skip=None):
    """blocks of plain buildings around a clear zone; x, y in metres times kt"""
    pitch = 46.0
    n = min(22, int(extent / (pitch * kt)) + 1)
    st = Stage(kt)
    wall = [grey('w1', .62), grey('w2', .52), grey('w3', .70)]
    for ix in range(-n, n + 1):
        for iy in range(-n, n + 1):
            x, y = ix * pitch, iy * pitch
            if math.hypot(x, y) * kt < clear_r: continue
            if front_clear and y < -20 and abs(x) < 70: continue
            if skip and skip(x, y): continue
            for (dx, dy) in ((-10, -9), (10, -9), (-10, 9), (10, 9)):
                h = rnd.choice([9, 12, 15, 18, 21])
                islit = rnd.random() < lit
                grp = rnd.randrange(groups) if (islit and groups) else 0
                key = f'tb_{h}_{int(islit)}_{grp}_{rnd.randint(0,2)}'
                if key not in bpy.data.meshes:
                    import bmesh
                    bm = bmesh.new()
                    def cube(cx, cy, cz, sx, sy, sz, mi):
                        r = bmesh.ops.create_cube(bm, size=1.0)
                        for v in r['verts']: v.co = Vector((cx + v.co.x * sx, cy + v.co.y * sy, cz + v.co.z * sz))
                        for f in set(f for v in r['verts'] for f in v.link_faces): f.material_index = mi
                    cube(0, 0, h / 2, 18, 16, h, 0)
                    for fl in range(int(h / 3)):
                        zz = 1.8 + fl * 3
                        for sgn in (1, -1):
                            cube(0, sgn * 8.03, zz, 15, .1, 1.3, 1); cube(sgn * 9.03, 0, zz, .1, 13, 1.3, 1)
                    me = bpy.data.meshes.new(key); bm.to_mesh(me); bm.free()
                    me.materials.append(rnd.choice(wall)); me.materials.append(grey('winlit%d' % grp, .9, emit=3.0) if islit else grey('win', .16, .3))
                st.put(bpy.data.meshes[key], x + dx, y + dy, 0)


# ---------- the six signs (metres, around the origin; the camera looks from -y)
def shopfront(st, x, y, w, shut, rnd, h=6.5):
    st.put(box('shopb', w, 10, h, grey('w1', .62)), x, y + 5, 0)
    if shut:
        st.put(box('shut', w - 1.2, .2, 3.0, grey('shutter', .78)), x, y - .1, 0)
        for i in range(7):
            st.put(box('slat', w - 1.2, .26, .06, grey('slat', .35)), x, y - .12, 0, z=.35 + i * .4)
    else:
        st.put(box('open', w - 1.2, .2, 3.0, grey('dark', .06)), x, y - .1, 0)
        st.put(box('awn', w - .6, 1.6, .15, grey('awning', .85)), x, y - .9, 0, z=3.1)
        for i in range(3):
            st.put(box('crate', 1.0, .7, .7, grey('crate', .5)), x - w / 2 + 1.5 + i * 1.4, y - 1.2, 0)


def sign_bank(st, rnd):
    # a bank: columns, a pediment, shutters down over the door; a long queue down the steps and along the street
    st.put(box('bankb', 26, 14, 13, grey('w3', .70)), 0, 9, 0)
    st.put(box('steps', 24, 3, .6, grey('step', .8)), 0, .5, 0)
    for i in range(6):
        st.put(Pr._mesh('col', lambda bm, slot: (slot(0), Pr._cyl(bm, 0, 0, 4.5, .55, 9, 'z', 10)), [grey('step', .8)]), -10 + i * 4, 1.2, 0)
    st.put(box('ped', 25, 3.4, 2.2, grey('step', .8)), 0, 1.4, 0, z=9)
    st.put(box('shut', 5, .2, 5.0, grey('shutter', .78)), 0, 2.0, 0, z=.6)
    for i in range(11):
        st.put(box('slat', 5, .26, .07, grey('slat', .35)), 0, 1.98, 0, z=.9 + i * .42)
    st.put(box('atm', 1.2, .6, 2.1, grey('dark', .06)), 9.5, -.2, 0)
    queue(st, [(-30, -9), (-12, -9), (-4, -6), (0, -1.2)], rnd, double=True)
    queue(st, [(30, -5), (16, -5), (9.5, -1.0)], rnd)
    return 34


def sign_bread(st, rnd):
    # a lorry with its back open, a table with sacks and loaves, a queue of people with bags
    st.put(Pr.truck(), 3, 4, 180, 1.0)
    st.put(box('table', 5, 1.1, .9, grey('table', .7)), -4, 1.5, 0)
    for i in range(6):
        st.put(box('sack', .7, .5, .45, grey('sack', .86)), -6 + i * .8, 1.5, rnd.uniform(-10, 10), z=.9)
    for i in range(5):
        st.put(box('sack', .7, .5, .45, grey('sack', .86)), -1 + rnd.uniform(-.6, .6), 3.5 + rnd.uniform(-.5, .5), rnd.uniform(0, 90), z=i * .45 * (i < 3))
    person(st, -5, 2.6, -90, 3); person(st, -3, 2.6, -90, 0)
    queue(st, [(-34, -10), (-18, -10), (-10, -4), (-4.5, .4)], rnd, bag=True, double=True)
    return 34


def sign_shut(st, rnd):
    # a shopping street: nine shopfronts, eight with shutters down, one open; two people
    for i in range(9):
        shopfront(st, -32 + i * 8, 2, 8, shut=(i != 5), rnd=rnd)
    person(st, 8, 0.2, 90, 2); person(st, -14, -3, 0, 4)
    for i in range(9):
        st.put(box('kerb', 7.6, .3, .15, grey('step', .8)), -32 + i * 8, -6, 0)
    for x in (-25, -9, 20):
        st.put(box('sale', 1.6, .08, 1.0, grey('paper', .92)), x, 1.82, 0, z=1.4)
    return 38


def sign_sell(st, rnd):
    # people sitting along a wall with their belongings laid out on cloths; two passers-by
    st.put(box('wall', 44, 1, 3.2, grey('w2', .52)), 0, 4, 0)
    i = 0
    for x in range(-18, 19, 4):
        st.put(box('cloth', 2.4, 1.6, .04, grey('sack', .86)), x, 1.2, rnd.uniform(-6, 6))
        for j in range(6):
            s = rnd.uniform(.2, .45)
            st.put(box('thing%d' % (j % 3), s, s, rnd.choice([.2, .35, .5]), grey('crate', .5) if j % 2 else grey('dark', .2)), x - .9 + (j % 3) * .8, .8 + (j // 3) * .7, rnd.uniform(0, 90), z=.04)
        person(st, x, 2.6, -90 + rnd.uniform(-20, 20), i, seated=True); i += 1
    person(st, -6, -2.5, 0, 1); person(st, 9, -1.8, 180, 5)
    return 26


def sign_halt(st, rnd):
    # a building site that stopped: bare concrete frames, a crane, a fence, nobody
    for (x, y, fl) in ((-14, 8, 5), (10, 10, 3), (14, -12, 2)):
        st.put(Pr.frame_building(24, 16, fl), x, y, 0)
    st.put(Pr.crane(42), -2, -4, 25)
    for i in range(30):
        a = i / 30 * 2 * math.pi
        st.put(box('fence', 6.6, .15, 2.0, grey('fence', .8)), 31 * math.cos(a), 26 * math.sin(a), math.degrees(a) + 90)
    for i in range(5):
        st.put(box('pile', 3, 1.2, .8, grey('crate', .5)), rnd.uniform(-20, 20), rnd.uniform(-20, -6), rnd.uniform(0, 90))
    return 36


def sign_dark(st, rnd):
    # dusk: a street of flats with nearly every window dark, three lit; one street lamp works
    return 30


SIGNS = dict(bank=sign_bank, bread=sign_bread, shut=sign_shut, sell=sign_sell, halt=sign_halt, dark=sign_dark)



def crowd(st, cx, cy, rx, ry, n, rnd, face=None, banners=0.0, light=True, round_=True):
    i = 0
    while i < n:
        x, y = rnd.uniform(-rx, rx), rnd.uniform(-ry, ry)
        if round_ and (x / rx) ** 2 + (y / ry) ** 2 > 1: continue
        rot = (math.degrees(math.atan2(face[1] - (cy + y), face[0] - (cx + x))) if face else rnd.uniform(0, 360)) + rnd.uniform(-25, 25)
        st.put(Pr.person(i, light), cx + x, cy + y, rot, 1.0)
        if rnd.random() < banners: st.put(Pr.flag(rnd.choice(['flag', 'banner'])), cx + x, cy + y, rot, 1.0)
        i += 1


def banner(st, x, y, rot, w=5.0):
    st.put(box('ban', w, .08, 1.1, grey('paper', .92)), x, y, rot, z=2.3)
    for d in (-w / 2, w / 2):
        st.put(box('banp', .08, .08, 3.4, grey('lamp', .3)), x + d * math.cos(math.radians(rot)), y + d * math.sin(math.radians(rot)), 0)


def gov(st, x, y):
    st.put(box('bankb', 26, 14, 13, grey('w3', .70)), x, y + 9, 0)
    st.put(box('steps', 24, 3, .6, grey('step', .8)), x, y + .5, 0)
    for i in range(6):
        st.put(Pr._mesh('col', lambda bm, slot: (slot(0), Pr._cyl(bm, 0, 0, 4.5, .55, 9, 'z', 10)), [grey('step', .8)]), x - 10 + i * 4, y + 1.2, 0)
    st.put(box('ped', 25, 3.4, 2.2, grey('step', .8)), x, y + 1.4, 0, z=9)
    st.put(box('door', 4, .2, 5.0, grey('dark', .06)), x, y + 2.0, 0, z=.6)
    st.put(Pr.flag('flag'), x, y + 2, 0, 2.2, z=11.2)


def fire(st, x, y, size, rnd):
    st.put(Pr.smoke_column(rnd.randint(0, 99), 1.0, True), x, y, 60 + rnd.uniform(-10, 10), size)


# ---------- protest
def sign_pa(st, rnd):      # a square full of people around a plinth, flags and banners
    st.put(box('plinth', 3, 3, 4, grey('step', .8)), 0, 0, 0); st.put(Pr.person(2, False), 0, 0, 0, 2.2, z=4)
    crowd(st, 0, 0, 30, 22, 620, rnd, face=(0, 0), banners=.04)
    for a in range(0, 360, 60): banner(st, 14 * math.cos(math.radians(a)), 10 * math.sin(math.radians(a)), a + 90)
    return 34


def sign_pb(st, rnd):      # a march: a dense column down an avenue, a wide banner in front
    for i in range(3): banner(st, -30, -4 + i * 4, 90, 4.0)
    crowd(st, 6, 0, 34, 6, 560, rnd, face=(-200, 0), banners=.05, round_=False)
    return 42


def sign_pc(st, rnd):      # a crowd facing a line of police with shields in front of a government building
    gov(st, 0, 10)
    for i in range(34):
        x = -20 + i * 1.2
        st.put(Pr.person(3, False), x, 4, -90, 1.05); st.put(box('shield', .8, .08, 1.2, grey('shield', .85)), x, 3.4, 0, z=.5)
    crowd(st, 0, -11, 26, 10, 480, rnd, face=(0, 30), banners=.05, round_=False)
    banner(st, -8, -2, 0); banner(st, 9, -3, 0)
    return 34


def sign_pd(st, rnd):      # a road blocked with burning tyres, smoke, a crowd behind the barricade
    st.put(box('road', 90, 12, .04, grey('road', .3)), 0, 0, 0)
    for i in range(16):
        st.put(Pr._mesh('tyre', lambda bm, slot: (slot(0), Pr._cyl(bm, 0, 0, .25, .55, .5, 'z', 10)), [grey('tyrep', .06)]), rnd.uniform(-1.5, 1.5), -6 + i * .8, 0, 1.0, z=rnd.choice([0, 0, .5]))
    for y in (-4, 0, 4): fire(st, 0, y, 7.0, rnd)
    crowd(st, 14, 0, 12, 6, 170, rnd, face=(-30, 0), banners=.05, round_=False)
    for i in range(3): st.put(box('carb', 4.3, 1.8, 1.3, grey('body2', .5)), -16 - i * 7, -2.5, 0)
    return 34


def sign_pe(st, rnd):      # a strike: a factory with shut gates and a cold chimney, a picket with banners outside
    st.put(box('shed', 46, 20, 9, grey('shed', .55)), 0, 18, 0)
    for i in range(6): st.put(box('saw', 7, 20, 2.2, grey('w2', .52)), -19.5 + i * 7.8, 18, 0, z=9)
    st.put(box('chim', 2.4, 2.4, 26, grey('chimney', .4)), 20, 24, 0)
    for i in range(14): st.put(box('fence', 6.6, .15, 2.4, grey('fence', .8)), -43 + i * 6.6, 5, 0)
    st.put(box('gate', 8, .3, 3.2, grey('slat', .35)), 0, 4.9, 0)
    crowd(st, 0, -3, 16, 5, 210, rnd, face=(0, 30), banners=.04, round_=False)
    for x in (-10, 0, 10): banner(st, x, 2, 0, 5)
    return 36


def sign_pf(st, rnd):      # a square occupied: rows of tents, people among them, a few banners
    for i in range(-5, 6):
        for j in range(-3, 4):
            if rnd.random() < .85: st.put(Pr.tent(), i * 5.2 + rnd.uniform(-.6, .6), j * 5.2 + rnd.uniform(-.6, .6), rnd.uniform(0, 90), 1.0)
    crowd(st, 0, 0, 30, 19, 150, rnd, banners=.05)
    for a in (0, 120, 240): banner(st, 22 * math.cos(math.radians(a)), 14 * math.sin(math.radians(a)), a + 90)
    return 36


# ---------- prosperity
def glass_tower(st, x, y, h, rnd):
    st.put(box('gt', 16, 16, h, grey('glass2', .45, .2)), x, y, 0)
    st.put(box('gtc', 17, 17, 1, grey('tower', .8)), x, y, 0, z=h)


def sign_ra(st, rnd):      # building boom: finished glass towers, frames going up, three cranes at work, lorries and workers
    glass_tower(st, -22, 14, 60, rnd); glass_tower(st, 0, 18, 78, rnd)
    st.put(Pr.frame_building(24, 16, 9), 22, 10, 0); st.put(Pr.frame_building(24, 16, 5), -8, -12, 0)
    st.put(Pr.crane(58), 34, 2, 200); st.put(Pr.crane(42), -20, -6, 70); st.put(Pr.crane(42), 8, -20, 320)
    for i in range(4): st.put(Pr.truck(), -30 + i * 14, -24, 0, 1.0)
    crowd(st, 6, -14, 22, 6, 40, rnd, light=False, round_=False)
    return 40


def sign_rb(st, rnd):      # a busy port: stacks of containers, gantry cranes, ships at the quay
    st.put(box('quay', 110, 30, 1.2, grey('quay', .6)), 0, 8, 0)
    for i in range(8):
        for j in range(2): st.put(Pr.containers(i * 2 + j), -50 + i * 13, 8 + j * 12, 0, .16 * 6.2)
    for x in (-34, -8, 20, 44):
        st.put(box('gl', 1.4, 1.4, 26, grey('gantry', .7)), x - 5, -3, 0); st.put(box('gl', 1.4, 1.4, 26, grey('gantry', .7)), x + 5, -3, 0)
        st.put(box('gb', 12, 34, 2, grey('gantry', .7)), x, -12, 0, z=26)
    st.put(Pr.ship(150, 'cargo'), -22, -22, 0, .42); st.put(Pr.ship(150, 'cargo'), 48, -22, 0, .42); st.put(Pr.ship(150, 'cargo'), 10, -52, 15, .42)
    return 60


def sign_rc(st, rnd):      # dusk: every window lit
    return 30


def sign_rd(st, rnd):      # a shopping street with every shop open, awnings out, café tables, full of people
    for i in range(9):
        shopfront(st, -32 + i * 8, 2, 8, shut=False, rnd=rnd)
    for i in range(10):
        x = -30 + i * 6.5
        st.put(box('ctab', .9, .9, .75, grey('table', .7)), x, -3.2, 0)
        for d in (-.8, .8): st.put(Pr.person(i, True), x + d, -3.2, 90 - 90 * d, 1.0, sz=.62)
    crowd(st, 0, -4, 34, 4.5, 260, rnd, round_=False)
    return 38


def sign_re(st, rnd):      # roads full: a wide road with cars and lorries both ways, a full car park at a big store
    st.put(box('road', 110, 14, .04, grey('road', .3)), 0, -14, 0)
    for lane, rot in ((-18.5, 0), (-15.5, 0), (-12.5, 180), (-9.5, 180)):
        x = -52 + rnd.uniform(0, 4)
        while x < 52:
            if rnd.random() < .15: st.put(Pr.truck(), x, lane, rot, .8); x += 11
            else: st.put(box('carb', 4.3, 1.8, 1.3, grey('body%d' % rnd.randint(1, 4), .5)), x, lane, 0); x += rnd.uniform(6, 9)
    st.put(box('store', 50, 22, 9, grey('w3', .70)), 0, 26, 0); st.put(box('sgl', 30, .3, 4, grey('glass2', .3, .2)), 0, 14.9, 0)
    for i in range(16):
        for j in range(3):
            if rnd.random() < .9: st.put(box('carb', 4.3, 1.8, 1.3, grey('body%d' % rnd.randint(1, 4), .5)), -24 + i * 3.2, -1 + j * 5.2, 90)
    crowd(st, 0, 12, 20, 2, 40, rnd, round_=False)
    return 54


def sign_rf(st, rnd):      # new homes: rows of new houses with pitched roofs, gardens, trees, a car at each
    for i in range(-4, 5):
        for j in range(-2, 3):
            x, y = i * 13, j * 15
            st.put(box('gard', 11, 12, .06, grey('garden', .4)), x, y, 0)
            st.put(box('hse', 7, 6, 5, grey('w1', .62)), x, y + 2, 0)
            st.put(Pr._mesh('hroof', lambda bm, slot: (slot(0), Pr._cyl(bm, 0, 0, 1.3, 5.6, 2.6, 'z', 4, .2)), [grey('roofh', .35)]), x, y + 2, 45, 1.0, z=5)
            st.put(box('carb', 4.3, 1.8, 1.3, grey('body%d' % rnd.randint(1, 4), .5)), x - 2, y - 4, 0)
            st.put(Pr._mesh('tree', lambda bm, slot: (slot(0), Pr._sphere(bm, 0, 0, 3.2, 1.7, 8, 6)), [grey('treec', .25)]), x + 4, y - 3.5, 0, 1.0)
    return 62


SIGNS.update(pa=sign_pa, pb=sign_pb, pc=sign_pc, pd=sign_pd, pe=sign_pe, pf=sign_pf, ra=sign_ra, rb=sign_rb, rc=sign_rc, rd=sign_rd, re=sign_re, rf=sign_rf)
DUSK = ('dark', 'rc')

def build(staging, height, samples=12):
    dist, k, kt = HEIGHTS[height]
    rnd = random.Random(7)
    S.reset(); people_mats()
    for n, v in [('olive', .3), ('olive_d', .22), ('tyre', .08), ('concrete', .6), ('crane', .75), ('steel', .5), ('glass', .16)]: grey(n, v)
    dusk = staging in DUSK
    S.world(space=(.02, .025, .04) if dusk else (.5, .5, .5), fill=(.10, .12, .2) if dusk else (.5, .5, .5), fill_strength=.5 if dusk else .45)
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = .25 if dusk else 2.2; sun.angle = math.radians(2)
    so = bpy.data.objects.new('sun', sun); bpy.context.scene.collection.objects.link(so); so.rotation_euler = (math.radians(52), 0, math.radians(35))
    g = bpy.data.objects.new('ground', box('ground', dist * 40, dist * 40, .1, grey('ground', .22), z0=-.1)); bpy.context.scene.collection.objects.link(g)
    st = Stage(k)
    r = SIGNS[staging](st, rnd)
    if staging not in DUSK:
        st.put(box('paved', r * 2.2, r * 1.5, .03, grey('paved', .33)), 0, -2, 0)
    skip = None
    if staging == 'rb':
        st.put(box('water', dist * 6, dist * 3, .05, grey('water', .12, .15)), 0, -dist * 1.5 / k - 6, 0)
        skip = lambda x, y: y * kt < 30 * k
    town(kt, dist * 1.3, (r + 6) * k if staging not in DUSK else 0, random.Random(3), lit={'dark': .035, 'rc': .93}.get(staging, 0.0), front_clear=(height == 'street'), skip=skip)
    pitch = {'street': 14 if staging not in DUSK else 24, 'district': 36, 'city': 42, 'country': 46}[height]
    if height == 'street': dist = dist * {'halt': 2.0, 'shut': 0.8, 'sell': 0.7, 'dark': 3.0, 'rc': 3.0, 'ra': 2.6, 'rb': 2.4, 'rf': 2.2, 're': 1.8, 'pa': 1.5, 'pb': 1.4, 'pc': 1.4, 'pd': 1.3, 'pe': 1.6, 'pf': 1.5, 'rd': 0.9}.get(staging, 1.0)
    p = math.radians(pitch); az = math.radians(-18)
    target = Vector((0, 0, 1.5 * k))
    pos = target + Vector((math.sin(az) * math.cos(p), -math.cos(az) * math.cos(p), math.sin(p))) * dist
    S.camera_look(pos, target, lens=35, up=Vector((0, 0, 1)))
    print('objects', st.n, 'cam', tuple(round(c,1) for c in pos))
    S.render(OUT + f'{staging}_{height}.png', 480, 270, samples)


if __name__ == '__main__':
    import os; os.makedirs(OUT, exist_ok=True)
    build(sys.argv[1], sys.argv[2])
