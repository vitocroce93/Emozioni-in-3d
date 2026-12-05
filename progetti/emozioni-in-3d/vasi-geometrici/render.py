"""blender -b -P render.py -- out.png [campioni] [colore] [vista: fronte|tre_quarti|alto] [stl: origami|spirale|stella|cristallo|origami_spirale] [rotazione z in gradi] [zoom]  - più stl/colori separati da virgola"""
import bpy, sys, os, math
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]; CAMP = int(argv[1]) if len(argv) > 1 else 64; COL = argv[2] if len(argv) > 2 else "#F3EFE9"
VISTA = argv[3] if len(argv) > 3 else "tre_quarti"
STL = argv[4] if len(argv) > 4 else "origami"
ROTZ = float(argv[5]) if len(argv) > 5 else 0.0
ZOOM = float(argv[6]) if len(argv) > 6 else 1.0
COLS = COL.split(",")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = CAMP
sc.cycles.use_denoising = False; sc.render.resolution_x, sc.render.resolution_y = (1600 if "," in STL else 1100), 1100
sc.view_settings.view_transform = "Filmic"; sc.view_settings.look = "Medium High Contrast"; sc.view_settings.exposure = -0.6
def rgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c] + [1]
def mat(n, hx, r):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = rgb(hx); b.inputs["Roughness"].default_value = r; return m
# più pezzi separati da virgola: messi in fila lungo X, centrati
oggetti = []
for n, nome in enumerate(STL.split(",")):
    bpy.ops.wm.stl_import(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), "parti", nome + ".stl"))
    o = bpy.context.selected_objects[0]
    o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    o.scale = (0.0075, 0.0075, 0.0075); o.rotation_euler = (0, 0, math.radians(ROTZ))
    o.data.materials.append(mat("pla%d" % n, COLS[n % len(COLS)], 0.42)); oggetti.append(o)
bpy.context.view_layer.update()
larg = [max(v[0] for v in o.bound_box) * 0.0075 * 2 for o in oggetti]
x = -(sum(larg) + 0.12 * (len(larg) - 1)) / 2
for o, l in zip(oggetti, larg):
    o.location.x = x + l / 2; x += l + 0.12
# coprivasi: aggiungo la piantina grassa e il terriccio, nella stessa posizione del vaso
for o, nome in zip(oggetti, STL.split(",")):
    tipo = "fioriera_mini" if nome.startswith("fioriera_mini") else ("fioriera" if nome.startswith("fioriera") else None)
    if not tipo:
        continue
    for parte, colore, rug in (("pianta", "#8DB39B", 0.55), ("terra", "#4A3A2E", 0.95)):
        bpy.ops.wm.stl_import(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), "parti", f"{parte}_{tipo}.stl"))
        p = bpy.context.selected_objects[0]
        if parte == "pianta":
            p.data.polygons.foreach_set("use_smooth", [True] * len(p.data.polygons))
        p.scale = o.scale; p.rotation_euler = o.rotation_euler; p.location = o.location
        p.data.materials.append(mat(parte + nome, colore, rug))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = rgb("#E8DCCB"); w.node_tree.nodes["Background"].inputs[1].default_value = 0.25
bpy.ops.mesh.primitive_plane_add(size=20); bpy.context.object.data.materials.append(mat("tavolo", "#DCCBB4", 0.7))
bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 3, 0), rotation=(math.radians(90), 0, 0)); bpy.context.object.data.materials.append(mat("fondo", "#E6D9C6", 0.9))
def luce(n, loc, en, s):
    l = bpy.data.lights.new(n, "AREA"); l.energy = en; l.size = s
    ob = bpy.data.objects.new(n, l); bpy.context.collection.objects.link(ob); ob.location = loc
    ob.rotation_euler = (Vector((0, 0, 0.3)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
sole = bpy.data.lights.new("sole", "SUN"); sole.energy = 3.2; sole.angle = math.radians(3)
so = bpy.data.objects.new("sole", sole); bpy.context.collection.objects.link(so); so.rotation_euler = (math.radians(55), 0, math.radians(-62))
luce("k", (-1.8, -1.2, 1.6), 90, 0.5); luce("f", (1.6, -1.6, 0.4), 45, 1.6); luce("r", (0.6, 1.6, 1.8), 140, 0.8)
c = bpy.data.cameras.new("c"); c.lens = 60; cam = bpy.data.objects.new("c", c); bpy.context.collection.objects.link(cam)
loc = {"fronte": (0.0, -3.4, 0.8), "tre_quarti": (1.8, -2.9, 1.3), "alto": (0.4, -1.8, 2.9)}[VISTA]
loc = tuple(c * ZOOM for c in loc)
cam.location = loc; cam.rotation_euler = (Vector((0, 0, 0.42 * min(ZOOM, 1.0))) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.camera = cam
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
