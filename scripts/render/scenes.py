"""Definition des plans. `k` est le module studio.

Repere : avant de la voiture vers -Y, sol a z = 0, longueur ~4,4 m.
"""

COLD = (0.72, 0.84, 1.0)
ICE = (0.86, 0.93, 1.0)


def run(name, k):
    globals()["scene_" + name](k)


def rig(k, objs):
    """Studio principal : cinq tubes au plafond, deux contre-jours, une boite a lumiere."""
    L = {}
    for i, y in enumerate((2.6, 1.0, -0.6, -2.2, -3.8)):
        L[f"tube{i + 1}"] = [k.area(f"tube{i + 1}", (0.2, y, 3.1), (5.2, 0.16), target=(0.2, y, 0), power=230, color=ICE)]
    L["contre"] = [
        k.area("contre_g", (-3.6, 0.6, 1.5), (0.35, 6.5), target=(0, 0, 0.5), power=230, color=COLD),
        k.area("contre_h", (0, 4.6, 2.2), (6, 0.4), target=(0, 0, 0.6), power=260, color=COLD),
    ]
    k.only_on(L["contre"][0], objs)
    L["flanc"] = [k.area("flanc", (5.2, 0.8, 1.25), (7.5, 0.28), target=(0, 0.2, 0.55), power=170, color=ICE)]
    L["face"] = [k.area("face", (1.6, -7.0, 2.6), (4.5, 1.4), target=(0, -1.6, 0.4), power=210, color=ICE)]
    L["feux"] = [
        k.spot(f"phare{s}", (0.72 * s, -2.55, 0.62), (0.95 * s, -7.5, -0.35), 420, 62, 1.0, (0.75, 0.87, 1.0))
        for s in (-1, 1)
    ]
    return L


def shoot(k, L, glow=(("Headlight", 1.6),)):
    for n, lights in L.items():
        k.solo(lights, n, glow if n == "feux" else ())


def scene_hero_d(k):
    objs, M = k.load_car(); k.glow_init(M); k.floor()
    L = rig(k, objs)
    k.camera((3.9, -6.5, 0.72), (0.1, -0.35, 0.72), 55, 1920, 1080, shift=(-0.15, 0.085), fstop=5.6, focus=(0.7, -2.0, 0.6))
    shoot(k, L); k.matte(objs)


def scene_hero_m(k):
    objs, M = k.load_car(); k.glow_init(M); k.floor()
    L = rig(k, objs)
    k.camera((3.0, -7.2, 0.95), (0.0, -0.9, 0.6), 74, 900, 1600, shift=(-0.10, 0.0), fstop=5.6, focus=(0.6, -2.0, 0.6))
    shoot(k, L); k.matte(objs)


def scene_final(k):
    objs, M = k.load_car(); k.glow_init(M); k.floor()
    L = rig(k, objs)
    L = {n: L[n] for n in ("tube1", "tube2", "tube3", "contre", "flanc")}
    # Le sol reste noir sous les textes : seule la carrosserie recoit les contre-jours.
    for lampe in L["contre"] + L["flanc"]:
        k.only_on(lampe, objs)
    L["feux"] = [k.area("lueur", (0, 2.25, 0.8), (1.9, 0.05), target=(0, 5, 0), power=26, color=(1.0, 0.04, 0.03))]
    k.camera((-3.7, 6.2, 0.9), (-0.1, 0.4, 0.62), 55, 1920, 1080, shift=(-0.2, 0.085), fstop=5.6, focus=(-0.4, 1.8, 0.8))
    shoot(k, L, (("Brakelight", 2.2),))


def _covered(k):
    import bpy
    import math
    from mathutils import Vector
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=k.A.covered)
    objs = [o for o in bpy.data.objects if o not in before]
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == "MESH" for c in o.bound_box]
    print("COV", [(round(min(p[i] for p in pts), 2), round(max(p[i] for p in pts), 2)) for i in range(3)])
    for m in bpy.data.materials:
        if m.name.startswith("covered"):
            nt, b = m.node_tree, k.bsdf(m)
            src = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].links else None
            if src:
                h = nt.nodes.new("ShaderNodeHueSaturation")
                h.inputs["Saturation"].default_value = 0.0
                h.inputs["Value"].default_value = 0.42
                mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
                mix.inputs["Factor"].default_value = 1
                nt.links.new(src, h.inputs["Color"])
                nt.links.new(h.outputs[0], mix.inputs[6])
                mix.inputs[7].default_value = (0.62, 0.76, 1.0, 1)
                nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    return objs


def _duo_lights(k, objs):
    L = [
        k.area("a", (0.6, -0.4, 3.4), (5.5, 0.5), target=(0.2, 0, 0), power=210, color=ICE),
        k.area("b", (-3.8, 1.2, 1.7), (0.5, 6), target=(0, 0, 0.5), power=260, color=COLD),
        k.area("c", (4.8, -1.0, 1.3), (6, 0.35), target=(0, 0, 0.6), power=130, color=ICE),
        k.area("d", (0, 4.8, 2.4), (6, 0.5), target=(0, 0, 0.6), power=260, color=COLD),
    ]
    k.only_on(L[1], objs)
    return L


def scene_duo_trouvee(k):
    objs, M = k.load_car(); k.glow_init(M); k.floor()
    k.camera((3.4, -6.2, 1.15), (0.0, -0.4, 0.6), 62, 1200, 1400, shift=(0, 0.1), fstop=4, focus=(0.6, -2, 0.6))
    k.solo(_duo_lights(k, objs), "duo-trouvee", (("Headlight", 1.6),))


def scene_duo_cherchee(k):
    objs = _covered(k); k.floor()
    k.camera((3.4, -6.2, 1.15), (0.0, -0.4, 0.6), 62, 1200, 1400, shift=(0, 0.1), fstop=4, focus=(0.6, -2, 0.6))
    k.solo(_duo_lights(k, objs), "duo-cherchee")


def scene_disque(k):
    """Roue propre, disque visible a travers la jante (recit de l'annonce)."""
    k.load_car(); k.floor()
    lights = [
        k.area("a", (3.2, -2.6, 1.9), (1.6, 1.2), target=(1, -1.49, 0.38), power=70, color=ICE),
        k.area("b", (2.6, 0.6, 0.9), (0.3, 1.8), target=(1, -1.49, 0.38), power=60, color=COLD),
        k.area("c", (1.2, -1.4, 3.0), (3, 0.4), target=(1, -1.4, 0), power=80, color=ICE),
    ]
    k.camera((3.0, -2.35, 0.55), (1.0, -1.45, 0.42), 62, 1600, 1000, fstop=5.6)
    k.solo(lights, "aa-disque")


# ---------- Gros plans des points de controle ----------

def scene_detail_carrosserie(k):
    """Portiere repeinte et mal ajustee : la teinte et le jour ne correspondent plus au reste."""
    import math
    objs, M = k.load_car(); k.glow_init(M); k.floor()
    teinte = M["Paint 1 Carmine"].copy()
    k.setp(teinte, Base_Color=(0.012, 0.034, 0.092, 1), Metallic=0.3, Roughness=0.42, Coat_Weight=0.6, Coat_Roughness=0.12)
    for o in objs:
        if o.name.startswith("BodyDoorLColor"):
            if o.name.endswith("1"):
                o.material_slots[0].material = teinte
            o.matrix_world.translation.x += 0.014
            o.matrix_world.translation.y -= 0.012
            o.matrix_world.translation.z -= 0.008
    L = [
        k.area("a", (3.4, 0.2, 2.2), (0.22, 4.5), target=(1.1, 0.6, 0.6), power=95, color=ICE),
        k.area("b", (2.8, 2.6, 0.9), (0.3, 2.2), target=(1.1, 0.6, 0.6), power=55, color=COLD),
        k.area("c", (1.0, 0.4, 3.0), (3, 0.4), target=(1, 0.5, 0), power=60, color=ICE),
    ]
    k.camera((2.75, 1.75, 0.95), (1.06, 0.55, 0.68), 62, 1200, 750, fstop=4)
    k.solo(L, "detail-carrosserie")


def scene_detail_frein(k):
    """Disque ventile, moyeu et etrier bleu. Modele pour le projet, sans marque."""
    import bpy, math
    k.floor(0.3).location.z = -1.18
    def mat(nom, couleur, rug, metal=0.0):
        m = bpy.data.materials.new(nom); m.use_nodes = True
        k.setp(m, Base_Color=couleur, Roughness=rug, Metallic=metal); return m
    acier, fonte = mat("acier", (0.42, 0.43, 0.46, 1), 0.36, 1.0), mat("fonte", (0.07, 0.074, 0.085, 1), 0.5, 0.8)
    noir, chrome = mat("noir", (0.004, 0.004, 0.005, 1), 0.7), mat("chrome", (0.6, 0.62, 0.66, 1), 0.2, 1.0)
    bleu = mat("bleu", (0.01, 0.045, 0.32, 1), 0.3); k.setp(bleu, Coat_Weight=0.8, Coat_Roughness=0.08)
    garn = mat("garniture", (0.045, 0.04, 0.038, 1), 0.85)
    # Traces d'usinage concentriques sur la piste de freinage.
    nt, b = acier.node_tree, k.bsdf(acier); co = nt.nodes.new("ShaderNodeTexCoord")
    w = nt.nodes.new("ShaderNodeTexWave"); w.wave_type = "RINGS"; w.rings_direction = "Z"
    w.inputs["Scale"].default_value = 34; w.inputs["Distortion"].default_value = 0.6
    bu = nt.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = 0.1; bu.inputs["Distance"].default_value = 0.004
    nt.links.new(co.outputs["Object"], w.inputs["Vector"]); nt.links.new(w.outputs[0], bu.inputs["Height"]); nt.links.new(bu.outputs[0], b.inputs["Normal"])
    X = (math.radians(90), 0, 0)
    def tour(profil, m, pas=192):  # solide de revolution autour de y ; profil = (rayon, y)
        n = len(profil); v = [(r * math.cos(2*math.pi*a/pas), y, r * math.sin(2*math.pi*a/pas)) for a in range(pas) for r, y in profil]
        f = [(a*n+q, a*n+(q+1) % n, ((a+1) % pas)*n+(q+1) % n, ((a+1) % pas)*n+q) for a in range(pas) for q in range(n)]
        me = bpy.data.meshes.new("t"); me.from_pydata([(x, z, y) for x, y, z in v], [], f); me.update()
        o = bpy.data.objects.new("t", me); k.S.collection.objects.link(o); o.rotation_euler = X; o.data.materials.append(m)
        e = o.modifiers.new("b", "BEVEL"); e.width = 0.006; e.segments = 3; e.limit_method = "ANGLE"
        o.modifiers.new("n", "WEIGHTED_NORMAL"); [setattr(q, "use_smooth", True) for q in me.polygons]
        return o
    # rotation X de 90 deg : z local -> -y monde. La face visible regarde vers -y.
    tour([(0.52, 0.05), (1.0, 0.05), (1.0, 0.0), (0.52, 0.0)], acier)
    tour([(0.54, -0.05), (1.0, -0.05), (1.0, -0.1), (0.54, -0.1)], acier)
    tour([(0.54, 0.0), (0.93, 0.0), (0.93, -0.05), (0.54, -0.05)], noir)
    tour([(0.1, 0.2), (0.47, 0.2), (0.53, 0.05), (0.53, -0.02), (0.1, -0.02)], fonte)
    tour([(0.0001, 0.34), (0.13, 0.34), (0.16, 0.3), (0.16, 0.18), (0.0001, 0.18)], chrome)
    def cyl(r, h, pos, m, seg=48):
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=pos, rotation=X, vertices=seg); o = bpy.context.object
        b = o.modifiers.new("b", "BEVEL"); b.width = min(0.008, r * 0.2); b.segments = 3; bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
    for a in range(5):
        q = 2 * math.pi * a / 5 + 0.3
        cyl(0.034, 0.2, (0.3 * math.cos(q), -0.27, 0.3 * math.sin(q)), chrome); cyl(0.062, 0.02, (0.3 * math.cos(q), -0.205, 0.3 * math.sin(q)), chrome, 6)
    for a in range(56):  # percages en quinconce
        q = 2 * math.pi * a / 56; r = (0.63, 0.72, 0.81, 0.9)[a % 4]
        cyl(0.021, 0.012, (r * math.cos(q), -0.0455, r * math.sin(q)), noir, 32)
    # Etrier : secteur epais a cheval sur le disque, quatre bossages de pistons.
    def secteur(r0, r1, y0, y1, a0, a1, m, bis=0.035, n=40):
        v = []; f = []
        for t in range(n + 1):
            q = math.radians(a0 + (a1 - a0) * t / n)
            v += [(r * math.cos(q), y, r * math.sin(q)) for r, y in ((r0, y0), (r1, y0), (r1, y1), (r0, y1))]
        for t in range(n):
            f += [(t*4+q, t*4+(q+1) % 4, t*4+4+(q+1) % 4, t*4+4+q) for q in range(4)]
        f += [(3, 2, 1, 0), (n*4, n*4+1, n*4+2, n*4+3)]
        me = bpy.data.meshes.new("s"); me.from_pydata(v, [], f); me.update(); o = bpy.data.objects.new("s", me); k.S.collection.objects.link(o)
        [setattr(q, "use_smooth", True) for q in me.polygons]
        import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        e = o.modifiers.new("b", "BEVEL"); e.width = bis; e.segments = 6; e.limit_method = "ANGLE"; o.modifiers.new("n", "WEIGHTED_NORMAL")
        o.data.materials.append(m); return o
    a0, a1 = 8, 78
    secteur(0.6, 1.1, -0.36, -0.13, a0, a1, bleu); secteur(1.03, 1.14, -0.3, 0.24, a0 + 4, a1 - 4, bleu, 0.03); secteur(0.6, 1.1, 0.18, 0.34, a0, a1, bleu)
    secteur(0.62, 0.97, -0.125, -0.085, a0 + 5, a1 - 5, chrome, 0.006); secteur(0.62, 0.97, -0.085, -0.053, a0 + 6, a1 - 6, garn, 0.006)
    for a in (27, 59):
        q = math.radians(a); cyl(0.155, 0.1, (0.845 * math.cos(q), -0.37, 0.845 * math.sin(q)), bleu, 96); cyl(0.05, 0.012, (0.845 * math.cos(q), -0.424, 0.845 * math.sin(q)), chrome, 6)
    for a in (a0 + 5, a1 - 5):
        q = math.radians(a); cyl(0.035, 0.03, (1.02 * math.cos(q), -0.37, 1.02 * math.sin(q)), chrome, 6)
    L = [
        k.area("a", (2.4, -3.4, 2.6), (2.6, 0.35), target=(0.2, 0, 0), power=190, color=ICE),
        k.area("b", (-3.2, -1.6, 0.6), (0.3, 2.6), target=(0, 0, 0), power=130, color=COLD),
        k.area("c", (0.2, 1.2, 3.2), (3, 0.4), target=(0, 0, 0.4), power=120, color=ICE),
        k.area("d", (-3.6, -4.2, -0.4), (2.6, 2.6), target=(-0.2, 0, -0.1), power=260, color=COLD),
    ]
    k.camera((-1.75, -3.7, 0.75), (0.1, 0, 0.04), 50, 1600, 1000, fstop=6.3, focus=(0.3, -0.2, 0.3))
    k.solo(L, "detail-frein")


def scene_detail_valise(k):
    """Valise de diagnostic affichant des defauts (codes generiques OBD-II)."""
    import bpy, math, os
    k.floor(0.3)
    def bloc(nom, taille, pos, couleur, rug=0.45, biseau=0.02, metal=0.0, rot=(0, 0, 0)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=pos, rotation=rot)
        o = bpy.context.object; o.name = nom; o.scale = taille
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        b = o.modifiers.new("b", "BEVEL"); b.width = biseau; b.segments = 5
        bpy.ops.object.shade_smooth()
        m = bpy.data.materials.new(nom); m.use_nodes = True
        k.setp(m, Base_Color=couleur, Roughness=rug, Metallic=metal)
        o.data.materials.append(m)
        return o
    inc = (math.radians(62), 0, math.radians(14))
    pivot = bpy.data.objects.new("pivot", None); k.S.collection.objects.link(pivot)
    coque = bloc("coque", (3.0, 1.95, 0.24), (0, 0, 0), (0.012, 0.014, 0.018, 1), 0.5, 0.1)
    bord = bloc("poignee_g", (0.34, 2.1, 0.34), (-1.5, 0, 0), (0.015, 0.05, 0.2, 1), 0.55, 0.12)
    bord2 = bloc("poignee_d", (0.34, 2.1, 0.34), (1.5, 0, 0), (0.015, 0.05, 0.2, 1), 0.55, 0.12)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0.1225)); ecran = bpy.context.object
    ecran.scale = (2.45, 1.58, 1)
    m = bpy.data.materials.new("ecran"); m.use_nodes = True
    t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.environ["FA_ECRAN"])
    b = k.bsdf(m); b.inputs["Base Color"].default_value = (0.005, 0.006, 0.008, 1); b.inputs["Roughness"].default_value = 0.12
    m.node_tree.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.9
    ecran.data.materials.append(m)
    for o in (coque, bord, bord2, ecran):
        o.parent = pivot
    pivot.rotation_euler = inc; pivot.location = (0, 0, 1.02)
    # Cable et prise OBD
    c = bpy.data.curves.new("cable", "CURVE"); c.dimensions = "3D"; c.bevel_depth = 0.055
    sp = c.splines.new("BEZIER"); pts = [(0.9, 0.55, 1.9), (2.0, 1.3, 0.6), (2.5, 0.0, 0.07), (2.0, -1.35, 0.13)]
    sp.bezier_points.add(len(pts) - 1)
    for bp, co in zip(sp.bezier_points, pts):
        bp.co = co; bp.handle_left_type = bp.handle_right_type = "AUTO"
    oc = bpy.data.objects.new("cable", c); k.S.collection.objects.link(oc)
    mc = bpy.data.materials.new("cable"); mc.use_nodes = True; k.setp(mc, Base_Color=(0.008, 0.009, 0.011, 1), Roughness=0.5); c.materials.append(mc)
    bloc("prise", (0.62, 0.62, 0.3), (1.92, -1.6, 0.16), (0.012, 0.014, 0.018, 1), 0.4, 0.05, rot=(0, 0, math.radians(14)))
    bloc("connecteur", (0.46, 0.3, 0.2), (1.82, -1.98, 0.16), (0.02, 0.09, 0.45, 1), 0.35, 0.03, rot=(0, 0, math.radians(14)))
    L = [
        k.area("a", (-3.5, 1.5, 3.4), (0.5, 4), target=(0, 0, 0.8), power=150, color=COLD),
        k.area("b", (3.5, -1.5, 3.6), (3, 0.4), target=(0.8, -0.6, 0.4), power=110, color=ICE),
        k.area("c", (0, 3.6, 2.6), (5, 0.4), target=(0, 0, 0.8), power=120, color=COLD),
    ]
    k.camera((0.9, -7.6, 2.35), (0.5, -0.1, 0.86), 60, 1200, 750, fstop=5.6)
    k.solo(L, "detail-valise")


def scene_detail_echappement(k):
    """Double sortie d'echappement encrassee, sous le bouclier arriere."""
    import bpy, math
    objs, M = k.load_car(); k.glow_init(M); k.floor()
    inox = bpy.data.materials.new("inox"); inox.use_nodes = True
    nt, b = inox.node_tree, k.bsdf(inox)
    b.inputs["Metallic"].default_value = 1.0
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 9; n.inputs["Detail"].default_value = 9
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = 0.38, 0.62
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (0.09, 0.05, 0.03, 1), (0.55, 0.57, 0.62, 1)
    nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.3
    suie = bpy.data.materials.new("suie"); suie.use_nodes = True
    k.setp(suie, Base_Color=(0.004, 0.004, 0.004, 1), Roughness=0.95)
    for x in (-0.42, -0.62):
        for rayon, mat, prof in ((0.085, inox, 0.34), (0.076, suie, 0.336)):
            bpy.ops.mesh.primitive_cylinder_add(radius=rayon, depth=prof, end_fill_type="NOTHING", vertices=96, location=(x, 2.02, 0.24), rotation=(math.radians(90), 0, 0))
            o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(mat)
            if mat is inox:
                e = o.modifiers.new("e", "SOLIDIFY"); e.thickness = 0.009; e.offset = -1
                g = o.modifiers.new("g", "BEVEL"); g.width = 0.003; g.segments = 3
    L = [
        k.area("a", (-2.6, 3.8, 1.3), (1.6, 0.3), target=(-0.5, 2, 0.3), power=60, color=ICE),
        k.area("b", (1.4, 3.6, 0.6), (0.3, 1.4), target=(-0.5, 2, 0.3), power=16, color=COLD),
        k.area("c", (-0.5, 3.0, 2.6), (3, 0.3), target=(-0.5, 2, 0.4), power=50, color=ICE),
    ]
    k.camera((-1.5, 3.75, 0.5), (-0.5, 2.1, 0.3), 68, 1200, 750, fstop=5.6)
    k.solo(L, "detail-echappement")


# ---------- Mecanique a domicile : specialites et avant / apres ----------

def scene_optique(k):
    """Bloc optique : glace ternie et jaunie, puis renovee. Meme bloc, meme lumiere, seule la glace change."""
    import bpy, math
    k.floor(0.3).location.z = -0.52
    def mat(nom, couleur, rug, metal=0.0):
        m = bpy.data.materials.new(nom); m.use_nodes = True
        k.setp(m, Base_Color=couleur, Roughness=rug, Metallic=metal); return m
    noir, chrome = mat("noir", (0.01, 0.011, 0.014, 1), 0.42), mat("chrome", (0.75, 0.77, 0.8, 1), 0.09, 1.0)
    satin = mat("satin", (0.09, 0.1, 0.12, 1), 0.35, 0.9)
    verre = mat("verre", (1, 1, 1, 1), 0.0); k.setp(verre, Transmission_Weight=1.0, IOR=1.46)
    jour = mat("jour", (0, 0, 0, 1), 0.4); k.setp(jour, Emission_Color=(0.75, 0.87, 1, 1), Emission_Strength=7)
    feu = mat("feu", (0, 0, 0, 1), 0.4); k.setp(feu, Emission_Color=(0.7, 0.85, 1, 1), Emission_Strength=9)
    forme = [(-1.12, -0.16), (-0.5, -0.34), (0.62, -0.38), (1.02, -0.08), (1.16, 0.4), (0.3, 0.34), (-0.7, 0.14)]
    def plaque(nom, m, y, prof, ech=1.0, biseau=0.03, rayon=0.11, plein=True):
        c = bpy.data.curves.new(nom, "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH" if plein else "NONE"
        sp = c.splines.new("POLY"); pts = []
        n = len(forme)
        for a in range(n):  # coins arrondis
            (x0, z0), (x1, z1), (x2, z2) = forme[a - 1], forme[a], forme[(a + 1) % n]
            def vers(x, z):
                l = math.hypot(x - x1, z - z1); return x1 + (x - x1) / l * rayon, z1 + (z - z1) / l * rayon
            (ax, az), (bx, bz) = vers(x0, z0), vers(x2, z2)
            for t in [q / 10 for q in range(11)]:
                pts.append(((1-t)**2*ax + 2*t*(1-t)*x1 + t*t*bx, (1-t)**2*az + 2*t*(1-t)*z1 + t*t*bz))
        sp.points.add(len(pts) - 1)
        for q, (x, z) in zip(sp.points, pts): q.co = (x * ech, z * ech, 0, 1)
        sp.use_cyclic_u = True; c.extrude = prof / 2; c.bevel_depth = biseau; c.bevel_resolution = 8
        o = bpy.data.objects.new(nom, c); k.S.collection.objects.link(o)
        o.rotation_euler = (math.radians(90), 0, 0); o.location.y = y; o.data.materials.append(m); return o
    def cyl(r, h, x, y, z, m, creux=False):
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=(x, y, z), rotation=(math.radians(90), 0, 0), vertices=128, end_fill_type="NOTHING" if creux else "NGON")
        o = bpy.context.object; bpy.ops.object.shade_auto_smooth() if hasattr(bpy.ops.object, "shade_auto_smooth") else bpy.ops.object.shade_smooth()
        if creux: e = o.modifiers.new("e", "SOLIDIFY"); e.thickness = 0.018
        b = o.modifiers.new("b", "BEVEL"); b.width = 0.006; b.segments = 3
        o.data.materials.append(m); return o
    plaque("coque", noir, 0.36, 0.34)                      # boitier
    plaque("fond", satin, 0.13, 0.02, 0.95, 0.01)          # masque interieur
    tour = plaque("tour", noir, 0.06, 0.2, 1.0, 0.035, plein=False); tour.data.bevel_depth = 0.03
    for x, z, r in ((0.52, 0.0, 0.235), (-0.08, -0.05, 0.2)):
        cyl(r, 0.16, x, 0.04, z, chrome, True); cyl(r * 0.86, 0.12, x, 0.06, z, noir, True); cyl(r * 0.8, 0.02, x, 0.1, z, chrome); cyl(r * 0.3, 0.02, x, 0.09, z, feu)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r * 0.74, location=(x, 0.06, z), segments=96, ring_count=48)
        o = bpy.context.object; o.scale.y = 0.62; bpy.ops.object.shade_smooth(); o.data.materials.append(verre)
    for i in range(5):                                      # feu de jour segmente
        bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.42 - i * 0.095, 0.05, 0.035 - i * 0.008), rotation=(0, math.radians(20), 0))
        o = bpy.context.object; o.scale = (0.062, 0.05, 0.13 - i * 0.012); o.data.materials.append(jour)
    # Glace claire : transparente aux lampes (un verre plein les bloquerait sans caustiques), reflets selon l'angle.
    clair = bpy.data.materials.new("clair"); clair.use_nodes = True; nc = clair.node_tree
    tr, gl, fr, mx = (nc.nodes.new("ShaderNode" + x) for x in ("BsdfTransparent", "BsdfGlossy", "LayerWeight", "MixShader"))
    gl.inputs["Roughness"].default_value = 0.03; fr.inputs["Blend"].default_value = 0.22
    nc.links.new(fr.outputs["Fresnel"], mx.inputs[0]); nc.links.new(tr.outputs[0], mx.inputs[1]); nc.links.new(gl.outputs[0], mx.inputs[2])
    nc.links.new(mx.outputs[0], next(x for x in nc.nodes if x.type == "OUTPUT_MATERIAL").inputs["Surface"])
    glace = plaque("glace", clair, -0.09, 0.03, 1.0, 0.05)
    terne = mat("terne", (0.72, 0.56, 0.25, 1), 0.5); k.setp(terne, IOR=1.3)
    nt, b = terne.node_tree, k.bsdf(terne)
    co = nt.nodes.new("ShaderNodeTexCoord"); n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 5.5; n.inputs["Detail"].default_value = 12
    ra = nt.nodes.new("ShaderNodeValToRGB"); ra.color_ramp.elements[0].position, ra.color_ramp.elements[1].position = 0.36, 0.66
    ra.color_ramp.elements[0].color, ra.color_ramp.elements[1].color = (0.27, 0.18, 0.06, 1), (0.31, 0.25, 0.14, 1)
    nt.links.new(co.outputs["Object"], n.inputs["Vector"]); nt.links.new(n.outputs[0], ra.inputs[0]); nt.links.new(ra.outputs[0], b.inputs["Base Color"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.35, 0.6
    nt.links.new(n.outputs[0], mr.inputs["Value"]); nt.links.new(mr.outputs[0], b.inputs["Roughness"])
    al = nt.nodes.new("ShaderNodeMapRange"); al.inputs["From Min"].default_value, al.inputs["From Max"].default_value = 0.3, 0.7
    al.inputs["To Min"].default_value, al.inputs["To Max"].default_value = 0.46, 0.68
    nt.links.new(n.outputs[0], al.inputs["Value"]); nt.links.new(al.outputs[0], b.inputs["Alpha"])
    L = [
        k.area("a", (1.6, -3.2, 2.0), (3.2, 0.3), target=(0, 0, 0), power=130, color=ICE),
        k.area("b", (-3.0, -1.4, 0.8), (0.3, 1.8), target=(0, 0, 0), power=90, color=COLD),
        k.area("c", (0, 1.4, 2.2), (3, 0.4), target=(0, 0, 0), power=90, color=ICE),
    ]
    k.camera((-1.0, -3.6, 0.5), (0.02, 0, 0.0), 54, 1600, 1000, fstop=8)
    k.solo(L, "optique-apres")
    glace.data.materials.clear(); glace.data.materials.append(terne); k.setp(jour, Emission_Strength=1.6); k.setp(feu, Emission_Strength=1.5)
    k.solo(L, "optique-avant")


def scene_multimedia(k):
    """Meme planche de bord avec un autoradio d'origine, puis un ecran multimedia. FA_ECRANS = dossier des ecrans."""
    import bpy, math, os
    def mat(nom, couleur, rug=0.5, metal=0.0, image=None, force=1.0):
        m = bpy.data.materials.new(nom); m.use_nodes = True
        k.setp(m, Base_Color=couleur, Roughness=rug, Metallic=metal)
        if image:
            nt = m.node_tree; t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(image)
            b = k.bsdf(m); nt.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = force
        return m
    grain = mat("grain", (0.012, 0.013, 0.017, 1), 0.62)
    nt = grain.node_tree; n = nt.nodes.new("ShaderNodeTexVoronoi"); n.inputs["Scale"].default_value = 160
    bu = nt.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = 0.12; bu.inputs["Distance"].default_value = 0.004
    nt.links.new(n.outputs[0], bu.inputs["Height"]); nt.links.new(bu.outputs[0], k.bsdf(grain).inputs["Normal"])
    satin = mat("satin", (0.02, 0.022, 0.028, 1), 0.32, 0.6)
    laque = mat("laque", (0.004, 0.004, 0.006, 1), 0.08)
    alu = mat("alu", (0.55, 0.57, 0.62, 1), 0.28, 1.0)
    cuir = mat("cuir", (0.016, 0.017, 0.022, 1), 0.5)
    bleu = mat("bleu", (0, 0, 0, 1)); k.setp(bleu, Emission_Color=(0.05, 0.2, 1, 1), Emission_Strength=1.6)
    def bloc(taille, pos, m, bis=0.02, rot=(0, 0, 0), seg=5):
        bpy.ops.mesh.primitive_cube_add(size=1, location=pos, rotation=rot); o = bpy.context.object; o.scale = taille
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        b = o.modifiers.new("b", "BEVEL"); b.width = bis; b.segments = seg
        bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
    def cyl(r, h, pos, m, rot=(math.radians(90), 0, 0), bis=0.004):
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=pos, rotation=rot, vertices=96); o = bpy.context.object
        b = o.modifiers.new("b", "BEVEL"); b.width = bis; b.segments = 3; bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
    def ecran(l, h, pos, m, rx):
        bpy.ops.mesh.primitive_plane_add(size=1, location=pos, rotation=(math.radians(90) + rx, 0, 0)); o = bpy.context.object
        o.scale = (l, h, 1); o.data.materials.append(m); return o
    # Planche : casquette, bandeau, facade centrale, tunnel. Unites en metres, conducteur a gauche (x < 0).
    bloc((1.9, 0.62, 0.13), (0, 0.30, 0.30), grain, 0.055, (math.radians(-5), 0, 0), 8)
    bloc((1.86, 0.4, 0.15), (0, 0.28, 0.175), satin, 0.03, (math.radians(-9), 0, 0))
    bloc((1.86, 0.46, 0.3), (0, 0.34, -0.03), grain, 0.05, (math.radians(-14), 0, 0), 8)
    bloc((1.84, 0.012, 0.005), (0, 0.077, 0.108), bleu, 0.002)
    bloc((0.36, 0.3, 0.52), (0, 0.24, -0.09), laque, 0.03, (math.radians(-9), 0, 0))
    bloc((0.34, 0.9, 0.2), (0, -0.28, -0.33), grain, 0.05, (0, 0, 0), 8)
    bloc((0.24, 0.5, 0.02), (0, -0.2, -0.225), laque, 0.012)
    for sx in (-0.30, 0.30, 0.78):
        bloc((0.2, 0.03, 0.085), (sx, 0.082, 0.178), laque, 0.012, (math.radians(-9), 0, 0))
        for i in range(5):
            bloc((0.184, 0.03, 0.004), (sx, 0.072, 0.150 + i * 0.0145), satin, 0.0015, (math.radians(16), 0, 0), 2)
        bloc((0.012, 0.02, 0.05), (sx, 0.062, 0.178), alu, 0.003)
    for sx in (-0.115, 0.115):
        cyl(0.03, 0.05, (sx, 0.055, -0.115), satin); cyl(0.0315, 0.008, (sx, 0.034, -0.115), alu)
    for i in range(4):
        bloc((0.03, 0.02, 0.016), (-0.054 + i * 0.036, 0.072, -0.115), satin, 0.004)
    cyl(0.018, 0.1, (0, -0.2, -0.17), alu, (0, 0, 0)); bpy.ops.mesh.primitive_uv_sphere_add(radius=0.034, location=(0, -0.2, -0.1), segments=64, ring_count=32)
    bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(cuir)
    # Volant
    piv = bpy.data.objects.new("volant", None); k.S.collection.objects.link(piv)
    parts = []
    bpy.ops.mesh.primitive_torus_add(major_radius=0.185, minor_radius=0.0165, major_segments=128, minor_segments=32); o = bpy.context.object
    bpy.ops.object.shade_smooth(); o.data.materials.append(cuir); parts.append(o)
    parts.append(cyl(0.062, 0.05, (0, 0, -0.012), grain, (0, 0, 0), 0.014)); parts.append(cyl(0.064, 0.006, (0, 0, -0.012), alu, (0, 0, 0), 0.002))
    for a in (0, 180, 270):
        q = math.radians(a); parts.append(bloc((0.13, 0.04, 0.02), (0.115 * math.cos(q), 0.115 * math.sin(q), -0.01), satin, 0.006, (0, 0, q)))
    for o in parts: o.parent = piv
    piv.location = (-0.47, -0.16, 0.13); piv.rotation_euler = (math.radians(68), 0, 0)
    bloc((0.34, 0.12, 0.13), (-0.47, 0.06, 0.3), grain, 0.04, (0, 0, 0), 8)
    D = os.environ["FA_ECRANS"]
    apres = [bloc((0.31, 0.018, 0.186), (0, 0.028, 0.115), laque, 0.008, (math.radians(-9), 0, 0)),
             ecran(0.296, 0.172, (0, 0.0178, 0.1165), mat("nav", (0, 0, 0, 1), 0.12, 0, D + "/nav.png", 1.35), math.radians(-9))]
    avant = [bloc((0.31, 0.02, 0.2), (0, 0.078, 0.11), satin, 0.008, (math.radians(-9), 0, 0)),
             bloc((0.19, 0.03, 0.056), (0, 0.062, 0.135), laque, 0.004, (math.radians(-9), 0, 0)),
             ecran(0.088, 0.024, (0.008, 0.0462, 0.143), mat("lcd", (0, 0, 0, 1), 0.3, 0, D + "/lcd.png", 1.1), math.radians(-9)),
             bloc((0.19, 0.03, 0.05), (0, 0.075, 0.068), grain, 0.006, (math.radians(-9), 0, 0))]
    avant += [cyl(0.0135, 0.03, (-0.068, 0.045, 0.136), alu)]
    avant += [bloc((0.012, 0.012, 0.007), (-0.03 + i * 0.0165, 0.049, 0.1215), satin, 0.002, seg=2) for i in range(6)]
    L = [
        k.area("a", (0.9, -1.1, 1.3), (1.6, 0.3), target=(0, 0.1, 0.1), power=42, color=ICE),
        k.area("b", (-1.3, -0.3, 0.9), (0.2, 1.4), target=(-0.3, 0.1, 0.1), power=30, color=COLD),
        k.area("c", (0.2, 0.9, 1.1), (2.4, 0.2), target=(0, 0.2, 0.3), power=34, color=ICE),
    ]
    k.camera((0.34, -0.92, 0.42), (-0.06, 0.08, 0.07), 40, 1600, 1000, fstop=5.6, focus=(0, 0.03, 0.12))
    for noms, a, b in (("multimedia-apres", apres, avant), ("multimedia-avant", avant, apres)):
        for o in a: o.hide_render = False
        for o in b: o.hide_render = True
        k.solo(L, noms)
