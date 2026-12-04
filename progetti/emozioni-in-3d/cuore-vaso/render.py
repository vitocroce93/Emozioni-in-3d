"""blender -b -P render.py -- out.png [campioni] [colore] [vista: fronte|tre_quarti|alto]"""
import bpy, sys, os, math
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]; CAMP = int(argv[1]) if len(argv) > 1 else 64; COL = argv[2] if len(argv) > 2 else "#F3EFE9"
VISTA = argv[3] if len(argv) > 3 else "tre_quarti"
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "parti", "cuore_vaso.stl")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = CAMP
sc.cycles.use_denoising = False; sc.render.resolution_x, sc.render.resolution_y = 1100, 1100
sc.view_settings.view_transform = "Filmic"; sc.view_settings.look = "Medium High Contrast"; sc.view_settings.exposure = -0.6
def rgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c] + [1]
def mat(n, hx, r):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = rgb(hx); b.inputs["Roughness"].default_value = r; return m
bpy.ops.wm.stl_import(filepath=P); o = bpy.context.selected_objects[0]
o.scale = (0.01, 0.01, 0.01); o.data.materials.append(mat("pla", COL, 0.42))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = rgb("#E8DCCB"); w.node_tree.nodes["Background"].inputs[1].default_value = 0.45
bpy.ops.mesh.primitive_plane_add(size=20); bpy.context.object.data.materials.append(mat("tavolo", "#DCCBB4", 0.7))
bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 3, 0), rotation=(math.radians(90), 0, 0)); bpy.context.object.data.materials.append(mat("fondo", "#E6D9C6", 0.9))
def luce(n, loc, en, s):
    l = bpy.data.lights.new(n, "AREA"); l.energy = en; l.size = s
    ob = bpy.data.objects.new(n, l); bpy.context.collection.objects.link(ob); ob.location = loc
    ob.rotation_euler = (Vector((0, 0, 0.3)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
luce("k", (-1.4, -1.8, 1.8), 260, 1.4); luce("f", (1.6, -1.2, 0.6), 90, 1.8); luce("r", (0.3, 1.6, 1.6), 140, 1.4)
c = bpy.data.cameras.new("c"); c.lens = 60; cam = bpy.data.objects.new("c", c); bpy.context.collection.objects.link(cam)
loc = {"fronte": (0.0, -2.6, 0.55), "tre_quarti": (1.3, -2.2, 0.9), "alto": (0.3, -1.3, 2.2)}[VISTA]
cam.location = loc; cam.rotation_euler = (Vector((0, 0, 0.3)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.camera = cam
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
