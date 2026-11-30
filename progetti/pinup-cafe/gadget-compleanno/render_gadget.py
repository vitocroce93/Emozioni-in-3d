"""Rendering hamburger antistress. Uso: blender -b -P render_gadget.py -- <chiuso|esteso|coppia> out.png [campioni]"""
import bpy, sys, os, glob, math
from mathutils import Vector, Euler
argv = sys.argv[sys.argv.index("--") + 1:]
VISTA, OUT = argv[0], argv[1]; CAMP = int(argv[2]) if len(argv) > 2 else 64
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "parti")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = CAMP
sc.cycles.use_denoising = False; sc.cycles.filter_width = 1.8
sc.render.resolution_x, sc.render.resolution_y = (1500, 1000) if VISTA == "coppia" else (1100, 1100)
sc.view_settings.view_transform = "Filmic"; sc.view_settings.look = "Medium High Contrast"; sc.view_settings.exposure = -0.3
COL = {"pane": "#C27326", "carne": "#5A3420", "formaggio": "#F6C12C", "insalata": "#5DA93B", "pomodoro": "#D9372B"}
def rgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c] + [1]
def mat(n, hx, r=0.5):
    m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = rgb(hx); b.inputs["Roughness"].default_value = r; return m
def carica(stato, dx=0.0, rotz=0.0):
    e = bpy.data.objects.new(stato, None); bpy.context.collection.objects.link(e); e.scale = (0.01, 0.01, 0.01)
    for f in sorted(glob.glob(os.path.join(P, f"r_{stato}_*.stl"))):
        col = os.path.basename(f)[:-4].split("_")[-1]
        bpy.ops.wm.stl_import(filepath=f); o = bpy.context.selected_objects[0]
        o.data.materials.append(mat(col, COL[col])); bpy.context.view_layer.objects.active = o
        bpy.ops.object.shade_smooth(); o.data.use_auto_smooth = True; o.data.auto_smooth_angle = math.radians(30); o.parent = e
    e.location = (dx, 0, 0); e.rotation_euler = Euler((0, 0, math.radians(rotz)))
    return e
def luce(n, loc, en, s, c=(1, 1, 1)):
    l = bpy.data.lights.new(n, "AREA"); l.energy = en; l.size = s; l.color = c
    o = bpy.data.objects.new(n, l); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, 0.3)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = rgb("#F2ECE3"); w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
bpy.ops.mesh.primitive_plane_add(size=20); bpy.context.object.data.materials.append(mat("tavolo", "#EDE6DC", 0.8))
if VISTA == "chiuso": carica("chiuso", 0, 200)
elif VISTA == "esteso": carica("esteso", 0, 200)
elif VISTA == "sotto":
    e = carica("chiuso", 0, 0); e.rotation_euler = Euler((math.radians(180), 0, 0)); e.location = (0, 0, 0.55)
else:
    carica("chiuso", -0.75, 200); carica("esteso", 0.05, 200)
luce("key", (-1.6, -2.0, 2.4), 260, 1.6, (1, 0.95, 0.88)); luce("fill", (2.0, -1.2, 1.0), 100, 2.0, (0.9, 0.95, 1)); luce("rim", (0.5, 2.0, 2.0), 160, 1.5)
c = bpy.data.cameras.new("c"); c.lens = 60 if VISTA == "coppia" else 75
cam = bpy.data.objects.new("c", c); bpy.context.collection.objects.link(cam)
loc, tgt = {"chiuso": ((0.15, -2.3, 1.0), (0, 0, 0.25)), "esteso": ((0.6, -3.8, 1.4), (0.35, 0.3, 0.6)),
            "coppia": ((0.0, -4.6, 1.6), (0.05, 0.25, 0.55)), "sotto": ((0.0, -1.2, 2.2), (0, 0, 0.5))}[VISTA]
cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.camera = cam
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
