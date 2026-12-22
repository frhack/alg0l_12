"""Estrazione della silhouette laterale dalle due foto di profilo (dx e sx specchiata).
Uscita: references/side_contours.npz (coordinate normalizzate: x avanti, z in alto, unita' = profondita' totale)
e analysis/out/mask_*.png per il controllo visivo."""
import cv2, numpy as np, os, json
os.makedirs("analysis/out", exist_ok=True)
REF = "references/original_photos/"
UP = 4  # sovracampionamento per contorni sub-pixel

def mask_side(path, mirror=False):
    im = cv2.imread(path)
    if mirror: im = cv2.flip(im, 1)
    big = cv2.resize(im, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC)
    big = cv2.bilateralFilter(big, 9, 30, 9)
    lab = cv2.cvtColor(big, cv2.COLOR_BGR2LAB).astype(np.int16)
    L, a, b = lab[..., 0], lab[..., 1] - 128, lab[..., 2] - 128
    # sfondo: stimato dagli angoli superiori (chiaro, poco saturo)
    bgL = np.median(L[:60, :]); bgb = np.median(b[:60, :])
    # base della scocca: il supporto museale nero e' la riga con una lunga corsa di pixel scuri
    dark = (L < 70)
    run = dark[:, : big.shape[1] * 2 // 3].sum(1)
    stand_top = np.where(run > 0.35 * big.shape[1])[0]
    stand_top = stand_top[stand_top > big.shape[0] * 0.7].min()
    cream = ((b - bgb) > 9)
    frac = cream[:, int(.15 * big.shape[1]):int(.55 * big.shape[1])].mean(1)
    base = max(r for r in range(stand_top) if frac[r] > 0.9)       # ultima riga "piena" di scocca
    # GrabCut: seme certo = scocca crema + parti molto scure; la cupola fume' viene decisa dal modello colore
    sure = (cream | (L < bgL - 55)).astype(np.uint8); sure[base + 1:, :] = 0
    sure = cv2.morphologyEx(sure, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    gc = np.full(L.shape, cv2.GC_BGD, np.uint8)
    near = cv2.dilate(sure, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (121, 121)))
    gc[near > 0] = cv2.GC_PR_BGD
    gc[cv2.dilate(sure, np.ones((25, 25), np.uint8)) > 0] = cv2.GC_PR_FGD
    gc[cv2.erode(sure, np.ones((9, 9), np.uint8)) > 0] = cv2.GC_FGD
    gc[base + 1:, :] = cv2.GC_BGD
    cv2.grabCut(big, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    m = np.where((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (41, 5)))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    n, lbl, st, _ = cv2.connectedComponentsWithStats(m)
    k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); m = (lbl == k).astype(np.uint8) * 255
    ff = m.copy(); cv2.floodFill(ff, None, (0, 0), 255); m = m | cv2.bitwise_not(ff)   # riempi fori
    return big, m, base

def strip_stand(m):
    """Rimuove il supporto museale nero: sotto la scocca la larghezza della maschera crolla."""
    w = (m > 0).sum(1); rows = np.where(w > 0)[0]
    wmax = w.max()
    # riga di base = ultima riga (dall'alto) con larghezza > 80% della massima
    base = rows[w[rows] > 0.62 * wmax].max()
    m2 = m.copy(); m2[base + 1:, :] = 0
    return m2, base

out = {}
for name, mir in (("09703_02_profilo_dx", False), ("09703_03_profilo_sx", True)):
    big, m, base = mask_side(REF + name + ".png", mir)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)[:, 0, :].astype(float) / UP      # pixel della foto (400x267)
    out[name] = c; out[name + "_base"] = np.array([base / UP])
    vis = big.copy(); cv2.drawContours(vis, [(c * UP).astype(np.int32)[:, None, :]], -1, (0, 0, 255), 2)
    cv2.imwrite(f"analysis/out/mask_{name}.png", vis)
    print(name, "x_retro=%.1f base_y=%.1f" % (c[:, 0].min(), base / UP))
np.savez("references/side_contours.npz", **out)
