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
    L["feux"] = [k.area("lueur", (0, 2.25, 0.8), (1.9, 0.05), target=(0, 5, 0), power=26, color=(1.0, 0.04, 0.03))]
    k.camera((-3.7, 6.2, 0.9), (-0.1, 0.4, 0.62), 55, 1920, 1080, shift=(-0.14, 0.06), fstop=5.6, focus=(-0.4, 1.8, 0.8))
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

