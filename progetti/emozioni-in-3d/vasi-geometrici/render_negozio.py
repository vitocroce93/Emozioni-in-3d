"""Foto per il negozio: oggetto COLORATO su sfondo trasparente con ombra a terra (shadow catcher).
blender -b -P render_negozio.py -- out.png file.stl vista rotz zoom campioni pianta(-|fioriera|fioriera_mini) #colore
Per i mini stampa anche dove cade il centro del pannello nell'immagine (PANNELLO x y in frazioni)."""
import bpy, sys, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index("--") + 1:]
OUT, STL, VISTA, ROTZ, ZOOM = a[0], a[1], a[2], float(a[3]), float(a[4])
CAMP = int(a[5]) if len(a) > 5 else 32
PIANTA = a[6] if len(a) > 6 else ""     # fioriera | fioriera_mini: aggiunge piantina e terra
STRATO = "tutto"
if PIANTA == "-": PIANTA = ""
HEX = a[7].lstrip("#")
COL = [((int(HEX[i:i+2], 16) / 255 + 0.055) / 1.055) ** 2.4 for i in (0, 2, 4)] + [1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = CAMP
sc.cycles.use_denoising = False; sc.render.resolution_x = sc.render.resolution_y = 800
sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "Filmic"; sc.view_settings.look = "Medium High Contrast"; sc.view_settings.exposure = -0.75
bpy.ops.wm.stl_import(filepath=STL); o = bpy.context.selected_objects[0]
o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
o.scale = (0.0075,) * 3; o.rotation_euler = (0, 0, math.radians(ROTZ))
m = bpy.data.materials.new("b"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = COL; b.inputs["Roughness"].default_value = 0.55
o.data.materials.append(m)
if PIANTA:
    import os
    cart = os.path.join(os.path.dirname(os.path.abspath(__file__)), "parti")
    for parte, col, rug in (("pianta", (0.27, 0.45, 0.33, 1), 0.6), ("terra", (0.07, 0.045, 0.03, 1), 0.95)):
        bpy.ops.wm.stl_import(filepath=os.path.join(cart, f"{parte}_{PIANTA}.stl")); p = bpy.context.selected_objects[0]
        p.scale = o.scale; p.rotation_euler = o.rotation_euler
        if parte == "pianta":
            p.data.polygons.foreach_set("use_smooth", [True] * len(p.data.polygons))
        mm = bpy.data.materials.new(parte); mm.use_nodes = True; bb = mm.node_tree.nodes["Principled BSDF"]
        bb.inputs["Base Color"].default_value = col; bb.inputs["Roughness"].default_value = rug; p.data.materials.append(mm)
        if STRATO == "vaso":
            p.is_holdout = True        # nel livello del vaso la pianta non c'è, ma copre il vaso dietro di lei
    if STRATO == "pianta":
        o.is_holdout = True            # nel livello della pianta il vaso è un buco trasparente
bpy.context.view_layer.update()
zmin = min((o.matrix_world @ Vector(v)).z for v in o.bound_box)
bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, zmin)); bpy.context.object.is_shadow_catcher = True
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.2
sole = bpy.data.lights.new("s", "SUN"); sole.energy = 1.6; sole.angle = math.radians(30)
so = bpy.data.objects.new("s", sole); sc.collection.objects.link(so); so.rotation_euler = (math.radians(35), 0, math.radians(-40))
def luce(n, loc, en, s):
    l = bpy.data.lights.new(n, "AREA"); l.energy = en; l.size = s
    ob = bpy.data.objects.new(n, l); sc.collection.objects.link(ob); ob.location = loc
    ob.rotation_euler = (Vector((0, 0, 0.3)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
luce("k", (-1.8, -1.2, 1.6), 90, 0.5); luce("f", (1.6, -1.6, 0.4), 60, 1.6); luce("r", (0.6, 1.6, 1.8), 140, 0.8)
c = bpy.data.cameras.new("c"); c.lens = 60; cam = bpy.data.objects.new("c", c); sc.collection.objects.link(cam)
loc = {"fronte": (0.0, -3.4, 0.8), "tre_quarti": (1.8, -2.9, 1.3)}[VISTA]
loc = tuple(v * ZOOM for v in loc)
cam.location = loc; cam.rotation_euler = (Vector((0, 0, 0.42 * min(ZOOM, 1.0))) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.camera = cam
bpy.context.view_layer.update()
ys = [(o.matrix_world @ Vector(v)).y for v in o.bound_box]; zs = [(o.matrix_world @ Vector(v)).z for v in o.bound_box]
p = world_to_camera_view(sc, cam, Vector((0, min(ys), (min(zs) + max(zs)) / 2)))
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
