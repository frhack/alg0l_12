"""Parametri centralizzati: config.yaml + misure da reverse engineering."""
import json, os, yaml, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = yaml.safe_load(open(os.path.join(ROOT, "config.yaml")))
MEAS = json.load(open(os.path.join(ROOT, "references", "measurements.json")))

V = {k: np.array(v) for k, v in MEAS["vertices_norm"].items()}
R = MEAS["radii_norm"]
ring_len_norm = float(np.linalg.norm(V["cornice_alto"] - V["cornice_basso"]))   # altezza del piano cornice / profondita'

o, ph, mf = CFG["original"], CFG["phone"], CFG["manufacturing"]
scale_width = CFG["miniature"]["target_width"] / o["width"]
# vincolo: il telefono (131.5 mm) deve stare nel piano inclinato della cornice, con gioco e pareti
required_slant = ph["height"] + 2 * mf["phone_clearance"] + 2 * mf["wall_thickness"]
scale_phone = required_slant / (ring_len_norm * o["depth"])
SCALE = max(scale_width, scale_phone) if CFG["miniature"]["scale_mode"] == "phone_fit" else scale_width
DEPTH = o["depth"] * SCALE                       # unita' del profilo normalizzato -> mm
WIDTH_FAITHFUL = o["width"] * SCALE
WIDTH = CFG["miniature"].get("width_override") or WIDTH_FAITHFUL
HEIGHT = MEAS["derived"]["H_over_D"] * DEPTH     # dalla silhouette fotografica, non dalla quota museale
g = CFG["geometry"]
CORNER_R = g["corner_radius"] * DEPTH
SCREEN_TILT = g["screen_tilt_deg"] or MEAS["derived"]["screen_tilt_deg"]

if __name__ == "__main__":
    print(f"scala da larghezza target: {scale_width:.4f}  | scala minima per i telefoni: {scale_phone:.4f}  -> SCALA = {SCALE:.4f}")
    print(f"miniatura: L {WIDTH:.1f} x H {HEIGHT:.1f} x P {DEPTH:.1f} mm; piano cornice {ring_len_norm*DEPTH:.1f} mm; inclinazione {SCREEN_TILT:.1f} deg")
    print(f"a scala {scale_width:.4f} il piano cornice sarebbe {ring_len_norm*o['depth']*scale_width:.1f} mm < telefono {ph['height']} mm")
