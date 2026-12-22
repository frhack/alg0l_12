"""Tavola 02: viste frontale, superiore e posteriore. Il contorno CAD (proiezione ortogonale) e' registrato
sul riquadro d'ingombro letto manualmente nella foto: confronto di forma, NON metrico (prospettiva non corretta)."""
import sys, json, numpy as np, cv2, trimesh
sys.path.insert(0, "cad")
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import parameters as K
VM = K.MEAS["views_manual"]
P = {n: trimesh.load(f"exports/STL/outer_v1_{n}.stl") for n in ("shell", "dome", "ring")}
ALL = trimesh.util.concatenate(list(P.values()))
def outline(mesh, ax0, ax1, res=6.0):
    t = mesh.vertices[mesh.faces][:, :, [ax0, ax1]]
    lo = t.reshape(-1, 2).min(0); hi = t.reshape(-1, 2).max(0)
    m = np.zeros((int((hi[1] - lo[1]) * res) + 8, int((hi[0] - lo[0]) * res) + 8), np.uint8)
    cv2.fillPoly(m, np.round((t - lo) * res + 4).astype(np.int32), 255)
    c = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0, :]
    return (c - 4) / res + lo, lo, hi
def fit_box(c, lo, hi, bx, by, flipx=False, flipy=True):
    u = (c[:, 0] - lo[0]) / (hi[0] - lo[0]); v = (c[:, 1] - lo[1]) / (hi[1] - lo[1])
    if flipx: u = 1 - u
    if flipy: v = 1 - v
    return bx[0] + u * (bx[1] - bx[0]), by[0] + v * (by[1] - by[0])
fig, axs = plt.subplots(1, 4, figsize=(19.2, 7.6), dpi=140, facecolor="#f4f2ee", gridspec_kw=dict(width_ratios=[1.5, 1, 1.5, 1.25], left=0.02, right=0.99, top=0.86, bottom=0.05, wspace=0.05))
fig.suptitle("ALGOL MINI · Tavola 02 — Viste frontale, superiore, posteriore: foto museali vs contorno CAD v1 (registrato sul riquadro d'ingombro)", fontsize=15, fontweight="bold", x=0.02, ha="left")
def show(ax, name, title):
    im = cv2.cvtColor(cv2.imread(f"references/original_photos/{name}.png"), cv2.COLOR_BGR2RGB); ax.imshow(im, interpolation="bicubic"); ax.set_title(title, fontsize=10.5, loc="left"); ax.axis("off")
f = VM["frontale"]; show(axs[0], "09703_01_frontale", "Frontale (09703_01)")
c, lo, hi = outline(ALL, 1, 2); x, y = fit_box(c, lo, hi, f["outer_x"], f["outer_y"]); axs[0].plot(x, y, color="#e84216", lw=1.6)
t = VM["superiore"]; show(axs[1], "09703_05_superiore", "Superiore (09703_05)")
c, lo, hi = outline(ALL, 1, 0); x, y = fit_box(c, lo, hi, t["dome_x"], [t["front_y_center"], t["rear_y"]], flipy=True); axs[1].plot(x, y, color="#e84216", lw=1.6)
r = VM["posteriore"]; show(axs[2], "09703_04_posteriore", "Posteriore (09703_04) — solo prisma posteriore")
shell = P["shell"]; rear = shell.slice_plane([0.25 * K.DEPTH, 0, 0], [-1, 0, 0])
c, lo, hi = outline(rear, 1, 2); x, y = fit_box(c, lo, hi, r["body_x"], r["body_y"]); axs[2].plot(x, y, color="#e84216", lw=1.6)
# tabella rapporti
bb = ALL.bounds; Wc = bb[1, 1] - bb[0, 1]; Hc = bb[1, 2] - bb[0, 2]; Dc = bb[1, 0] - bb[0, 0]
rb = rear.bounds; Wr = rb[1, 1] - rb[0, 1]; hr = rb[1, 2] - rb[0, 2]
dome = P["dome"]; dv = dome.vertices; xc = dv[np.abs(dv[:, 1]) < 3][:, 0].max(); xe = dv[np.abs(np.abs(dv[:, 1]) - (Wc / 2 - 0.1 * Wc)) < 3][:, 0].max()
rows = [("RAPPORTO", "FOTO", "CAD", "Δ"),
        ("Larghezza / altezza (frontale)", f["W_over_H"], Wc / Hc),
        ("Profondità / larghezza (superiore)", t["D_over_W"], Dc / Wc),
        ("Largh. retro / altezza retro (posteriore)", r["W_rear_over_h_rear"], Wr / hr),
        ("Largh. retro / largh. fronte", VM["derived"]["rear_width_over_front_width"], Wr / Wc),
        ("Freccia in pianta della calotta / largh.", t["plan_front_sag_over_W"], (xc - xe) / Wc)]
ax = axs[3]; ax.axis("off"); y = 0.95; rep = {}
for i, row in enumerate(rows):
    if i == 0: a, b, c_, d = row
    else: a, b, c_, d = row[0], f"{row[1]:.3f}", f"{row[2]:.3f}", f"{100 * (row[2] / row[1] - 1):+.1f}%"; rep[row[0]] = dict(photo=row[1], cad=float(row[2]))
    fw = "bold" if i == 0 else "normal"
    ax.text(0, y, a, fontsize=9.2, fontweight=fw); ax.text(0.66, y, b, fontsize=9.2, fontweight=fw); ax.text(0.80, y, c_, fontsize=9.2, fontweight=fw); ax.text(0.93, y, d, fontsize=9.2, fontweight=fw); y -= 0.07
ax.text(0, y - 0.02, f"Miniatura v1: {Wc:.1f} × {Hc:.1f} × {Dc:.1f} mm (L × H × P), scala {K.SCALE*100:.1f}%\n\nLetture foto manuali, ±2 px (≈ ±1–1,5% sui rapporti).\nLa prospettiva non è corretta: il contorno arancio è\nadattato al riquadro, quindi evidenzia differenze di forma\n(raggi, bombature), non di dimensione.\n\nNon ancora modellati: maniglia, comandi, feritoie, piedini,\nbombatura dei fianchi, giunzione tra i semigusci.", fontsize=8.6, va="top", linespacing=1.5, color="#333")
fig.text(0.02, 0.012, "Foto: Museo Nazionale Scienza e Tecnologia Leonardo da Vinci, Milano — inv. IGB-9703.", fontsize=8, color="#555")
fig.savefig("renders/tavola_02_viste.png"); json.dump(rep, open("documentation/views_report.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(rep, indent=1, ensure_ascii=False))
