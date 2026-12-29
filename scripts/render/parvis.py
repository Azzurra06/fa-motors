"""Decor de l'accompagnement a la vente : un parvis contemporain, vu par l'appareil de la photo de la voiture.

La camera est celle retrouvee sur la photographie (scripts/media/compacte.py). Un volume de voiture, invisible,
porte les ombres et les reflets au sol. Usage : python3 parvis.py <sortie.png> [echelle] [echantillons] [fils]
"""
import math, os, random, sys
import bpy
from mathutils import Matrix, Vector

SORTIE, ECH, N, FILS = sys.argv[1], float((sys.argv + [""] * 4)[2] or 1), int((sys.argv + [""] * 4)[3] or 64), int((sys.argv + [""] * 5)[4] or 4)
# Appareil, en unites de la photo (largeur 1500), et cadre final dans ces memes unites.
F, C, T = 3157.5, Vector((-5.7595, 6.4425, 1.1067)), Vector((0.031, 0.2872, 0.7483))
OX, OY, L, H = -270, -740, 1860, 1860
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; S.render.engine = "CYCLES"; S.cycles.samples = N; S.cycles.use_denoising = True; S.cycles.sample_clamp_indirect = 5
S.render.threads_mode = "FIXED"; S.render.threads = FILS; S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = 0.95


def matiere(nom, couleur, rugosite, metal=0.0, relief=0.0, tache=0.0, echelle=1.5, emission=None):
    m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*couleur, 1); b.inputs["Roughness"].default_value = rugosite; b.inputs["Metallic"].default_value = metal
    if emission: b.inputs["Emission Color"].default_value = (*emission[0], 1); b.inputs["Emission Strength"].default_value = emission[1]
    if tache or relief:
        g = t.nodes.new("ShaderNodeNewGeometry"); a = t.nodes.new("ShaderNodeTexNoise"); a.inputs["Scale"].default_value = echelle; a.inputs["Detail"].default_value = 9; a.inputs["Roughness"].default_value = 0.62
        t.links.new(g.outputs["Position"], a.inputs["Vector"])
        r = t.nodes.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = 0.3; r.inputs["From Max"].default_value = 0.7; r.inputs["To Min"].default_value = 1 - tache; r.inputs["To Max"].default_value = 1 + tache
        t.links.new(a.outputs["Fac"], r.inputs["Value"]); x = t.nodes.new("ShaderNodeVectorMath"); x.operation = "SCALE"; x.inputs[0].default_value = couleur
        t.links.new(r.outputs[0], x.inputs["Scale"]); t.links.new(x.outputs[0], b.inputs["Base Color"])
        q = t.nodes.new("ShaderNodeMapRange"); q.inputs["From Min"].default_value = 0.35; q.inputs["From Max"].default_value = 0.65; q.inputs["To Min"].default_value = rugosite * 0.7; q.inputs["To Max"].default_value = min(1, rugosite * 1.25)
        t.links.new(a.outputs["Fac"], q.inputs["Value"]); t.links.new(q.outputs[0], b.inputs["Roughness"])
        if relief:
            f = t.nodes.new("ShaderNodeTexNoise"); f.inputs["Scale"].default_value = 90; f.inputs["Detail"].default_value = 5; t.links.new(g.outputs["Position"], f.inputs["Vector"])
            u = t.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = relief; u.inputs["Distance"].default_value = 0.01; t.links.new(f.outputs["Fac"], u.inputs["Height"]); t.links.new(u.outputs[0], b.inputs["Normal"])
    return m


BETON = matiere("beton", (0.30, 0.315, 0.34), 0.72, relief=0.12, tache=0.13); SOL = matiere("sol", (0.15, 0.155, 0.163), 0.30, relief=0.10, tache=0.22, echelle=0.9)
NOIR = matiere("noir", (0.012, 0.014, 0.018), 0.35, 0.6); JOINT = matiere("joint", (0.03, 0.032, 0.036), 0.9); BLANC = matiere("plafond", (0.55, 0.57, 0.6), 0.8)
VERRE = matiere("verre", (0.02, 0.03, 0.04), 0.03); b = next(n for n in VERRE.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Transmission Weight"].default_value = 0.0; b.inputs["Alpha"].default_value = 0.32; b.inputs["Specular IOR Level"].default_value = 0.9
LED = matiere("led", (1, 1, 1), 1, emission=((0.80, 0.90, 1.0), 9)); CHAUD = matiere("suspension", (1, 1, 1), 1, emission=((1.0, 0.86, 0.68), 7))

v = T - C; v.z = 0; v.normalize(); ang = math.atan2(-v.x, v.y) + math.radians(-17)  # facade tournee de 17 degres
REP = Matrix.Translation(Vector((0, 0, 0)) + v * 5.6) @ Matrix.Rotation(ang, 4, "Z")  # x le long de la facade, y vers le fond


def bloc(x0, x1, y0, y1, z0, z1, m, biseau=0.006, rep=REP):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object
    o.matrix_world = rep @ Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1)); o.data.materials.append(m)
    if biseau: d = o.modifiers.new("b", "BEVEL"); d.width = biseau; d.segments = 2
    return o


random.seed(4)
# sol : grandes dalles, joints creux
bloc(-30, 30, -30, 14, -0.2, -0.012, JOINT, 0)
for i in range(-9, 10):
    for j in range(-13, 5): bloc(i * 2.4 + 0.004, i * 2.4 + 2.396, j * 1.2 + 0.004, j * 1.2 + 1.196, -0.1, random.uniform(-0.0012, 0.0), SOL, 0.004)
# grand volume de beton en porte-a-faux, banche en panneaux
for i in range(-6, 6):
    for z in range(3): bloc(i * 2.4 + 0.006, i * 2.4 + 2.394, -1.7, -1.5, 3.25 + z * 1.55 + 0.006, 3.25 + (z + 1) * 1.55 - 0.006, BETON, 0.008)
    for z in range(3):
        for dx in (0.45, 1.95):
            for dz in (0.35, 1.2):
                bpy.ops.mesh.primitive_cylinder_add(radius=0.022, depth=0.012, vertices=20); o = bpy.context.object; o.matrix_world = REP @ Matrix.Translation((i * 2.4 + dx, -1.7, 3.25 + z * 1.55 + dz)) @ Matrix.Rotation(math.pi / 2, 4, "X"); o.data.materials.append(JOINT)
bloc(-14.4, 14.4, -1.5, 8, 3.25, 8, JOINT, 0); bloc(-14.4, 14.4, -1.62, 7, 3.18, 3.25, BLANC, 0)
for x in range(-6, 6): bloc(x * 2.4 + 0.25, x * 2.4 + 2.15, -0.9, -0.86, 3.165, 3.18, LED, 0)
# mur lateral et rez-de-chaussee vitre
bloc(2.4, 14.4, 0.9, 1.3, 0, 3.18, BETON, 0.01)
for x in (4.8, 7.2, 9.6): bloc(x - 0.008, x + 0.008, 0.888, 0.92, 0, 3.18, JOINT, 0)
for i in range(-6, 1): bloc(i * 2.4 - 0.03, i * 2.4 + 0.03, 0.86, 1.02, 0, 3.18, NOIR, 0.004)
bloc(-14.4, 2.4, 0.86, 1.02, 0, 0.07, NOIR, 0.004); bloc(-14.4, 2.4, 0.86, 1.02, 3.08, 3.18, NOIR, 0.004); bloc(-14.4, 2.4, 0.93, 0.945, 0.07, 3.08, VERRE, 0)
bloc(-14.4, 2.4, 6.8, 7.0, 0, 3.18, BETON, 0); bloc(-14.4, 2.4, 1.0, 7, -0.02, 0.0, BLANC, 0)
for x, y in ((-7.4, 3.2), (-5.6, 4.6), (-3.6, 3.0), (-1.6, 4.4), (0.6, 3.4)): bloc(x, x + 1.2, y, y + 0.05, 2.7, 2.735, CHAUD, 0)
bloc(-4.6, -2.0, 5.2, 5.9, 0, 0.95, NOIR, 0.01); bloc(-8.6, -6.4, 5.4, 6.0, 0, 1.0, NOIR, 0.01)
# banc et haie basse taillee, a droite
bloc(4.2, 9.2, -0.2, 0.5, 0, 0.46, BETON, 0.012)

# voiture : volume cache a la camera
bpy.ops.import_scene.gltf(filepath=os.environ["FA_CAR_GLB"])
autos = [o for o in bpy.context.selected_objects]; racine = bpy.data.objects.new("golf", None); S.collection.objects.link(racine)
for o in autos:
    if o.parent is None: o.parent = racine
    o.visible_camera = False
racine.matrix_world = Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Diagonal((1.0, 1.0, 0.94, 1))
bpy.context.view_layer.update(); z = min((o.matrix_world @ Vector(c)).z for o in autos if o.type == "MESH" for c in o.bound_box); racine.location.z -= z

W = bpy.data.worlds.new("ciel"); S.world = W; W.use_nodes = True; t = W.node_tree; bg = next(n for n in t.nodes if n.type == "BACKGROUND")
co = t.nodes.new("ShaderNodeTexCoord"); se = t.nodes.new("ShaderNodeSeparateXYZ"); ra = t.nodes.new("ShaderNodeValToRGB"); t.links.new(co.outputs["Generated"], se.inputs[0]); t.links.new(se.outputs["Z"], ra.inputs[0]); t.links.new(ra.outputs[0], bg.inputs[0])
ra.color_ramp.elements[0].color = (0.62, 0.72, 0.86, 1); ra.color_ramp.elements[1].position = 0.6; ra.color_ramp.elements[1].color = (0.24, 0.34, 0.52, 1); bg.inputs[1].default_value = 0.75
so = bpy.data.lights.new("soleil", "SUN"); so.energy = 2.2; so.angle = math.radians(14); so.color = (1, 0.95, 0.9); ob = bpy.data.objects.new("soleil", so); S.collection.objects.link(ob)
ob.rotation_euler = (Vector((0.75, -0.35, -0.8))).to_track_quat("-Z", "Y").to_euler()

ca = bpy.data.cameras.new("a"); cam = bpy.data.objects.new("a", ca); S.collection.objects.link(cam); S.camera = cam
cam.location = C; cam.rotation_euler = (T - C).to_track_quat("-Z", "Y").to_euler()
ca.sensor_fit = "HORIZONTAL"; ca.sensor_width = 36; ca.lens = 36 * F / L; ca.shift_x = (OX + L / 2 - 750) / L; ca.shift_y = -(OY + H / 2 - 391) / L
ca.dof.use_dof = True; ca.dof.focus_distance = 7.6; ca.dof.aperture_fstop = 2.0
if os.environ.get("TELEPHONE"):  # premier plan seul, fond transparent : l'ecran montre l'image passee en parametre
    for o in list(S.objects):
        if o not in (cam, ob): bpy.data.objects.remove(o)
    av = (T - C).normalized(); dr = av.cross(Vector((0, 0, 1))).normalized(); ht = dr.cross(av); D = 1.0
    X, Y = float(os.environ.get("TX", 1290)), float(os.environ.get("TY", 850))
    ce = C + av * D + dr * ((X - 750) / F * D) + ht * (-(Y - 391) / F * D)
    M = Matrix((dr, -av, ht)).transposed().to_4x4(); M.translation = ce; M = M @ Matrix.Rotation(math.radians(-7), 4, "Y") @ Matrix.Rotation(math.radians(-9), 4, "Z")
    # repere du telephone : x a droite, y vers le visage, z en haut
    coque = matiere("coque", (0.02, 0.022, 0.026), 0.3, 0.4); bloc(-0.077, 0.077, -0.004, 0.004, -0.0365, 0.0365, coque, 0.0036, M); bloc(-0.0745, 0.0745, 0.004, 0.0042, -0.034, 0.034, NOIR, 0, M)
    ec = matiere("ecran", (0, 0, 0), 0.2); t2 = ec.node_tree; be = next(n for n in t2.nodes if n.type == "BSDF_PRINCIPLED"); im = t2.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(os.path.abspath(os.environ["TELEPHONE"]))
    t2.links.new(im.outputs[0], be.inputs["Emission Color"]); be.inputs["Emission Strength"].default_value = 0.75
    me = bpy.data.meshes.new("ecran"); me.from_pydata([M @ Vector(p) for p in ((-0.066, 0.0044, -0.0325), (0.058, 0.0044, -0.0325), (0.058, 0.0044, 0.0325), (-0.066, 0.0044, 0.0325))], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(); [setattr(uv.data[i], "uv", q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(ec); o = bpy.data.objects.new("ecran", me); S.collection.objects.link(o)
    peau = matiere("peau", (0.50, 0.29, 0.20), 0.5); q = next(n for n in peau.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); q.inputs["Subsurface Weight"].default_value = 0.25; q.inputs["Subsurface Scale"].default_value = 0.01; q.inputs["Subsurface Radius"].default_value = (1, 0.35, 0.2)
    drap = matiere("drap", (0.018, 0.022, 0.032), 0.9)

    def membre(points, m):
        """Doigt, paume ou manche : une metaballe le long d'une ligne (x, y, z, rayon)."""
        b = bpy.data.metaballs.new("m"); b.resolution = 0.004; b.render_resolution = 0.0025; b.threshold = 0.2
        for p, n in zip(points, points[1:]):
            k = max(2, int((Vector(p[:3]) - Vector(n[:3])).length / 0.004))
            for i in range(k): e = b.elements.new(); w = i / (k - 1); e.co = Vector(p[:3]).lerp(Vector(n[:3]), w); e.radius = 1.35 * (p[3] * (1 - w) + n[3] * w)
        o = bpy.data.objects.new("m", b); o.matrix_world = M; S.collection.objects.link(o); b.materials.append(m)

    # main droite : pouce sur la tranche de l'ecran, index sur le dessus, doigts derriere, paume a droite
    membre([(0.063, 0.013, -0.012, 0.0085), (0.080, 0.016, -0.026, 0.0105), (0.100, 0.012, -0.050, 0.013), (0.118, 0.004, -0.078, 0.022), (0.128, 0.0, -0.105, 0.027), (0.140, 0.0, -0.150, 0.027)], peau)
    membre([(0.040, -0.004, 0.043, 0.0072), (0.066, -0.008, 0.046, 0.0085), (0.092, -0.012, 0.026, 0.0095), (0.108, -0.010, -0.010, 0.012), (0.120, -0.004, -0.060, 0.019)], peau)
    membre([(0.045, -0.014, -0.012, 0.008), (0.080, -0.020, -0.018, 0.009), (0.112, -0.014, -0.050, 0.014)], peau)
    membre([(0.142, 0.0, -0.150, 0.034), (0.165, 0.01, -0.230, 0.040), (0.19, 0.02, -0.33, 0.046)], drap)
    S.render.film_transparent = True; ca.dof.aperture_fstop = 7.0; S.render.image_settings.color_mode = "RGBA"
S.render.resolution_x, S.render.resolution_y = L, H; S.render.resolution_percentage = round(100 * ECH)
S.render.image_settings.file_format = "PNG"; S.render.filepath = os.path.abspath(SORTIE); bpy.ops.render.render(write_still=True)
