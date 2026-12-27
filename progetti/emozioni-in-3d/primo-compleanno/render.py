"""blender -b -P render.py -- out.png scena1.json[,scena2.json...] [campioni] [vista: tre_quarti|fronte|alto] [rotz] [zoom] [larghezza]
Ogni scena è la lista delle parti (stl, colore) che genera.py scrive in parti/<oggetto>_scena.json.
Più scene separate da virgola: messe in fila lungo X. L'inquadratura si adatta da sola."""
import bpy, sys, os, math, json
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]
OUT, SCENE = argv[0], argv[1].split(",")
CAMP = int(argv[2]) if len(argv) > 2 else 64
VISTA = argv[3] if len(argv) > 3 else "tre_quarti"
ROTZ = float(argv[4]) if len(argv) > 4 else -25.0
ZOOM = float(argv[5]) if len(argv) > 5 else 1.0
LARG = int(argv[6]) if len(argv) > 6 else 1200
ANCORE = argv[7] if len(argv) > 7 else ""      # json {nome: {"punti": [[x,y,z] in mm]}}: li proietta e scrive OUT.json
ACCESO = [c.upper() for c in os.environ.get("ACCESO", "").split(",") if c]   # es. ACCESO="#F07A1E": luce spenta, quelle parti brillano
S = 0.01                                     # 1 mm = 0,01 unità
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = CAMP
sc.cycles.use_denoising = False
sc.render.resolution_x, sc.render.resolution_y = LARG, int(os.environ.get("ALTEZZA", 1000))
sc.view_settings.view_transform = "Filmic"; sc.view_settings.look = "Medium High Contrast"; sc.view_settings.exposure = -0.5

def rgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c] + [1]
MAT = {}
def mat(hx, r=0.45):
    if (hx, r) not in MAT:
        m = bpy.data.materials.new(hx); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = rgb(hx); b.inputs["Roughness"].default_value = r
        MAT[(hx, r)] = m
    return MAT[(hx, r)]

gruppi = []
for f in SCENE:
    parti = json.load(open(f))
    vuoto = bpy.data.objects.new("g", None); bpy.context.collection.objects.link(vuoto)
    for p in parti:
        bpy.ops.wm.stl_import(filepath=p["stl"])
        o = bpy.context.selected_objects[0]
        o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
        o.data.use_auto_smooth = True; o.data.auto_smooth_angle = math.radians(32)
        if os.environ.get("NORMALI_PESATE"):           # evita le righe scure sulle facce lunghe e sottili
            wn = o.modifiers.new("wn", "WEIGHTED_NORMAL"); wn.keep_sharp = True; wn.weight = 100
        o.data.materials.append(mat(p["colore"], 0.55 if p["colore"].upper() == "#2A2426" else 0.42))
        if p.get("metallo"):                          # monete e oggetti metallici
            o.data.materials.clear(); mm = bpy.data.materials.new("met" + p["colore"]); mm.use_nodes = True
            bb = mm.node_tree.nodes["Principled BSDF"]; bb.inputs["Base Color"].default_value = rgb(p["colore"])
            bb.inputs["Metallic"].default_value = 1.0; bb.inputs["Roughness"].default_value = 0.3
            o.data.materials.append(mm)
        if p["colore"].upper() in ACCESO:            # parti che fanno luce (lampade)
            b = o.data.materials[-1].node_tree.nodes["Principled BSDF"]
            b.inputs["Emission Color" if "Emission Color" in b.inputs else "Emission"].default_value = rgb(p["colore"])
            b.inputs["Emission Strength"].default_value = 6.0
        o.parent = vuoto
    vuoto.scale = (S, S, S); vuoto.rotation_euler = (0, 0, math.radians(ROTZ))
    gruppi.append(vuoto)
bpy.context.view_layer.update()

def ingombro(g):
    pts = [o.matrix_world @ Vector(c) for o in g.children for c in o.bound_box]
    return [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]
# in fila lungo X, appoggiati a z=0
x = 0.0
for g in gruppi:
    lo, hi = ingombro(g)
    g.location.x += x - lo[0]; g.location.y -= (lo[1] + hi[1]) / 2; g.location.z -= lo[2]
    x += (hi[0] - lo[0]) + 0.10
    bpy.context.view_layer.update()
for g in gruppi:
    g.location.x -= (x - 0.10) / 2
bpy.context.view_layer.update()
lo = [min(ingombro(g)[0][i] for g in gruppi) for i in range(3)]
hi = [max(ingombro(g)[1][i] for g in gruppi) for i in range(3)]
centro = Vector([(lo[i] + hi[i]) / 2 for i in range(3)])
dim = max(hi[0] - lo[0], (hi[2] - lo[2]) * LARG / 1000, (hi[1] - lo[1]))

w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = rgb("#F3E6E4"); w.node_tree.nodes["Background"].inputs[1].default_value = 0.35
bpy.ops.mesh.primitive_plane_add(size=40); bpy.context.object.data.materials.append(mat("#F1DCD8", 0.75))
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 4, 0), rotation=(math.radians(90), 0, 0)); bpy.context.object.data.materials.append(mat("#F6E9E6", 0.9))
def luce(n, loc, en, s):
    l = bpy.data.lights.new(n, "AREA"); l.energy = en; l.size = s
    ob = bpy.data.objects.new(n, l); bpy.context.collection.objects.link(ob); ob.location = Vector(loc) * max(dim, 0.5) * 2
    ob.rotation_euler = (centro - ob.location).to_track_quat("-Z", "Y").to_euler()
    l.energy = en * max(dim, 0.5) ** 2 * 4
sole = bpy.data.lights.new("sole", "SUN"); sole.energy = 2.6; sole.angle = math.radians(6)
so = bpy.data.objects.new("sole", sole); bpy.context.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(-55))
luce("k", (-1.6, -1.4, 1.5), 60, 0.6); luce("f", (1.6, -1.6, 0.5), 30, 1.6); luce("r", (0.5, 1.5, 1.8), 80, 0.8)
c = bpy.data.cameras.new("c"); c.lens = 70; cam = bpy.data.objects.new("c", c); bpy.context.collection.objects.link(cam)
dirz = {"fronte": Vector((0.0, -1.0, 0.18)), "tre_quarti": Vector((0.45, -1.0, 0.42)), "alto": Vector((0.2, -0.8, 1.2)), "tre_quarti_alto": Vector((0.5, -1.0, 0.85))}[VISTA].normalized()
dist = dim * 2.45 / ZOOM
cam.location = centro + dirz * dist
cam.rotation_euler = (centro - cam.location).to_track_quat("-Z", "Y").to_euler(); sc.camera = cam
if ANCORE:
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    mw = gruppi[0].matrix_world
    out = {}
    for k, v in json.load(open(ANCORE)).items():
        out[k] = {kk: [[round(c.x, 4), round(1 - c.y, 4)] for c in (world_to_camera_view(sc, cam, mw @ Vector(p)) for p in pts)]
                  for kk, pts in v.items() if isinstance(pts, list)}
    json.dump(out, open(os.path.splitext(OUT)[0] + ".json", "w"))
if ACCESO:
    w.node_tree.nodes["Background"].inputs[0].default_value = rgb("#120E16"); w.node_tree.nodes["Background"].inputs[1].default_value = 0.4
    for ob in bpy.data.objects:
        if ob.type == "LIGHT":
            ob.data.energy *= 0.04
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
