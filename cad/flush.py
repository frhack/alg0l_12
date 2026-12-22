"""Configurazione A FILO: vetro degli iPhone complanare alla faccia frontale della mascherina (incasso zero).
Per contenere i 131.5 mm del telefono la mascherina diventa un prisma dritto (niente rastremazione inferiore,
niente bombatura) con spigolo frontale piccolo: e' una DEVIAZIONE dichiarata dalla silhouette originale.
Esporta exports/STL/flush_*.stl e exports/flush_scene.json."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cadquery as cq, trimesh
import body as Bd, parameters as K
ph = K.CFG["phone"]
FRONT = 42.0              # quota della faccia frontale piana dal piano cornice (calotta originale: spigoli a 39, apice a 46.5)
BODY_GAP = 1.0            # STIMA (tasti laterali contrapposti)
PHONE_R = 9.0             # STIMA raggio d'angolo telefono
EDGE_R = 2.0              # spigolo frontale della mascherina
CLR = 0.3
DISP_W = ph["display_width_px"] / ph["ppi"] * 25.4; DISP_H = ph["display_height_px"] / ph["ppi"] * 25.4
cb, ct, fb, ft, nrm, sag = Bd.dome_geometry()
v = (ct - cb) / np.linalg.norm(ct - cb); n = np.array([v[1], -v[0]]); C0 = (cb + ct) / 2; HR = float(np.linalg.norm(ct - cb))
def sec(d, w, h, r, u0=0.0, v0=0.0):
    c = C0 + n * d + v * v0
    return Bd.section(c - v * h / 2, c + v * h / 2, w, r, u0)
STACKED = ph.get("layout") == "stacked_landscape"      # due telefoni in orizzontale, uno sopra l'altro
if STACKED: PW, PH = ph["height"] + 2 * CLR, 2 * ph["width"] + BODY_GAP + 2 * CLR
else:       PW, PH = 2 * ph["width"] + BODY_GAP + 2 * CLR, ph["height"] + 2 * CLR

def build():
    parts, _ = Bd.build()
    hood = cq.Solid.makeLoft([sec(0, Bd.W, HR, Bd.R_LONG), sec(FRONT, Bd.W, HR, Bd.R_LONG)], True)
    front = max(hood.Faces(), key=lambda f: f.Center().x)
    hood = hood.fillet(EDGE_R, front.Edges())
    pocket = cq.Solid.makeLoft([sec(-12, PW, PH, PHONE_R + CLR), sec(FRONT + 2, PW, PH, PHONE_R + CLR)], True)
    hood = hood.cut(parts["ring"]).cut(pocket); hood = max(hood.Solids(), key=lambda q: q.Volume())
    out = {"shell": parts["shell"].cut(pocket), "ring": parts["ring"].cut(pocket), "hood": hood}
    quads = []
    for i, sgn in enumerate((1, -1) if STACKED else (-1, 1)):          # impilati: indice 0 = telefono in alto
        off = sgn * (ph["width"] + BODY_GAP) / 2
        u0, v0 = (0.0, off) if STACKED else (off, 0.0)
        bw, bh = (ph["height"], ph["width"]) if STACKED else (ph["width"], ph["height"])
        dw, dh = (DISP_H, DISP_W) if STACKED else (DISP_W, DISP_H)
        p = cq.Solid.makeLoft([sec(FRONT - ph["thickness"], bw, bh, PHONE_R, u0, v0), sec(FRONT, bw, bh, PHONE_R, u0, v0)], True)
        try:
            f = p.fillet(1.2, p.Edges()); p = f if f.isValid() else p
        except Exception: pass
        out[f"phone_{'LR'[i]}"] = p
        c = C0 + n * (FRONT + 0.03) + v * v0
        def P3(u, s): q = c + v * s; return [float(q[0]), float(u), float(q[1])]
        quads.append([P3(u0 - dw / 2, -dh / 2), P3(u0 + dw / 2, -dh / 2), P3(u0 + dw / 2, dh / 2), P3(u0 - dw / 2, dh / 2)])
    return out, quads

if __name__ == "__main__":
    parts, quads = build(); ex = os.path.join(K.ROOT, "exports"); allv = []
    for k, s in parts.items():
        vv, ff = s.tessellate(0.05, 0.1); tm = trimesh.Trimesh([p.toTuple() for p in vv], ff); allv.append(tm.vertices)
        print(f"{k:8s} valido={s.isValid()} chiuso={tm.is_watertight} vol {s.Volume()/1000:.1f} cm3"); tm.export(os.path.join(ex, "STL", f"flush_{k}.stl"))
        cq.exporters.export(cq.Workplane(obj=s), os.path.join(ex, "STEP", f"flush_{k}.step"))
    a = np.vstack(allv); bb = a.max(0) - a.min(0)
    info = dict(display_quads_mm=quads, display_w=DISP_W, display_h=DISP_H, optical_gap=(ph["width"] - DISP_W) + BODY_GAP, body_gap=BODY_GAP, flush=True, stacked=STACKED,
                frame_top_bottom=float((HR - PH) / 2), frame_sides=float((Bd.W - PW) / 2), overall_mm=[float(bb[1]), float(bb[2]), float(bb[0])],
                bottom_front_drop_vs_original=float(((cb + (fb - cb) * FRONT / ((fb - cb) @ n)) - (cb + n * FRONT)) @ v))
    json.dump(info, open(os.path.join(ex, "flush_scene.json"), "w"), indent=1); print({k: (round(x, 2) if isinstance(x, float) else x) for k, x in info.items() if k != "display_quads_mm"})
