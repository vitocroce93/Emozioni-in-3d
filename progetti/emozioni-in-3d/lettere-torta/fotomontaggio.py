# Fotomontaggio: lettere sulla foto della torta. Camera ricavata dai bordi della torta nella foto (D, h, inclinazione, f px, cx, cy, imbardata).
# blender -b -P fotomontaggio.py -- lettere_torta.stl out.png lettere|sagoma anteprime/camera_foto_cliente.txt [spostamento_z] [rotazione_gradi]
import bpy, sys, math
argv = sys.argv[sys.argv.index("--") + 1:]
STL, OUT, MODO = argv[0], argv[1], argv[2]          # MODO: lettere | sagoma
D, h, th, f, cx, cy, yaw = map(float, open(argv[3]).read().split(","))
W, H = 1449, 2576; DZ = float(argv[4]) if len(argv) > 4 else 0.0
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 128; sc.cycles.use_denoising = False
sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.film_transparent = True
sc.unit_settings.scale_length = 0.001
cam = bpy.data.cameras.new("c"); cam.sensor_fit = "VERTICAL"; cam.sensor_height = 36.0; cam.lens = f * 36.0 / H
cam.shift_x = (W / 2 - cx) / max(W, H); cam.shift_y = (cy - H / 2) / max(W, H); cam.clip_start = 1; cam.clip_end = 10000
co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
co.location = (0, -D, h); co.rotation_euler = (math.pi / 2 - th, 0, yaw)
torta = bpy.data.meshes.new("t"); 
bpy.ops.mesh.primitive_cylinder_add(vertices=256, radius=125, depth=150, location=(0, 0, 75)); cil = bpy.context.object
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 1.6
if MODO == "sagoma":
    m = bpy.data.materials.new("b"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (1, 1, 1, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, 1, 1, 1); m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 5
    cil.data.materials.append(m); sc.cycles.samples = 8
else:
    cil.is_shadow_catcher = True
    bpy.ops.wm.stl_import(filepath=STL); let = bpy.context.selected_objects[0]; let.location.z += DZ; let.rotation_euler.z = math.radians(float(argv[5]) if len(argv) > 5 else 0)
    m = bpy.data.materials.new("r"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs[0].default_value = (0.75, 0.025, 0.035, 1); b.inputs["Roughness"].default_value = 0.42
    let.data.materials.append(m)
    # luce morbida dall'alto a sinistra davanti, come nella foto
    l = bpy.data.lights.new("a", "AREA"); l.energy = 1.6e6; l.size = 900
    lo = bpy.data.objects.new("a", l); sc.collection.objects.link(lo); lo.location = (-500, -900, 900)
    lo.rotation_euler = (math.radians(50), 0, math.radians(-30))
    l2 = bpy.data.lights.new("b", "AREA"); l2.energy = 5e5; l2.size = 1200
    lo2 = bpy.data.objects.new("b", l2); sc.collection.objects.link(lo2); lo2.location = (600, -900, 300)
    lo2.rotation_euler = (math.radians(75), 0, math.radians(35))
sc.render.filepath = OUT; sc.render.image_settings.color_mode = "RGBA"
bpy.ops.render.render(write_still=True)
