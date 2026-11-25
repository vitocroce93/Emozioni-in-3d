"""Rendering del puntale. Uso: blender -b -P render_puntale.py -- <albero|fronte|retro|esploso> out.png [campioni]"""
import bpy, sys, os, json, math, random
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index("--") + 1:]
VISTA, OUT = argv[0], argv[1]
CAMP = int(argv[2]) if len(argv) > 2 else 64
QUI = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(QUI, "parti")
info = json.load(open(os.path.join(P, "info.json")))
S = 0.01  # mm -> unità

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = CAMP
sc.cycles.use_denoising = False; sc.cycles.max_bounces = 6; sc.cycles.filter_width = 1.8
sc.render.resolution_x, sc.render.resolution_y = (1100, 1400) if VISTA == "albero" else (1200, 1200)
sc.view_settings.view_transform = "Filmic"; sc.view_settings.look = "Medium High Contrast"

def rgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c] + [1]

def mat(nome, hexc, rough=0.42, metal=0.0):
    m = bpy.data.materials.get(nome)
    if m: return m
    m = bpy.data.materials.new(nome); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = rgb(hexc); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m

COL = {"bianco": "#F4F4F0", "grigio": "#62665F", "rosso": "#962837", "blu": "#28506E", "catenella": "#62665F"}

def importa(fn, colore, parent):
    bpy.ops.wm.stl_import(filepath=os.path.join(P, fn))
    o = bpy.context.selected_objects[0]
    o.data.materials.append(mat(colore, COL[colore]))
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.shade_smooth(); o.data.use_auto_smooth = True; o.data.auto_smooth_angle = math.radians(35)
    o.parent = parent
    return o

def vuoto(nome):
    e = bpy.data.objects.new(nome, None); bpy.context.collection.objects.link(e); return e

def meta(nome, parent):
    e = vuoto(nome); e.parent = parent
    for c in ("bianco", "grigio", "rosso", "blu"):
        f = f"{nome}_{c}.stl"
        if os.path.exists(os.path.join(P, f)): importa(f, c, e)
    return e

h = info["spessore_meta"]; yo = info["occhiello_y"]
TUBO, INT_L, INT_W = 1.6, 20.0, 8.0
rr = INT_W / 2 + TUBO

def anello(parent, loc, rot):
    # anello = primo anello della catenella isolato: lo ricostruisco da catenella.stl separando le parti
    o = bpy.data.objects["_anello_base"].copy(); o.data = bpy.data.objects["_anello_base"].data
    bpy.context.collection.objects.link(o); o.parent = parent; o.hide_render = False
    o.location = Vector(loc) ; o.rotation_euler = Euler(rot)
    return o

def prepara_anello_base():
    import bmesh
    bpy.ops.wm.stl_import(filepath=os.path.join(P, "catenella.stl"))
    o = bpy.context.selected_objects[0]
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.separate(type="LOOSE"); bpy.ops.object.mode_set(mode="OBJECT")
    parts = sorted(bpy.context.selected_objects, key=lambda x: min((x.matrix_world @ Vector(c)).x for c in x.bound_box))
    base = parts[0]
    for p in parts[1:]: bpy.data.objects.remove(p)
    # riporta l'anello piatto (era inclinato di 45 gradi) e centrato
    bpy.context.view_layer.objects.active = base
    bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")
    base.location = (0, 0, 0); base.rotation_euler = (math.radians(-45), 0, 0)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=False)
    base.data.materials.clear(); base.data.materials.append(mat("catenella", COL["catenella"], 0.35))
    bpy.ops.object.shade_smooth(); base.data.use_auto_smooth = True
    base.name = "_anello_base"; base.hide_render = True
    return base

def medaglione_assemblato(radice):
    m = vuoto("medaglione"); m.parent = radice
    f = meta("medaglione_fronte", m)
    r = meta("medaglione_retro", m)
    r.rotation_euler = Euler((0, math.radians(180), 0)); r.location = (0, 0, 2 * h)   # capovolto sul fronte
    # catenella: anello 0 nell'occhiello (piano del medaglione), poi alternati
    y = yo + rr
    anello(m, (0, y, h), (0, 0, 0))
    yc = y
    for i in range(1, 4):
        yc += 14.6
        if i % 2: anello(m, (0, yc, h), (math.radians(90), 0, math.radians(90)))   # piano YZ, asse lungo Y
        else:     anello(m, (0, yc, h), (0, 0, math.radians(90)))
    return m, yc + INT_L / 2 + TUBO

def luce(nome, loc, e, size, col=(1, 1, 1)):
    l = bpy.data.lights.new(nome, "AREA"); l.energy = e; l.size = size; l.color = col
    o = bpy.data.objects.new(nome, l); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

def camera(loc, tgt, lens):
    c = bpy.data.cameras.new("c"); c.lens = lens
    o = bpy.data.objects.new("c", c); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.camera = o; return o

def mondo(hexc, f):
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = rgb(hexc); w.node_tree.nodes["Background"].inputs[1].default_value = f

def sfondo(hexc, y=3.0):
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, y, 0), rotation=(math.radians(90), 0, 0))
    bpy.context.object.data.materials.append(mat("sf" + hexc, hexc, 0.9))

prepara_anello_base()
radice = vuoto("radice"); radice.scale = (S, S, S)

if VISTA == "albero":
    med, ytop = medaglione_assemblato(radice)
    radice.rotation_euler = Euler((math.radians(90), 0, math.radians(-12)))   # appeso verticale
    radice.location = (0, 0, -0.9)
    bpy.context.view_layer.update()
    top = radice.matrix_world @ Vector((0, ytop, h))
    # punta dell'albero curva (tubo che si assottiglia) che finisce sopra la catenella
    cu = bpy.data.curves.new("punta", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1.0; cu.bevel_resolution = 6
    sp = cu.splines.new("NURBS")
    tx, tz = top.x, top.z
    pts = [(tx - 1.75, 0.25, tz - 4.6, 0.36), (tx - 1.70, 0.20, tz - 2.4, 0.26), (tx - 1.55, 0.15, tz - 0.7, 0.16),
           (tx - 1.20, 0.10, tz + 0.35, 0.09), (tx - 0.60, 0.05, tz + 0.65, 0.06), (tx - 0.12, 0.0, tz + 0.40, 0.04),
           (tx, 0.0, tz + 0.03, 0.03)]
    sp.points.add(len(pts) - 1)
    for p, (x, y, z, r) in zip(sp.points, pts): p.co = (x, y, z, 1); p.radius = r
    sp.use_endpoint_u = True; sp.order_u = 4
    ob = bpy.data.objects.new("punta", cu); bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat("abete", "#1F5A34", 0.75))
    # aghi: tanti piccoli coni verdi lungo la punta
    random.seed(5)
    for i in range(260):
        t = random.random(); sp_pts = pts
        k = t * (len(sp_pts) - 1); i0 = int(k); f = k - i0; i1 = min(i0 + 1, len(sp_pts) - 1)
        x = sp_pts[i0][0] * (1 - f) + sp_pts[i1][0] * f; y = sp_pts[i0][1] * (1 - f) + sp_pts[i1][1] * f
        z = sp_pts[i0][2] * (1 - f) + sp_pts[i1][2] * f; r = sp_pts[i0][3] * (1 - f) + sp_pts[i1][3] * f
        a = random.uniform(0, 2 * math.pi); L = r * 1.6 + 0.05
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.018 + r * 0.05, depth=L,
                                        location=(x + math.cos(a) * r * 0.9, y + math.sin(a) * r * 0.9, z),
                                        rotation=(random.uniform(0.6, 1.4) * (1 if math.sin(a) > 0 else -1), random.uniform(-0.6, 0.6), a))
        bpy.context.object.data.materials.append(mat("aghi", "#2A6B3F", 0.7))
    # lucine
    for i in range(28):
        t = random.uniform(0.0, 0.85); k = t * (len(pts) - 1); i0 = int(k); f = k - i0; i1 = i0 + 1
        x = pts[i0][0] * (1 - f) + pts[i1][0] * f; z = pts[i0][2] * (1 - f) + pts[i1][2] * f; r = pts[i0][3] * (1 - f) + pts[i1][3] * f
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.025, location=(x + random.uniform(-1, 1) * r, -r - 0.05, z))
        m = bpy.data.materials.new(f"l{i}"); m.use_nodes = True; n = m.node_tree.nodes; e = n.new("ShaderNodeEmission")
        e.inputs[0].default_value = rgb("#FFD27A"); e.inputs[1].default_value = 25
        m.node_tree.links.new(e.outputs[0], n["Material Output"].inputs[0]); bpy.context.object.data.materials.append(m)
    mondo("#0E2A1C", 0.35); sfondo("#123524", 4.0)
    luce("key", (-2.0, -3.0, 2.0), 520, 2.5, (1, 0.93, 0.82)); luce("fill", (2.5, -2.4, -0.5), 200, 3.0, (0.85, 0.92, 1)); luce("rim", (0.5, 2.0, 2.0), 220, 2.0)
    camera((-0.2, -7.4, 0.2), (-0.45, 0, -0.1), 50)
else:
    if VISTA == "esploso":
        f = meta("medaglione_fronte", radice); f.rotation_euler = Euler((0, math.radians(180), 0)); f.location = (0, 0, h)
        r = meta("medaglione_retro", radice); r.location = (210, 0, 0)
        bpy.ops.wm.stl_import(filepath=os.path.join(P, "catenella.stl"))
        c = bpy.context.selected_objects[0]; c.data.materials.append(mat("catenella", COL["catenella"], 0.35)); c.parent = radice
        c.location = (105, -130, 0)
        radice.location = (-1.05, 0.25, 0)
        mondo("#FBF6EE", 0.55)
        bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, -0.001)); bpy.context.object.data.materials.append(mat("piatto", "#2B2B2E", 0.6))
        luce("key", (-1.5, -1.8, 2.6), 400, 2.0, (1, 0.96, 0.9)); luce("fill", (2, -1.0, 1.5), 150, 2.5)
        camera((0.0, -4.1, 4.5), (0, -0.25, 0), 50)
    else:
        med, _ = medaglione_assemblato(radice)
        radice.rotation_euler = Euler((math.radians(90), 0, math.radians(180 if VISTA == "retro" else 0)))
        radice.location = (0, 0, -0.25)
        mondo("#FBF6EE", 0.55); sfondo("#F3E9DA", 2.0)
        luce("key", (-1.5, -2.6, 1.8), 330, 2.0, (1, 0.96, 0.9)); luce("fill", (2.0, -1.8, 0.2), 130, 2.5, (0.9, 0.95, 1)); luce("rim", (0.3, 1.5, 1.8), 150, 1.5)
        camera((0.35, -6.4, 0.25), (0, 0, 0.2), 60); sc.view_settings.exposure = -0.5

sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
