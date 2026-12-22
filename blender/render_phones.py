"""Render Cycles delle configurazioni con iPhone a vista, dalle mesh CAD (exports/STL/<scena>_*.stl).
Uso: python3 blender/render_phones.py <noglass|flush> [samples] [percentuale risoluzione] [filtro vista]"""
import bpy, sys, os, math, json, yaml
from mathutils import Vector
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCENE = sys.argv[1]
CFG = yaml.safe_load(open(os.path.join(ROOT, "config.yaml"))); S = json.load(open(os.path.join(ROOT, "exports", f"{SCENE}_scene.json")))
SCENE = sys.argv[1]; SAMPLES = int(sys.argv[2]) if len(sys.argv) > 2 else 64; PCT = int(sys.argv[3]) if len(sys.argv) > 3 else 100
def rgb(h): h = h.lstrip("#"); return tuple(((int(h[i:i+2], 16) / 255) ** 2.2) for i in (0, 2, 4)) + (1,)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(name, color, rough, metal=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color; b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if "Coat Weight" in b.inputs: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.05
    return m
MATS = {"shell": mat("scocca", rgb(CFG["colors"]["body"]), 0.25, coat=0.4), "hood": mat("mascherina", rgb(CFG["colors"]["bezel"]), 0.42),
        "ring": mat("cromo", (0.85, 0.85, 0.85, 1), 0.12, metal=1.0), "phone_L": mat("iphone", (0.004, 0.004, 0.005, 1), 0.08, coat=1.0)}
MATS["phone_R"] = MATS["phone_L"]
for n, m in MATS.items():
    bpy.ops.wm.stl_import(filepath=os.path.join(ROOT, "exports", "STL", f"{SCENE}_{n}.stl"), global_scale=0.001)
    o = bpy.context.selected_objects[0]; o.name = n; o.data.materials.append(m); bpy.ops.object.shade_auto_smooth(angle=math.radians(30))
for i, q in enumerate(S["display_quads_mm"]):
    me = bpy.data.meshes.new(f"display_{i}"); me.from_pydata([[c / 1000 for c in p] for p in q], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(); 
    for l, c in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))): l.uv = c
    o = bpy.data.objects.new(f"display_{i}", me); sc.collection.objects.link(o)
    m = bpy.data.materials.new(f"oled_{i}"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(os.path.join(ROOT, "blender", f"{SCENE}_screen_{'LR'[i]}.png"))
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.6; out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tex.outputs["Color"], em.inputs["Color"]); nt.links.new(em.outputs[0], out.inputs["Surface"]); me.materials.append(m)
ctr = Vector((0.115, 0, 0.070))
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, -0.0045)); bpy.context.object.data.materials.append(mat("fondale", (0.52, 0.51, 0.50, 1), 0.65))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.80, 0.79, 0.77, 1); bg.inputs[1].default_value = 0.45
def area(loc, size, power):
    d = bpy.data.lights.new("a", "AREA"); d.size = size; d.energy = power; o = bpy.data.objects.new("a", d); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (ctr - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
area((0.35, -0.65, 0.80), 1.0, 11); area((0.75, 0.55, 0.30), 0.8, 2.5); area((-0.55, 0.15, 0.6), 0.7, 3)
cd = bpy.data.cameras.new("cam"); cd.lens = 85; cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.engine = "CYCLES"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 2560, 1440; sc.render.resolution_percentage = PCT
sc.render.dither_intensity = 1.0; sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
VIEWS = {f"{SCENE}_tre_quarti": (0.92, -0.55, 0.40), f"{SCENE}_frontale": (1.10, -0.06, 0.37), f"{SCENE}_laterale": (0.108, -1.25, 0.075), f"{SCENE}_posteriore": (-0.62, -0.95, 0.42)}
if len(sys.argv) > 4 and sys.argv[4] == "hero":
    VIEWS = {"hero": VIEWS[f"{SCENE}_tre_quarti"]}
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    bpy.data.objects["Plane"].visible_camera = False
    sc.render.resolution_x = 1720
os.makedirs(os.path.join(ROOT,"renders"), exist_ok=True)
if len(sys.argv) > 4: VIEWS = {k: v for k, v in VIEWS.items() if sys.argv[4] in k}
for name, loc in VIEWS.items():
    cam.location = loc; cam.rotation_euler = (ctr - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(ROOT, "renders", name + ".png"); bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "blender", f"algol_mini_{SCENE}.blend"))
