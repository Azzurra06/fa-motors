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


def _salir(k, M, noms, couleur=(0.17, 0.135, 0.095, 1), force=1.0, echelle=3.0):
    """Ajoute une couche de poussiere seche a un materiau (demonstration avant / apres)."""
    for nom in noms:
        m = M[nom]; nt = m.node_tree; b = k.bsdf(m)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Roughness"].default_value = echelle, 12, 0.72
        r = nt.nodes.new("ShaderNodeMapRange")
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.36, 0.66
        r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = 0.12 * force, 0.74 * force
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"]); nt.links.new(n.outputs[0], r.inputs["Value"])
        dust = nt.nodes.new("ShaderNodeBsdfDiffuse"); dust.inputs["Color"].default_value = couleur
        mix = nt.nodes.new("ShaderNodeMixShader")
        out = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL")
        src = out.inputs["Surface"].links[0].from_socket
        nt.links.new(r.outputs[0], mix.inputs[0]); nt.links.new(src, mix.inputs[1]); nt.links.new(dust.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])


def scene_aa_carrosserie(k):
    objs, M = k.load_car(); k.glow_init(M); k.floor()
    lights = _duo_lights(k, objs) + [k.area("e", (2.2, -6, 2.4), (3, 1), target=(0.6, -2, 0.5), power=160, color=ICE)]
    k.camera((3.1, -4.5, 1.25), (0.62, -1.75, 0.55), 50, 1600, 1000, fstop=5.6)
    k.solo(lights, "carrosserie-apres")
    _salir(k, M, ("Paint 1 Carmine", "Paint 2 Carmine", "Glass", "Tireside", "Tiretread"))
    k.solo(lights, "carrosserie-avant")


def scene_aa_jante(k):
    objs, M = k.load_car(); k.glow_init(M); k.floor()
    lights = [
        k.area("a", (3.2, -2.6, 1.9), (1.6, 1.2), target=(1, -1.49, 0.38), power=70, color=ICE),
        k.area("b", (2.6, 0.6, 0.9), (0.3, 1.8), target=(1, -1.49, 0.38), power=60, color=COLD),
        k.area("c", (1.2, -1.4, 3.0), (3, 0.4), target=(1, -1.4, 0), power=80, color=ICE),
    ]
    k.camera((3.0, -2.35, 0.55), (1.0, -1.45, 0.42), 62, 1600, 1000, fstop=5.6)
    k.solo(lights, "jante-apres")
    _salir(k, M, ("Rim1", "Rim2", "Disc", "Brake"), (0.105, 0.062, 0.036, 1), 1.05, 9)
    _salir(k, M, ("Paint 1 Carmine", "Paint 2 Carmine", "Tireside", "Tiretread"))
    k.solo(lights, "jante-avant")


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
    """Disque et etrier, roue deposee."""
    objs, M = k.load_car(); k.glow_init(M); k.floor()
    for o in objs:
        if o.name.startswith("WheelFrontL") and "Brake" not in o.name:
            o.hide_render = True
    k.setp(M["Disc"], Base_Color=(0.16, 0.17, 0.19, 1), Metallic=0.9, Roughness=0.38)
    L = [
        k.area("a", (3.0, -2.6, 1.6), (1.4, 0.8), target=(1, -1.49, 0.38), power=60, color=ICE),
        k.area("b", (2.4, 0.2, 0.7), (0.3, 1.6), target=(1, -1.49, 0.38), power=55, color=COLD),
        k.area("c", (1.6, -1.4, 2.4), (2, 0.4), target=(1, -1.4, 0.2), power=60, color=ICE),
    ]
    k.camera((2.25, -2.15, 0.62), (0.98, -1.44, 0.4), 60, 1200, 750, fstop=5.6)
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
