"""Scocca esterna v1 (modello estetico) in B-Rep CadQuery.
Principio: due prismi a sezione rettangolare raccordata (posteriore piu' stretto, anteriore ruotato),
uniti da un loft liscio che segue il profilo laterale ricostruito. La calotta fume' e' un prisma
rastremato chiuso da una superficie sferica (tipo cinescopio). Tutto deriva da measurements.json."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cadquery as cq
import profile as P, parameters as K
Vec = cq.Vector
D = K.DEPTH; W = K.WIDTH
VM = K.MEAS["views_manual"]
W_REAR = VM["derived"]["rear_width_over_front_width"] * W
R_REAR = VM["posteriore"]["corner_radius_over_W_rear"] * W_REAR
R_FRONT = VM["frontale"]["corner_radius_over_W"] * W
REAR_EDGE_R = K.R["retro_alto"] * D                 # raggio del perimetro posteriore (dal profilo)

# ---- profilo laterale: catene superiore e inferiore -------------------------------------------------
_v, _r = P.unpack(K.MEAS["x"]); _pts = P.sample(P.primitives(_v, _r), 0.0005) * D
V = {k: v * D for k, v in K.V.items()}
def _chain(a, b):
    """punti del profilo campionato tra i vertici a e b (percorso piu' corto lungo il contorno)."""
    ia = np.argmin(np.linalg.norm(_pts - a, axis=1)); ib = np.argmin(np.linalg.norm(_pts - b, axis=1))
    n = len(_pts); f = [(ia + k) % n for k in range((ib - ia) % n + 1)]; g = [(ia - k) % n for k in range((ia - ib) % n + 1)]
    return _pts[f if len(f) < len(g) else g]
def _at(chain, t):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(chain, axis=0), axis=1))]; s /= s[-1]
    return np.array([np.interp(t, s, chain[:, 0]), np.interp(t, s, chain[:, 1])])
X_SPLIT = 0.40 * D
TOP_REAR = lambda x: np.array([x, V["retro_alto"][1] + (V["transizione_sup"][1] - V["retro_alto"][1]) * x / V["transizione_sup"][0]])
TOP_F = _chain(TOP_REAR(X_SPLIT), V["cornice_alto"]); BOT_F = _chain(np.array([X_SPLIT, 0.0]), V["cornice_basso"])

def section(B, T, w, r, u0=0.0):
    """filo rettangolare raccordato nel piano che contiene l'asse Y e la retta B->T (B, T nel piano XZ)."""
    B = np.asarray(B, float); T = np.asarray(T, float); h = np.linalg.norm(T - B); v = (T - B) / h
    r = min(r, 0.49 * h, 0.49 * w)
    def p(u, s): q = B + v * s; return Vec(q[0], u + u0, q[1])
    k = r * (1 - np.sqrt(0.5)); a, hh = w / 2, h
    e = [cq.Edge.makeLine(p(-a + r, 0), p(a - r, 0)), cq.Edge.makeThreePointArc(p(a - r, 0), p(a - k, k), p(a, r)),
         cq.Edge.makeLine(p(a, r), p(a, hh - r)), cq.Edge.makeThreePointArc(p(a, hh - r), p(a - k, hh - k), p(a - r, hh)),
         cq.Edge.makeLine(p(a - r, hh), p(-a + r, hh)), cq.Edge.makeThreePointArc(p(-a + r, hh), p(-a + k, hh - k), p(-a, hh - r)),
         cq.Edge.makeLine(p(-a, hh - r), p(-a, r)), cq.Edge.makeThreePointArc(p(-a, r), p(-a + k, k), p(-a + r, 0))]
    return cq.Wire.assembleEdges(e)

X_RING = 0.5 * (V["cornice_alto"][0] + V["cornice_basso"][0])
def width_at(x): return W_REAR + (W - W_REAR) * np.clip(x / X_RING, 0, 1)
def radius_at(x): return R_REAR + (R_FRONT - R_REAR) * np.clip(x / X_RING, 0, 1)

def shell_stations():
    st = [(np.array([x, 0.0]), TOP_REAR(x)) for x in (0.0, 0.14 * D, 0.28 * D)]
    st += [(_at(BOT_F, t), _at(TOP_F, t)) for t in np.linspace(0, 1, 9)]
    return st

def shell_loft():
    """Prisma A (rigato, 0 -> 0.14 D, perimetro posteriore raccordato) + loft liscio fino al piano della cornice."""
    wires = [section(B, T, width_at((B[0] + T[0]) / 2), radius_at((B[0] + T[0]) / 2)) for B, T in shell_stations()]
    A = cq.Solid.makeLoft([wires[0], wires[1]], True)
    rear = min(A.Faces(), key=lambda f: f.Center().x)
    A = A.fillet(REAR_EDGE_R, rear.Edges())
    # loft liscio da 0.14 D: le prime due stazioni (0.14 e 0.28 D) sono allineate al prisma A e ne fissano la tangenza
    Bf = cq.Solid.makeLoft(wires[1:], False)
    s = A.fuse(Bf).clean()
    sol = s.Solids(); assert len(sol) == 1, "scocca non fusa in un unico solido"
    return sol[0]

R_LONG = 0.5 * (R_REAR + R_FRONT)     # raggio unico degli spigoli longitudinali (retro letto 0.085 W, fronte 0.10 W: media)

def shell():
    """Scocca v2: profilo laterale estruso, fianchi rastremati in pianta, spigoli longitudinali raccordati a raggio
    costante, poi perimetro posteriore. Superfici analitiche (niente loft): nessuna ondulazione."""
    names = ["retro_basso", "stacco_inferiore", "cornice_basso", "cornice_alto", "transizione_sup", "retro_alto"]
    verts = np.array([K.V[k] for k in names]); verts[0] = (0, 0); verts[-1][0] = 0
    radii = [0, K.R["stacco_inferiore"], 0, 0, K.R["transizione_sup"], 0]
    prims = P.primitives(verts, radii)
    wp = cq.Workplane("XZ").moveTo(*(prims[0][1] * D))
    for p in prims:
        wp = wp.lineTo(*(p[2] * D)) if p[0] == "line" else wp.threePointArc(tuple(p[2] * D), tuple(p[3] * D))
    s = wp.close().extrude(W, both=True).val()
    xe = V["cornice_basso"][0] + 5
    we = W_REAR + (W - W_REAR) * xe / X_RING
    plan = cq.Workplane("XY").polyline([(0, -W_REAR / 2), (xe, -we / 2), (xe, we / 2), (0, W_REAR / 2)]).close().extrude(2 * D).translate((0, 0, -D / 2)).val()
    s = s.intersect(plan); s = max(s.Solids(), key=lambda q: q.Volume())
    cb = V["cornice_basso"]; v = V["cornice_alto"] - cb; v /= np.linalg.norm(v); n = np.array([v[1], -v[0]])
    def on_ring(p): return abs((p.x - cb[0]) * n[0] + (p.z - cb[1]) * n[1]) < 1e-3
    edges = []
    for e in s.Edges():
        a, b = e.startPoint(), e.endPoint()
        side = abs(abs(a.y) - (W_REAR + (W - W_REAR) * a.x / X_RING) / 2) < 1e-2 and abs(abs(b.y) - (W_REAR + (W - W_REAR) * b.x / X_RING) / 2) < 1e-2 and a.y * b.y > 0
        if side and not (a.x < 1e-3 and b.x < 1e-3) and not (on_ring(a) and on_ring(b)): edges.append(e)
    s = s.fillet(R_LONG, edges)
    rear = min(s.Faces(), key=lambda f: f.Center().x)
    s = s.fillet(REAR_EDGE_R, rear.Edges())
    assert s.isValid()
    return s

def dome_geometry():
    cb, ct = V["cornice_basso"], V["cornice_alto"]; fb, ft = V["cupola_basso"], V["cupola_alto"]
    front = _chain(fb, ft)                                   # profilo frontale della calotta (con raccordi)
    ch = (ft - fb) / np.linalg.norm(ft - fb); nrm = np.array([ch[1], -ch[0]])
    sag = float(np.max((front - fb) @ nrm))
    return cb, ct, fb, ft, nrm, sag

def dome(sag_override=None, front_fillet=None):
    cb, ct, fb, ft, nrm, sag = dome_geometry()
    sag = sag_override or sag
    e = 1.35                                                 # prolungamento del prisma oltre la sezione frontale
    fb2, ft2 = cb + (fb - cb) * e, ct + (ft - ct) * e
    prism = cq.Solid.makeLoft([section(cb, ct, W, R_LONG), section(fb2, ft2, W, R_LONG)], True)
    c = np.linalg.norm(ft - fb); Rs = c * c / (8 * sag) + sag / 2
    mid = (fb + ft) / 2; cen = mid + nrm * (sag - Rs)
    sph = cq.Solid.makeSphere(Rs, Vec(cen[0], 0, cen[1]))
    sph = sph.rotate(Vec(cen[0], 0, cen[1]), Vec(cen[0], 0, cen[1] + 1), 180)   # cucitura della sfera lontana dalla calotta
    d = prism.intersect(sph)
    d = d.Solids()[0] if d.ShapeType() == "Compound" else d
    sph_edges = [e for f in d.Faces() if f.geomType() == "SPHERE" for e in f.Edges()]
    rim = [e for e in sph_edges if sum(e.isSame(o) for o in sph_edges) == 1]      # esclude la cucitura della sfera
    rr = front_fillet or 0.5 * (K.R["cupola_alto"] + K.R["cupola_basso"]) * D
    for r in (rr, rr * 0.7, rr * 0.4):
        try:
            f = d.fillet(r, rim)
            if f.isValid(): return f, dict(sphere_radius=Rs, sagitta=sag, front_fillet=r)
        except Exception:
            pass
    return d, dict(sphere_radius=Rs, sagitta=sag, front_fillet=0.0)

def ring(th=None, proud=None):
    """cornice cromata tra scocca e calotta."""
    th = th or 2.2 * K.SCALE * 1.4; proud = proud or 1.0 * K.SCALE
    cb, ct = V["cornice_basso"], V["cornice_alto"]; v = (ct - cb) / np.linalg.norm(ct - cb); n = np.array([v[1], -v[0]])
    def plate(off, grow):
        b, t = cb - v * grow + n * off, ct + v * grow + n * off
        return section(b, t, W + 2 * grow, R_LONG + grow)
    outer = cq.Solid.makeLoft([plate(-th / 2, proud), plate(th / 2, proud)], True)
    inner = cq.Solid.makeLoft([plate(-th, -4.0), plate(th, -4.0)], True)
    return outer.cut(inner)

# ---- feritoie laterali (lettura manuale delle foto di profilo, +/-2 px; coordinate normalizzate sulla profondita') ----
LOUVRE_X = (0.115, 0.415)            # estensione in x (entrambe i lati)
LOUVRE_RIGHT_Z = (0.516, 0.500, 0.080, 0.062)          # lato destro (foto 09703_02): due coppie di feritoie
LOUVRE_LEFT_Z = tuple(np.linspace(0.048, 0.503, 14))   # lato sinistro (foto 09703_03): griglia di 14 feritoie
LOUVRE_H = 1.6; LOUVRE_DEPTH = 3.0   # mm alla scala mini (originale ~2 mm): asole cieche finche' la scocca non e' svuotata

def louvre_cutters(depth=LOUVRE_DEPTH):
    x0, x1 = LOUVRE_X[0] * D, LOUVRE_X[1] * D; out = []
    wmin = min(width_at(x0), width_at(x1)) / 2
    right = LOUVRE_LEFT_Z if K.CFG["geometry"].get("louvre_right") == "grille" else LOUVRE_RIGHT_Z
    for sgn, zs in ((-1, right), (1, LOUVRE_LEFT_Z)):      # lato destro del televisore = -Y
        for z in zs:
            y0 = wmin - depth if sgn > 0 else -wmin - 20
            out.append(cq.Solid.makeBox(x1 - x0, depth + 20, LOUVRE_H, Vec(x0, y0, z * D - LOUVRE_H / 2)))
    return out

def build():
    s = shell(); d, info = dome(); r = ring()
    for c in louvre_cutters(): s = s.cut(c)
    s = max(s.Solids(), key=lambda q: q.Volume())
    return {"shell": s, "dome": d.cut(r), "ring": r}, info

if __name__ == "__main__":
    import trimesh
    parts, info = build()
    out = os.path.join(K.ROOT, "exports")
    asm = cq.Assembly(name="algol_mini_outer_v1")
    col = {"shell": K.CFG["colors"]["body"], "dome": "#2a2624", "ring": K.CFG["colors"]["handle"]}
    for n, s in parts.items():
        bb = s.BoundingBox(); v, f = s.tessellate(0.05, 0.1); tm = trimesh.Trimesh([p.toTuple() for p in v], f)
        print(f"{n:6s} valido={s.isValid()} chiuso={tm.is_watertight} bbox {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm  vol {s.Volume()/1000:.0f} cm3")
        cq.exporters.export(cq.Workplane(obj=s), os.path.join(out, "STEP", f"outer_v1_{n}.step"))
        tm.export(os.path.join(out, "STL", f"outer_v1_{n}.stl"))
        h = col[n].lstrip("#"); asm.add(s, name=n, color=cq.Color(*[int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]))
    asm.save(os.path.join(out, "STEP", "algol_mini_outer_v1.step"))
    print("calotta:", {k: round(v, 2) for k, v in info.items()}, f"| W_retro {W_REAR:.1f}  R_retro {R_REAR:.1f}  R_fronte {R_FRONT:.1f}  raccordo perimetro retro {REAR_EDGE_R:.1f} mm")

def vented_shell(trim):
    """Offset the original exterior inward, leaving the sloped front open."""
    outer = shell()
    front = max(outer.Faces(), key=lambda face: face.Center().x if face.geomType() == "PLANE" else -1)
    wall = K.CFG["manufacturing"]["wall_thickness"]
    hollow = outer.shell([front], -wall)
    assert hollow.isValid()
    # Extend past the lower fillet and the full taper of the sides.
    case = hollow.cut(*louvre_cutters(depth=W_REAR / 2)).cut(trim)
    assert case.isValid() and len(case.Solids()) == 1
    return case.Solids()[0]
