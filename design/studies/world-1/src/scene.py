# Blender scene for the world studies: one Earth (a sphere with a world texture), detailed patches of land over it,
# a sun, dark space with no glow, a camera placed by longitude, latitude and height. Units: kilometres.
import math, os
import numpy as np
import bpy
from mathutils import Vector, Matrix

R = 6371.0
OUT = '/home/claude/world/out'
os.makedirs(OUT, exist_ok=True)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 48
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transparent_max_bounces = 8
    sc.render.film_transparent = False
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    sc.render.image_settings.file_format = 'PNG'
    return sc


def xyz(lon, lat, h=0.0):
    lo, la = math.radians(lon), math.radians(lat)
    r = R + h
    return Vector((r * math.cos(la) * math.cos(lo), r * math.cos(la) * math.sin(lo), r * math.sin(la)))


def xyz_np(lon, lat, h):
    lo, la = np.radians(lon), np.radians(lat)
    r = R + h
    return np.stack([r * np.cos(la) * np.cos(lo), r * np.cos(la) * np.sin(lo), r * np.sin(la)], -1)


def enu(lon, lat):
    """east, north, up unit vectors at a point"""
    lo, la = math.radians(lon), math.radians(lat)
    e = Vector((-math.sin(lo), math.cos(lo), 0))
    n = Vector((-math.sin(la) * math.cos(lo), -math.sin(la) * math.sin(lo), math.cos(la)))
    u = Vector((math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)))
    return e, n, u


def image(path, colorspace='sRGB'):
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = colorspace
    return img


def world(space=(0.006, 0.009, 0.012), fill=(0.22, 0.30, 0.42), fill_strength=1.0):
    """dark space for the camera, a soft sky light for the land"""
    w = bpy.data.worlds.new('world'); bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    lp = nt.nodes.new('ShaderNodeLightPath')
    b1 = nt.nodes.new('ShaderNodeBackground'); b1.inputs[0].default_value = (*space, 1); b1.inputs[1].default_value = 1
    b2 = nt.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value = (*fill, 1); b2.inputs[1].default_value = fill_strength
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0])
    nt.links.new(b2.outputs[0], mx.inputs[1]); nt.links.new(b1.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return w


def sun_at(lon, lat, azimuth_deg, elevation_deg, strength=4.0, colour=(1.0, 0.96, 0.90), angle_deg=1.2):
    e, n, u = enu(lon, lat)
    az, el = math.radians(azimuth_deg), math.radians(elevation_deg)
    to_sun = (n * math.cos(az) + e * math.sin(az)) * math.cos(el) + u * math.sin(el)
    s = bpy.data.lights.new('sun', 'SUN'); s.energy = strength; s.color = colour; s.angle = math.radians(angle_deg)
    o = bpy.data.objects.new('sun', s); bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = (-to_sun).to_track_quat('-Z', 'Y').to_euler()
    return o


def sun_subsolar(lon, lat, strength=4.4, colour=(1.0, 0.96, 0.90), angle_deg=0.6):
    to_sun = xyz(lon, lat, 0).normalized()
    s = bpy.data.lights.new('sun', 'SUN'); s.energy = strength; s.color = colour; s.angle = math.radians(angle_deg)
    o = bpy.data.objects.new('sun', s); bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = (-to_sun).to_track_quat('-Z', 'Y').to_euler()
    return o


def camera_look(pos, target, lens=35, up=None, sensor=36):
    cam = bpy.data.cameras.new('cam'); cam.lens = lens; cam.sensor_width = sensor; cam.clip_start = 0.05; cam.clip_end = 120000
    o = bpy.data.objects.new('cam', cam); bpy.context.scene.collection.objects.link(o)
    o.location = pos
    d = (target - pos).normalized()
    up = up or pos.normalized()
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    # roll so that the local up of the place points up in the picture
    m = Matrix.Identity(3)
    z = -d; x = d.cross(up).normalized(); y = z.cross(x)
    m.col[0], m.col[1], m.col[2] = x, y, z
    o.rotation_euler = m.to_euler()
    bpy.context.scene.camera = o
    return o


def camera_orbit(target_lon, target_lat, dist_km, heading_deg, pitch_deg, lens=35, target_h=0.0):
    """camera at dist from a target on the ground, looking from heading (deg from north, the direction the camera faces), down by pitch"""
    e, n, u = enu(target_lon, target_lat)
    t = xyz(target_lon, target_lat, target_h)
    hd, pt = math.radians(heading_deg), math.radians(pitch_deg)
    fwd = (n * math.cos(hd) + e * math.sin(hd)) * math.cos(pt) - u * math.sin(pt)
    pos = t - fwd * dist_km
    return camera_look(pos, t, lens, up=u)


def mat_globe(tex_path, bump_path=None, height_path=None, bump_strength=0.6):
    m = bpy.data.materials.new('globe'); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = image(tex_path); ti.interpolation = 'Cubic'
    nt.links.new(ti.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.85
    if bump_path:
        tw = nt.nodes.new('ShaderNodeTexImage'); tw.image = image(bump_path, 'Non-Color')
        # water mask in R: glossy sea
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value = 0.88; mr.inputs[4].default_value = 0.55
        nt.links.new(tw.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], b.inputs['Roughness'])
        sp = nt.nodes.new('ShaderNodeMapRange'); sp.inputs[3].default_value = 0.5; sp.inputs[4].default_value = 0.22
        nt.links.new(tw.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[0], b.inputs['Specular IOR Level'])
    if height_path:
        th = nt.nodes.new('ShaderNodeTexImage'); th.image = image(height_path, 'Non-Color'); th.interpolation = 'Cubic'
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump_strength; bp.inputs['Distance'].default_value = 60.0
        nt.links.new(th.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return add_haze(m)


HAZE = dict(dist=1500.0, start=0.0, colour=(0.50, 0.60, 0.72), amount=0.55)


def add_haze(m):
    """aerial perspective: land fades toward a pale haze with distance from the camera (no glow around the globe)"""
    nt = m.node_tree
    out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    src = out.inputs['Surface'].links[0].from_socket
    cd = nt.nodes.new('ShaderNodeCameraData')
    sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = HAZE['start']; sub.use_clamp = False
    nt.links.new(cd.outputs['View Distance'], sub.inputs[0])
    mx0 = nt.nodes.new('ShaderNodeMath'); mx0.operation = 'MAXIMUM'; mx0.inputs[1].default_value = 0.0; nt.links.new(sub.outputs[0], mx0.inputs[0])
    mth = nt.nodes.new('ShaderNodeMath'); mth.operation = 'DIVIDE'; mth.inputs[1].default_value = HAZE['dist']
    nt.links.new(mx0.outputs[0], mth.inputs[0])
    ex = nt.nodes.new('ShaderNodeMath'); ex.operation = 'MULTIPLY'; ex.inputs[1].default_value = -1.0
    nt.links.new(mth.outputs[0], ex.inputs[0])
    e2 = nt.nodes.new('ShaderNodeMath'); e2.operation = 'EXPONENT'; nt.links.new(ex.outputs[0], e2.inputs[0])
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; nt.links.new(e2.outputs[0], inv.inputs[1])
    amt = nt.nodes.new('ShaderNodeMath'); amt.operation = 'MULTIPLY'; amt.inputs[1].default_value = HAZE['amount']; nt.links.new(inv.outputs[0], amt.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*HAZE['colour'], 1); em.inputs[1].default_value = 1.0
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(amt.outputs[0], mx.inputs[0]); nt.links.new(src, mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return m


def mat_patch(tex_path, water_path, name='patch'):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = image(tex_path); ti.interpolation = 'Cubic'; ti.extension = 'EXTEND'
    tw = nt.nodes.new('ShaderNodeTexImage'); tw.image = image(water_path, 'Non-Color'); tw.interpolation = 'Linear'; tw.extension = 'EXTEND'
    nt.links.new(ti.outputs[0], b.inputs['Base Color'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value = 0.9; mr.inputs[4].default_value = 0.34
    nt.links.new(tw.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], b.inputs['Roughness'])
    mr2 = nt.nodes.new('ShaderNodeMapRange'); mr2.inputs[3].default_value = 0.0; mr2.inputs[4].default_value = 0.5
    nt.links.new(tw.outputs[0], mr2.inputs[0]); nt.links.new(mr2.outputs[0], b.inputs['Specular IOR Level'])
    return add_haze(m)


def mesh_grid(name, pts, W, H, uv=True):
    """pts: (H, W, 3) array"""
    me = bpy.data.meshes.new(name)
    v = pts.reshape(-1, 3).astype(np.float32)
    ii, jj = np.meshgrid(np.arange(H - 1), np.arange(W - 1), indexing='ij')
    a = (ii * W + jj).ravel(); b = a + 1; c = a + W + 1; d = a + W
    quads = np.stack([a, d, c, b], 1).astype(np.int32)
    me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel())
    me.loops.add(quads.size); me.loops.foreach_set('vertex_index', quads.ravel())
    me.polygons.add(len(quads)); me.polygons.foreach_set('loop_start', np.arange(0, quads.size, 4, dtype=np.int32))
    me.polygons.foreach_set('loop_total', np.full(len(quads), 4, np.int32))
    if uv:
        u = (np.arange(W) + 0.5) / W; vv = 1 - (np.arange(H) + 0.5) / H
        U, V = np.meshgrid(u, vv)
        uvs = np.stack([U.ravel(), V.ravel()], 1)[quads.ravel()]
        lay = me.uv_layers.new(name='UVMap'); lay.data.foreach_set('uv', uvs.ravel().astype(np.float32))
    me.update(); me.validate()
    me.polygons.foreach_set('use_smooth', np.ones(len(quads), bool))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return o


def patch(fr, h_km, tex_path, water_path, name='patch'):
    H, W = h_km.shape
    lon = fr.lon0 + (np.arange(W) + 0.5) / W * (fr.lon1 - fr.lon0)
    lat = fr.lat1 - (np.arange(H) + 0.5) / H * (fr.lat1 - fr.lat0)
    LO, LA = np.meshgrid(lon, lat)
    pts = xyz_np(LO, LA, h_km)
    o = mesh_grid(name, pts, W, H)
    o.data.materials.append(mat_patch(tex_path, water_path, name))
    return o


def globe(tex_path, mask_path, radius_drop=0.0, segs=(1024, 512), height_path=None, bump_strength=0.6):
    """the whole Earth, textured equirectangular, longitudes -180..180"""
    W, H = segs
    lon = -180 + np.arange(W + 1) / W * 360
    lat = 90 - np.arange(H + 1) / H * 180
    LO, LA = np.meshgrid(lon, lat)
    pts = xyz_np(LO, LA, np.full(LO.shape, -radius_drop))
    me = bpy.data.meshes.new('globe')
    v = pts.reshape(-1, 3).astype(np.float32)
    Wp = W + 1
    ii, jj = np.meshgrid(np.arange(H), np.arange(W), indexing='ij')
    a = (ii * Wp + jj).ravel(); b = a + 1; c = a + Wp + 1; d = a + Wp
    quads = np.stack([a, d, c, b], 1).astype(np.int32)
    me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel())
    me.loops.add(quads.size); me.loops.foreach_set('vertex_index', quads.ravel())
    me.polygons.add(len(quads)); me.polygons.foreach_set('loop_start', np.arange(0, quads.size, 4, dtype=np.int32))
    me.polygons.foreach_set('loop_total', np.full(len(quads), 4, np.int32))
    U, V = np.meshgrid(np.arange(W + 1) / W, 1 - np.arange(H + 1) / H)
    uvs = np.stack([U.ravel(), V.ravel()], 1)[quads.ravel()]
    lay = me.uv_layers.new(name='UVMap'); lay.data.foreach_set('uv', uvs.ravel().astype(np.float32))
    me.update(); me.validate()
    me.polygons.foreach_set('use_smooth', np.ones(len(quads), bool))
    o = bpy.data.objects.new('globe', me); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat_globe(tex_path, mask_path, height_path, bump_strength))
    return o


def render(path, w, h, samples=48):
    sc = bpy.context.scene
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
    sc.cycles.samples = samples
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path


# ---------- simple materials for props
def mat(name, rgb, rough=0.6, metal=0.0, emit=None, emit_strength=0.0, alpha=1.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = emit_strength
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
    return m


def srgb(hexs):
    h = hexs.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def ring_seal(lon, lat, h_km, r_out, width, thick, gap_deg=2.6, parts=(30, 9, 40, 12, 25, 9, 45, 11, 41), start_deg=90, name='seal', material=None, segs_per_deg=2):
    """the emblem's broken ring of nine arcs, lying flat over a place"""
    import bmesh
    e, n, u = enu(lon, lat)
    C = xyz(lon, lat, h_km)
    total = sum(parts); avail = 360 - gap_deg * len(parts)
    bm = bmesh.new()
    a = start_deg
    r_in = r_out - width
    for p in parts:
        span = avail * p / total
        k = max(2, int(span * segs_per_deg))
        angs = [math.radians(a - span * i / k) for i in range(k + 1)]
        rows = []
        for ang in angs:
            d = e * math.cos(ang) + n * math.sin(ang)
            rows.append([bm.verts.new(C + d * r_out), bm.verts.new(C + d * r_in), bm.verts.new(C + d * r_in + u * thick), bm.verts.new(C + d * r_out + u * thick)])
        for r0, r1 in zip(rows[:-1], rows[1:]):
            for i in range(4):
                j = (i + 1) % 4
                bm.faces.new([r0[i], r1[i], r1[j], r0[j]])
        bm.faces.new(list(reversed(rows[0]))); bm.faces.new(rows[-1])
        a -= span + gap_deg
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(material or mat('gold', srgb('#E9B23B'), rough=0.38, metal=0.55))
    return o
