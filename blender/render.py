"""Render Cycles direttamente dalle mesh esportate dal CAD (exports/STL/outer_v1_*.stl).
Uso: python3 blender/render.py [samples]   -> renders/v1_tre_quarti_anteriore.png, v1_tre_quarti_posteriore.png, blender/algol_mini.blend"""
import bpy, sys, os, math, yaml
from mathutils import Vector
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = yaml.safe_load(open(os.path.join(ROOT, "config.yaml")))
SAMPLES = int(sys.argv[1]) if len(sys.argv) > 1 else 64
PCT = int(sys.argv[2]) if len(sys.argv) > 2 else 100
def rgb(h): h = h.lstrip("#"); return tuple(((int(h[i:i+2], 16) / 255) ** 2.2) for i in (0, 2, 4)) + (1,)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def mat(name, color, rough, metal=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color; b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if "Coat Weight" in b.inputs: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.05
    return m
MATS = {"shell": mat("scocca", rgb(CFG["colors"]["body"]), 0.28, coat=0.3),
        "dome": mat("calotta_fume", (0.012, 0.011, 0.010, 1), 0.06, coat=1.0),
        "ring": mat("cromo", (0.85, 0.85, 0.85, 1), 0.12, metal=1.0)}
objs = []
for n, m in MATS.items():
    bpy.ops.wm.stl_import(filepath=os.path.join(ROOT, "exports", "STL", f"outer_v1_{n}.stl"), global_scale=0.001)
    o = bpy.context.selected_objects[0]; o.name = n; o.data.materials.append(m)
    bpy.ops.object.shade_auto_smooth(angle=math.radians(30)) if hasattr(bpy.ops.object, "shade_auto_smooth") else bpy.ops.object.shade_smooth()
    objs.append(o)
lo = Vector((min((o.matrix_world @ Vector(c)).x for o in objs for c in o.bound_box), 0, 0))
ctr = Vector((0.108, 0, 0.068))
# piano di posa + fondale continuo
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, -0.0045)); fl = bpy.context.object
fl.data.materials.append(mat("fondale", (0.82, 0.81, 0.79, 1), 0.6))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.9, 0.9, 0.9, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.5
def area(loc, size, power):
    d = bpy.data.lights.new("a", "AREA"); d.size = size; d.energy = power; o = bpy.data.objects.new("a", d); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (ctr - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
area((0.5, -0.55, 0.75), 0.9, 15); area((0.55, 0.6, 0.35), 0.8, 3.5); area((-0.5, 0.1, 0.6), 0.7, 3)
cd = bpy.data.cameras.new("cam"); cd.lens = 85; cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.engine = "CYCLES"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 2560, 1440; sc.render.resolution_percentage = PCT; sc.render.threads_mode = "AUTO"; sc.view_settings.view_transform = "AgX"
VIEWS = {"v1_tre_quarti_anteriore": (0.95, -0.72, 0.38), "v1_tre_quarti_posteriore": (-0.75, -0.85, 0.42)}
for name, loc in VIEWS.items():
    cam.location = loc; cam.rotation_euler = (ctr - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(ROOT, "renders", name + ".png"); bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "blender", "algol_mini.blend"))
