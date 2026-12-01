# Figures and objects for the events: built in code, realistic in shape, shown at board scale so they read at country level.
import math, random
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
import scene as S


def _box(bm, cx, cy, cz, sx, sy, sz):
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r['verts']:
        v.co = Vector((cx + v.co.x * sx, cy + v.co.y * sy, cz + v.co.z * sz))
    return r


def _cyl(bm, cx, cy, cz, rad, depth, axis='z', segs=12, rad2=None):
    r = bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=rad, radius2=rad if rad2 is None else rad2, depth=depth)
    rot = {'z': Matrix.Identity(3), 'x': Matrix.Rotation(math.pi / 2, 3, 'Y'), 'y': Matrix.Rotation(math.pi / 2, 3, 'X')}[axis]
    for v in r['verts']:
        v.co = rot @ v.co + Vector((cx, cy, cz))
    return r


def _sphere(bm, cx, cy, cz, rad, segs=10, rings=6, sz=1.0):
    r = bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=rad)
    for v in r['verts']:
        v.co = Vector((cx + v.co.x, cy + v.co.y, cz + v.co.z * sz))
    return r


def _mesh(name, build, mats):
    """build(bm, slot) adds geometry; slot(i) sets material index for faces added since the last call"""
    if name in bpy.data.meshes: return bpy.data.meshes[name]
    bm = bmesh.new()
    marks = []
    def slot(i):
        marks.append((len(bm.faces), i))
    build(bm, slot)
    bm.faces.ensure_lookup_table()
    marks.append((len(bm.faces), None))
    faces = list(bm.faces)
    for k in range(len(marks) - 1):
        a, i = marks[k]; b, _ = marks[k + 1]
        for f in faces[a:b]: f.material_index = i
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    for p in me.polygons: p.use_smooth = False
    return me


# ---------- materials
def M(name):
    tbl = {
        'olive': ('#56603E', 0.75), 'olive_d': ('#3E4530', 0.8), 'tyre': ('#1E2123', 0.9), 'sand_v': ('#9A8A68', 0.7),
        'cloth1': ('#5B6B7C', 0.85), 'cloth2': ('#8A4B3C', 0.85), 'cloth3': ('#C9BFAE', 0.85), 'cloth4': ('#3E4A57', 0.85),
        'cloth5': ('#7D7A52', 0.85), 'cloth6': ('#A9876A', 0.85), 'skin': ('#9C7457', 0.7),
        'wall': ('#D9CFC0', 0.8), 'wall2': ('#CBBBA6', 0.8), 'wall3': ('#BFB4A4', 0.8), 'roof': ('#A65E44', 0.7), 'roof2': ('#8F8579', 0.75),
        'glass': ('#4C6170', 0.25), 'crane': ('#E0B040', 0.5), 'steel': ('#8D9499', 0.45), 'concrete': ('#A8A49C', 0.85),
        'smoke': ('#4A4744', 1.0), 'smoke_l': ('#8E8A84', 1.0), 'ash': ('#2B2A28', 1.0), 'tent': ('#D7D2C4', 0.85),
        'hull': ('#E6E1D6', 0.5), 'hull_d': ('#3B4650', 0.5), 'flag': ('#B23A35', 0.8), 'banner': ('#E8E1D2', 0.8),
        'container1': ('#B5553A', 0.7), 'container2': ('#3F6E8C', 0.7), 'container3': ('#D2A24C', 0.7),
        'rail': ('#55514C', 0.8), 'train': ('#D8DCDF', 0.4), 'tree': ('#3F5A33', 0.9), 'ruin': ('#8C8277', 0.9),
    }
    hexs, rough = tbl[name]
    return S.mat(name, S.srgb(hexs), rough=rough)


def fire_mat():
    return S.mat('fire', S.srgb('#F07A2A'), rough=0.9, emit=S.srgb('#FF8A3A'), emit_strength=6.0)


def window_mat(strength=2.2):
    return S.mat('window_lit', S.srgb('#F3D9A0'), rough=0.6, emit=S.srgb('#FFD58A'), emit_strength=strength)


# ---------- models (metres, x forward, z up)
def tank():
    def b(bm, slot):
        slot(0); _box(bm, 0, 0, 1.15, 7.0, 3.5, 1.0); _box(bm, 0.4, 0, 1.75, 5.6, 3.2, 0.3)
        slot(1); _box(bm, 0, 1.55, 0.55, 7.4, 0.7, 1.0); _box(bm, 0, -1.55, 0.55, 7.4, 0.7, 1.0)
        slot(0); _box(bm, -0.4, 0, 2.3, 3.4, 2.5, 0.85); _cyl(bm, 3.5, 0, 2.35, 0.14, 5.0, 'x', 8)
    return _mesh('tank', b, [M('olive'), M('tyre')])


def truck():
    def b(bm, slot):
        slot(0); _box(bm, 2.6, 0, 1.6, 1.8, 2.4, 1.9)
        slot(1); _box(bm, -1.2, 0, 1.9, 5.0, 2.5, 2.4)
        slot(2); _box(bm, 0.5, 0, 0.55, 8.0, 2.2, 0.6)
    return _mesh('truck', b, [M('olive'), M('olive_d'), M('tyre')])


def person(i=0, light=False):
    if light:
        cl = ['cloth3', 'banner', 'cloth1', 'cloth6', 'cloth3', 'flag', 'tent', 'cloth1'][i % 8]
        def b(bm, slot):
            slot(0); _cyl(bm, 0, 0.12, 0.45, 0.11, 0.9, 'z', 6); _cyl(bm, 0, -0.12, 0.45, 0.11, 0.9, 'z', 6)
            slot(1); _cyl(bm, 0, 0, 1.2, 0.24, 0.7, 'z', 8, 0.2)
            slot(2); _sphere(bm, 0, 0, 1.7, 0.13, 8, 5)
        return _mesh('personL' + str(i % 8), b, [M('cloth4'), M(cl), M('skin')])
    cl = ['cloth1', 'cloth2', 'cloth3', 'cloth4', 'cloth5', 'cloth6'][i % 6]
    def b(bm, slot):
        slot(0); _cyl(bm, 0, 0.12, 0.45, 0.11, 0.9, 'z', 6); _cyl(bm, 0, -0.12, 0.45, 0.11, 0.9, 'z', 6)
        slot(1); _cyl(bm, 0, 0, 1.2, 0.24, 0.7, 'z', 8, 0.2)
        slot(2); _sphere(bm, 0, 0, 1.7, 0.13, 8, 5)
    return _mesh('person' + str(i % 6), b, [M('cloth4' if cl != 'cloth4' else 'cloth1'), M(cl), M('skin')])


def person_bundle(i=0):
    """a person carrying a bundle on the back, for people leaving"""
    cl = ['cloth1', 'cloth2', 'cloth3', 'cloth4', 'cloth5', 'cloth6'][i % 6]
    def b(bm, slot):
        slot(0); _cyl(bm, 0, 0.12, 0.45, 0.11, 0.9, 'z', 6); _cyl(bm, 0, -0.12, 0.45, 0.11, 0.9, 'z', 6)
        slot(1); _cyl(bm, 0.03, 0, 1.2, 0.24, 0.7, 'z', 8, 0.2)
        slot(2); _sphere(bm, 0.05, 0, 1.68, 0.13, 8, 5)
        slot(3); _box(bm, -0.3, 0, 1.3, 0.4, 0.5, 0.55)
    return _mesh('personb' + str(i % 6), b, [M('cloth4'), M(cl), M('skin'), M('cloth3' if cl != 'cloth3' else 'cloth6')])


def flag(colour='flag'):
    def b(bm, slot):
        slot(0); _cyl(bm, 0, 0, 2.0, 0.03, 4.0, 'z', 5)
        slot(1); _box(bm, 0.55, 0, 3.55, 1.1, 0.04, 0.7)
    return _mesh('flag_' + colour, b, [M('steel'), M(colour)])


def building(w, d, h, kind=0, lit=False):
    key = f'bld_{w:.0f}_{d:.0f}_{h:.0f}_{kind}_{int(lit)}'
    walls = ['wall', 'wall2', 'wall3'][kind % 3]
    def b(bm, slot):
        slot(0); _box(bm, 0, 0, h / 2, w, d, h)
        slot(1); _box(bm, 0, 0, h + 0.4, w * 0.96, d * 0.96, 0.8)
        # window bands on the two long sides
        slot(2)
        floors = max(1, int(h / 3.2))
        for f in range(floors):
            z = 1.8 + f * 3.2
            if z > h - 1: break
            _box(bm, 0, d / 2 + 0.03, z, w * 0.82, 0.08, 1.2)
            _box(bm, 0, -d / 2 - 0.03, z, w * 0.82, 0.08, 1.2)
    return _mesh(key, b, [M(walls), M('roof' if kind % 2 == 0 and h < 14 else 'roof2'), window_mat() if lit else M('glass')])


def tower(h, lit=False):
    key = f'tower_{h:.0f}_{int(lit)}'
    def b(bm, slot):
        slot(0); _box(bm, 0, 0, h / 2, 26, 26, h)
        slot(1)
        for z in np.arange(4, h - 2, 3.6):
            for s in (1, -1):
                _box(bm, 0, s * 13.05, z, 24, 0.1, 1.6); _box(bm, s * 13.05, 0, z, 0.1, 24, 1.6)
        slot(2); _box(bm, 0, 0, h + 1.5, 18, 18, 3)
    return _mesh(key, b, [M('concrete'), window_mat(1.8) if lit else M('glass'), M('steel')])


def crane(h=60):
    def b(bm, slot):
        slot(0)
        _box(bm, 0, 0, h / 2, 2.2, 2.2, h)
        _box(bm, 14, 0, h + 1, 52, 1.6, 1.6)
        _box(bm, -9, 0, h + 0.5, 6, 2.2, 2.5)
        _cyl(bm, 30, 0, h - 10, 0.15, 20, 'z', 4)
    return _mesh(f'crane_{h}', b, [M('crane')])


def smoke_column(seed, height=1.0, dark=True):
    """a leaning column of soft puffs, unit size, about 1 wide and height tall"""
    key = f'smoke_{seed}_{height:.1f}_{int(dark)}'
    rnd = random.Random(seed)
    def b(bm, slot):
        slot(0)
        n = int(9 * height)
        x = y = 0.0
        for i in range(n):
            t = i / max(1, n - 1)
            x += 0.05 + rnd.uniform(-0.02, 0.05); y += rnd.uniform(-0.03, 0.03)
            r = 0.18 + 0.38 * t + rnd.uniform(-0.04, 0.05)
            _sphere(bm, x, y, 0.15 + t * height, r, 12, 8, 0.8)
        slot(1)
        _sphere(bm, 0, 0, 0.06, 0.16, 8, 6, 0.6)
    me = _mesh(key, b, [M('smoke' if dark else 'smoke_l'), fire_mat()])
    return me


def plume(seed, height=1.0, lean=0.55, dark=True, density=1.0):
    """a smoke plume: a widening, leaning tube filled with a soft volume; unit width at the top about 0.9, height in units"""
    key = f'plume_{seed}_{height:.1f}_{int(dark)}_{density:.1f}'
    if key in bpy.data.meshes: return bpy.data.meshes[key]
    rnd = random.Random(seed)
    bm = bmesh.new()
    rings = []
    K, Nseg = 26, 14
    x = y = 0.0
    for i in range(K + 1):
        t = i / K
        x += lean * height / K * (0.4 + 1.2 * t) + rnd.uniform(-0.01, 0.01)
        y += rnd.uniform(-0.015, 0.015)
        z = t * height
        r = 0.07 + 0.42 * t ** 0.8 + rnd.uniform(-0.02, 0.02)
        ring = [bm.verts.new((x + r * math.cos(a), y + r * math.sin(a) * 0.9, z)) for a in np.linspace(0, 2 * math.pi, Nseg, endpoint=False)]
        rings.append(ring)
    for r0, r1 in zip(rings[:-1], rings[1:]):
        for j in range(Nseg):
            bm.faces.new([r0[j], r0[(j + 1) % Nseg], r1[(j + 1) % Nseg], r1[j]])
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(key); bm.to_mesh(me); bm.free()
    m = bpy.data.materials.new(key); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    pv = nt.nodes.new('ShaderNodeVolumePrincipled')
    pv.inputs['Color'].default_value = (*(S.srgb('#4A4642') if dark else S.srgb('#9A9690')), 1)
    pv.inputs['Anisotropy'].default_value = 0.2
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 4.0; nz.inputs['Detail'].default_value = 6.0; nz.inputs['Roughness'].default_value = 0.6
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeMapRange'); cr.inputs[1].default_value = 0.42; cr.inputs[2].default_value = 0.75; cr.inputs[3].default_value = 0.0; cr.inputs[4].default_value = 1.0
    nt.links.new(nz.outputs[0], cr.inputs[0])
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
    fall = nt.nodes.new('ShaderNodeMapRange'); fall.inputs[1].default_value = height * 0.55; fall.inputs[2].default_value = height; fall.inputs[3].default_value = 1.0; fall.inputs[4].default_value = 0.15
    nt.links.new(sep.outputs['Z'], fall.inputs[0])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; nt.links.new(cr.outputs[0], mul.inputs[0]); nt.links.new(fall.outputs[0], mul.inputs[1])
    mul2 = nt.nodes.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; mul2.inputs[1].default_value = density
    nt.links.new(mul.outputs[0], mul2.inputs[0])
    nt.links.new(mul2.outputs[0], pv.inputs['Density'])
    nt.links.new(pv.outputs[0], out.inputs['Volume'])
    me.materials.append(m)
    return me


def ship(length=120, kind='cargo'):
    def b(bm, slot):
        slot(0); _box(bm, 0, 0, 3, length, length * 0.16, 6)
        slot(1); _box(bm, -length * 0.38, 0, 9, length * 0.14, length * 0.14, 8)
        slot(2)
        if kind == 'cargo':
            for i in range(6):
                for j in (-1, 0, 1):
                    _box(bm, -length * 0.25 + i * length * 0.11, j * length * 0.045, 7.5, length * 0.1, length * 0.04, 3)
    return _mesh(f'ship_{length}_{kind}', b, [M('hull_d'), M('hull'), M('container1')])


def boat(length=14):
    def b(bm, slot):
        slot(0); _box(bm, 0, 0, 0.8, length, length * 0.3, 1.6)
        slot(1); _box(bm, -length * 0.15, 0, 2.2, length * 0.3, length * 0.22, 1.4)
    return _mesh(f'boat_{length}', b, [M('hull'), M('hull_d')])


def containers(seed=0):
    key = f'containers_{seed}'
    if key in bpy.data.meshes: return bpy.data.meshes[key]
    rnd = random.Random(seed)
    def b(bm, slot):
        for i in range(6):
            for j in range(4):
                hgt = rnd.randint(1, 4)
                for k in range(hgt):
                    slot(rnd.randint(0, 2)); _box(bm, i * 12.6, j * 2.8, 1.3 + k * 2.6, 12.2, 2.45, 2.5)
    return _mesh(key, b, [M('container1'), M('container2'), M('container3')])


def frame_building(w=24, d=16, floors=6):
    key = f'frame_{w}_{d}_{floors}'
    def b(bm, slot):
        slot(0)
        for f in range(floors + 1):
            _box(bm, 0, 0, f * 3.4 + 0.15, w, d, 0.3)
        for x in (-w / 2 + 0.4, 0, w / 2 - 0.4):
            for y in (-d / 2 + 0.4, d / 2 - 0.4):
                _box(bm, x, y, floors * 1.7, 0.6, 0.6, floors * 3.4)
    return _mesh(key, b, [M('concrete')])


def train(cars=8):
    key = f'train_{cars}'
    def b(bm, slot):
        slot(0)
        for i in range(cars):
            _box(bm, i * 26.5, 0, 2.2, 25.5, 3.0, 3.6)
    return _mesh(key, b, [M('train')])


def tent():
    def b(bm, slot):
        slot(0); _cyl(bm, 0, 0, 1.1, 2.4, 2.2, 'z', 4, 0.05)
    return _mesh('tent', b, [M('tent')])


def paving(colour='#C2BBAE'):
    key = 'paving_' + colour
    if key in bpy.data.meshes: return bpy.data.meshes[key]
    def b(bm, slot):
        slot(0); _cyl(bm, 0, 0, 0.004, 1.0, 0.008, 'z', 48)
    return _mesh(key, b, [S.mat(key, S.srgb(colour), rough=0.8)])


def strip(colour='#B9B2A6'):
    key = 'strip_' + colour
    if key in bpy.data.meshes: return bpy.data.meshes[key]
    def b(bm, slot):
        slot(0); _box(bm, 0.5, 0, 0.004, 1.0, 1.0, 0.008)
    return _mesh(key, b, [S.mat('pv_' + colour, S.srgb(colour), rough=0.8)])


def scorch_mat():
    m = bpy.data.materials.get('scorch_soft')
    if m: return m
    m = bpy.data.materials.new('scorch_soft'); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*S.srgb('#2E2A25'), 1); b.inputs['Roughness'].default_value = 1.0
    tc = nt.nodes.new('ShaderNodeTexCoord'); gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 4
    nt.links.new(tc.outputs['Object'], gr.inputs['Vector']); nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY'
    nt.links.new(gr.outputs[1], mx.inputs[0]); nt.links.new(nz.outputs[0], mx.inputs[1])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 0.05; mr.inputs[2].default_value = 0.45; mr.inputs[3].default_value = 0.0; mr.inputs[4].default_value = 0.85
    nt.links.new(mx.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], b.inputs['Alpha'])
    return m


def scorch():
    def b(bm, slot):
        slot(0); _cyl(bm, 0, 0, 0.02, 1.0, 0.04, 'z', 24)
    return _mesh('scorch2', b, [scorch_mat()])


# ---------- placing
class Placer:
    def __init__(self, terrain, scale):
        self.t = terrain; self.scale = scale; self.n = 0
        self.col = bpy.data.collections.new('props'); bpy.context.scene.collection.children.link(self.col)

    def put(self, me, lon, lat, heading_deg=0.0, scale=None, lift=0.0, sx=1.0, sy=1.0, sz=1.0):
        s = (scale or self.scale) / 1000.0     # metres to km, times board scale
        h = self.t.at(lon, lat)
        e, n, u = S.enu(lon, lat)
        p = S.xyz(lon, lat, h + lift)
        hd = math.radians(heading_deg)
        fwd = n * math.cos(hd) + e * math.sin(hd)
        left = u.cross(fwd)
        m = Matrix.Identity(4)
        m.col[0][:3] = fwd * s * sx; m.col[1][:3] = left * s * sy; m.col[2][:3] = u * s * sz; m.col[3][:3] = p
        o = bpy.data.objects.new(me.name + str(self.n), me); self.n += 1
        o.matrix_world = m
        self.col.objects.link(o)
        return o


def km_to_deg(lat, dx_km, dy_km):
    return dx_km / (111.32 * math.cos(math.radians(lat))), dy_km / 110.57


def offset(lon, lat, dx_km, dy_km):
    a, b = km_to_deg(lat, dx_km, dy_km)
    return lon + a, lat + b
