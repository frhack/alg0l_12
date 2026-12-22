"""Contenuto dello schermo: scena ORIGINALE in pixel art stile arcade anni '80 (corsa al tramonto), disegnata in codice.
1 pixel arcade = 1 mm. L'immagine virtuale copre i due display impilati piu' la fascia centrale (che ne nasconde una striscia).
Uso: python3 blender/pixel_art.py <scena>"""
import json, os, sys, numpy as np, cv2
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SCENE = sys.argv[1] if len(sys.argv) > 1 else "noglass"
S = json.load(open(os.path.join(ROOT, "exports", f"{SCENE}_scene.json"))); assert S.get("stacked"), "previsto per i telefoni impilati in orizzontale"
Wmm, Hmm = S["display_h"], 2 * S["display_w"] + S["optical_gap"]; W, H = 125, 123
def C(h): h = h.lstrip("#"); return (int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16))     # BGR
img = np.zeros((H, W, 3), np.uint8); HZ = 50; cx = 62
sky = ["#0b0630", "#1a0a4a", "#34106b", "#5a1582", "#8a1c8c", "#c22a86", "#ee4a6b", "#ff7a4a", "#ffa63a", "#ffd04a"]
for y in range(HZ): img[y] = C(sky[min(len(sky) - 1, y * len(sky) // HZ)])
rng = np.random.default_rng(7)
for _ in range(38):
    x, y = rng.integers(0, W), rng.integers(0, 24); img[y, x] = (255, 255, 255) if rng.random() < 0.6 else C("#9fd8ff")
for y in range(HZ - 34, HZ):                                                   # sole a bande
    r = 19; dy = y - (HZ - 15)
    if abs(dy) <= r and not (dy > 2 and (y % 4 == 0)):
        hw = int((r * r - dy * dy) ** 0.5); img[y, cx - hw:cx + hw + 1] = C(["#fff06a", "#ffd23a", "#ffa52e", "#ff6a3a", "#ff3d6e"][min(4, (dy + r) * 5 // (2 * r))])
for x in range(W):                                                             # colline all'orizzonte
    h = int(5 + 4 * np.sin(x * 0.13) + 3 * np.sin(x * 0.31 + 1)); 
    if abs(x - cx) > 20: img[HZ - max(h, 1):HZ, x] = C("#2a0f52")
for y in range(HZ, H):                                                         # prato, strada, cordoli
    t = (y - HZ) / (H - HZ); band = int(18 / (t + 0.06)) % 2
    img[y] = C("#12a05a") if band else C("#0c7a48")
    hw = 2 + (y - HZ) * 0.62; x0, x1 = int(cx - hw), int(cx + hw)
    img[y, x0:x1 + 1] = C("#5a5a6e") if band else C("#4a4a5c")
    k = max(1, int(hw * 0.09)); col = C("#ffffff") if band else C("#e8203a")
    img[y, x0:x0 + k] = col; img[y, x1 - k + 1:x1 + 1] = col
    if band: img[y, cx - max(0, int(hw * 0.03)):cx + max(1, int(hw * 0.03)) + 1] = C("#ffe85a")
def palm(x, base, top):
    img[top:base, x:x + 2] = C("#5b2c12")
    for dx, dy in [(-7, 3), (-5, 1), (-3, -1), (-1, -2), (2, -2), (4, -1), (6, 1), (8, 3), (-6, 5), (7, 5), (-4, 3), (5, 3), (0, -3), (1, -3)]:
        cv2.line(img, (x + 1, top), (x + 1 + dx, top + dy), C("#0a5a34"), 1)
palm(13, 84, 40); palm(108, 78, 44); palm(26, 66, 47); palm(96, 64, 48)
car = ["....RRRRRRRRRRRRR....", "...RRRRRRRRRRRRRRR...", "..RRBBBBBBBBBBBBBRR..", "..RBBBBBBBBBBBBBBBR..", ".RRRRRRRRRRRRRRRRRRR.", "RRRRRRRRRRRRRRRRRRRRR",
       "RYYRRRRRWWWWWRRRRRYYR", "RYYRRRRRWWWWWRRRRRYYR", "RRRRRRRRRRRRRRRRRRRRR", "DDDDDDDDDDDDDDDDDDDDD", "KKKK.............KKKK", "KKKK.............KKKK"]
pal = {"R": "#e8203a", "B": "#1b2a6b", "Y": "#ffd23a", "W": "#f4f4f4", "D": "#8a1022", "K": "#101018"}
for j, row in enumerate(car):
    for i, ch in enumerate(row):
        if ch != ".": img[88 + j, cx - 10 + i] = C(pal[ch])
F = {"0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111", "4": "101101111001001", "5": "111100111001111", "6": "111100111101111", "7": "111001001001001",
     "8": "111101111101111", "9": "111101111001111", "S": "111100111001111", "C": "111100100100111", "O": "111101101101111", "R": "110101110101101", "E": "111100110100111", "T": "111010010010010",
     "A": "010101111101101", "G": "111100101101111", "P": "111101111100100", "D": "110101101101110", "K": "101101110101101", "M": "101111111101101", "H": "101101111101101", "I": "111010010010111", " ": "0" * 15}
def text(s, x, y, col):
    for ch in s:
        for k, b in enumerate(F[ch]):
            if b == "1": img[y + k // 3, x + k % 3] = C(col)
        x += 4
text("SCORE 042800", 9, 16, "#ffffff"); text("STAGE 3", 89, 16, "#ffe85a"); text("SPEED 187 KMH", 9, 103, "#7df9ff"); text("HI 096400", 81, 103, "#ff9de0")
PX = 16; w, h = int(Wmm * PX), int(Hmm * PX); big = cv2.resize(img, (w, h), interpolation=cv2.INTER_NEAREST); dw = int(S["display_w"] * PX)
cv2.imwrite(os.path.join(ROOT, "blender", f"{SCENE}_screen_L.png"), big[:dw]); cv2.imwrite(os.path.join(ROOT, "blender", f"{SCENE}_screen_R.png"), big[h - dw:])
vis = big.copy(); vis[dw:h - dw] = 0; cv2.imwrite(os.path.join(ROOT, "blender", "screen_full.png"), vis)
