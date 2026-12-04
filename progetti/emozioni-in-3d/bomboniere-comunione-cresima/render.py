"""Rendering prodotto: blender -b -P render.py -- <modello|gruppo> out.png [campioni] [colore_rilievo]"""
import bpy, sys, os, math
from mathutils import Vector, Euler
argv = sys.argv[sys.argv.index("--") + 1:]
CHI, OUT = argv[0], argv[1]; CAMP = int(argv[2]) if len(argv) > 2 else 64
RIL = argv[3] if len(argv) > 3 else "#C9A24A"
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "parti")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = CAMP
sc.cycles.use_denoising = False; sc.cycles.filter_width = 1.6
sc.render.resolution_x, sc.render.resolution_y = (1800, 900) if CHI == "gruppo" else (1000, 1000)
sc.view_settings.view_transform = "Filmic"; sc.view_settings.look = "Medium High Contrast"; sc.view_settings.exposure = -0.9
def rgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c] + [1]
def mat(n, hx, r, met=0.0):
    m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = rgb(hx); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = met
    return m
def pezzo(k, x, z, rz):
    e = bpy.data.objects.new(k, None); bpy.context.collection.objects.link(e); e.scale = (0.01, 0.01, 0.01)
    for parte, m in (("base", mat("bianco", "#F6F4EF", 0.45)), ("rilievo", mat("ril", RIL, 0.3, 0.75))):
        bpy.ops.wm.stl_import(filepath=os.path.join(P, f"{k}_{parte}.stl")); o = bpy.context.selected_objects[0]
        o.data.materials.append(m); bpy.context.view_layer.objects.active = o
        bpy.ops.object.shade_smooth(); o.data.use_auto_smooth = True; o.data.auto_smooth_angle = math.radians(30); o.parent = e
    e.rotation_euler = Euler((math.radians(78), 0, math.radians(rz))); e.location = (x, 0, 0)
    bpy.context.view_layer.update()
    zmin = min((o.matrix_world @ Vector(c)).z for o in e.children for c in o.bound_box)
    xs = [(o.matrix_world @ Vector(c)).x for o in e.children for c in o.bound_box]
    e.location = (x - (min(xs) + max(xs)) / 2 + x, 0, -zmin + z)
    return e
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = rgb("#E8DCCB"); w.node_tree.nodes["Background"].inputs[1].default_value = 0.45
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0)); bpy.context.object.data.materials.append(mat("tavolo", "#E2D3BF", 0.7))
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 3, 0), rotation=(math.radians(90), 0, 0)); bpy.context.object.data.materials.append(mat("fondo", "#E9DECF", 0.9))
if CHI == "gruppo":
    disp = [("colomba", -1.75, 8), ("calice", -1.07, 4), ("cuore", -0.37, -3), ("albero", 0.35, 3), ("croce", 1.03, -4), ("fiore", 1.7, -8)]
    for k, x, rz in disp: pezzo(k, x, 0.0, rz)
    cam_loc, tgt, lens = (0.0, -4.3, 1.35), (0, 0, 0.33), 37
else:
    pezzo(CHI, 0, 0.0, -8)
    cam_loc, tgt, lens = (0.3, -2.1, 0.8), (0, 0, 0.36), 60
def luce(n, loc, en, s, c=(1, 1, 1)):
    l = bpy.data.lights.new(n, "AREA"); l.energy = en; l.size = s; l.color = c
    o = bpy.data.objects.new(n, l); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, 0.35)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
k = 3.0 if CHI == "gruppo" else 1.0
luce("key", (-1.5, -2.2, 2.2), 220 * k, 2.0, (1, 0.96, 0.9)); luce("fill", (2.0, -1.8, 0.8), 90 * k, 2.5, (0.92, 0.95, 1)); luce("rim", (0.5, 2.0, 2.0), 120 * k, 2.0)
c = bpy.data.cameras.new("c"); c.lens = lens; cam = bpy.data.objects.new("c", c); bpy.context.collection.objects.link(cam)
cam.location = cam_loc; cam.rotation_euler = (Vector(tgt) - Vector(cam_loc)).to_track_quat("-Z", "Y").to_euler(); sc.camera = cam
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
