"""Profilo laterale parametrico dell'Algol (unica fonte di verita' per analisi e CAD).
Poligono a vertici raccordati: ogni vertice ha un raggio; il risultato e' una catena
di segmenti e archi tangenti (continuita' G1), convertibile 1:1 in B-Rep.
Coordinate: x in avanti (0 = retro), z in alto (0 = piano d'appoggio della scocca), normalizzate sulla profondita'."""
import numpy as np

VERT_NAMES = ["retro_basso", "stacco_inferiore", "cornice_basso", "cupola_basso", "cupola_m1",
              "cupola_m2", "cupola_alto", "cornice_alto", "transizione_sup", "retro_alto"]

def primitives(verts, radii):
    """-> lista di ('line', p, q) e ('arc', p, mid, q) in senso antiorario."""
    V = np.asarray(verts, float); n = len(V); T = []
    for i in range(n):
        P, C, N = V[i - 1], V[i], V[(i + 1) % n]
        u1 = (P - C); l1 = np.linalg.norm(u1); u1 /= l1
        u2 = (N - C); l2 = np.linalg.norm(u2); u2 /= l2
        ang = np.arccos(np.clip(u1 @ u2, -1, 1))
        r = max(float(radii[i]), 1e-5)
        d = min(r / np.tan(ang / 2), 0.49 * l1, 0.49 * l2)
        r = d * np.tan(ang / 2)
        bis = u1 + u2; nb = np.linalg.norm(bis)
        if nb < 1e-9 or d < 3e-3:      # raccordi sotto ~0.6 mm (a scala mini): spigolo vivo, evita facce degeneri
            T.append((C, C, C)); continue
        bis /= nb; cen = C + bis * r / np.sin(ang / 2)
        mid = cen - bis * r
        T.append((C + u1 * d, mid, C + u2 * d))
    prims = []
    for i in range(n):
        a, m, b = T[i]
        if np.linalg.norm(a - b) > 2e-4: prims.append(("arc", a, m, b))
        nxt = T[(i + 1) % n][0]
        if np.linalg.norm(b - nxt) > 2e-4: prims.append(("line", b, nxt))
    return prims

def _arc_pts(a, m, b, k):
    # cerchio per tre punti
    A = np.array([[b[0] - a[0], b[1] - a[1]], [m[0] - a[0], m[1] - a[1]]]) * 2
    B = np.array([b @ b - a @ a, m @ m - a @ a])
    c = np.linalg.solve(A, B); r = np.linalg.norm(a - c)
    t0 = np.arctan2(*(a - c)[::-1]); t1 = np.arctan2(*(b - c)[::-1]); tm = np.arctan2(*(m - c)[::-1])
    def unwrap(t, ref, sgn):
        while (t - ref) * sgn < 0: t += sgn * 2 * np.pi
        return t
    sgn = 1 if ((m - a)[0] * (b - m)[1] - (m - a)[1] * (b - m)[0]) > 0 else -1
    t1 = unwrap(t1, t0, sgn)
    t = np.linspace(t0, t1, k)
    return c + r * np.c_[np.cos(t), np.sin(t)]

def sample(prims, step=0.002):
    pts = []
    for p in prims:
        if p[0] == "line":
            k = max(2, int(np.linalg.norm(p[2] - p[1]) / step))
            pts.append(p[1] + (p[2] - p[1]) * np.linspace(0, 1, k, endpoint=False)[:, None])
        else:
            try:
                L = np.linalg.norm(p[2] - p[1]) + np.linalg.norm(p[3] - p[2])
                pts.append(_arc_pts(p[1], p[2], p[3], max(3, int(L / step)))[:-1])
            except np.linalg.LinAlgError:
                pts.append(np.array([p[1]]))
    return np.vstack(pts)

def unpack(x):
    """vettore dei parametri -> (vertici, raggi)."""
    x = list(x)
    hA = x[0]; xb = x[1]
    free = np.array(x[2:16]).reshape(7, 2)        # cornice_basso ... transizione_sup
    radii = x[16:26]
    verts = np.vstack([[0, 0], [xb, 0], free, [0, hA]])
    return verts, np.abs(radii)

# stima iniziale (lettura manuale delle foto), raffinata da analysis/fit_geometry.py
X0 = [0.538, 0.62,
      0.830, 0.011,  0.995, 0.075,  1.000, 0.20,  0.93, 0.47,  0.835, 0.660,  0.659, 0.622,  0.46, 0.550,
      0.015, 0.30, 0.01, 0.03, 0.5, 0.5, 0.03, 0.01, 0.25, 0.012]
