"""Rendering portachiavi polpo: blender -b -P render_pk.py -- out.png [campioni]"""
import bpy, sys, os, glob, math
from mathutils import Vector, Euler
argv = sys.argv[sys.argv.index("--") + 1:]; OUT = argv[0]; CAMP = int(argv[1]) if len(argv) > 1 else 64
PREF = argv[2] if len(argv) > 2 else "pkposa"
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "parti")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = CAMP
sc.cycles.use_denoising = False; sc.render.resolution_x, sc.render.resolution_y = 1400, 1000
sc.view_settings.view_transform = "Filmic"; sc.view_settings.look = "Medium High Contrast"
def rgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c] + [1]
def mat(n, hx, r=0.4, met=0.0):
    m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = rgb(hx); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = met; return m
TINTE = [("#F5C518", -0.42), ("#8A3FD1", 0.0), ("#1FAF8E", 0.42)] if PREF == "pkposa" else [("#E86A7A", -0.42), ("#F08A3C", 0.0), ("#5B8FE0", 0.42)]
ALTEZZA = 0.60 if PREF == "pkposa" else 0.89
for tinta, dx in TINTE:
    e = bpy.data.objects.new("p", None); bpy.context.collection.objects.link(e); e.scale = (0.01, 0.01, 0.01)
    for f in sorted(glob.glob(os.path.join(P, PREF + "_*.stl"))):
        col = os.path.basename(f)[:-4].split("_")[-1]
        bpy.ops.wm.stl_import(filepath=f); o = bpy.context.selected_objects[0]
        hx = {"arancio": tinta, "rosa": tinta, "bianco": "#F4F4F0", "nero": "#151515"}[col]
        o.data.materials.append(mat(col + tinta, hx)); bpy.context.view_layer.objects.active = o
        bpy.ops.object.shade_smooth(); o.data.use_auto_smooth = True; o.data.auto_smooth_angle = math.radians(35); o.parent = e
    e.location = (dx, 0, 0.12); e.rotation_euler = Euler((0, 0, math.radians(dx * 40)))
    # anello portachiavi
    bpy.ops.mesh.primitive_torus_add(major_radius=0.06, minor_radius=0.008, location=(dx, 0, 0.12 + ALTEZZA), rotation=(math.radians(90), 0, math.radians(dx * 40)))
    bpy.context.object.data.materials.append(mat("metallo", "#C8C8CC", 0.25, 1.0))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = rgb("#151515"); w.node_tree.nodes["Background"].inputs[1].default_value = 0.4
def luce(n, loc, en, s):
    l = bpy.data.lights.new(n, "AREA"); l.energy = en; l.size = s
    o = bpy.data.objects.new(n, l); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, 0.4)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
luce("k", (-1.2, -1.8, 1.6), 220, 1.2); luce("f", (1.5, -1.2, 0.8), 90, 1.5); luce("r", (0, 1.5, 1.5), 120, 1.2)
c = bpy.data.cameras.new("c"); c.lens = 60; cam = bpy.data.objects.new("c", c); bpy.context.collection.objects.link(cam)
Z_T = 0.42 if PREF == "pkposa" else 0.58
cam.location = (0, -2.2 if PREF == "pkposa" else 2.9 * -1, 0.55 if PREF == "pkposa" else 0.75); cam.rotation_euler = (Vector((0, 0, Z_T)) - cam.location).to_track_quat("-Z", "Y").to_euler(); sc.camera = cam
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
