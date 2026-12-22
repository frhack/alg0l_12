"""Tavola comparativa profilo laterale: foto museali vs silhouette del solido CAD (STL esportato).
Uscita: renders/tavola_01_profilo_laterale.png + documentation/silhouette_side_report.json"""
import sys, json, numpy as np, cv2, trimesh
sys.path.insert(0, "cad")
from scipy.spatial import cKDTree
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import parameters as K

LM = json.load(open("references/landmarks_side.json")); C = np.load("references/side_contours.npz")
MEAS = K.MEAS; S = 8  # px di rasterizzazione per pixel foto
PARTS = [trimesh.load(f"exports/STL/outer_v1_{n}.stl") for n in ("shell", "dome", "ring")]
assert all(p.is_watertight for p in PARTS)
mesh = trimesh.util.concatenate(PARTS)
tri = mesh.vertices[mesh.faces][:, :, [0, 2]] / K.DEPTH          # proiezione ortogonale laterale, normalizzata

def cad_mask(info, shape=(267, 400)):
    m = np.zeros((shape[0] * S, shape[1] * S), np.uint8)
    px = np.empty_like(tri)
    px[..., 0] = (info["x_rear_px"] + tri[..., 0] * info["D_px"]) * S
    px[..., 1] = (info["base_y_px"] - tri[..., 1] * info["D_px"]) * S
    cv2.fillPoly(m, np.round(px).astype(np.int32), 255)
    return m

def photo_ref(name):
    lm = LM[name]; c = C[name]; info = MEAS["photo_stats"][name]
    rt, rb = np.array(lm["ring_top"]), np.array(lm["ring_bottom"])
    t = (c[:, 1] - rt[1]) / (rb[1] - rt[1]); xr = rt[0] + t * (rb[0] - rt[0])
    shell = c[(c[:, 0] < xr - 2) & (c[:, 1] < lm["base_y"] - 1.5)]
    return shell, np.array(lm["dome"] + [lm["ring_top"], lm["ring_bottom"]]), info

fig = plt.figure(figsize=(19.2, 12.6), dpi=140, facecolor="#f4f2ee")
gs = fig.add_gridspec(2, 3, left=0.03, right=0.985, top=0.9, bottom=0.07, wspace=0.08, hspace=0.2)
fig.suptitle("ALGOL MINI · Tavola 01 — Profilo laterale: originale (Museo Scienza e Tecnologia, IGB-9703) vs ricostruzione CAD", fontsize=17, fontweight="bold", x=0.03, ha="left", y=0.965)
report = {}
names = [("09703_02_profilo_dx", False, "Foto 09703_02 · profilo destro"), ("09703_03_profilo_sx", True, "Foto 09703_03 · profilo sinistro (specchiato)")]
alld = []
for col, (name, mir, title) in enumerate(names):
    im = cv2.imread(f"references/original_photos/{name}.png")
    if mir: im = cv2.flip(im, 1)
    rgb = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
    shell, dome, info = photo_ref(name)
    m = cad_mask(info)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cc = max(cs, key=cv2.contourArea)[:, 0, :] / S
    tree = cKDTree(cc)
    ds = tree.query(shell)[0] / info["D_px"] * 100; dd = tree.query(dome)[0] / info["D_px"] * 100
    d = np.r_[ds, dd]; alld.append(d)
    report[name] = dict(n_points=int(len(d)), mean_pct_D=float(d.mean()), median_pct_D=float(np.median(d)), p95_pct_D=float(np.percentile(d, 95)), max_pct_D=float(d.max()),
                        shell_mean_pct_D=float(ds.mean()), dome_mean_pct_D=float(dd.mean()))
    # riga 1: foto + sovrapposizione semitrasparente della silhouette CAD
    ax = fig.add_subplot(gs[0, col]); ax.imshow(rgb, extent=(0, 400, 267, 0), interpolation="bicubic")
    ov = np.zeros((m.shape[0], m.shape[1], 4)); ov[m > 0] = (0.91, 0.26, 0.09, 0.38)
    ax.imshow(ov, extent=(0, 400, 267, 0)); ax.plot(cc[:, 0], cc[:, 1], color="#b3200a", lw=1.1)
    ax.set_title(title + " + silhouette CAD (arancio)", fontsize=11, loc="left"); ax.set_xlim(0, 400); ax.set_ylim(250, 0); ax.axis("off")
    # riga 2: scostamenti
    ax = fig.add_subplot(gs[1, col]); ax.imshow(rgb, extent=(0, 400, 267, 0), alpha=0.35, interpolation="bicubic")
    ax.plot(cc[:, 0], cc[:, 1], color="k", lw=0.8)
    pts = np.vstack([shell, dome]); sc = ax.scatter(pts[:, 0], pts[:, 1], c=d, cmap="turbo", vmin=0, vmax=2.5, s=np.r_[np.full(len(shell), 5), np.full(len(dome), 34)], edgecolors="none")
    ax.scatter(dome[:, 0], dome[:, 1], s=34, facecolors="none", edgecolors="k", lw=0.5)
    ax.set_title(f"Scostamento riferimento → CAD:  media {d.mean():.2f}%  ·  p95 {np.percentile(d,95):.2f}%  ·  max {d.max():.2f}%", fontsize=10, loc="left")
    ax.set_xlim(0, 400); ax.set_ylim(250, 0); ax.axis("off")
    cb = fig.colorbar(sc, ax=ax, orientation="horizontal", fraction=0.04, pad=0.02, aspect=50); cb.set_label("% della profondità  (punti piccoli: contorno automatico scocca · cerchi: punti manuali cupola)", fontsize=8); cb.ax.tick_params(labelsize=8)

# colonna 3 in alto: profilo CAD quotato
ax = fig.add_subplot(gs[0, 2]); ax.set_aspect("equal")
m0 = cad_mask(dict(x_rear_px=20, base_y_px=240, D_px=350)); cs, _ = cv2.findContours(m0, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
pc = max(cs, key=cv2.contourArea)[:, 0, :] / S; pc = np.c_[(pc[:, 0] - 20) / 350, (240 - pc[:, 1]) / 350] * K.DEPTH
ax.fill(pc[:, 0], pc[:, 1], color=K.CFG["colors"]["body"], alpha=0.9, lw=0); ax.plot(pc[:, 0], pc[:, 1], "k", lw=1)
V = {k: v * K.DEPTH for k, v in K.V.items()}
ax.plot(*zip(V["cornice_alto"], V["cornice_basso"]), color="#151515", lw=2.2)
for k, lab, off in [("retro_alto", "retro alto", (4, 6)), ("transizione_sup", "transizione sup.", (-40, 7)), ("cornice_alto", "cornice alto", (-30, 7)), ("cornice_basso", "cornice basso", (-20, -11)), ("stacco_inferiore", "stacco dal piano", (-30, -11))]:
    ax.plot(*V[k], "o", ms=5, mfc="w", mec="k"); ax.annotate(lab, V[k], V[k] + np.array(off), fontsize=8, ha="left")
D = MEAS["derived"]; H = D["H_over_D"] * K.DEPTH
ax.annotate("", (0, -20), (K.DEPTH, -20), arrowprops=dict(arrowstyle="<->", lw=0.8)); ax.text(K.DEPTH / 2, -27, f"profondità {K.DEPTH:.1f} mm", ha="center", fontsize=9)
ax.annotate("", (K.DEPTH + 9, 0), (K.DEPTH + 9, H), arrowprops=dict(arrowstyle="<->", lw=0.8)); ax.text(K.DEPTH + 13, H / 2, f"{H:.1f}", rotation=90, va="center", fontsize=9)
ax.annotate("", (-9, 0), (-9, V["retro_alto"][1]), arrowprops=dict(arrowstyle="<->", lw=0.8)); ax.text(-13, V["retro_alto"][1] / 2, f"{V['retro_alto'][1]:.1f}", rotation=90, va="center", ha="right", fontsize=9)
ax.set_title(f"Profilo CAD (sezione del solido STEP/STL) · scala {K.SCALE*100:.1f}%", fontsize=11, loc="left")
ax.set_xlim(-28, K.DEPTH + 26); ax.set_ylim(-36, H + 16); ax.axis("off")

# colonna 3 in basso: tabella
ax = fig.add_subplot(gs[1, 2]); ax.axis("off")
da = np.concatenate(alld); ok = da.mean() < 2.0
rows = [("GRANDEZZA (stima fotografica, non quota ufficiale)", "VALORE", "INCERTEZZA"),
        ("Altezza silhouette / profondità", f"{D['H_over_D']:.3f}", "±0.01"),
        ("Altezza corpo posteriore / altezza totale", f"{D['rear_height_over_H']:.3f}", "±0.015"),
        ("Inclinazione piano schermo (dalla verticale)", f"{D['screen_tilt_deg']:.1f}°", "±1°"),
        ("Pendenza tetto del volume anteriore", f"{D['front_roof_slope_deg']:.1f}°", "±1.5°"),
        ("Inizio transizione superiore (x / profondità)", f"{D['transition_x_over_D']:.3f}", "±0.02"),
        ("Stacco inferiore dal piano (x / profondità)", f"{D['lift_start_x_over_D']:.3f}", "±0.03"),
        ("Sollevamento bordo inferiore cornice / profondità", f"{D['front_lift_over_D']:.4f}", "±0.004"),
        ("Pendenza del fondo sotto il frontale", f"{D['underside_lift_deg']:.1f}°", "±1°"),
        ("", "", ""),
        ("Altezza originale stimata (se profondità = 315 mm)", f"{D['H_over_D']*315:.0f} mm", "±4 mm"),
        ("Altezza scheda museale", "235 mm ca.", "vedi nota"),
        ("", "", ""),
        ("SCOSTAMENTO MEDIO SILHOUETTE (2 foto)", f"{da.mean():.2f} % D", "obiettivo < 2 %"),
        ("95° percentile / massimo", f"{np.percentile(da,95):.2f} % / {da.max():.2f} %", ""),
        ("ESITO CONFRONTO PROFILO LATERALE", "SUPERATO" if ok else "NON SUPERATO", "")]
y = 0.98
for i, (a, b, c) in enumerate(rows):
    fw = "bold" if i in (0, 13, 15) else "normal"
    ax.text(0.0, y, a, fontsize=9.3, fontweight=fw, va="top"); ax.text(0.66, y, b, fontsize=9.3, fontweight=fw, va="top"); ax.text(0.86, y, c, fontsize=8.5, va="top", color="#555")
    y -= 0.052
ax.text(0, y - 0.01, "Nota: le foto sono miniature 400×267 px (1 px ≈ 0,9 mm sull'originale); prospettiva non corretta.\nSporgenze escluse dal modello v1: manopola, vano maniglia, presa antenna, piedini.\nL'altezza 235 mm della scheda non coincide con la silhouette fotografata (≈207 mm):\nprobabile misura con maniglia/antenna o altro ingombro — da verificare su altra fonte.", fontsize=8.2, va="top", color="#333", linespacing=1.5)
fig.text(0.03, 0.02, "Foto: Museo Nazionale Scienza e Tecnologia Leonardo da Vinci, Milano — collezioni-online.museoscienza.org, inv. IGB-9703. Silhouette CAD proiettata dal solido CadQuery esportato (exports/STL/outer_v1_*.stl).", fontsize=8, color="#555")
fig.savefig("renders/tavola_01_profilo_laterale.png")
report["overall"] = dict(mean_pct_D=float(da.mean()), p95_pct_D=float(np.percentile(da, 95)), max_pct_D=float(da.max()), target_pct=2.0, passed=bool(ok))
json.dump(report, open("documentation/silhouette_side_report.json", "w"), indent=1)
print(json.dumps(report, indent=1))
