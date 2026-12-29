"""Housse de presentation : une vraie nappe de tissu, posee sur la 2008 puis simulee jusqu'au repos.

Usage : FA_CAR_GLB=... python3 housse.py <sortie.npz> [maille_m] [images]
Le resultat (sommets et faces) est repris par scenes.py (scene_photo_housse).
"""
import math, os, sys, time
import bpy
import numpy as np
from mathutils import Vector

SORTIE, PAS, N = sys.argv[1], float((sys.argv + [""] * 3)[2] or 0.03), int((sys.argv + [""] * 3)[3] or 130)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=os.environ["FA_CAR_GLB"])
O = [o for o in bpy.context.scene.objects if o.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT")
for o in O: o.select_set(True)
bpy.context.view_layer.objects.active = O[0]; bpy.ops.object.make_single_user(object=True, obdata=True); bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM"); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join()
c = bpy.context.object; co = np.empty(len(c.data.vertices) * 3, "f"); c.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3); bas, haut = co.min(0), co.max(0); print("voiture", bas.round(2), haut.round(2))


def etape(nom, genre, **v):
    m = c.modifiers.new(nom, genre)
    for a, b in v.items(): setattr(m, a, b)
    bpy.ops.object.modifier_apply(modifier=nom)


# Fermeture : calandre, roues et creux disparaissent sous un volume continu, les retroviseurs restent perceptibles
etape("r", "REMESH", mode="VOXEL", voxel_size=0.035)
for d in (0.05, 0.05, 0.05): etape("d", "DISPLACE", strength=d, mid_level=0); etape("r", "REMESH", mode="VOXEL", voxel_size=0.035)
for d in (0.055, 0.055, 0.055): etape("d", "DISPLACE", strength=-d, mid_level=0); etape("l", "SMOOTH", factor=0.5, iterations=4)
etape("r", "REMESH", mode="VOXEL", voxel_size=0.03); etape("l", "SMOOTH", factor=0.5, iterations=8)
print("collision", len(c.data.vertices))
c.modifiers.new("c", "COLLISION"); c.collision.thickness_outer = 0.012; c.collision.cloth_friction = 3; c.collision.damping = 0.6
bpy.ops.mesh.primitive_plane_add(size=16, location=(0, 0, bas[2])); s = bpy.context.object; s.modifiers.new("c", "COLLISION"); s.collision.thickness_outer = 0.01; s.collision.cloth_friction = 30; s.collision.damping = 0.9

# Patron : la nappe suit la hauteur de la voiture, l'ourlet se pose une quinzaine de centimetres sur le sol
P = np.empty(len(c.data.vertices) * 3, "f"); c.data.vertices.foreach_get("co", P); P = P.reshape(-1, 3); OURLET = 0.17; print("volume", P.min(0).round(2), P.max(0).round(2))
ty = np.linspace(P[P[:, 2] > 0.5, 1].min() - 0.01, P[P[:, 2] > 0.5, 1].max() + 0.01, 60); prof = np.array([P[(abs(P[:, 1] - y) < 0.06) & (abs(P[:, 0]) < 0.8), 2].max() for y in ty]) - bas[2]
prof[:6] = np.maximum(prof[:6], prof[6] - 0.012 * np.arange(6, 0, -1)); prof[-5:] = np.maximum(prof[-5:], prof[-6] - 0.03 * np.arange(1, 6))  # la nappe quitte le nez et le hayon par le haut
# un tissu tendu enjambe les creux (baie de pare-brise) et ignore les petits reliefs
lisse = lambda p, s: np.convolve(np.pad(p, 12, "edge"), np.exp(-0.5 * (np.arange(-12, 13) / s) ** 2) / np.exp(-0.5 * (np.arange(-12, 13) / s) ** 2).sum(), "valid")
env = np.array([max(prof[i] + (prof[j] - prof[i]) * (k - i) / (j - i) for i in range(k + 1) for j in range(max(k, i + 1), 60)) if 0 < k < 59 else prof[k] for k in range(60)])
prof = lisse(np.maximum(prof, 0.65 * prof + 0.35 * env), 2.2)
arc = np.r_[0, np.cumsum(np.hypot(np.diff(ty), np.diff(prof)))]; toit = arc[prof.argmax()]; print("arc", arc[-1].round(2), "hauteurs", prof[[0, 30, -1]].round(2))
z0 = haut[2] + 0.05; ys = np.arange(-prof[0] - 0.5, arc[-1] + prof[-1] + 0.5, PAS); xs = np.arange(-2.9, 2.9 + PAS, PAS)
X, Y = np.meshgrid(xs, ys, indexing="ij"); dx = np.clip(abs(X) - 0.86, 0, None); dy = np.maximum(0, np.maximum(-Y, Y - arc[-1]))
g = np.hypot(dx, dy) <= np.interp(Y, arc, prof) + OURLET + 0.05 * np.minimum(dx, dy)
idx = -np.ones(X.shape, int); idx[g] = np.arange(g.sum()); rng = np.random.default_rng(3)
plat = np.c_[X[g], Y[g] - toit + ty[prof.argmax()], np.full(g.sum(), z0)]  # patron a plat : longueurs au repos
w = np.clip((abs(X[g]) - 0.86) / 0.35, 0, 1) * 0.75; plat[:, 1] = plat[:, 1] * (1 - w) + (np.interp(Y[g], arc, ty) + np.minimum(0, Y[g]) + np.maximum(0, Y[g] - arc[-1])) * w  # flancs coupes a la longueur du bas de caisse
# Depart : dessus pose sur le profil, retombees verticales legerement evasees, ourlet deja couche au sol
x, y = X[g], Y[g]; yc = np.clip(y, 0, arc[-1]); hz = np.interp(yc, arc, prof) + 0.045; ex = np.clip(x, -0.86, 0.86); ey = np.interp(yc, arc, ty)
nx, ny = x - ex, y - yc; d = np.hypot(nx, ny); u = np.where(d > 0, nx / np.maximum(d, 1e-6), 0), np.where(d > 0, ny / np.maximum(d, 1e-6), 0)
chute = np.minimum(d, hz - 0.03); reste = d - chute; angle = np.arctan2(u[1], u[0])
onde = 0.05 * np.clip(d / 0.9, 0, 1) * (np.sin(17 * angle + 1.3) * (abs(u[0] * u[1]) > 0.02) + 0.55 * np.sin(ey * 9.5 + 2 * np.sin(ey * 2.3)) * (abs(u[0]) > 0.98) + 0.5 * np.sin(ex * 13 + 0.7) * (abs(u[1]) > 0.98))
evase = 0.13 * np.clip(d / 0.1, 0, 1) + 0.16 * chute + reste + onde
V = np.c_[ex + u[0] * evase, ey + u[1] * evase, bas[2] + hz - chute + rng.normal(0, 0.001, g.sum())]
F = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4); F = F[(F >= 0).all(1)]
me = bpy.data.meshes.new("nappe"); me.from_pydata(V.tolist(), [], F.tolist()); o = bpy.data.objects.new("nappe", me); S.collection.objects.link(o); print("tissu", len(V))
o.shape_key_add(name="pose"); r = o.shape_key_add(name="plat"); r.data.foreach_set("co", plat.astype("f").ravel()); r.value = 0
m = o.modifiers.new("t", "CLOTH"); q = m.settings; q.quality = 7; q.mass = 0.9; q.air_damping = 1.0; q.bending_model = "ANGULAR"
q.tension_stiffness = 22; q.compression_stiffness = 22; q.shear_stiffness = 4; q.bending_stiffness = 5; q.rest_shape_key = r; q.tension_damping = 8; q.compression_damping = 8; q.shear_damping = 6; q.bending_damping = 1.0
k = m.collision_settings; k.collision_quality = 3; k.distance_min = 0.012; k.use_self_collision = True; k.self_distance_min = 0.008; k.self_friction = 6
m.point_cache.frame_start, m.point_cache.frame_end = 1, N; S.frame_start, S.frame_end = 1, N
t = time.time()
for i in range(1, N + 1):
    S.frame_set(i)
    if i in (1, 5) or i % 10 == 0 or i == N:
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; P = np.empty(len(e.vertices) * 3, "f"); e.vertices.foreach_get("co", P); P = P.reshape(-1, 3)
        np.savez_compressed(SORTIE, V=P, F=F); print(i, round(time.time() - t), "s bas", P[:, 2].min().round(3), "haut", P[:, 2].max().round(3), flush=True)
