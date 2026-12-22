"""Esporta la configurazione 'noglass' in un unico GLB per il visualizzatore web (website/model.glb).
Geometria tassellata direttamente dai solidi CadQuery; i due display portano la schermata come texture."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, trimesh, cv2
from PIL import Image
from trimesh.visual.material import PBRMaterial
import noglass as NG, parameters as K
def hexc(h): h = h.lstrip("#"); return [int(h[i:i + 2], 16) for i in (0, 2, 4)] + [255]
MAT = {"shell": PBRMaterial(name="scocca", baseColorFactor=hexc(K.CFG["colors"]["body"]), metallicFactor=0.0, roughnessFactor=0.32),
       "hood": PBRMaterial(name="mascherina", baseColorFactor=hexc("#1b1b1d"), metallicFactor=0.0, roughnessFactor=0.5),
       "ring": PBRMaterial(name="cromo", baseColorFactor=hexc("#dcdcdc"), metallicFactor=1.0, roughnessFactor=0.15),
       "phone": PBRMaterial(name="iphone", baseColorFactor=hexc("#060608"), metallicFactor=0.0, roughnessFactor=0.12)}
parts, quads = NG.build(); sc = trimesh.Scene()
# ---- Mac mini (2024): 127 x 127 x 50 mm da scheda Apple; raggio d'angolo in pianta STIMATO ----
import cadquery as cq, body as Bd
MAC = dict(w=127.0, d=127.0, h=50.0, r=22.0, x0=8.0, z0=10.0)     # x0: distanza dal retro; z0: rialzo dal piano (distanziali, presa d'aria inferiore)
def mac_solid(grow=0.0):
    return (cq.Workplane("XY").box(MAC["d"] + 2 * grow, MAC["w"] + 2 * grow, MAC["h"] + 2 * grow, centered=(True, True, True))
            .edges("|Z").fillet(MAC["r"] + grow).translate((MAC["x0"] + MAC["d"] / 2, 0, MAC["z0"] + MAC["h"] / 2)).val())
mac = mac_solid(); wall = K.CFG["manufacturing"]["wall_thickness"]
env = mac_solid(wall); outer = Bd.shell()
inside = env.intersect(outer).Volume() / env.Volume()
clash = sum(mac.intersect(parts[k]).Volume() for k in ("phone_L", "phone_R", "hood"))
fit = dict(mac_plus_wall_inside_shell=round(float(inside), 5), clash_with_phones_or_hood_mm3=round(float(clash), 3), wall=wall, **MAC)
json.dump(fit, open(os.path.join(K.ROOT, "documentation", "macmini_fit.json"), "w"), indent=1); print("Mac mini:", fit)
MAT["macmini"] = PBRMaterial(name="macmini", baseColorFactor=hexc("#c9ccd1"), metallicFactor=0.9, roughnessFactor=0.35)
parts["macmini"] = mac
for k, s in parts.items():
    v, f = s.tessellate(0.12, 0.2); m = trimesh.Trimesh([p.toTuple() for p in v], f)
    m = trimesh.graph.smooth_shade(m, angle=np.radians(32))
    m.visual = trimesh.visual.TextureVisuals(material=MAT["phone" if k.startswith("phone") else k]); sc.add_geometry(m, geom_name=k, node_name=k)
    print(k, len(m.faces))
for i, q in enumerate(quads):
    im = cv2.imread(os.path.join(K.ROOT, "blender", f"noglass_screen_{'LR'[i]}.png")); im = cv2.resize(im, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_NEAREST)
    pil = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))
    m = trimesh.Trimesh(np.array(q), [[0, 1, 2], [0, 2, 3]], process=False)
    m.visual = trimesh.visual.TextureVisuals(uv=[[0, 0], [1, 0], [1, 1], [0, 1]], material=PBRMaterial(name=f"display_{i}", baseColorTexture=pil, metallicFactor=0.0, roughnessFactor=1.0))
    sc.add_geometry(m, geom_name=f"display_{i}", node_name=f"display_{i}")
R = trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]); sc.apply_transform(R)      # Z in alto -> Y in alto (glTF)
out = os.path.join(K.ROOT, "website", "model.glb"); open(out, "wb").write(sc.export(file_type="glb")); print(out, os.path.getsize(out) // 1024, "KB", sc.bounds.round(1).tolist())
