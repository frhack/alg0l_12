"""Configurazione SENZA calotta trasparente: la calotta diventa una mascherina nera aperta (stessa sagoma esterna),
con un breve imbuto verso i due iPhone, avanzati di PHONE_FWD mm rispetto al piano della cornice.
Disposizione da config.yaml (phone.layout): affiancati in verticale oppure impilati in orizzontale.
Esporta exports/STL/noglass_*.stl e exports/noglass_scene.json (quadrilateri dei display per il render)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cadquery as cq, trimesh
import body as Bd, parameters as K
ph = K.CFG["phone"]
STACKED = ph.get("layout") == "stacked_landscape"
PHONE_FWD = 33.5 if STACKED else 18.0   # avanzamento del vetro oltre il piano cornice (limite: inizio del raccordo frontale)
HOOD_SAG = 3.0            # bombatura residua della faccia della mascherina (calotta originale 7.5): avvicina il bordo agli schermi
HOOD_FILLET = 4.0         # raccordo frontale della mascherina (calotta originale 6.8)
BODY_GAP = 1.0            # STIMA: i tasti laterali contrapposti impediscono il contatto dei corpi
PHONE_R = 9.0             # STIMA del raggio d'angolo del telefono (da sostituire col disegno Apple)
NOTCH = 6.0               # fascia laterale da nascondere per coprire la tacca (STIMA 5.6 mm + margine)
CLR = 0.4; LIP = 1.2      # gioco della tasca; spessore della battuta che copre il bordo dei telefoni
DISP_W = ph["display_width_px"] / ph["ppi"] * 25.4; DISP_H = ph["display_height_px"] / ph["ppi"] * 25.4
GAP_OPT = (ph["width"] - DISP_W) + BODY_GAP

cb, ct, fb, ft, nrm, sag = Bd.dome_geometry()
v = (ct - cb) / np.linalg.norm(ct - cb); n = np.array([v[1], -v[0]]); C0 = (cb + ct) / 2
def lim(d):   # estremi (lungo v, rispetto al centro cornice) della sezione esterna della mascherina alla quota d
    b = (cb + (fb - cb) * d / ((fb - cb) @ n) - C0) @ v; t = (ct + (ft - ct) * d / ((ft - ct) @ n) - C0) @ v
    return b, t
def sec(d, w, h, r, vc, u0=0.0):
    c = C0 + n * d + v * vc
    return Bd.section(c - v * h / 2, c + v * h / 2, w, r, u0)
bP, tP = lim(PHONE_FWD); VC = (bP + tP) / 2; bf, tf = lim(39.0); VCF = (bf + tf) / 2
if STACKED:
    PW, PH = ph["height"] + 2 * CLR, 2 * ph["width"] + BODY_GAP + 2 * CLR
    ASPECT = 1.18                                   # L/H dello schermo originale corretto per l'inclinazione (stima 1.18-1.23)
    AP_W = DISP_H - 2 * NOTCH; AP_H = AP_W / ASPECT  # la tacca (a sinistra) resta sotto la mascherina; taglio simmetrico a destra
else:
    PW, PH = 2 * ph["width"] + BODY_GAP + 2 * CLR, ph["height"] + 2 * CLR
    ASPECT = 1.20
    AP_W = 2 * DISP_W + GAP_OPT - 1.6; AP_H = AP_W / ASPECT
FLARE = 0.40                                         # svasatura dell'imbuto per lato (mm per mm di profondita')

def build(vented=True):
    parts, _ = Bd.build()
    hood0, _ = Bd.dome(HOOD_SAG, HOOD_FILLET); parts["dome"] = hood0.cut(parts["ring"])
    pk = lambda d0, d1: cq.Solid.makeLoft([sec(d0, PW, PH, PHONE_R + CLR, VC), sec(d1, PW, PH, PHONE_R + CLR, VC)], True)
    pocket = pk(-12, PHONE_FWD)
    dz = 60 - PHONE_FWD
    funnel = cq.Solid.makeLoft([sec(PHONE_FWD - 0.01, AP_W, AP_H, 7.0, VC), sec(60, AP_W + 2 * FLARE * dz, AP_H + 2 * FLARE * dz * 0.65, 7.0 + FLARE * dz, VCF)], True)
    hood = parts["dome"].cut(funnel).cut(pk(-12, PHONE_FWD + 0.3)).fuse(pk(PHONE_FWD + 0.3, PHONE_FWD + 0.3 + LIP).cut(funnel)).clean()
    hood = max(hood.Solids(), key=lambda s: s.Volume())
    if vented: parts["shell"] = Bd.vented_shell(parts["ring"])
    out = {"shell": parts["shell"].cut(pocket), "ring": parts["ring"].cut(pocket), "hood": hood}
    quads = []
    for i, sgn in enumerate((1, -1) if STACKED else (-1, 1)):          # impilati: indice 0 = telefono in alto
        off = sgn * (ph["width"] + BODY_GAP) / 2
        u0, v0 = (0.0, off) if STACKED else (off, 0.0)
        bw, bh = (ph["height"], ph["width"]) if STACKED else (ph["width"], ph["height"])
        dw, dh = (DISP_H, DISP_W) if STACKED else (DISP_W, DISP_H)
        p = cq.Solid.makeLoft([sec(PHONE_FWD - ph["thickness"], bw, bh, PHONE_R, VC + v0, u0), sec(PHONE_FWD, bw, bh, PHONE_R, VC + v0, u0)], True)
        try:
            f = p.fillet(1.2, p.Edges()); p = f if f.isValid() else p
        except Exception: pass
        out[f"phone_{'LR'[i]}"] = p
        c = C0 + n * (PHONE_FWD + 0.03) + v * (VC + v0)
        def P3(u, s): q = c + v * s; return [float(q[0]), float(u), float(q[1])]
        quads.append([P3(u0 - dw / 2, -dh / 2), P3(u0 + dw / 2, -dh / 2), P3(u0 + dw / 2, dh / 2), P3(u0 - dw / 2, dh / 2)])
    return out, quads

if __name__ == "__main__":
    parts, quads = build(); ex = os.path.join(K.ROOT, "exports")
    for k, s in parts.items():
        vv, ff = s.tessellate(0.05, 0.1); tm = trimesh.Trimesh([p.toTuple() for p in vv], ff)
        print(f"{k:8s} valido={s.isValid()} chiuso={tm.is_watertight} vol {s.Volume()/1000:.1f} cm3"); tm.export(os.path.join(ex, "STL", f"noglass_{k}.stl"))
        cq.exporters.export(cq.Workplane(obj=s), os.path.join(ex, "STEP", f"noglass_{k}.step"))
    info = dict(display_quads_mm=quads, display_w=DISP_W, display_h=DISP_H, optical_gap=GAP_OPT, body_gap=BODY_GAP, stacked=STACKED, aperture=[AP_W, AP_H], phone_forward=PHONE_FWD,
                wall_at_phone=float(((tP - bP) - PH) / 2), side_frame_at_phone=float((Bd.W - PW) / 2), recess_to_front_rim=float(39.0 - PHONE_FWD), width=float(Bd.W), width_faithful=float(K.WIDTH_FAITHFUL))
    json.dump(info, open(os.path.join(ex, "noglass_scene.json"), "w"), indent=1); print({k: (round(x, 2) if isinstance(x, float) else x) for k, x in info.items() if k != "display_quads_mm"})
