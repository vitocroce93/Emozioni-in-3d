"""Rendering ciondolo patatine: blender -b -P render_pc.py -- out.png [campioni]"""
import bpy, sys, os, glob, math
from mathutils import Vector, Euler
argv = sys.argv[sys.argv.index("--") + 1:]; OUT = argv[0]; CAMP = int(argv[1]) if len(argv) > 1 else 64
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "parti")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = CAMP
sc.cycles.use_denoising = False; sc.render.resolution_x, sc.render.resolution_y = 1200, 1100
sc.view_settings.view_transform = "Filmic"; sc.view_settings.look = "Medium High Contrast"; sc.view_settings.exposure = -0.4
def rgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c] + [1]
def mat(n, hx, r=0.42, met=0.0):
    m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = rgb(hx); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = met; return m
COL = {"rosso": "#C8202F", "bianco": "#F4F4F0", "patatina": "#F3B63A"}
for dx, rz in ((-0.2, 18), (0.2, 160)):
    e = bpy.data.objects.new("p", None); bpy.context.collection.objects.link(e); e.scale = (0.01, 0.01, 0.01)
    for f in sorted(glob.glob(os.path.join(P, "pc_*.stl"))):
        col = os.path.basename(f)[:-4].split("_")[-1]
        bpy.ops.wm.stl_import(filepath=f); o = bpy.context.selected_objects[0]
        o.data.materials.append(mat(col, COL[col])); bpy.context.view_layer.objects.active = o
        bpy.ops.object.shade_smooth(); o.data.use_auto_smooth = True; o.data.auto_smooth_angle = math.radians(30); o.parent = e
    e.location = (dx, 0, 0.02); e.rotation_euler = Euler((0, 0, math.radians(rz)))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.07, minor_radius=0.007, location=(dx, 0, 0.02 + 0.426 + 0.07), rotation=(math.radians(90), 0, math.radians(rz + 90)))
    bpy.context.object.data.materials.append(mat("metallo", "#C8C8CC", 0.25, 1.0))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = rgb("#F2ECE3"); w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
bpy.ops.mesh.primitive_plane_add(size=10); bpy.context.object.data.materials.append(mat("tavolo", "#EDE6DC", 0.8))
def luce(n, loc, en, s):
    l = bpy.data.lights.new(n, "AREA"); l.energy = en; l.size = s
    o = bpy.data.objects.new(n, l); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, 0.25)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
luce("k", (-0.9, -1.4, 1.2), 140, 1.0); luce("f", (1.2, -0.9, 0.6), 60, 1.2); luce("r", (0, 1.2, 1.2), 80, 1.0)
c = bpy.data.cameras.new("c"); c.lens = 60; cam = bpy.data.objects.new("c", c); bpy.context.collection.objects.link(cam)
cam.location = (0, -1.55, 0.55); cam.rotation_euler = (Vector((0, 0, 0.3)) - cam.location).to_track_quat("-Z", "Y").to_euler(); sc.camera = cam
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
