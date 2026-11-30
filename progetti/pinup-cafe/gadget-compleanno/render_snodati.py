"""Rendering flexi. Uso: blender -b -P render_snodati.py -- <pesce|polpo> <dritto|piegato|coppia> out.png [campioni]"""
import bpy, sys, os, glob, math
from mathutils import Vector, Euler
argv = sys.argv[sys.argv.index("--") + 1:]
CHI, POSA, OUT = argv[0], argv[1], argv[2]; CAMP = int(argv[3]) if len(argv) > 3 else 64
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "parti")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = CAMP
sc.cycles.use_denoising = False; sc.cycles.filter_width = 1.8
sc.render.resolution_x, sc.render.resolution_y = (1600, 900) if POSA == "coppia" else (1100, 1100)
sc.view_settings.view_transform = "Filmic"; sc.view_settings.look = "Medium High Contrast"; sc.view_settings.exposure = -0.3
COL = {"azzurro": "#2E8FD0", "arancio": "#E8742A", "bianco": "#F4F4F0", "nero": "#202020", "verde": "#3FA34D",
       "viola": "#7B3FC4", "pane": "#D9A04E", "wurstel": "#B4472E", "senape": "#F2C230"}
LARGHI = {"serpente": 1.0, "drago": 1.1, "hotdog": 0.8, "serpentetondo": 0.85, "hotdogtondo": 0.75}
ELEV = {"serpentetondo": 0.75, "hotdogtondo": 0.75}
def rgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c] + [1]
def mat(n, hx, r=0.45):
    m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = rgb(hx); b.inputs["Roughness"].default_value = r; return m
def carica(posa, dx, rz):
    e = bpy.data.objects.new(posa, None); bpy.context.collection.objects.link(e); e.scale = (0.01, 0.01, 0.01)
    for f in sorted(glob.glob(os.path.join(P, f"posa_{CHI}_{posa}_*.stl"))):
        col = os.path.basename(f)[:-4].split("_")[-1]
        bpy.ops.wm.stl_import(filepath=f); o = bpy.context.selected_objects[0]
        o.data.materials.append(mat(col, COL[col])); bpy.context.view_layer.objects.active = o
        bpy.ops.object.shade_smooth(); o.data.use_auto_smooth = True; o.data.auto_smooth_angle = math.radians(30); o.parent = e
    e.location = (dx, 0, 0); e.rotation_euler = Euler((0, 0, math.radians(rz)))
def luce(n, loc, en, s, c=(1, 1, 1)):
    l = bpy.data.lights.new(n, "AREA"); l.energy = en; l.size = s; l.color = c
    o = bpy.data.objects.new(n, l); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = rgb("#F2ECE3"); w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
bpy.ops.mesh.primitive_plane_add(size=20); bpy.context.object.data.materials.append(mat("tavolo", "#EDE6DC", 0.8))
if POSA == "coppia":
    k = LARGHI.get(CHI, 0.62)
    if CHI in LARGHI:
        carica("dritto", 0, 0); bpy.data.objects["dritto"].location = (0, 0.32 * k + 0.05, 0)
        carica("piegato", 0, 0); bpy.data.objects["piegato"].location = (0, -0.32 * k - 0.05, 0)
        dist = 2.6 * k + 0.9
    else:
        carica("dritto", -0.62, 0); carica("piegato", 0.62, 0); dist = 3.0
else:
    carica(POSA, 0, 0); dist = 1.9
luce("key", (-1.4, -1.8, 2.6), 260, 1.6, (1, 0.95, 0.88)); luce("fill", (1.8, -1.0, 1.4), 90, 2.0, (0.9, 0.95, 1)); luce("rim", (0.4, 1.8, 2.0), 140, 1.5)
c = bpy.data.cameras.new("c"); c.lens = 50
cam = bpy.data.objects.new("c", c); bpy.context.collection.objects.link(cam)
e_ = ELEV.get(CHI, 0.55); cam.location = (0, -dist * e_ * 1.25, dist * (1.0 if e_ == 0.55 else 0.8)); cam.rotation_euler = (Vector((0, 0, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler(); sc.camera = cam
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
