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
    """Nappe simulee (scripts/render/housse.py) : satin bleu nuit, tissage fin, revers mat."""
    import bpy
    import numpy as np
    d = np.load(k.A.covered); me = bpy.data.meshes.new("nappe"); me.from_pydata(d["V"].tolist(), [], d["F"].tolist())
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new("nappe", me); k.S.collection.objects.link(o)
    l = o.modifiers.new("l", "SMOOTH"); l.factor = 0.5; l.iterations = 3
    f = o.modifiers.new("f", "SUBSURF"); f.levels = f.render_levels = 2
    e = o.modifiers.new("e", "SOLIDIFY"); e.thickness = 0.004; e.offset = 1
    m = bpy.data.materials.new("satin"); m.use_nodes = True; t, b = m.node_tree, k.bsdf(m)
    k.setp(m, Base_Color=(0.006, 0.016, 0.062, 1), Roughness=0.47, Specular_IOR_Level=0.5, Sheen_Weight=0.18, Sheen_Roughness=0.35, Sheen_Tint=(0.35, 0.5, 0.9, 1), Anisotropic=0.5)
    g = t.nodes.new("ShaderNodeNewGeometry"); a = t.nodes.new("ShaderNodeTexNoise"); a.inputs["Scale"].default_value = 420; a.inputs["Detail"].default_value = 2
    c = t.nodes.new("ShaderNodeTexNoise"); c.inputs["Scale"].default_value = 9; c.inputs["Detail"].default_value = 4; x = t.nodes.new("ShaderNodeMath"); x.operation = "MULTIPLY_ADD"; x.inputs[1].default_value = 0.10
    for n in (a, c): t.links.new(g.outputs["Position"], n.inputs["Vector"])
    t.links.new(a.outputs["Fac"], x.inputs[0]); t.links.new(c.outputs["Fac"], x.inputs[2]); u = t.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = 0.22; u.inputs["Distance"].default_value = 0.006
    t.links.new(x.outputs[0], u.inputs["Height"]); t.links.new(u.outputs[0], b.inputs["Normal"]); me.materials.append(m)
    return [o]


def _duo(k, nom, couverte, mobile=False, photo=None):
    """Deux univers qui se font face : la voiture entiere, en bas, devant un cyclorama eclaire par le sol.

    Trois groupes de lampes rendus separement, melanges ensuite (scripts/media/scenes.py) :
    fond = lueur du cyclorama, corps = silhouette, eclat = lumiere ajoutee au survol.
    Le cadrage depend seulement de `sens` (cote de la diagonale) et des proportions du vehicule.
    """
    import bpy, math
    if couverte:
        objs = _covered(k)
    else:
        objs, M = k.load_car(); k.glow_init(M)
    sol = k.floor(0.3)
    sens = -1 if couverte else 1  # la trouvee regarde vers la droite, la cherchee vers la gauche
    bpy.ops.mesh.primitive_cylinder_add(radius=11, depth=14, location=(0, 0, 7), end_fill_type="NOTHING", vertices=160)
    mur = bpy.context.object; bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new("mur"); m.use_nodes = True
    k.setp(m, Base_Color=(0.055, 0.062, 0.08, 1), Roughness=0.85); mur.data.materials.append(m)
    cam = (-4.1 * sens, -7.4, 1.05)
    a = math.atan2(-cam[1], -cam[0])  # axe camera -> voiture
    def au_fond(d, lat=0.0, z=0.0):
        return (d * math.cos(a) - lat * math.sin(a), d * math.sin(a) + lat * math.cos(a), z)
    fond = [k.area("fond", au_fond(6.4, 0, 0.12), (8, 0.3), target=au_fond(11, 0, 2.3), power=330, color=(0.5, 0.68, 1.0))]
    k.only_on(fond[0], [mur, sol])
    corps = [
        k.area("haut", (0.2, 0, 3.5), (4.6, 0.7), target=(0, 0, 0), power=150, color=ICE),
        k.area("dos", au_fond(4.6, 0, 2.4), (6, 0.4), target=(0, 0, 0.7), power=260, color=COLD),
        k.area("flanc", (-5.2 * sens, 0.4, 1.4), (6.5, 0.5), target=(0, 0, 0.6), power=260, color=ICE),
    ]
    eclat = [
        k.area("face", (-1.2 * sens, -6.4, 2.9), (4.6, 0.9), target=(0, -1.6, 0.5), power=330, color=ICE),
        k.area("trait", (1.6 * sens, 0.2, 3.0), (0.3, 6.5), target=(0, 0, 0.5), power=150, color=ICE),
    ]
    for l in corps + eclat:
        k.only_on(l, objs + [sol] if l.name == "haut" else objs)
    if photo and couverte:  # meme appareil que la voiture de gauche, en miroir
        _appareil(k, photo); k.solo(fond, "fond"); k.solo(corps, "corps"); k.solo(eclat, "eclat"); return
    if photo:
        _appareil(k, photo); _passes(k, {"fond": fond, "corps": corps, "eclat": eclat}, objs, M, (("Headlight", 1.6),)); return
    if mobile:
        k.camera(cam, (0, 0, 0.7), 42, 1000, 1500, shift=(0.035 * sens, 0.25), fstop=1.8, focus=(0, -1.6, 0.6))
    else:
        k.camera(cam, (0, 0, 0.7), 59 if couverte else 51, 1600, 1300, shift=(0.182 if not couverte else -0.045, 0.195), fstop=1.8, focus=(0, -1.6, 0.6))
    feux = () if couverte else (("Headlight", 1.6),)
    k.solo(fond, "fond"); k.solo(corps, "corps", feux); k.solo(eclat, "eclat")




def _roue_ajouree(M, centre):
    """Jante a dix rayons fins, flanc de pneu nervure, disque ventile et etrier : pour voir le frein a travers la roue."""
    import math, vehicule as v
    from mathutils import Vector
    for n, m in M.items(): v.MAT[n] = m
    v.MAT["fonte"] = M["Disque"].copy(); v.MAT["bol"] = M["Disque"].copy()
    R, d, os = v.ROUE, math.radians, []
    P = [(-.085, .222), (-.108, .270), (-.108, .305), (-.080, .3425), (0, R + .0008), (.045, R), (.072, .3445), (.084, .3400), (.094, .3330), (.0985, .3270), (.1000, .3262), (.1035, .3180), (.1065, .3000),
         (.1072, .2985), (.1085, .2975), (.1088, .2955), (.1075, .2940), (.1085, .2720), (.1095, .2710), (.1095, .2690), (.1080, .2670), (.1060, .2500), (.1010, .2370), (.0960, .2300), (.0860, .2220)]
    os.append(v.tour("pneu", P, "Tireside", 160))

    def pave(a, r0, r1, x0, x1, larg, vrille, mat, ep=.0016):
        """Petit pave radial : entre r0 et r1, face avant en x0 puis x1, tourne de `vrille`."""
        L = []
        for x in (0, -ep):
            for r, xx, s in ((r0, x0, -1), (r0, x0, 1), (r1, x1, 1), (r1, x1, -1)):
                t = a + (vrille if r == r1 else 0) + s * larg / r
                L.append(Vector((xx + x, r * math.cos(t), r * math.sin(t))))
        os.append(v.maille("pave", L, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], mat, False))
    for i in range(72):   # epaules de la bande de roulement
        pave(d(i * 5), .3275, .3425, .1015, .0800, .0105, d(1.1), "Tireside", .006)
    for i in range(180):  # stries du flanc
        pave(d(i * 2), .2745, .2925, .1092, .1084, .0011, d(1.5), "Tireside")
    os.append(v.tour("jante", [(-.085, .223), (-.08, .208), (0, .204), (.055, .207), (.080, .212), (.088, .2165), (.090, .2205), (.088, .2245), (.080, .2255)], "Satin", 160))
    os.append(v.tour("disque", [(-.004, .085), (-.004, .182), (-.001, .184), (.018, .184), (.021, .182), (.021, .108), (.021, .100)], "fonte", 160))
    for r in (.112, .127, .143, .159, .175):  # traces d'usure concentriques
        os.append(v.tour("trace", [(.0208, r), (.0215, r + .0012), (.0208, r + .0024)], "bol", 160))
    os.append(v.tour("bol", [(.021, .106), (.030, .103), (.046, .098), (.050, .092), (.050, .001)], "Jante", 96))
    face = lambda r: .062 + .022 * min(1, max(0, (r - .04) / .15))
    for i in range(5):
        for s in (-1, 1):
            a = d(90 + 72 * i)
            for mat, l0, l1, dx in (("Jante", .0135, .0105, -.004), ("Satin", .0105, .0078, 0)):
                L = []
                for x in (0, 1):
                    for r, l, t in ((.045, l0, s * d(8)), (.125, l1, s * d(10)), (.2105, l1, s * d(14.5))):
                        for u in (-1, 1): L.append(Vector(((.030 if x else face(r) + dx), r * math.cos(a + t + u * l / r), r * math.sin(a + t + u * l / r))))
                F = [(0, 1, 3, 2), (2, 3, 5, 4), (7, 6, 8, 9), (9, 8, 10, 11), (0, 2, 8, 6), (2, 4, 10, 8), (3, 1, 7, 9), (5, 3, 9, 11), (1, 0, 6, 7), (4, 5, 11, 10)]
                os.append(v.maille("rayon", L, F, mat, False))
        t = d(126 + 72 * i)
        os.append(v.tour("vis", [(.060, .0105), (.072, .0100), (.074, .0085), (.074, .001)], "Chrome", 6)); os[-1].location = (0, .034 * math.cos(t), .034 * math.sin(t))
    os.append(v.tour("moyeu", [(.030, .058), (.062, .056), (.067, .052), (.067, .001)], "Satin", 96))
    os.append(v.tour("cache", [(.067, .021), (.077, .020), (.079, .017), (.079, .001)], "NoirLaque", 64))
    # Etrier : arc de matiere a cheval sur le disque.
    L = [Vector((x, r * math.cos(d(t)), r * math.sin(d(t)))) for x in (-.03, .046) for r in (.128, .196) for t in range(-32, 33, 4)]
    n = 17; F = []
    for q in range(n - 1): F += [(q, q + 1, n + q + 1, n + q), (2 * n + q + 1, 2 * n + q, 3 * n + q, 3 * n + q + 1), (n + q, n + q + 1, 3 * n + q + 1, 3 * n + q), (q + 1, q, 2 * n + q, 2 * n + q + 1)]
    F += [(0, n, 3 * n, 2 * n), (2 * n - 1, n - 1, 3 * n - 1, 4 * n - 1)]
    os.append(v.maille("etrier", L, F, "Brake", False))
    b = os[-1].modifiers.new("b", "BEVEL"); b.width, b.segments, b.limit_method = .008, 4, "ANGLE"
    for o in os: o.location = Vector(o.location) + Vector(centre)
    return os


def scene_disque(k):
    """Frein visible a travers une jante ajouree (recit de l'annonce)."""
    objs, M = k.load_car(); k.floor()
    from mathutils import Vector
    centre = (.752, -1.303, .3465)
    for o in objs:  # la roue du modele laisse la place
        if o.type != "MESH": continue
        c = sum((o.matrix_world @ Vector(p) for p in o.bound_box), Vector()) / 8
        if c.x > .5 and abs(c.y - centre[1]) < .25 and c.z < .5 and max(o.dimensions) < .8: o.hide_render = True
    _roue_ajouree(M, centre)
    k.setp(M["Satin"], Base_Color=(0.42, 0.44, 0.48, 1), Metallic=1.0, Roughness=0.24)
    k.setp(M["Brake"], Base_Color=(0.008, 0.035, 0.20, 1), Roughness=0.35); k.setp(M["Laque"], Base_Color=(0.004, 0.013, 0.036, 1))
    c = (0.80, -1.30, 0.36)
    lights = [
        k.area("a", (3.2, -2.5, 1.9), (1.6, 1.2), target=c, power=62, color=ICE),
        k.area("b", (2.6, 0.7, 0.9), (0.3, 1.8), target=c, power=22, color=COLD),
        k.area("c", (1.2, -1.3, 3.0), (3, 0.4), target=(1, -1.3, 0), power=60, color=ICE),
        k.spot("d", (2.6, -1.7, 1.0), c, 60, angle=22, blend=1, color=ICE, radius=0.25),
    ]
    k.camera((2.75, -2.05, 0.50), (0.80, -1.29, 0.375), 68, 1600, 1000, fstop=8)
    k.solo(lights, "aa-disque")


# ---------- Gros plans des points de controle ----------

def scene_detail_carrosserie(k):
    """Portiere repeinte et mal ajustee : la teinte et le jour ne correspondent plus au reste."""
    import vehicule
    objs, M = k.load_car(); k.glow_init(M); k.floor()
    teinte = M["Laque"].copy()
    k.setp(teinte, Base_Color=(0.013, 0.037, 0.092, 1), Metallic=0.3, Roughness=0.42, Coat_Weight=0.6, Coat_Roughness=0.12)
    # La portiere avant, repeinte, est posee en surepaisseur : le jour devient irregulier.
    vehicule.MAT["teinte"] = teinte
    caisse = vehicule.Caisse(next(o for o in objs if o.name.startswith("caisse")))
    contour = [(.775, -.79, 1.026), (.864, -.832, .934), (.881, -.856, .771), (.874, -.858, .565), (.868, -.832, .392), (.855, .100, .392), (.858, .108, .578), (.877, .133, .779), (.856, .163, .960), (.785, .204, 1.036)]
    caisse.piece("portiere", contour, "teinte", 0.013, n=(1, 0, 0), r=0.004, bord=0.012, double=False)
    L = [
        k.area("a", (3.4, 0.2, 2.2), (0.22, 4.5), target=(1.1, 0.6, 0.6), power=95, color=ICE),
        k.area("b", (2.8, 2.6, 0.9), (0.3, 2.2), target=(1.1, 0.6, 0.6), power=55, color=COLD),
        k.area("c", (1.0, 0.4, 3.0), (3, 0.4), target=(1, 0.5, 0), power=60, color=ICE),
    ]
    k.camera((2.55, 1.35, 1.08), (0.86, 0.16, 0.76), 62, 1200, 750, fstop=4)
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
    for o in objs:
        if o.name.startswith("echappement"): o.hide_render = True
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
            bpy.ops.mesh.primitive_cylinder_add(radius=rayon, depth=prof, end_fill_type="NOTHING", vertices=96, location=(x, 2.06, 0.31), rotation=(math.radians(90), 0, 0))
            o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(mat)
            if mat is inox:
                e = o.modifiers.new("e", "SOLIDIFY"); e.thickness = 0.009; e.offset = -1
                g = o.modifiers.new("g", "BEVEL"); g.width = 0.003; g.segments = 3
    L = [
        k.area("a", (-2.6, 3.8, 1.3), (1.6, 0.3), target=(-0.5, 2, 0.3), power=60, color=ICE),
        k.area("b", (1.4, 3.6, 0.6), (0.3, 1.4), target=(-0.5, 2, 0.3), power=16, color=COLD),
        k.area("c", (-0.5, 3.0, 2.6), (3, 0.3), target=(-0.5, 2, 0.4), power=50, color=ICE),
    ]
    k.camera((-1.5, 3.85, 0.62), (-0.5, 2.1, 0.40), 68, 1200, 750, fstop=5.6)
    k.solo(L, "detail-echappement")


# ---------- Mecanique a domicile : specialites et avant / apres ----------

def scene_multimedia(k):
    """Planche de bord avec ecran multimedia. FA_ECRANS = dossier des ecrans."""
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
    bloc((0.31, 0.018, 0.186), (0, 0.028, 0.115), laque, 0.008, (math.radians(-9), 0, 0))
    ecran(0.296, 0.172, (0, 0.0178, 0.1165), mat("nav", (0, 0, 0, 1), 0.12, 0, D + "/nav.png", 1.35), math.radians(-9))
    L = [
        k.area("a", (0.9, -1.1, 1.3), (1.6, 0.3), target=(0, 0.1, 0.1), power=42, color=ICE),
        k.area("b", (-1.3, -0.3, 0.9), (0.2, 1.4), target=(-0.3, 0.1, 0.1), power=30, color=COLD),
        k.area("c", (0.2, 0.9, 1.1), (2.4, 0.2), target=(0, 0.2, 0.3), power=34, color=ICE),
    ]
    k.camera((0.34, -0.92, 0.42), (-0.06, 0.08, 0.07), 40, 1600, 1000, fstop=5.6, focus=(0, 0.03, 0.12))
    k.solo(L, "multimedia")


# ---------- Photographies reeclairees ----------
# Positions des appareils retrouvees a partir des photos (largeur ramenee a 500 px) : le modele 3D se superpose
# au vehicule photographie et fournit la lumiere du studio, lampe par lampe (scripts/media/photo2008.py).
APPAREILS = {
    "avant": dict(h=285, c=(5.0551, -7.5856, 1.4320), t=(0.4765, -1.0602, 0.7576), f=1251.2, a=-0.01289),
    # Ouverture : le meme vehicule, vu de plus pres et de plus bas (scripts/media/appareil.py).
    "avant_bas": dict(h=285, c=(3.6286, -5.5349, 0.78), t=(0.30, -0.75, 0.72), f=849.6, a=-0.01289, photo="avant"),
    "arriere": dict(h=309, c=(3.9734, 7.0748, 1.5319), t=(-0.0842, 0.2401, 0.6254), f=1193.2, a=0.00533),
    "droite": dict(h=283, c=(-5.5278, -8.2730, 1.4350), t=(-0.4205, -0.9841, 0.7651), f=1354.6, a=0.00315),
    "gauche": dict(h=283, c=(5.5278, -8.2730, 1.4350), t=(0.4205, -0.9841, 0.7651), f=1354.6, a=-0.00315),
}
# Cadre final : largeur, hauteur, echelle (px par unite photo), decalage x, y.
CADRES = {
    "hero_d": ("avant_bas", 2200, 1100, 2.742, 863, 325),
    "releve": ("avant", 1920, 1095, 3.84, 0, 0),
    "hero_m": ("avant_bas", 900, 1600, 2.4, 49, 495),
    "final": ("arriere", 1920, 1080, 2.75, 562, 249),
    "duo_trouvee": ("droite", 1600, 1300, 1.74, 117, 722),
    "duo_cherchee": ("gauche", 1600, 1300, 1.66, 620, 753),
    "duo_trouvee_m": ("droite", 1000, 1500, 1.66, 92, 862),
    "duo_cherchee_m": ("gauche", 1000, 1500, 1.58, 98, 883),
}


def _appareil(k, cadre):
    import math
    from mathutils import Matrix, Vector
    nom, w, h, e, ox, oy = CADRES[cadre]; q = APPAREILS[nom]
    o = k.camera(q["c"], q["t"], q["f"] * e * 36 / w, w, h, shift=((w / 2 - 250 * e - ox) / w, (q["h"] / 2 * e + oy - h / 2) / w))
    o.data.sensor_width = 36; o.data.sensor_fit = "HORIZONTAL"
    o.matrix_world = Matrix.Translation(q["c"]) @ (Vector(q["c"]) - Vector(q["t"])).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(q["a"], 4, "Z")
    return q["c"]


def _passes(k, L, objs, M, glow=()):
    """Trois rendus par lampe : reflets (materiaux reels), eclairement (blanc mat), sol seul."""
    import bpy
    vl = k.S.view_layers[0]; blanc = bpy.data.materials.new("blanc"); blanc.use_nodes = True
    k.setp(blanc, Base_Color=(0.8, 0.8, 0.8, 1), Roughness=1.0, Specular_IOR_Level=0.0)
    # Identifiants : laque en rouge, vitres en vert, noir laque en bleu.
    if not k.A.only or "id" in k.A.only.split(","):
        liens = [(s, s.material) for o in objs if o.type == "MESH" for s in o.material_slots]; ident = {}
        for n, c in (("Laque", (1, 0, 0)), ("Glass", (0, 1, 0)), ("NoirLaque", (0, 0, 1)), ("", (1, 1, 1))):
            m = bpy.data.materials.new("id" + n); m.use_nodes = True
            k.setp(m, Base_Color=(0, 0, 0, 1), Specular_IOR_Level=0.0, Emission_Color=(*c, 1), Emission_Strength=1.0); ident[n] = m
        for s, m in liens: s.material = ident[m.name if m.name in ident else ""]
        k.solo([], "id"); [setattr(s, "material", m) for s, m in liens]
    for n, lampes in L.items():
        g = glow if n in ("feux", "corps") else ()
        k.solo(lampes, n + "-r", g)
        k.S.render.resolution_percentage = 50  # lumiere douce : la demi-definition suffit
        vl.material_override = blanc; k.solo(lampes, n + "-e", ()); vl.material_override = None
        for o in objs: o.visible_camera = False
        k.solo(lampes, n + "-s", g); k.S.render.resolution_percentage = 100
        for o in objs: o.visible_camera = True


def _cyclo(k, cadre):
    """Mur courbe du studio, a huit metres derriere la voiture, face a l'appareil."""
    import bpy, math
    from mathutils import Vector
    q = APPAREILS[CADRES[cadre][0]]; v = Vector(q["t"]) - Vector(q["c"]); v.z = 0; v.normalize(); g = Vector((-v.y, v.x, 0)); o = Vector((0, 0, 0)) + v * 5.2
    profil = [(0, .001)] + [(2.4 * math.sin(a), 2.4 - 2.4 * math.cos(a)) for a in (math.pi / 2 * i / 24 for i in range(1, 25))] + [(2.4, 14)]
    V = [tuple(o + v * d + g * x + Vector((0, 0, z))) for x in (-24, 24) for d, z in profil]; n = len(profil)
    me = bpy.data.meshes.new("cyclo"); me.from_pydata(V, [], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]); ob = bpy.data.objects.new("cyclo", me); k.S.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth = True
    m = bpy.data.materials.new("cyclo"); m.use_nodes = True; k.setp(m, Base_Color=(0.055, 0.075, 0.12, 1), Roughness=0.9, Specular_IOR_Level=0.1); me.materials.append(m)
    return ob, v, g


def _studio_ouverture(k, objs, cadre):
    """Studio de l'ouverture : quatre tubes au plafond, contre-jours, bandeaux lateraux, mur eclaire par l'arriere."""
    from mathutils import Vector
    mur, v, g = _cyclo(k, cadre); L = {}
    for i, y in enumerate((2.5, 0.6, -1.3, -3.4)):
        L[f"tube{i + 1}"] = [k.area(f"tube{i + 1}", (0.2, y, 3.1), (5.2, 0.16), target=(0.2, y, 0), power=230, color=ICE)]
    # La lumiere du mur part du sol, cachee par la voiture : claire a l'horizon, elle s'eteint en montant.
    p = v * 3.4 + g * -0.4
    L["halo"] = [k.area("halo", (p.x, p.y, 0.25), (5.5, 0.5), target=tuple(v * 7.6 + g * -0.4 + Vector((0, 0, 1.5))), power=260, color=(0.36, 0.55, 1.0))]
    L["contre"] = [k.area("contre_g", (-3.6, 0.6, 1.5), (0.35, 6.5), target=(0, 0, 0.5), power=230, color=COLD),
                   k.area("contre_h", (0, 4.6, 2.2), (6, 0.4), target=(0, 0, 0.6), power=260, color=COLD)]
    L["flanc"] = [k.area("flanc", (5.4, 0.6, 1.15), (8.5, 0.34), target=(0, 0.2, 0.6), power=230, color=ICE),
                  k.area("flanc_l", (5.4, 7.6, 1.02), (12.0, 0.30), target=(0, 3.0, 0.75), power=420, color=ICE),
                  k.area("face", (1.6, -7.0, 2.8), (4.5, 1.0), target=(0, -1.6, 0.4), power=60, color=ICE)]
    L["feux"] = [k.spot(f"phare{s}", (0.72 * s, -2.55, 0.62), (0.95 * s, -7.5, -0.35), 420, 62, 1.0, (0.75, 0.87, 1.0)) for s in (-1, 1)]
    for n in ("contre", "flanc"):
        for lampe in L[n]: k.only_on(lampe, objs)
    return L


def scene_photo_hero_d(k, cadre="hero_d"):
    objs, M = k.load_car(); k.glow_init(M); k.floor(0.13); L = _studio_ouverture(k, objs, cadre); _appareil(k, cadre)
    _passes(k, L, objs, M, (("Headlight", 1.6),))


def scene_releve(k):
    """Position 3D de chaque pixel de la photo d'ouverture : sert a deplacer l'appareil apres coup."""
    import bpy
    k.load_car(); _appareil(k, "releve"); m = bpy.data.materials.new("position"); m.use_nodes = True; nt = m.node_tree
    g = nt.nodes.new("ShaderNodeNewGeometry"); e = nt.nodes.new("ShaderNodeEmission"); d = nt.nodes.new("ShaderNodeVectorMath"); d.operation = "ADD"; d.inputs[1].default_value = (4, 4, 4)
    nt.links.new(g.outputs["Position"], d.inputs[0]); nt.links.new(d.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL").inputs[0])
    k.S.view_layers[0].material_override = m; k.S.cycles.use_denoising = False; k.S.cycles.filter_width = 0.01; k.solo([], "position")


def scene_photo_hero_m(k): scene_photo_hero_d(k, "hero_m")


def scene_photo_final(k):
    objs, M = k.load_car(); k.glow_init(M); k.floor(); L = rig(k, objs)
    L = {n: L[n] for n in ("tube1", "tube2", "tube3", "contre", "flanc")}
    for lampe in L["contre"] + L["flanc"]: k.only_on(lampe, objs)
    L["feux"] = [k.area("lueur", (0, 2.35, 0.95), (1.9, 0.05), target=(0, 5, 0), power=26, color=(1.0, 0.04, 0.03))]
    _appareil(k, "final"); _passes(k, L, objs, M, (("Brakelight", 2.2),))


def scene_photo_duo(k): _duo(k, "trouvee", False, photo="duo_trouvee")
def scene_photo_housse(k): _duo(k, "cherchee", True, photo="duo_cherchee")
def scene_photo_housse_m(k): _duo(k, "cherchee", True, True, photo="duo_cherchee_m")
def scene_photo_duo_m(k): _duo(k, "trouvee", False, True, photo="duo_trouvee_m")
