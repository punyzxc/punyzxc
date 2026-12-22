"""Runs inside Blender: one scene for the whole page, the camera only moves down."""
import bpy, bmesh, sys, json, math, time
from mathutils import Vector, Matrix
J = json.load(open(sys.argv[sys.argv.index('--')+1])); t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); C = bpy.context; sc = C.scene
def lin(h): return tuple(((v/255+.055)/1.055)**2.4 if v > 10 else v/255/12.92 for v in (int(h[i:i+2], 16) for i in (1, 3, 5)))+(1,)
def mat(col, **k):
    m = bpy.data.materials.new('m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = lin(col)
    for a, v in k.items(): b.inputs[a.replace('_', ' ')].default_value = v
    return m
def add(o, m=None): C.collection.objects.link(o); m and o.data.materials.append(m); return o
def mesh(o): me = bpy.data.meshes.new_from_object(o.evaluated_get(C.evaluated_depsgraph_get())); n = add(bpy.data.objects.new('m', me)); n.matrix_world = o.matrix_world.copy(); bpy.data.objects.remove(o); return n
def flat(cs, depth, bevel, z=0, m=None):
    c = bpy.data.curves.new('g', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = max(depth/2-bevel, 1e-4); c.bevel_depth = bevel; c.bevel_resolution = 4; c.offset = -bevel
    for q in cs:
        s = c.splines.new('POLY'); s.points.add(len(q)-1); s.use_cyclic_u = True
        for p, (x, y) in zip(s.points, q): p.co = (x, y, 0, 1)
    o = add(bpy.data.objects.new('g', c), m); o.location.z = z+depth/2; return o
def tube(P, m=None):
    c = bpy.data.curves.new('t', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = 1; c.bevel_resolution = 8; c.use_fill_caps = True; s = c.splines.new('POLY'); s.points.add(len(P)-1); s.use_smooth = True
    for p, (x, y, z, r) in zip(s.points, P): p.co = (x, y, z, 1); p.radius = r
    return add(bpy.data.objects.new('t', c), m)
def ball(p, m=None, fl=1.):
    me = bpy.data.meshes.new('b'); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=4, radius=p[3]); b.to_mesh(me); b.free(); o = add(bpy.data.objects.new('b', me), m); o.location = p[:3]; o.scale.z = fl
    for f in me.polygons: f.use_smooth = True
    return o
def liquid(L, v, it, f=.5, m=None):
    """parts become one body, joints melt"""
    L = [mesh(o) for o in L]
    if len(L) > 1:
        with C.temp_override(active_object=L[0], selected_editable_objects=L, selected_objects=L): bpy.ops.object.join()
    o = L[0]; r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = v; s = o.modifiers.new('s', 'SMOOTH'); s.factor = f; s.iterations = it; o = mesh(o); o.data.materials.clear(); o.data.materials.append(m or HG)
    for q in o.data.polygons: q.use_smooth = True
    return o
HG = mat('#DDE1EA', Metallic=1., Roughness=.03)
def glyph(cs, s, b): return flat(cs, .30*s, b*s)
def loft(P, s, y0, y1):
    """the stem of the letter runs on as the stream: a rounded box that slowly turns into a round jet"""
    V, F, n = [], [], 0
    for x, y, r in P:
        t = min(max((y0-y)/(y0-y1), 0), 1); t = t*t*(3-2*t); h = .30*s*(1-t)+2*r*.95*t; a = r*1.004; c = min(.078*s*(1-t)+r*t, a-.002, h/2-.002)
        R = [(sx*(a-c)+c*math.cos(q), h/2+sz*(h/2-c)+c*math.sin(q)) for sx, sz, q0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for q in (math.radians(q0+k*9) for k in range(11))]; n = len(R); V += [(x+u, y, z) for u, z in R]
    m = len(P); F = [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(m-1) for k in range(n)]+[tuple(range(n))[::-1], tuple(range((m-1)*n, m*n))]; me = bpy.data.meshes.new('l'); me.from_pydata(V, [], F); q = bmesh.new(); q.from_mesh(me); bmesh.ops.recalc_face_normals(q, faces=q.faces); q.to_mesh(me); q.free(); return add(bpy.data.objects.new('l', me))
liquid([glyph(g, J['hero']['s'], .078) for g in J['hero']['g']]+[loft(J['loft'], J['hero']['s'], *J['span'])]+[tube(p) for p in J['flow']], .016, 18)
for t in J['titles']: liquid([glyph(g, t['s'], .045) for g in t['g']], .013, 14)
# words: the same metal under a big soft light, so they stay readable; h runs from the baseline (0) to the top of a capital (1)
SV = mat('#E8EBF2', Metallic=1., Roughness=.05); n = SV.node_tree; N = n.nodes.new; b = n.nodes['Principled BSDF']; at = N('ShaderNodeAttribute'); at.attribute_name = 'h'; g = N('ShaderNodeNewGeometry'); z = N('ShaderNodeSeparateXYZ'); r = N('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs[1].default_value = .45; r.inputs[2].default_value = 1.; w = N('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = .9; w.inputs['Detail'].default_value = 0; ad = N('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .8; ad.inputs[2].default_value = -.4; su = N('ShaderNodeMath'); c = N('ShaderNodeValToRGB'); e = c.color_ramp.elements; ST = ((0, '#2A3046'), (.24, '#98A2BC'), (.44, '#525C7A'), (.56, '#F4F7FF'), (.74, '#C6CEE2'), (1, '#7C88A6'))
while len(e) < len(ST): e.new(.5)
for q, (t, k) in zip(e, ST): q.position = t
for q, (t, k) in zip(e, ST): q.color = lin(k)
for i, o in ((g.outputs['Normal'], z.inputs[0]), (z.outputs[2], r.inputs[0]), (r.outputs[0], b.inputs['Emission Strength']), (g.outputs['Position'], w.inputs['Vector']), (w.outputs[0], ad.inputs[0]), (ad.outputs[0], su.inputs[0]), (at.outputs['Fac'], su.inputs[1]), (su.outputs[0], c.inputs[0]), (c.outputs[0], b.inputs['Emission Color'])): n.links.new(i, o)
WD = []
def height(o, x, y, a, h): M = o.matrix_world; A = o.data.attributes.new('h', 'FLOAT', 'POINT'); A.data.foreach_set('value', [(-(p.x-x)*math.sin(a)+(p.y-y)*math.cos(a))/h for p in (M @ v.co for v in o.data.vertices)]); WD.append(o)
for q in J['words']: s = q['s']; height(liquid([flat(q['c'], .34*s, .03*s, .13)], max(.0055, .0105*s), 9 if s > .6 else 5, .55, SV), *q['o'], q['a'], .72*s)
ys = [p[1] for c_ in J['sign'] for p in c_]; o = mesh(flat(J['sign'], .34, .035, .13, SV)); height(o, 0, min(ys), 0, max(ys)-min(ys))
for p in J['drops']: ball(p, HG)
for c in J['faces']: flat(c, .16, .012, 0, HG)
# floor with smoke in it
f = mat('#07070B', Roughness=.40, Specular_IOR_Level=.4); n = f.node_tree; N = n.nodes.new; b = n.nodes['Principled BSDF']; g = N('ShaderNodeNewGeometry'); a = N('ShaderNodeTexNoise'); a.inputs['Scale'].default_value = .42; a.inputs['Detail'].default_value = 7; a.inputs['Roughness'].default_value = .56; a.inputs['Distortion'].default_value = .7; r = N('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs[1].default_value = .47; r.inputs[2].default_value = .80; r.inputs[4].default_value = .30; b.inputs['Emission Color'].default_value = (.42, .47, .60, 1)
for p, q in ((g.outputs['Position'], a.inputs['Vector']), (a.outputs[0], r.inputs[0]), (r.outputs[0], b.inputs['Emission Strength'])): n.links.new(p, q)
sx = N('ShaderNodeSeparateXYZ'); mm = N('ShaderNodeMapRange'); mm.interpolation_type = 'SMOOTHSTEP'; mm.inputs[1].default_value = -7.; mm.inputs[2].default_value = -4.4; mm.inputs[3].default_value = .42; mm.inputs[4].default_value = 1.; mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'
for p, q in ((g.outputs['Position'], sx.inputs[0]), (sx.outputs[1], mm.inputs[0]), (mm.outputs[0], mu.inputs[1]), (r.outputs[0], mu.inputs[0]), (mu.outputs[0], b.inputs['Emission Strength'])): n.links.new(p, q)
me = bpy.data.meshes.new('floor'); me.from_pydata([(-9, 9, 0), (9, 9, 0), (9, -J['H']-9, 0), (-9, -J['H']-9, 0)], [], [(3, 2, 1, 0)]); add(bpy.data.objects.new('floor', me), f)
L = []
LY = [q[0] for q in J['lights']]; edge = [-300]+[(a+b)/2 for a, b in zip(LY, LY[1:])]+[J['H']*100+300]
for i, (y, l, r_, p) in enumerate(J['lights']):
    y0, y1 = edge[i:i+2]; hh = (y1-y0)/100; y = (y0+y1)/2
    for sx, col in ((-1, l), (1, r_)):
        q = bpy.data.lights.new('a', 'AREA'); q.shape = 'RECTANGLE'; q.size = .9; q.size_y = hh; q.energy = 100*p*hh; q.color = lin(col)[:3]; o = add(bpy.data.objects.new('a', q)); o.location = (sx*6.6, -y/100, 2.3); o.rotation_euler = (Vector((sx*1.5, -y/100, 0))-o.location).to_track_quat('-Z', 'Y').to_euler(); L.append(o)
# what the metal sees: darkness with a few thin windows
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; n = w.node_tree; N = n.nodes.new; bg = n.nodes['Background']; tc = N('ShaderNodeTexCoord'); acc = None; win = []
for d, a0, a1, e in (((-.45, .80, .40), .875, .93, 4.), ((.75, -.45, .48), .955, .975, 1.5), ((.10, .98, -.05), .93, .97, .8), ((-.95, -.1, .3), .97, .985, 1.2), ((0, 0, 1), 0, 1, .012)):
    v = Vector(d).normalized(); k = N('ShaderNodeVectorMath'); k.operation = 'DOT_PRODUCT'; k.inputs[1].default_value = v; m = N('ShaderNodeMapRange'); m.interpolation_type = 'SMOOTHSTEP'; m.inputs[1].default_value = a0; m.inputs[2].default_value = a1; m.inputs[4].default_value = e; n.links.new(tc.outputs['Generated'], k.inputs[0]); n.links.new(k.outputs['Value'], m.inputs[0]); s = m.outputs[0]; win.append((k, m, e))
    if acc: ad = N('ShaderNodeMath'); n.links.new(acc, ad.inputs[0]); n.links.new(s, ad.inputs[1]); s = ad.outputs[0]
    acc = s
bg.inputs[0].default_value = (.90, .94, 1, 1); n.links.new(acc, bg.inputs[1])
sc.render.engine = 'CYCLES'; p = C.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type == 'OPTIX'
c = sc.cycles; c.device = 'GPU'; c.samples = J['spp']; c.adaptive_threshold = .012; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 8; c.sample_clamp_indirect = 5; sc.render.use_persistent_data = True
cam = bpy.data.cameras.new('c'); co = add(bpy.data.objects.new('c', cam)); cam.type = 'ORTHO'; cam.sensor_fit = 'HORIZONTAL'; cam.ortho_scale = J['W']; sc.camera = co; r = sc.render; r.resolution_x = J['px']; r.resolution_percentage = J['pct']; r.image_settings.file_format = 'PNG'; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = .1; print('OK scene', f'{time.time()-t0:.1f}s')
for s in J['shots']:
    t1 = time.time(); H = s['y1']-s['y0']; co.location = (0, -(s['y0']+s['y1'])/2, 20); r.resolution_y = round(J['px']*H/J['W']); r.filepath = s['out']
    if 'sweep' in s:
        for o in L+WD: o.hide_render = True
        n2 = f.node_tree.nodes; [setattr(m.inputs[4], 'default_value', 0) for _, m, _ in win]; f.node_tree.nodes['Map Range'].inputs[4].default_value = 0; a = math.radians(200-220*s['sweep']); k, m, _ = win[0]; k.inputs[1].default_value = Vector((math.cos(a)*.86, math.sin(a)*.86, .5)).normalized(); m.inputs[1].default_value = .90; m.inputs[2].default_value = .97; m.inputs[4].default_value = 4.5
    bpy.ops.render.render(write_still=True); print('OK', s['out'][-16:], f'{time.time()-t1:.1f}s', flush=True)
