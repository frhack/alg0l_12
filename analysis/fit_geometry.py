"""Fit ai minimi quadrati del profilo laterale parametrico sulle due foto di profilo.
Riferimento = contorno automatico della scocca opaca + punti manuali della cupola fume'.
Scrive references/measurements.json."""
import sys, json, numpy as np
sys.path.insert(0, "cad")
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
import profile as P

LM = json.load(open("references/landmarks_side.json"))
C = np.load("references/side_contours.npz")
ORIG_DEPTH = 315.0

def reference(name):
    lm = LM[name]; c = C[name]; base = lm["base_y"]
    dome = np.array(lm["dome"]); rt = np.array(lm["ring_top"]); rb = np.array(lm["ring_bottom"])
    H = base - dome[:, 1].min()
    rear = c[(c[:, 1] > base - 0.8 * H) & (c[:, 1] < base - 0.2 * H) & (c[:, 0] < c[:, 0].min() + 8)]
    x_rear = np.median(rear[:, 0])
    D = dome[:, 0].max() - x_rear
    # solo scocca opaca: a sinistra della retta della cornice cromata (margine 2 px), sopra la base
    t = (c[:, 1] - rt[1]) / (rb[1] - rt[1]); x_ring = rt[0] + t * (rb[0] - rt[0])
    shell = c[(c[:, 0] < x_ring - 2) & (c[:, 1] < base - 1.5)]
    pts = np.vstack([shell, dome, [rt], [rb]])
    w = np.r_[np.ones(len(shell)), np.full(len(dome) + 2, 8.0)]      # pochi punti manuali, peso maggiore
    n = np.c_[(pts[:, 0] - x_rear) / D, (base - pts[:, 1]) / D]
    # base piana: riferimento per definizione
    xb = np.linspace(0.03, 0.55, 60); n = np.vstack([n, np.c_[xb, np.zeros_like(xb)]]); w = np.r_[w, np.ones(60)]
    return n, w, dict(x_rear_px=float(x_rear), base_y_px=float(base), D_px=float(D), H_px=float(H), H_over_D=float(H / D))

refs = {k: reference(k) for k in ("09703_02_profilo_dx", "09703_03_profilo_sx")}
allp = np.vstack([r[0] for r in refs.values()]); allw = np.concatenate([r[1] for r in refs.values()])

def model_pts(x):
    v, r = P.unpack(x); return P.sample(P.primitives(v, r), 0.002)

def resid(x):
    m = model_pts(x); d, _ = cKDTree(m).query(allp)
    pen = [50 * (m[:, 0].max() - 1.0), 50 * m[:, 0].min(), 50 * m[:, 1].min()]   # profondita' = 1, retro a x=0, base a z=0
    return np.r_[d * np.sqrt(allw), pen]

x0 = np.array(P.X0)
lo = x0 - 0.12; hi = x0 + 0.12
lo[16:] = 0.001; hi[16:] = [0.06, 1.5, 0.05, 0.08, 3, 3, 0.08, 0.05, 1.0, 0.05]
sol = least_squares(resid, x0, bounds=(lo, hi), loss="soft_l1", f_scale=0.004, x_scale=0.05, diff_step=2e-3, max_nfev=400)
x = sol.x; v, r = P.unpack(x); m = model_pts(x)
tree = cKDTree(m)
stats = {}
for k, (n, w, info) in refs.items():
    d = tree.query(n[:-60])[0]
    stats[k] = dict(info, mean_dev_pct=float(100 * d.mean()), median_dev_pct=float(100 * np.median(d)), p95_dev_pct=float(100 * np.percentile(d, 95)), max_dev_pct=float(100 * d.max()))
    print(k, {a: round(b, 3) for a, b in stats[k].items()})

V = dict(zip(P.VERT_NAMES, v.tolist())); R = dict(zip(P.VERT_NAMES, r.tolist()))
ct, cb = np.array(V["cornice_alto"]), np.array(V["cornice_basso"])
tilt = np.degrees(np.arctan2(cb[0] - ct[0], ct[1] - cb[1]))
ts = np.array(V["transizione_sup"])
roof_front = np.degrees(np.arctan2(ct[1] - ts[1], ct[0] - ts[0]))
st = np.array(V["stacco_inferiore"])
lift_ang = np.degrees(np.arctan2(cb[1] - st[1], cb[0] - st[0]))
H = m[:, 1].max()
derived = dict(H_over_D=float(H), rear_height_over_D=float(V["retro_alto"][1]), rear_height_over_H=float(V["retro_alto"][1] / H),
               screen_tilt_deg=float(tilt), front_roof_slope_deg=float(roof_front), underside_lift_deg=float(lift_ang),
               front_lift_over_D=float(cb[1]), lift_start_x_over_D=float(st[0]), transition_x_over_D=float(ts[0]))
print({a: round(b, 4) for a, b in derived.items()})
unc = "+/-1 px su ~343 px di profondita' = +/-0.3% D per punto; angoli +/-1 grado; prospettiva non corretta (foto singola, focale ignota): errore sistematico stimato fino a 1-2% D"
json.dump(dict(source="Museo Scienza e Tecnologia Milano, IGB-9703, foto 09703_02 e 09703_03 (miniature 400x267 px)",
               method="contorno automatico (Lab + GrabCut) per la scocca opaca, punti manuali per la cupola; fit soft-L1 di un poligono raccordato",
               uncertainty=unc, x=x.tolist(), vertices_norm=V, radii_norm=R, derived=derived, photo_stats=stats,
               museum_dims_mm=dict(width=265, height=235, depth=315, note="quote 'ca.' della scheda museale"),
               photo_estimate_mm=dict(depth=ORIG_DEPTH, height_from_profile=float(H * ORIG_DEPTH),
                    note="STIMA fotografica, non quota ufficiale: assumendo profondita' 315 mm l'altezza della silhouette (scocca+cupola, senza supporto museale) risulta ~%.0f mm, non 235 mm" % (H * ORIG_DEPTH))),
          open("references/measurements.json", "w"), indent=1)
