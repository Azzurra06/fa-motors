"""Voiture principale, modelisee pour le projet (SUV urbain, sans marque ni logo).

Usage : python3 vehicule.py <sortie.glb>     exporte le modele
Repere de construction : avant vers -Y, sol a z = 0, metres. Demi-voiture (x >= 0) en miroir.

La carrosserie est une pile d'anneaux fermes, du bas de caisse au pavillon (CAGE), lissee par
subdivision. Vitres, optiques et garnitures sont des contours projetes sur cette surface (piece).
"""
import math
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

ESSIEUX = (-1.30, 1.305)
ROUE = 0.347
# Chaque anneau : 17 points (x, y, z) du milieu avant au milieu arriere.
CAGE = [
    # bas de caisse
    [(0.0, -2.02, 0.215), (0.36, -2.01, 0.215), (0.598, -1.97, 0.22), (0.726, -1.83, 0.225), (0.788, -1.7, 0.23), (0.8, -1.3, 0.23), (0.8, -0.86, 0.225), (0.8, -0.35, 0.22), (0.8, 0.2, 0.22), (0.8, 0.72, 0.225), (0.8, 1.0, 0.235), (0.8, 1.33, 0.25), (0.79, 1.7, 0.28), (0.75, 1.9, 0.31), (0.62, 2.02, 0.33), (0.34, 2.06, 0.33), (0, 2.07, 0.33)],
    # jupe
    [(0.0, -2.105, 0.27), (0.37, -2.09, 0.27), (0.638, -2.02, 0.275), (0.771, -1.86, 0.28), (0.84, -1.7, 0.28), (0.862, -1.3, 0.28), (0.862, -0.86, 0.28), (0.858, -0.35, 0.28), (0.858, 0.2, 0.28), (0.86, 0.72, 0.285), (0.862, 1.0, 0.29), (0.862, 1.33, 0.3), (0.852, 1.72, 0.33), (0.8, 1.95, 0.36), (0.65, 2.075, 0.38), (0.35, 2.115, 0.38), (0, 2.125, 0.38)],
    # creux de portiere
    [(0.0, -2.14, 0.42), (0.385, -2.118, 0.42), (0.663, -2.04, 0.42), (0.798, -1.87, 0.42), (0.86, -1.7, 0.43), (0.88, -1.3, 0.44), (0.868, -0.86, 0.42), (0.848, -0.35, 0.42), (0.848, 0.2, 0.42), (0.866, 0.72, 0.43), (0.88, 1.0, 0.44), (0.886, 1.33, 0.45), (0.874, 1.74, 0.47), (0.825, 1.985, 0.49), (0.67, 2.115, 0.5), (0.36, 2.15, 0.5), (0, 2.158, 0.5)],
    # milieu de portiere
    [(0.0, -2.15, 0.6), (0.385, -2.125, 0.6), (0.658, -2.04, 0.6), (0.798, -1.86, 0.6), (0.864, -1.69, 0.62), (0.886, -1.3, 0.64), (0.876, -0.86, 0.62), (0.862, -0.35, 0.6), (0.862, 0.2, 0.6), (0.876, 0.72, 0.62), (0.888, 1.0, 0.64), (0.88, 1.33, 0.66), (0.858, 1.74, 0.66), (0.818, 1.985, 0.66), (0.67, 2.115, 0.665), (0.36, 2.15, 0.665), (0, 2.158, 0.665)],
    # epaule
    [(0.0, -2.14, 0.78), (0.385, -2.112, 0.78), (0.653, -2.018, 0.78), (0.788, -1.83, 0.78), (0.854, -1.67, 0.795), (0.88, -1.3, 0.81), (0.88, -0.86, 0.8), (0.878, -0.35, 0.79), (0.878, 0.2, 0.79), (0.882, 0.72, 0.8), (0.886, 1.0, 0.82), (0.872, 1.328, 0.84), (0.832, 1.732, 0.84), (0.782, 1.95, 0.84), (0.63, 2.06, 0.84), (0.35, 2.085, 0.84), (0, 2.091, 0.84)],
    # arete haute
    [(0.0, -2.085, 0.915), (0.385, -2.055, 0.912), (0.638, -1.955, 0.905), (0.761, -1.76, 0.905), (0.828, -1.61, 0.915), (0.862, -1.28, 0.925), (0.866, -0.86, 0.925), (0.866, -0.35, 0.925), (0.866, 0.2, 0.935), (0.866, 0.72, 0.95), (0.862, 1.0, 0.965), (0.836, 1.325, 0.98), (0.773, 1.722, 0.985), (0.723, 1.925, 0.985), (0.595, 2.025, 0.985), (0.33, 2.05, 0.985), (0, 2.057, 0.985)],
    # capot, ceinture de caisse
    [(0.0, -1.94, 0.985), (0.37, -1.92, 0.98), (0.583, -1.82, 0.97), (0.691, -1.63, 0.965), (0.763, -1.47, 0.972), (0.81, -1.18, 0.985), (0.832, -0.86, 0.985), (0.832, -0.35, 0.985), (0.83, 0.2, 0.998), (0.826, 0.72, 1.02), (0.818, 1.0, 1.035), (0.784, 1.322, 1.055), (0.71, 1.692, 1.062), (0.662, 1.89, 1.062), (0.555, 1.99, 1.062), (0.31, 2.017, 1.062), (0, 2.025, 1.062)],
    # capot
    [(0.0, -1.46, 1.045), (0.34, -1.44, 1.042), (0.555, -1.39, 1.03), (0.665, -1.25, 1.018), (0.715, -1.14, 1.012), (0.755, -0.98, 1.01), (0.79, -0.8, 1.012), (0.8, -0.35, 1.012), (0.798, 0.2, 1.026), (0.792, 0.72, 1.058), (0.782, 1.0, 1.076), (0.744, 1.319, 1.106), (0.67, 1.662, 1.132), (0.627, 1.83, 1.11), (0.525, 1.92, 1.082), (0.3, 1.947, 1.078), (0, 1.955, 1.078)],
    # pied de pare-brise, bas des vitres
    [(0.0, -1.09, 1.062), (0.32, -1.07, 1.06), (0.525, -1.03, 1.054), (0.632, -0.945, 1.05), (0.685, -0.915, 1.046), (0.722, -0.84, 1.042), (0.755, -0.72, 1.04), (0.772, -0.35, 1.04), (0.77, 0.2, 1.058), (0.764, 0.72, 1.088), (0.753, 1.0, 1.112), (0.727, 1.317, 1.158), (0.655, 1.56, 1.205), (0.612, 1.735, 1.16), (0.505, 1.845, 1.118), (0.29, 1.872, 1.112), (0, 1.88, 1.11)],
    # milieu des vitres
    [(0.0, -0.66, 1.268), (0.32, -0.645, 1.266), (0.515, -0.61, 1.26), (0.612, -0.535, 1.252), (0.655, -0.51, 1.246), (0.684, -0.44, 1.242), (0.704, -0.36, 1.24), (0.712, -0.12, 1.242), (0.712, 0.24, 1.25), (0.708, 0.7, 1.262), (0.698, 0.97, 1.268), (0.676, 1.27, 1.285), (0.65, 1.49, 1.3), (0.61, 1.64, 1.282), (0.505, 1.715, 1.286), (0.28, 1.745, 1.288), (0, 1.753, 1.288)],
    # bord du pavillon
    [(0.0, -0.23, 1.452), (0.3, -0.22, 1.45), (0.48, -0.195, 1.443), (0.566, -0.13, 1.432), (0.598, -0.11, 1.424), (0.618, -0.04, 1.42), (0.63, 0.04, 1.42), (0.636, 0.2, 1.424), (0.638, 0.4, 1.427), (0.634, 0.74, 1.424), (0.626, 0.98, 1.417), (0.612, 1.24, 1.406), (0.596, 1.43, 1.396), (0.572, 1.56, 1.388), (0.48, 1.615, 1.39), (0.27, 1.64, 1.394), (0, 1.65, 1.396)],
    # pavillon
    [(0.0, -0.1, 1.488), (0.27, -0.09, 1.486), (0.425, -0.07, 1.478), (0.505, -0.01, 1.469), (0.535, 0.01, 1.464), (0.552, 0.08, 1.462), (0.56, 0.16, 1.462), (0.564, 0.32, 1.466), (0.564, 0.5, 1.468), (0.56, 0.76, 1.463), (0.552, 0.97, 1.456), (0.538, 1.19, 1.444), (0.52, 1.36, 1.432), (0.49, 1.47, 1.423), (0.4, 1.515, 1.424), (0.23, 1.53, 1.427), (0, 1.535, 1.428)],
]
# Aretes marquees : (anneau, colonnes, force) et (colonne, anneaux, force).
PLIS_ANNEAU = [(5, 0, 5, .55), (5, 5, 13, .25), (5, 13, 16, .3), (8, 0, 16, .5), (10, 0, 5, .3), (10, 5, 12, .35), (10, 12, 16, .8)]
PLIS_COLONNE = [(5, 8, 11, .45), (13, 8, 11, .5)]
# Pavillon : grille interieure qui ferme le dernier anneau.
DOS = [(.16, 1.500), (.40, 1.506), (.66, 1.503), (.88, 1.495), (1.08, 1.482), (1.28, 1.466)]


def neuf():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def lier(nom, mesh, mats=()):
    o = bpy.data.objects.new(nom, mesh)
    bpy.context.scene.collection.objects.link(o)
    for m in mats:
        o.data.materials.append(m)
    return o


def rampe(x, a, b):
    t = min(1, max(0, (x - a) / (b - a))); return t


def doux(x, a, b):
    t = rampe(x, a, b); return t * t * (3 - 2 * t)


def pli(d, l, w=.035):
    """Rampe dont le pied est arrondi sur `w` : un pli net, sans escalier dans le maillage."""
    t = max(0, d + w / 2); q = t * t / (2 * w) if t < w else t - w / 2
    return l * .5 * (1 + math.tanh((q / l - .5) * 2)) / l - .5 * (1 - math.tanh(1)) if q > 0 else 0


def sculpter(p):
    """Facettes des flancs : pli diagonal de la portiere arriere, creux des bas de porte."""
    x, y, z = p; s = 1 if x > 0 else -1
    if abs(x) < .6 or z > 1.06 or z < .33: return p
    # Distance signee au pli qui descend de la ceinture vers le passage de roue arriere
    d = (y - .40) * .62 + (z - 1.03) * .785
    a = .017 * pli(d, .20) * (1 - doux(y, 1.25, 1.75)) * (1 - doux(z, .95, 1.05)) * (1 if y > .1 else 0)
    # Aile avant : epaulement symetrique, plus discret
    e = -(y + .72) * .75 + (z - .98) * .66
    a += .010 * pli(e, .16) * doux(y, -1.75, -1.35) * (1 - doux(z, .92, 1.02)) * (1 if y < -.45 else 0)
    # Bas de portiere : gorge a arete vive
    m = doux(y, -.80, -.55) * (1 - doux(y, .55, .82)); h = z - (.475 + .03 * (y + .8))
    a -= .013 * m * (doux(h, -.085, 0) if h < 0 else 1 - doux(h, 0, .18))
    return Vector((x + s * a, y, z))


def carrosserie(niveau=4):
    """Surface lisse de la caisse entiere, faces orientees vers l'exterieur."""
    bm = bmesh.new()
    n = 17
    A = [[bm.verts.new(p) for p in r] for r in CAGE]
    for a, b in zip(A, A[1:]):
        for i in range(n - 1):
            f = bm.faces.new((a[i], b[i], b[i + 1], a[i + 1]))
            f.material_index = 1 if a is A[8] or a is A[9] or a is A[10] else 0
    # Pavillon : le dernier anneau est relie a l'axe par des quads.
    h = A[-1]
    axe = [h[0]] + [bm.verts.new((0, y, z)) for y, z in DOS] + [h[-1]]
    r = h[1:-1]  # 15 points, 8 points d'axe : bandes transversales
    L = [bm.verts.new((.27, y + .0, z - .006)) for y, z in DOS]
    # avant : h1,h2,h3 -> premiere rangee
    bm.faces.new((h[0], h[1], L[0], axe[1]))
    bm.faces.new((h[1], h[2], h[3], L[0])); bm.faces.new((h[3], h[4], h[5], L[0]))
    bm.faces.new((h[5], h[6], h[7], L[0]))
    bm.faces.new((L[0], h[7], h[8], L[1])); bm.faces.new((L[1], h[8], h[9], L[2])) ; bm.faces.new((L[2], h[9], h[10], L[3])) ; bm.faces.new((L[3], h[10], h[11], L[4]))
    bm.faces.new((L[4], h[11], h[12], L[5]))
    bm.faces.new((h[12], h[13], h[14], L[5])); bm.faces.new((h[14], h[15], h[16], L[5])) if False else None
    bm.faces.new((L[5], h[14], h[15], axe[7])) if False else None
    bm.faces.new((h[14], h[15], axe[6], L[5])); bm.faces.new((h[15], h[16], axe[6]))
    for i in range(5):
        bm.faces.new((axe[i + 1], L[i], L[i + 1], axe[i + 2]))
    me = bpy.data.meshes.new("caisse")
    for f in bm.faces:
        if all(v.co.z > 1.4 for v in f.verts): f.material_index = 1
    cl = bm.edges.layers.float.new("crease_edge")
    for k, i0, i1, v in PLIS_ANNEAU:
        for i in range(i0, i1):
            e = bm.edges.get((A[k][i], A[k][i + 1]))
            e[cl] = v
    for i, k0, k1, v in PLIS_COLONNE:
        for k in range(k0, k1):
            bm.edges.get((A[k][i], A[k + 1][i]))[cl] = v
    bm.to_mesh(me); bm.free()
    o = lier("caisse", me)
    but = [v.co.copy() for v in me.vertices]
    m = o.modifiers.new("m", "MIRROR"); m.use_clip = True; m.merge_threshold = 1e-4
    s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = 2
    # La subdivision retrecit la cage : on la corrige pour que la surface passe par les points voulus.
    for _ in range(5):
        dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg).data
        ecart = [but[i] - ev.vertices[i].co for i in range(len(but))]
        for v, d in zip(me.vertices, ecart):
            v.co += d * 0.8
            if abs(but[v.index].x) < 1e-6: v.co.x = 0
        me.update()
    print("ecart max", max(d.length for d in ecart))
    s.levels = s.render_levels = niveau
    dg = bpy.context.evaluated_depsgraph_get()
    me2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o)
    bm = bmesh.new(); bm.from_mesh(me2); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if max(bm.verts, key=lambda v: v.co.z).normal.z < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    for v in bm.verts: v.co = sculpter(v.co)
    for f in bm.faces: f.smooth = True
    bm.to_mesh(me2); bm.free()
    return lier("caisse", me2)


# ---------------------------------------------------------------- outils
MAT = {}


def matieres():
    def m(nom, couleur, rug=0.4, metal=0.0, **kw):
        x = bpy.data.materials.new(nom); x.use_nodes = True
        b = next(n for n in x.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*couleur, 1); b.inputs["Roughness"].default_value = rug; b.inputs["Metallic"].default_value = metal
        for k, v in kw.items(): b.inputs[k.replace("_", " ")].default_value = v
        MAT[nom] = x
    m("Laque", (0.007, 0.027, 0.070), 0.24, 0.5, Coat_Weight=1.0, Coat_Roughness=0.02)
    m("NoirLaque", (0.004, 0.0045, 0.006), 0.07)
    m("Carbone", (0.012, 0.0125, 0.014), 0.55)
    m("Joint", (0.001, 0.001, 0.0012), 0.9)
    m("Chrome", (0.62, 0.65, 0.70), 0.16, 1.0)
    m("Calandre", (0.30, 0.32, 0.36), 0.30, 1.0)
    m("Satin", (0.20, 0.21, 0.23), 0.36, 0.9)
    m("Glass", (0.01, 0.014, 0.02), 0.01)
    m("Optique", (0.05, 0.055, 0.065), 0.12, 0.7)
    for n, c in (("Headlight", (0.80, 0.90, 1.0)), ("Brakelight", (1.0, 0.02, 0.015)), ("Dashboard", (0.25, 0.5, 1.0))):
        m(n, tuple(v * 0.35 for v in c), 0.25, 0.0, Emission_Color=(*c, 1), Emission_Strength=0.25 if n == "Dashboard" else 1.0)
    m("Rouge", (0.35, 0.006, 0.006), 0.2)
    m("Tireside", (0.010, 0.0105, 0.012), 0.62)
    m("Jante", (0.010, 0.011, 0.013), 0.22, 0.4)
    m("JanteUsinee", (0.74, 0.76, 0.80), 0.38, 1.0)
    m("Brake", (0.02, 0.10, 0.62), 0.3)
    m("Disque", (0.32, 0.33, 0.35), 0.35, 1.0)
    m("Interieur", (0.018, 0.019, 0.023), 0.7)
    m("Sellerie", (0.012, 0.03, 0.09), 0.6)


def maille(nom, V, F, mat, lisse=True):
    me = bpy.data.meshes.new(nom); me.from_pydata([tuple(v) for v in V], [], F); me.validate()
    o = lier(nom, me, [MAT[mat]])
    if lisse:
        for p in me.polygons: p.use_smooth = True
    return o


def symetrie(V, F):
    n = len(V)
    return V + [Vector((-v[0], v[1], v[2])) for v in V], F + [tuple(n + i for i in reversed(f)) for f in F]


def dedans(p, C):
    r = False
    for (x1, y1), (x2, y2) in zip(C, C[1:] + C[:1]):
        if (y1 > p[1]) != (y2 > p[1]) and p[0] < (x2 - x1) * (p[1] - y1) / (y2 - y1) + x1: r = not r
    return r


def bord_dist(p, C):
    d = 9
    for a, b in zip(C, C[1:] + C[:1]):
        ax, ay = b[0] - a[0], b[1] - a[1]; l = ax * ax + ay * ay or 1e-12
        t = max(0, min(1, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / l))
        d = min(d, math.hypot(p[0] - a[0] - t * ax, p[1] - a[1] - t * ay))
    return d


def arrondir(C, r, pas):
    """Coins adoucis (Bezier quadratique), cotes subdivises."""
    n, P = len(C), []
    for i in range(n):
        a, b, c = (Vector(C[i - 1]), Vector(C[i]), Vector(C[(i + 1) % n]))
        ab, cb = (a - b), (c - b); k = min(r, ab.length * 0.45, cb.length * 0.45)
        p, q = b + ab.normalized() * k, b + cb.normalized() * k
        m = max(2, int(k / 0.004)) if k > 0.002 else 1
        m = min(m, 8)
        P += [p * (1 - t) ** 2 + b * (2 * t * (1 - t)) + q * t * t for t in [j / m for j in range(m + 1)]] if k > 0.0005 else [b]
    R = []
    for a, b in zip(P, P[1:] + P[:1]):
        m = max(1, math.ceil((b - a).length / pas)); R += [tuple(a + (b - a) * j / m) for j in range(m)]
    S = []
    for p in R:
        if not S or math.hypot(p[0] - S[-1][0], p[1] - S[-1][1]) > 4e-4: S.append(p)
    return S


class Caisse:
    """Surface de reference : tout ce qui habille la voiture y est projete."""

    def __init__(self, o):
        self.o = o; self.bv = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get())

    def plan(self, pts, n=None):
        c = sum((Vector(p) for p in pts), Vector()) / len(pts)
        if n is None:
            n = sum((self.bv.find_nearest(Vector(p))[1] for p in pts), Vector())
        n = Vector(n).normalized(); u = Vector((0, 0, 1)).cross(n)
        u = u.normalized() if u.length > 0.2 else Vector((1, 0, 0)); return c, n, u, n.cross(u)

    def entier(self, pts, axe):
        pts = [Vector(p) for p in pts]
        if axe:
            for i in (0, -1): pts[i] = Vector((0, pts[i].y, pts[i].z))
            pts = pts + [Vector((-p.x, p.y, p.z)) for p in reversed(pts[1:-1])]
        return pts

    def piece(self, nom, pts, mat, e=0.004, axe=False, n=None, r=0.008, pas=0.022, bord=0.012, creux=0.0, double=True):
        pts = self.entier(pts, axe); c, n, u, v = self.plan(pts, n)
        C = [((p - c).dot(u), (p - c).dot(v)) for p in pts]
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(C, C[1:] + C[:1])) < 0: C.reverse()
        C = arrondir(C, r, min(pas, 0.02)); N = len(C); ins = min(0.003, pas / 4)
        I = []
        for i in range(N):
            a, b = Vector(C[i - 1]), Vector(C[(i + 1) % N]); t = (b - a).normalized(); q = (C[i][0] - t.y * ins, C[i][1] + t.x * ins)
            I.append(q)
        I2 = [q for q in I if dedans(q, C) and bord_dist(q, C) > ins * 0.6]
        xs, ys = [p[0] for p in C], [p[1] for p in C]; G = []
        y, k = min(ys), 0
        while y < max(ys):
            x = min(xs) + (pas / 2 if k % 2 else 0)
            while x < max(xs):
                if dedans((x, y), C) and bord_dist((x, y), C) > pas * 0.45: G.append((x, y))
                x += pas
            y += pas * 0.866; k += 1
        P = [Vector(p) for p in C + I2 + G]
        W, _, F, *_ = delaunay_2d_cdt(P, [(i, (i + 1) % N) for i in range(N)], [], 0, 1e-6)
        F = [f for f in F if dedans(((W[f[0]][0] + W[f[1]][0] + W[f[2]][0]) / 3, (W[f[0]][1] + W[f[1]][1] + W[f[2]][1]) / 3), C)]
        V3, No = [], []
        for w in W:
            o = c + u * w[0] + v * w[1]; h = self.bv.ray_cast(o + n * 0.5, -n, 1.0)
            if h[0] is None or h[1].dot(n) < 0.02: h = self.bv.find_nearest(o)
            d = bord_dist(w, C); k = min(1, d / ins) if e > 0 else 1
            V3.append(h[0] + h[1] * (e - creux * min(1, d / 0.012))); No.append(h[1])
        F = [tuple(f) if (W[f[1]] - W[f[0]]).cross(W[f[2]] - W[f[0]]) > 0 else tuple(reversed(f)) for f in F]
        # Tranche : le bord replonge dans la caisse.
        # Sommets dedoubles : l'arete reste franche et la lumiere ne bave pas sur la face.
        m = len(V3); V3 += V3[:N] + [V3[i] - No[i] * (bord + e) for i in range(N)]
        F += [(m + i, m + N + i, m + N + (i + 1) % N, m + (i + 1) % N) for i in range(N)]
        if double and not axe: V3, F = symetrie(V3, F)
        return maille(nom, V3, F, mat)

    def ruban(self, nom, pts, mat="Joint", l=0.0018, e=0.0007, axe=False, ferme=False, bombe=0.0, double=True, pas=0.014):
        pts = [Vector(p) for p in pts]
        if axe: pts = [Vector((-p.x, p.y, p.z)) for p in reversed(pts[1:])] + pts
        if ferme: pts = pts + pts[:1]
        P = []
        for i in range(len(pts) - 1):  # Catmull-Rom centripete simplifiee
            p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
            m = max(1, math.ceil((p2 - p1).length / pas))
            for j in range(m):
                t = j / m
                P.append(p1.lerp(p2, t) if ferme else 0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
        if not ferme: P.append(pts[-1])
        H = [self.bv.find_nearest(p) for p in P]; V3, F = [], []; n = len(H)
        for i, h in enumerate(H):
            a, b = H[(i - 1) % n if ferme else max(i - 1, 0)][0], H[(i + 1) % n if ferme else min(i + 1, n - 1)][0]
            s = (b - a).cross(h[1]).normalized()
            for k, z in ((-1, e * 0.2), (-0.7, e + bombe * 0.7), (0, e + bombe), (0.7, e + bombe * 0.7), (1, e * 0.2)):
                q = self.bv.find_nearest(h[0] + s * l * k); V3.append(q[0] + q[1] * z)
        for i in range(n if ferme else n - 1):
            for k in range(4):
                a, b = i * 5 + k, ((i + 1) % n) * 5 + k; F.append((a, a + 1, b + 1, b))
        if double and not axe: V3, F = symetrie(V3, F)
        return maille(nom, V3, F, mat)

    def percer(self, pts, axe=False, n=None, marge=0.003):
        """Marque les faces de la caisse situees sous une vitre."""
        pts = self.entier(pts, axe); c, n, u, v = self.plan(pts, n); C = [((p - c).dot(u), (p - c).dot(v)) for p in pts]; R = set()
        for S in ((1, -1) if not axe else (1,)):
            for f in self.o.data.polygons:
                q = Vector((f.center.x * S, f.center.y, f.center.z)); no = Vector((f.normal.x * S, f.normal.y, f.normal.z)); d = q - c
                if abs(d.dot(n)) < 0.4 and no.dot(n) > 0.1:
                    w = (d.dot(u), d.dot(v))
                    if dedans(w, C) and bord_dist(w, C) > marge: R.add(f.index)
        return R


def boite(nom, centre, taille, mat, rot=(0, 0, 0), bis=0.01, seg=3, double=False, sub=0):
    os = []
    for s in ((1, -1) if double else (1,)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(centre[0] * s, centre[1], centre[2]), rotation=(rot[0], rot[1] * s, rot[2] * s))
        o = bpy.context.object; o.name = nom; o.scale = taille; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        if sub:
            m = o.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = sub
        else:
            m = o.modifiers.new("b", "BEVEL"); m.width = bis; m.segments = seg
        bpy.ops.object.shade_smooth() if sub else bpy.ops.object.shade_auto_smooth()
        o.data.materials.append(MAT[mat]); os.append(o)
    return os


def tour(nom, profil, mat, N=72, part=1.0):
    """Solide de revolution autour de l'axe X : profil = [(x, r)]."""
    a = lambda i: 2 * math.pi * (i / N - (.25 if part < 1 else 0))
    V3 = [(x, r * math.sin(a(i)), r * math.cos(a(i))) for i in range(N) for x, r in profil]; m = len(profil); n = N if part == 1 else int(N * part)
    return maille(nom, V3, [(i * m + k, ((i + 1) % N) * m + k, ((i + 1) % N) * m + k + 1, i * m + k + 1) for i in range(n) for k in range(m - 1)], mat)


def roue():
    """Roue de reference, face exterieure vers +X, centree sur l'origine."""
    R, os = ROUE, []
    P = [(-.085, .222), (-.098, .235), (-.108, .270), (-.108, .305), (-.098, .328), (-.080, .3425), (-.045, R), (0, R + .0008), (.045, R), (.080, .3425), (.098, .328), (.108, .305), (.109, .270), (.099, .236), (.086, .222)]
    os.append(tour("pneu", P, "Tireside", 96))
    for x in (-.05, -.017, .017, .05):
        os.append(tour("rainure", [(x - .0045, R + .0004), (x - .004, R + .0012), (x + .004, R + .0012), (x + .0045, R + .0004)], "Joint", 96))
    os.append(tour("jante", [(-.085, .223), (-.08, .205), (0, .195), (.055, .203), (.078, .212), (.084, .219), (.086, .2235), (.082, .226)], "Jante", 96))
    os.append(tour("listel", [(.0862, .2205), (.0880, .2210), (.0882, .2235), (.0865, .2245)], "JanteUsinee", 96))
    os.append(tour("disque", [(-.02, .06), (-.02, .150), (.0, .150), (.0, .06)], "Disque", 64))
    os.append(tour("moyeu", [(.0, .001), (.072, .002), (.074, .024), (.070, .030), (.03, .040), (.0, .075)], "Jante", 48))

    def bras(pts, x0, x1, mat, ch=0.0):
        n = len(pts); V3 = [Vector((x1(r) if callable(x1) else x1, r * math.cos(a), r * math.sin(a))) for r, a in pts] + [Vector((x0, r * math.cos(a), r * math.sin(a))) for r, a in pts]
        os.append(maille("bras", V3, [tuple(range(n))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], mat, False))
    face = lambda r: .060 + .024 * min(1, max(0, (r - .04) / .16))
    def cart(L, a0, s):
        return [(math.hypot(x, y), a0 + math.atan2(s * y, x)) for x, y in L]
    d = math.radians
    for k in range(2):   # deux chevrons opposes, bras coudes a face usinee
        a0 = math.pi * k + math.pi / 2
        for s in (-1, 1):
            bras(cart([(.030, 0), (.080, 0), (.170, .128), (.134, .168), (.050, .036), (.030, .03)], a0, s), .012, lambda r: face(r) - .004, "Jante")
            bras(cart([(.040, .0006), (.073, .0006), (.1625, .135), (.143, .156), (.054, .020), (.040, .016)], a0, s), .02, face, "JanteUsinee")
            bras([(r, a0 + s * d(a)) for r, a in ((.213, 36), (.2145, 30), (.2145, 24), (.213, 18), (.168, 31))], .03, .082, "JanteUsinee")
            bras([(.222, a0 + s * d(a)) for a in range(56, 91, 4)] + [(.222, a0 + s * d(90.5))] + [(.207, a0 + s * d(90.5))] + [(.207, a0 + s * d(a)) for a in range(88, 55, -4)], .05, .0855, "JanteUsinee")
            bras([(.205, a0 + s * d(a)) for a in range(60, 93, 5)] + [(.045, a0 + s * d(90)), (.075, a0 + s * d(68)), (.125, a0 + s * d(57))], .03, .066, "Jante")
        bras([(.208, a0 + d(a)) for a in range(-28, 29, 7)] + [(.100, a0)], .02, .045, "Jante")
    os.append(tour("cache", [(.074, .0005), (.0775, .002), (.0775, .021), (.074, .024)], "NoirLaque", 40))
    return os


def joindre(os, nom):
    dg = bpy.context.evaluated_depsgraph_get(); L = []
    for o in os:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); L.append((o, me))
    for o, me in L:
        o.modifiers.clear(); o.data = me; o.matrix_world = Matrix.Identity(4)
    bpy.ops.object.select_all(action="DESELECT")
    for o in os: o.select_set(True)
    bpy.context.view_layer.objects.active = os[0]; bpy.ops.object.join(); os[0].name = nom
    return os[0]


# ---------------------------------------------------------------- vehicule
VITRES = {
    "pare_brise": ([(0, -1.070, 1.076), (.35, -1.050, 1.072), (.59, -.985, 1.066), (.668, -.90, 1.066), (.645, -.60, 1.20), (.553, -.205, 1.402), (.50, -.225, 1.424), (.28, -.255, 1.436), (0, -.262, 1.440)], True),
    "vitre_av": ([(.788, -.500, 1.040), (.743, -.518, 1.114), (.718, -.445, 1.194), (.684, -.320, 1.281), (.662, -.171, 1.340), (.655, -.007, 1.374), (.654, .167, 1.385), (.760, .144, 1.066)], False),
    "vitre_ar": ([(.656, .272, 1.385), (.655, 1.000, 1.360), (.738, .935, 1.146), (.758, .250, 1.076)], False),
    "vitre_ar2": ([(.656, 1.045, 1.352), (.722, 1.205, 1.178), (.735, .985, 1.152)], False),
    "custode": ([(.648, 1.090, 1.354), (.640, 1.340, 1.342), (.652, 1.452, 1.296), (.645, 1.560, 1.226), (.720, 1.262, 1.184)], False),
    "lunette": ([(0, 1.690, 1.352), (.30, 1.672, 1.350), (.548, 1.610, 1.345), (.572, 1.660, 1.300), (.600, 1.800, 1.140), (.49, 1.855, 1.128), (.30, 1.88, 1.124), (0, 1.895, 1.122)], True),
}


def construire(niveau=4):
    neuf(); matieres()
    o = carrosserie(niveau); o.data.materials.append(MAT["Laque"]); o.data.materials.append(MAT["NoirLaque"])
    K = Caisse(o); trous = set()
    for nom, (c, axe) in VITRES.items():
        K.piece(nom, c, "Glass", 0.004, axe, r=0.03, bord=0, pas=.03)
        trous |= K.percer(c, axe)
        K.ruban("cadre_" + nom, K.entier(c, axe), "NoirLaque", .024 if axe else .021, .0012, ferme=True, double=not axe)
    # Passages de roue
    for y in ESSIEUX:
        for f in o.data.polygons:
            if abs(f.center.x) > .5 and math.hypot(f.center.y - y, f.center.z - ROUE) < .435 and f.center.z < .85: trous.add(f.index)
        A = [math.radians(a) for a in range(-6, 187, 4)]
        ext = [(.9, y - .502 * math.cos(a), ROUE + .005 + .490 * math.sin(a)) for a in A]; inte = [(.9, y - .404 * math.cos(a), ROUE + .008 + .404 * math.sin(a)) for a in reversed(A)]
        K.piece("aile", ext + inte, "Carbone", .013, n=(1, 0, 0), r=0.012, bord=.035)
        for s in (1, -1):
            P = tour("passage", [(.42 * s, .01), (.42 * s, .415), (.84 * s, .425)], "Joint", 48, .5); P.location = (0, y, ROUE + .008)
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in trous], context="FACES"); bm.to_mesh(o.data); bm.free()

    # Bas de caisse et boucliers
    K.piece("bas_caisse", [(.86, -.84, .372), (.85, -.40, .378), (.85, .12, .383), (.86, .83, .390), (.86, .83, .235), (.85, -.84, .228)], "Carbone", .007, n=(1, 0, 0), r=.004)
    K.piece("levre", [(0, -2.12, .312), (.30, -2.11, .304), (.44, -2.095, .304), (.57, -2.07, .329), (.68, -2.0, .342), (.79, -1.87, .353), (.77, -1.86, .235), (.6, -1.97, .228), (0, -2.02, .224)], "Carbone", .006, True, n=(0, -1, 0), r=.004)
    K.piece("levre_c", [(.79, -1.93, .349), (.85, -1.74, .358), (.86, -1.60, .362), (.83, -1.60, .238), (.77, -1.92, .236)], "Carbone", .0055, n=(.94, -.34, 0), r=.004)
    K.piece("bouclier", [(0, 2.159, .645), (.39, 2.15, .643), (.72, 2.097, .643), (.775, 2.04, .638), (.775, 2.0, .372), (.6, 2.08, .372), (.28, 2.11, .352), (0, 2.12, .348)], "Carbone", .008, True, n=(0, 1, 0), r=.006)
    K.piece("bouclier_c", [(.872, 1.62, .498), (.872, 1.752, .502), (.864, 1.84, .524), (.844, 1.927, .602), (.80, 2.02, .636), (.74, 2.08, .640), (.72, 2.06, .374), (.80, 1.93, .366), (.85, 1.62, .30)], "Carbone", .0085, n=(.86, .5, 0), r=.006)
    K.piece("satin", [(0, 2.16, .620), (.395, 2.155, .619), (.594, 2.138, .617), (.640, 2.131, .594), (.627, 2.134, .580), (.426, 2.155, .585), (0, 2.164, .588)], "Satin", .013, True, n=(0, 1, 0), r=.004)
    K.ruban("pli_bouclier", [(0, 2.16, .50), (.45, 2.14, .50), (.62, 2.11, .49), (.68, 2.09, .44)], "Joint", .003, .0095, True)
    K.piece("antibrouillard", [(.8165, 2.0086, .528), (.758, 2.0766, .534), (.764, 2.050, .448), (.8198, 1.977, .438)], "Rouge", .013, r=.004)
    for s in (1, -1): boite("echappement", (.46 * s, 2.085, .338), (.13, .10, .035), "Chrome", bis=.012)

    # Hayon : bandeau noir, feux a trois griffes
    K.piece("bandeau", [(0, 1.99, 1.112), (.45, 1.95, 1.114), (.585, 1.87, 1.112), (.645, 1.83, 1.098), (.690, 1.80, 1.074), (.690, 1.92, 1.018), (.62, 1.99, 1.012), (.385, 2.042, 1.008), (0, 2.052, 1.006)], "NoirLaque", .006, True, n=(0, 1, .05), r=.004)
    K.piece("bandeau_c", [(.786, 1.585, .998), (.7104, 1.597, 1.087), (.683, 1.786, 1.074), (.638, 1.88, 1.098), (.625, 1.93, 1.06), (.660, 1.97, 1.017), (.715, 1.83, 1.010)], "NoirLaque", .0065, n=(.82, .57, .05), r=.004)
    for nom, y0 in (("a", 0), ("b", 1)):
        L = ([[(.6975, 1.795, 1.056), (.664, 1.902, 1.057), (.672, 1.911, 1.046), (.708, 1.797, 1.045)], [(.649, 1.927, 1.057), (.592, 1.980, 1.057), (.603, 1.985, 1.046), (.660, 1.933, 1.046)], [(.571, 1.99, 1.056), (.4845, 2.013, 1.056), (.497, 2.019, 1.045), (.583, 1.996, 1.045)]],
             [[(.720, 1.8115, 1.034), (.679, 1.9255, 1.035), (.687, 1.934, 1.024), (.731, 1.813, 1.023)], [(.664, 1.945, 1.035), (.607, 1.993, 1.035), (.618, 1.997, 1.024), (.673, 1.953, 1.024)], [(.588, 2.002, 1.035), (.504, 2.024, 1.035), (.516, 2.028, 1.024), (.600, 2.006, 1.024)]])[y0]
        for i, q in enumerate(L): K.piece(f"feu_{nom}{i}", q, "Brakelight", .0095, r=.002, bord=.004, pas=.012)
    K.piece("cuvette", [(0, 2.069, .908), (.41, 2.062, .910), (.405, 2.09, .82), (.382, 2.12, .752), (.33, 2.133, .724), (0, 2.139, .722)], "Laque", .002, True, n=(0, 1, 0), r=.03, creux=.014)
    K.piece("poignee_hayon", [(0, 2.069, .918), (.415, 2.062, .919), (.392, 2.07, .888), (0, 2.075, .892)], "NoirLaque", .010, True, n=(0, 1, 0), r=.004)
    boite("plaque_ar", (0, 2.128, .805), (.52, .012, .11), "NoirLaque", (math.radians(-9), 0, 0), .004)
    K.ruban("joint_hayon", [(.600, 1.83, 1.13), (.648, 1.93, 1.07), (.684, 1.953, 1.012), (.687, 2.0065, .919), (.700, 2.051, .797), (.7185, 2.097, .648)])
    K.ruban("joint_pc", [(0, 2.158, .650), (.39, 2.152, .649), (.72, 2.098, .650), (.815, 2.004, .634), (.846, 1.927, .608), (.866, 1.84, .531), (.874, 1.752, .508)], l=.003, axe=True)
    # Becquet : lame qui prolonge le pavillon
    V3, F = [], []; N = 24
    for i in range(N + 1):
        x = -.575 + 1.15 * i / N; q = (abs(x) / .575) ** 2.6; y0, z0 = 1.63 - .075 * q, 1.402 - .022 * q
        V3 += [(x, y0 - .14, z0 + .022), (x, y0 - .02, z0 + .014), (x, y0 + .085, z0 - .004), (x, y0 + .095, z0 - .013), (x, y0 + .086, z0 - .022), (x, y0 + .01, z0 - .030), (x, y0 - .10, z0 - .03)]
    F = [(i * 7 + k, i * 7 + k + 1, i * 7 + k + 8, i * 7 + k + 7) for i in range(N) for k in range(6)] + [tuple(range(6, -1, -1)), tuple(N * 7 + k for k in range(7))]
    b = maille("becquet", V3, F, "NoirLaque"); m = b.modifiers.new("e", "EDGE_SPLIT"); m.split_angle = math.radians(50)
    boite("feu_stop", (0, 1.700, 1.381), (.30, .012, .010), "Brakelight", bis=.003)
    maille("antenne", [(-.022, 1.31, 1.455), (.022, 1.31, 1.455), (-.024, 1.47, 1.440), (.024, 1.47, 1.440), (-.004, 1.455, 1.512), (.004, 1.455, 1.512), (-.004, 1.475, 1.506), (.004, 1.475, 1.506)], [(0, 1, 5, 4), (0, 4, 6, 2), (1, 3, 7, 5), (4, 5, 7, 6), (2, 6, 7, 3)], "NoirLaque", False)
    K.ruban("essuie_glace", [(0, 1.87, 1.150), (.18, 1.86, 1.158), (.34, 1.82, 1.185)], "Joint", .010, .012, double=False, bombe=.01)

    # Face avant
    CAL = [(0, -2.112, .866), (.213, -2.104, .866), (.377, -2.081, .872), (.43, -2.064, .884), (.489, -2.045, .888), (.515, -2.060, .844), (.583, -2.056, .789), (.505, -2.097, .721), (.412, -2.121, .641), (.385, -2.126, .631), (.239, -2.141, .629), (0, -2.15, .629)]
    K.piece("calandre", CAL, "Joint", .002, True, n=(0, -1, 0), r=.008)
    C2 = [(p[0], p[2]) for p in CAL]
    def sur(x, z, no=(0, -1, 0)):
        h = K.bv.ray_cast(Vector((x, -3, z)), Vector((0, 1, 0))); return h[0], h[1]
    V3, F = [], []
    def lamelle(a, b, l, ep, V3=V3, F=F):
        """Petite barrette a arete vive entre deux points (x, z) de la face avant."""
        (p, n), (q, m) = sur(*a), sur(*b); t = (q - p).normalized(); s = t.cross(n).normalized() * l; k = len(V3)
        for c, no in ((p, n), (q, m)): V3.extend([c - s, c - s * .35 + no * ep, c + s * .35 + no * ep, c + s])
        F.extend([(k + i, k + i + 1, k + i + 5, k + i + 4) for i in range(3)] + [(k, k + 1, k + 2, k + 3), (k + 7, k + 6, k + 5, k + 4)])
    Nz = 7
    for i in range(0, 12):
        for s in ((1, -1) if i else (1,)):
            for j in range(Nz):
                z1, z2 = .880 - (.248 / Nz) * j - .0015, .880 - (.248 / Nz) * (j + .97); dec = .0028 * (1 if j % 2 else -1)
                X = lambda z: (i * .0375 + (i * .0068) * (z - .63) / .25)
                a, b = (X(z1) + dec, z1), (X(z2) + dec, z2)
                lim = .40 + (.09) * (z1 - .63) / .25
                if a[0] < lim and dedans(b, C2_plein(C2)) and dedans((a[0], a[1] + .0), C2_plein(C2)):
                    lamelle((a[0] * s, a[1]), (b[0] * s, b[1]), .0052 - .00010 * i, .016)
    for j in range(9):   # ailettes horizontales vers les phares
        z = .842 - j * .0235; x0 = .418 + .09 * (z - .63) / .25; x1 = x0
        while dedans((x1 + .008, z - .004), C2_plein(C2)): x1 += .004
        if x1 - x0 > .02:
            for s in (1, -1): lamelle((x0 * s, z), (x1 * s, z - .003), .0042, .011)
    maille("lamelles", V3, F, "Calandre", False)
    BAS = [(0, -2.144, .492), (.275, -2.135, .496), (.454, -2.114, .507), (.556, -2.08, .362), (.492, -2.093, .340), (.133, -2.12, .318), (0, -2.12, .314)]
    K.piece("grille_basse", BAS, "Joint", .002, True, n=(0, -1, 0), r=.006)
    V3, F = [], []; B2 = C2_plein([(p[0], p[2]) for p in BAS])
    for j in range(8):
        z = .482 - j * .0205; x1 = .125
        while dedans((x1 + .012, z), B2): x1 += .004
        for s in (1, -1):
            n = 6
            for i in range(n): lamelle(((.125 + (x1 - .125) * i / n) * s, z), ((.125 + (x1 - .125) * (i + 1) / n) * s, z), .0055, .010, V3, F)
    maille("lames_basses", V3, F, "Carbone", False)
    K.piece("radar", [(0, -2.144, .488), (.112, -2.14, .488), (.098, -2.12, .325), (0, -2.12, .322)], "Carbone", .014, True, n=(0, -1, 0), r=.008)
    K.piece("lame", [(.098, -2.125, .327), (.0885, -2.119, .303), (.44, -2.095, .305), (.5695, -2.071, .331), (.556, -2.080, .362), (.479, -2.095, .337), (.134, -2.121, .315)], "Chrome", .012, r=.003, pas=.016)
    boite("plaque_av", (0, -2.166, .555), (.52, .012, .11), "NoirLaque", (math.radians(3), 0, 0), .004)
    # Griffes de jour
    K.piece("logement", [(.5215, -2.10, .544), (.588, -2.075, .643), (.642, -2.04, .705), (.704, -1.98, .7255), (.796, -1.837, .737), (.809, -1.838, .643), (.816, -1.842, .499), (.804, -1.865, .449), (.737, -1.967, .416), (.711, -1.998, .427), (.630, -2.06, .489)], "Carbone", .003, r=.014, pas=.018)
    K.piece("griffes_verre", [(.682, -2.006, .705), (.791, -1.849, .7265), (.795, -1.866, .616), (.768, -1.924, .442), (.734, -1.972, .436), (.640, -2.055, .500)], "NoirLaque", .007, r=.012, pas=.018)
    for i, q in enumerate(([(.704, -1.985, .703), (.716, -1.970, .7075), (.679, -2.028, .5057), (.6645, -2.039, .5117)], [(.737, -1.940, .714), (.748, -1.924, .717), (.7145, -1.995, .4755), (.7010, -2.009, .482)], [(.772, -1.883, .7216), (.784, -1.862, .7244), (.7495, -1.952, .4498), (.7355, -1.971, .457)])):
        K.piece(f"griffe{i}", q, "Headlight", .012, r=.003, pas=.012, bord=.006)
    # Phares : fond, modules, trait de lumiere, glace
    PH = [(.509, -2.062, .845), (.585, -2.053, .795), (.694, -1.9665, .801), (.784, -1.82, .811), (.806, -1.735, .866), (.757, -1.578, .955), (.683, -1.854, .922), (.534, -2.038, .876)]
    K.ruban("contour_phare", PH, "Joint", .005, .001, ferme=True)
    K.piece("phare_fond", PH, "NoirLaque", .003, r=.008, pas=.018)
    for i, q in enumerate(([(.600, -2.02, .872), (.648, -1.975, .884), (.650, -1.985, .840), (.606, -2.03, .832)], [(.668, -1.945, .889), (.706, -1.885, .900), (.710, -1.90, .851), (.672, -1.96, .843)], [(.724, -1.850, .905), (.752, -1.77, .918), (.762, -1.785, .862), (.730, -1.868, .854)])):
        K.piece(f"module{i}", q, "Optique", .006, r=.010, pas=.010, creux=.004); c = sum((Vector(p) for p in q), Vector()) / 4
        K.piece(f"lentille{i}", [c + (Vector(p) - c) * .42 for p in q], "Headlight", .0075, r=.006, pas=.008, bord=.004)
    K.ruban("trait_phare", [(.60, -2.043, .812), (.70, -1.957, .818), (.778, -1.822, .829), (.788, -1.755, .866)], "Optique", .0045, .006, bombe=.003)

    # Joints de carrosserie
    K.ruban("capot", [(0, -2.088, .909), (.385, -2.058, .906), (.497, -2.035, .899)], axe=True, l=.0024)
    K.ruban("capot_c", [(.497, -2.035, .899), (.54, -2.03, .884), (.685, -1.852, .930), (.759, -1.576, .963), (.778, -1.30, .986), (.780, -1.10, 1.000), (.772, -.86, 1.022)], l=.0024)
    K.ruban("porte_av", [(.770, -.80, 1.035), (.8636, -.843, .934), (.881, -.868, .771), (.874, -.8715, .565), (.868, -.844, .376), (.866, -.829, .24)])
    K.ruban("porte_b", [(.752, .215, 1.10), (.782, .2235, 1.043), (.856, .18, .960), (.877, .149, .779), (.858, .122, .578), (.855, .118, .24)])
    K.ruban("porte_ar", [(.722, 1.25, 1.175), (.770, 1.225, 1.10), (.843, 1.182, .992), (.877, 1.1355, .879), (.888, 1.09, .755)])
    K.ruban("trappe", [(.837, 1.256, .992), (.809, 1.47, .990), (.818, 1.4985, .968), (.859, 1.455, .849), (.8645, 1.432, .83), (.879, 1.22, .83), (.877, 1.203, .856), (.849, 1.235, .970)], l=.0013, ferme=True)
    K.ruban("ceinture", [(.772, -.80, 1.045), (.775, -.35, 1.042), (.773, .20, 1.060), (.766, .72, 1.090), (.756, 1.0, 1.114), (.728, 1.33, 1.160), (.655, 1.56, 1.207)], "NoirLaque", .006, .001, bombe=.003)
    K.piece("ecusson_aile", [(.791, -1.14, .995), (.783, -.813, 1.013), (.836, -.782, .981), (.838, -1.051, .973)], "NoirLaque", .005, r=.004)
    for a, b in (((.872, -.105, .897), (.869, .131, .918)), ((.867, .8145, .951), (.8615, 1.062, .9625))):
        a, b = Vector(a), Vector(b); c = (a + b) / 2; h = K.bv.find_nearest(c); L = (b - a).length
        an = math.atan2(b.z - a.z, b.y - a.y)
        K.piece("creux_poignee", [c + Vector((0, math.cos(t) * L * .36, math.sin(t) * .030 - .006)) for t in [2 * math.pi * i / 20 for i in range(20)]], "Laque", .0008, creux=.010, r=.001, pas=.012, bord=0)
        for s in (1, -1):
            boite("poignee", ((c.x + .022) * s, c.y, c.z + .004), (.034, L * 1.22, .040), "Laque", (an, 0, 0), sub=3)
    # Retroviseurs, barres de toit
    boite("retro", (.925, -.585, 1.098), (.215, .125, .150), "NoirLaque", (0, 0, math.radians(-10)), sub=3, double=True)
    boite("retro_pied", (.825, -.615, 1.045), (.13, .07, .035), "NoirLaque", (0, math.radians(-18), 0), .012, double=True)
    boite("retro_bas", (.920, -.590, 1.052), (.17, .085, .020), "Carbone", bis=.008, double=True)
    boite("retro_glace", (.922, -.532, 1.100), (.140, .008, .092), "Chrome", (0, 0, math.radians(-10)), .0035, double=True)
    V3, F = [], []; B = [Vector((.572 - .05 * abs(2 * t - .85) ** 2.2, -.20 + 1.56 * t, 0)) for t in [i / 40 for i in range(41)]]
    for i, p in enumerate(B):
        t = i / 40; h = K.bv.ray_cast(Vector((p.x, p.y, 2)), Vector((0, 0, -1)))[0]; z = h.z + .036 * min(1, min(t, 1 - t) / .07) ** .6 - .004
        V3 += [(p.x - .013, p.y, z - .004), (p.x - .010, p.y, z + .012), (p.x + .008, p.y, z + .012), (p.x + .013, p.y, z), (p.x + .009, p.y, z - .012), (p.x - .009, p.y, z - .012)]
    F = [(i * 6 + k, i * 6 + (k + 1) % 6, i * 6 + 6 + (k + 1) % 6, i * 6 + 6 + k) for i in range(40) for k in range(6)] + [tuple(range(5, -1, -1)), tuple(240 + k for k in range(6))]
    V3, F = symetrie([Vector(v) for v in V3], F); b = maille("barres", V3, F, "NoirLaque"); m = b.modifiers.new("e", "EDGE_SPLIT"); m.split_angle = math.radians(40)

    # Dessous et habitacle
    boite("plancher", (0, 0, .26), (1.30, 3.7, .06), "Joint"); boite("fond", (0, .25, .42), (1.40, 2.3, .06), "Interieur")
    boite("planche", (0, -.62, .96), (1.36, .42, .17), "Interieur", (math.radians(8), 0, 0), .05); boite("planche2", (0, -.52, .74), (1.36, .22, .34), "Interieur", bis=.05)
    boite("ecran", (0, -.395, 1.045), (.27, .014, .13), "Dashboard", (math.radians(-14), 0, 0), .006); boite("combine", (.37, -.46, 1.065), (.25, .10, .07), "Interieur", bis=.02)
    bpy.ops.mesh.primitive_torus_add(major_radius=.165, minor_radius=.014, location=(.37, -.27, .955), rotation=(math.radians(68), 0, 0), major_segments=48, minor_segments=10); v = bpy.context.object; v.data.materials.append(MAT["Interieur"]); bpy.ops.object.shade_smooth()
    boite("moyeu_volant", (.37, -.275, .95), (.12, .05, .09), "Interieur", (math.radians(-22), 0, 0), .02)
    for x, y in ((.37, .18), (-.37, .18), (.36, 1.02), (-.36, 1.02)):
        boite("assise", (x, y - .06, .58), (.50, .52, .20), "Interieur", (math.radians(6), 0, 0), .07, 5); boite("dossier", (x, y + .24, .90), (.48, .16, .60), "Interieur", (math.radians(-16), 0, 0), .06, 5)
        boite("bande", (x, y + .150, .90), (.20, .02, .44), "Sellerie", (math.radians(-16), 0, 0), .01); boite("appuie_tete", (x, y + .335, 1.235), (.25, .10, .15), "Interieur", (math.radians(-12), 0, 0), .045, 5)
    # Roues
    r = joindre(roue(), "roue")
    for y in ESSIEUX:
        for s in (1, -1):
            q = r.copy(); bpy.context.scene.collection.objects.link(q); q.name = f"roue_{'av' if y < 0 else 'ar'}_{'g' if s > 0 else 'd'}"
            q.location = (.752 * s, y, ROUE); q.rotation_euler = (.35 if y < 0 else 1.1, 0, 0 if s > 0 else math.pi)
            boite("etrier", (.752 * s, y + .115, ROUE + .02), (.07, .06, .13), "Brake", bis=.015)
    bpy.data.objects.remove(r)
    return K


def C2_plein(C):
    return C + [(-x, z) for x, z in reversed(C)]


def exporter(sortie, niveau=4):
    construire(niveau)
    bpy.ops.export_scene.gltf(filepath=sortie, export_format="GLB", export_apply=True, export_yup=True)


if __name__ == "__main__":
    exporter(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 4)
