# Six short films in colour, 5.5 seconds each at 12 frames a second: two signs for each of poverty, protest and prosperity.
# Run: python3 film.py <name> [one frame number]      names: pov_lights pov_petrol pro_march pro_police ric_port ric_lights
import sys, math, random, os
sys.path.insert(0, '/home/claude/world'); sys.path.insert(0, '/home/claude/pov')
import bpy
from mathutils import Vector
import scene as S, props as Pr, sketch as K
K.COLOUR = True
K.PAL['ground'] = '#8C887C'
name = sys.argv[1]; only = int(sys.argv[2]) if len(sys.argv) > 2 else None
N = 66
out = f'/home/claude/pov/film/{name}/'; os.makedirs(out, exist_ok=True)
S.reset()
sc = bpy.context.scene; sc.render.resolution_x = 640; sc.render.resolution_y = 360; sc.cycles.samples = 14
rnd = random.Random(11)


def light(sky, fill, fs, sun_e, sun_col=(1, .96, .9), el=50, az=35):
    S.world(space=sky, fill=fill, fill_strength=fs)
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = sun_e; l.color = sun_col; l.angle = math.radians(2.5)
    o = bpy.data.objects.new('sun', l); sc.collection.objects.link(o); o.rotation_euler = (math.radians(90 - el), 0, math.radians(az))


def ground(size):
    g = bpy.data.objects.new('ground', K.box('ground', size, size, .1, K.grey('ground', .22), z0=-.1)); sc.collection.objects.link(g)


def cam(target, dist, pitch, az=-18):
    p, a = math.radians(pitch), math.radians(az)
    pos = Vector(target) + Vector((math.sin(a) * math.cos(p), -math.cos(a) * math.cos(p), math.sin(p))) * dist
    return S.camera_look(pos, Vector(target), lens=35, up=Vector((0, 0, 1)))


def run(update):
    for f in ([only] if only is not None else range(N)):
        update(f)
        sc.render.filepath = out + f'{f:03d}.png'; bpy.ops.render.render(write_still=True)


def ease(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def lights_film(start_lit, going_out):
    G = 48
    light((.05, .08, .16), (.12, .16, .30), .35, .25, (.7, .8, 1.0), el=20)
    ground(80000)
    K.town(3, 1500 * 1.3, 0, random.Random(3), lit=.9, groups=G)
    cam((0, 0, 0), 1500, 42)
    r2 = random.Random(5); order = list(range(G)); r2.shuffle(order)
    n_first = int(G * start_lit)
    hold = 8
    when = {g: hold + (i / G) ** 0.85 * (N - hold - 10) for i, g in enumerate(order)}
    def update(f):
        for i, g in enumerate(order):
            m = bpy.data.materials.get('winlit%d' % g)
            if not m: continue
            if going_out: on = (i >= G - 2) or f < when[g]            # two groups in 48 stay lit
            else: on = (i < n_first) or f >= when[g]
            b = m.node_tree.nodes['Principled BSDF']
            b.inputs['Emission Strength'].default_value = 3.2 if on else 0.0
            b.inputs['Base Color'].default_value = (.9, .75, .5, 1) if on else (.02, .025, .035, 1)
    run(update)


if name == 'pov_lights':
    lights_film(1.0, True)
elif name == 'ric_lights':
    lights_film(0.10, False)

elif name == 'pov_petrol':
    light((.62, .64, .67), (.55, .57, .60), 1.1, 1.0, (.95, .96, 1.0), el=48)      # flat, grey light
    ground(20000)
    st = K.Stage(1)
    st.put(K.box('paved', 60, 44, .03, K.grey('paved', .33)), 0, 0, 0)
    st.put(K.box('canopy', 26, 12, .7, K.grey('canopy', .85)), 0, 0, 0, z=5.2)
    st.put(K.box('canband', 26.2, 12.2, .25, K.grey('pump', .1)), 0, 0, 0, z=5.3)
    for x in (-11, 11):
        for y in (-4.5, 4.5): st.put(K.box('post', .5, .5, 5.2, K.grey('canopy', .85)), x, y, 0)
    for x in (-7, 0, 7): st.put(K.box('pumpb', 1.0, .7, 1.9, K.grey('pump', .1)), x, 0, 0)
    st.put(K.box('shop', 14, 7, 3.6, K.grey('w3', .70)), 0, 13, 0)
    st.put(K.box('shopshut', 6, .2, 2.6, K.grey('shutter', .78)), 0, 9.45, 0)
    # the way in is closed: a barrier across it, so the forecourt stays empty
    st.put(K.box('barrier', 9, .25, .25, K.grey('pump', .1)), 24, -14, 62, z=1.0)
    for d in (-4.3, 4.3): st.put(K.box('bpost', .3, .3, 1.1, K.grey('canopy', .85)), 24 + d * math.cos(math.radians(62)), -14 + d * math.sin(math.radians(62)), 0)
    K.town(1, 420, 0, random.Random(3), skip=lambda x, y: (abs(x) < 30 and abs(y) < 30) or (abs(y + 23) < 24 and -30 < x < 140) or (abs(x - 115) < 24 and y > -40))
    st.put(K.box('road', 150, 13, .05, K.grey('road', .3)), 62, -23, 0); st.put(K.box('road', 13, 480, .07, K.grey('road', .3)), 115, 210, 0)
    path = [(27, -19), (30, -23), (115, -23), (115, 420)]
    seg = []; tot = 0
    for a, b in zip(path[:-1], path[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); seg.append((a, b, L, tot)); tot += L
    def at(s):
        s = max(0, min(tot - .01, s))
        for a, b, L, s0 in seg:
            if s <= s0 + L:
                t = (s - s0) / L
                return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, math.degrees(math.atan2(a[1] - b[1], a[0] - b[0]))
    def car(i):
        key = 'car%d' % i
        if key in bpy.data.meshes: return bpy.data.meshes[key]
        import bmesh
        bm = bmesh.new()
        def cube(cx, cz, sx, sy, sz, mi):
            r = bmesh.ops.create_cube(bm, size=1.0)
            for v in r['verts']: v.co = Vector((cx + v.co.x * sx, v.co.y * sy, cz + v.co.z * sz))
            for fc in set(fc for v in r['verts'] for fc in v.link_faces): fc.material_index = mi
        cube(0, .55, 4.3, 1.8, .7, 0); cube(-.2, 1.15, 2.2, 1.6, .55, 1)
        me = bpy.data.meshes.new(key); bm.to_mesh(me); bm.free()
        me.materials.append(K.grey('body%d' % (i + 1), .5)); me.materials.append(K.grey('cab', .08)); return me
    M = 50; gap = 6.2
    cars = []
    for i in range(M):
        o = bpy.data.objects.new('c%d' % i, car(rnd.randrange(4))); sc.collection.objects.link(o); cars.append(o)
    start = 10
    arrive = [0 if i < start else (i - start + 1) / (M - start) * (N - 8) for i in range(M)]
    for i in (0, 1, 3, 4, 6, 8):          # drivers standing beside their cars
        x, y, r = at(i * gap); st.put(Pr.person(i, False), x + .5, y - 1.7, r, 1.0)
    cam((56, 6, 0), 182, 46, az=-25)
    def update(f):
        for i, o in enumerate(cars):
            x, y, r = at(i * gap + max(0.0, arrive[i] - f) * 6.5)
            o.location = (x, y, 0); o.rotation_euler = (0, 0, math.radians(r))
    run(update)

elif name == 'pro_march':
    K.PAL['paved'] = '#7C776C'; K.PAL['road'] = '#55534F'
    light((.78, .66, .52), (.50, .42, .36), .8, 3.0, (1.0, .78, .55), el=24, az=60)       # low, warm, uneasy light
    ground(20000)
    st = K.Stage(1)
    st.put(K.box('road', 400, 20, .05, K.grey('road', .3)), 0, 0, 0)
    K.town(1, 300, 0, random.Random(3), skip=lambda x, y: abs(y) < 26 or (-95 < y < 0 and abs(x) < 120))
    st.put(K.box('paved', 240, 80, .03, K.grey('paved', .33)), 0, -50, 0)
    people = []
    for i in range(1150):
        x = rnd.uniform(0, 120); y = rnd.gauss(0, 3.6)
        if abs(y) > 8: continue
        o = st.put(Pr.person(i, True), x, y, 180 + rnd.uniform(-10, 10), 1.0); people.append((o, x, y))
        if rnd.random() < .05:
            o2 = st.put(Pr.flag(rnd.choice(['flag', 'banner'])), x, y, rnd.uniform(0, 360), 1.0); people.append((o2, x, y))
    ban = []
    for yy in (-5, 0, 5):
        for part, dx, dy, mesh, z in (('b', 0, 0, K.box('ban', .08, 4.2, 1.1, K.grey('paper', .92)), 2.3), ('p', 0, -2.1, K.box('banp', .08, .08, 3.4, K.grey('lamp', .3)), 0), ('p', 0, 2.1, K.box('banp', .08, .08, 3.4, K.grey('lamp', .3)), 0)):
            o = st.put(mesh, -2 + dx, yy + dy, 0, z=z); ban.append((o, -2 + dx, yy + dy))
    cam((0, 5, 0), 66, 30)
    def update(f):
        shift = 34 - f * (74 / N)
        for o, x, y in people + ban:
            o.location.x = x + shift
    run(update)

elif name == 'pro_police':
    K.PAL['paved'] = '#7C776C'
    light((.78, .66, .52), (.50, .42, .36), .8, 3.0, (1.0, .78, .55), el=24, az=60)
    ground(20000)
    st = K.Stage(1)
    st.put(K.box('paved', 80, 56, .03, K.grey('paved', .33)), 0, -6, 0)
    K.gov(st, 0, 10)
    for i in range(34):
        x = -20 + i * 1.2
        st.put(Pr.person(3, False), x, 4, -90, 1.05); st.put(K.box('shield', .8, .08, 1.2, K.grey('shield', .85)), x, 3.4, 0, z=.5)
    K.town(1, 300, 46, random.Random(3), front_clear=True)
    people = []
    for i in range(640):
        tx, ty = rnd.uniform(-27, 27), rnd.uniform(-24, -1.5)
        t0 = 0 if i < 70 else rnd.uniform(0, N - 14)
        o = st.put(Pr.person(i, True), tx, ty, 90 + rnd.uniform(-20, 20), 1.0); people.append((o, tx, ty, t0, rnd.uniform(-12, 12)))
        if rnd.random() < .05:
            o2 = st.put(Pr.flag(rnd.choice(['flag', 'banner'])), tx, ty, rnd.uniform(0, 360), 1.0); people.append((o2, tx, ty, t0, people[-1][4]))
    K.banner(st, -8, -2.5, 0); K.banner(st, 9, -3, 0)
    cam((0, -6, 0), 84, 27)
    def update(f):
        for o, tx, ty, t0, drift in people:
            d = max(0.0, t0 - f)                      # frames still to walk
            o.location = (tx + drift * min(1, d / 20), ty - d * 2.6, 0)
    run(update)

elif name == 'ric_port':
    light((.55, .70, .86), (.45, .55, .70), .9, 3.6, (1.0, .97, .92), el=46, az=30)       # clear, bright light
    ground(20000)
    st = K.Stage(1)
    st.put(K.box('water', 1400, 700, .05, K.grey('water', .12, .15)), 0, -357, 0)
    st.put(K.box('quay', 150, 34, 1.2, K.grey('quay', .6)), 0, 10, 0)
    stacks = []
    cols = ['container1', 'container2', 'container3']
    for lvl in range(3):
        for i in range(11):
            for j in range(8):
                o = st.put(K.box('cont', 11.6, 2.4, 2.5, Pr.M(cols[(i * 7 + j * 3 + lvl) % 3])), -64 + i * 12.6, 1.5 + j * 2.9 + (j // 2) * 1.6, 0, z=1.2 + lvl * 2.55)
                stacks.append((lvl, rnd.random(), o))
    stacks.sort(key=lambda t: (t[0] * .45 + t[1]))
    stacks = [o for _, _, o in stacks]
    gant = []
    for x in (-46, -14, 18, 50):
        for d in (-5, 5): st.put(K.box('gl', 1.4, 1.4, 26, K.grey('gantry', .7)), x + d, -4, 0, z=1.2)
        st.put(K.box('gb', 12, 34, 2, K.grey('gantry', .7)), x, -13, 0, z=27)
        gant.append(st.put(K.box('gt', 3, 3, 3, K.grey('cab', .08)), x, -13, 0, z=24))
    ships = [st.put(Pr.ship(150, 'cargo'), -30, -24, 0, .5), st.put(Pr.ship(150, 'cargo'), 44, -24, 0, .5), st.put(Pr.ship(150, 'cargo'), 300, -70, 0, .5), st.put(Pr.ship(150, 'cargo'), 420, -120, 0, .5)]
    K.town(1, 420, 0, random.Random(3), skip=lambda x, y: y < 40)
    cam((0, -8, 0), 190, 27)
    def update(f):
        t = f / (N - 1)
        for i, o in enumerate(stacks):
            on = i < 40 or (i / len(stacks)) < 0.15 + t * 0.9                # 40 containers at the start, 264 at the end
            o.scale = (1, 1, 1) if on else (0, 0, 0)
        for i, g in enumerate(gant): g.location.y = -13 + 11 * math.sin(t * 6.283 * 1.5 + i * 1.7)
        ships[2].location = (300 - 262 * ease(t * 1.3), -70 + 14 * ease(t * 1.3), 0)       # a third ship comes in and ties up outside
        ships[3].location = (430 - 240 * ease(t), -125, 0)                                  # a fourth follows
    run(update)
