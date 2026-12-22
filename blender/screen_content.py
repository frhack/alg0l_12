"""Contenuto dello schermo: scena costiera SINTETICA in bianco e nero (segnaposto disegnato in codice,
in attesa di una fotografia d'epoca di pubblico dominio). L'immagine virtuale copre i due display PIU' la
fascia centrale: la parte dietro la fascia viene scartata, cosi' le linee proseguono dritte da un telefono all'altro."""
import json, os, sys, numpy as np, cv2
SCENE = sys.argv[1] if len(sys.argv) > 1 else "noglass"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = json.load(open(os.path.join(ROOT, "exports", f"{SCENE}_scene.json")))
PX = 16; ST = bool(S.get("stacked"))
W, H = (S["display_h"], S["display_w"] * 2 + S["optical_gap"]) if ST else (S["display_w"] * 2 + S["optical_gap"], S["display_h"])
w, h = int(W * PX), int(H * PX)
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); hz = (0.40 if ST else 0.50) * h      # impilati: orizzonte fuori dalla fascia centrale
img = np.where(yy < hz, 150 + 70 * (yy / hz) ** 1.5, 0).astype(np.float32)                       # cielo
sea = 95 - 45 * ((yy - hz) / (h - hz)) + 16 * np.sin(yy * 0.9 + 6 * np.sin(xx * 0.004)) * ((yy - hz) / (h - hz) + 0.15)
img = np.where(yy >= hz, sea, img)
sun = (int(0.66 * w), int(hz - 0.17 * h)); cv2.circle(img, sun, int(0.055 * w), 250, -1, cv2.LINE_AA)
glit = np.exp(-((xx - sun[0]) / (0.05 * w)) ** 2) * (yy > hz) * (0.5 + 0.5 * np.sin(yy * 1.7)) * 110; img += glit
# promontorio che attraversa la fascia centrale + paese + barca
head = np.array([[0, hz + 2], [0, 0.40 * h], [0.10 * w, 0.365 * h], [0.20 * w, 0.39 * h], [0.30 * w, 0.43 * h], [0.42 * w, 0.455 * h], [0.56 * w, 0.485 * h], [0.63 * w, hz + 2]], np.int32)
cv2.fillPoly(img, [head], 38, cv2.LINE_AA)
rng = np.random.default_rng(4)
for i in range(16):
    x = int((0.03 + 0.022 * i) * w); y = int(np.interp(x, head[1:, 0], head[1:, 1])) ; hh = int(rng.uniform(0.012, 0.03) * h)
    cv2.rectangle(img, (x, y - hh // 3), (x + int(0.016 * w), y + hh), float(rng.uniform(150, 215)), -1)
cv2.rectangle(img, (int(0.115 * w), int(0.30 * h)), (int(0.127 * w), int(0.38 * h)), 185, -1)          # campanile
bx, by = int(0.80 * w), int(hz + 0.10 * h)
cv2.fillPoly(img, [np.array([[bx, by - int(0.085 * h)], [bx, by - 6], [bx + int(0.05 * w), by - 6]], np.int32)], 235, cv2.LINE_AA)
cv2.fillPoly(img, [np.array([[bx - int(0.03 * w), by], [bx + int(0.06 * w), by], [bx + int(0.045 * w), by + int(0.014 * h)], [bx - int(0.02 * w), by + int(0.014 * h)]], np.int32)], 30, cv2.LINE_AA)
img = cv2.GaussianBlur(img, (0, 0), 1.6)
img *= 0.93 + 0.07 * np.sin(yy * np.pi / 3.2)                                                   # righe di scansione
r2 = ((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2; img *= 1 - 0.22 * np.clip(r2 - 0.3, 0, 1)
img = np.clip(img + rng.normal(0, 3, img.shape), 0, 255).astype(np.uint8)
dw = int(S["display_w"] * PX)
def phone_mask(d):
    """angoli arrotondati del pannello e tacca: STIME (raggio ~6 mm, tacca ~27 x 5.6 mm), visibili solo nella configurazione a filo."""
    m = np.zeros(d.shape, np.uint8); r = int(6 * PX); hh, ww = d.shape
    cv2.rectangle(m, (r, 0), (ww - r, hh), 255, -1); cv2.rectangle(m, (0, r), (ww, hh - r), 255, -1)
    for c in ((r, r), (ww - r, r), (r, hh - r), (ww - r, hh - r)): cv2.circle(m, c, r, 255, -1, cv2.LINE_AA)
    nw, nh, nr = int(27 * PX), int(5.6 * PX), int(2.6 * PX)
    cv2.rectangle(m, (ww // 2 - nw // 2, 0), (ww // 2 + nw // 2, nh - nr), 0, -1); cv2.rectangle(m, (ww // 2 - nw // 2 + nr, 0), (ww // 2 + nw // 2 - nr, nh), 0, -1)
    for cx in (ww // 2 - nw // 2 + nr, ww // 2 + nw // 2 - nr): cv2.circle(m, (cx, nh - nr), nr, 0, -1, cv2.LINE_AA)
    return (d.astype(np.float32) * m / 255).astype(np.uint8)
if ST:
    L, R = img[:dw, :], img[h - dw:, :]                      # L = telefono in alto, R = in basso
    if S.get("flush"):                                       # tacca a sinistra: maschera verticale ruotata
        L, R = [cv2.rotate(phone_mask(cv2.rotate(d, cv2.ROTATE_90_CLOCKWISE)), cv2.ROTATE_90_COUNTERCLOCKWISE) for d in (L, R)]
else:
    L, R = img[:, :dw], img[:, w - dw:]
    if S.get("flush"): L, R = phone_mask(L), phone_mask(R)
cv2.imwrite(os.path.join(ROOT, "blender", f"{SCENE}_screen_L.png"), L); cv2.imwrite(os.path.join(ROOT, "blender", f"{SCENE}_screen_R.png"), R)
cv2.imwrite(os.path.join(ROOT, "blender", "screen_full.png"), img)
