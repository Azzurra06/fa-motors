"""Studio virtuel FA Motors (Blender / Cycles).

Chaque lampe est calculee dans un rendu distinct : comme la lumiere est additive,
le navigateur peut ensuite les melanger en temps reel (voir apps/website/src/scenes/relight.ts).

Usage : python3 studio.py <scene> <dossier_sortie> [--scale 0.25] [--samples 48] [--only nom,nom]
"""
import argparse
import math
import os
import sys

import bpy
from mathutils import Vector

ap = argparse.ArgumentParser()
ap.add_argument("scene")
ap.add_argument("out")
ap.add_argument("--car", default=os.environ.get("FA_CAR_GLB", "CarConcept.glb"))
ap.add_argument("--covered", default=os.environ.get("FA_COVERED", ""))
ap.add_argument("--scale", type=float, default=1.0)
ap.add_argument("--samples", type=int, default=64)
ap.add_argument("--only", default="")
ap.add_argument("--threads", type=int, default=0)
A = ap.parse_args()
os.makedirs(A.out, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = "CYCLES"
S.cycles.device = "CPU"
S.cycles.samples = A.samples
S.cycles.use_denoising = True
S.cycles.max_bounces = 6
S.cycles.glossy_bounces = 4
S.cycles.transmission_bounces = 5
S.cycles.caustics_reflective = False
S.cycles.caustics_refractive = False
S.cycles.sample_clamp_indirect = 4
S.render.use_persistent_data = True
if A.threads:
    S.render.threads_mode = "FIXED"
    S.render.threads = A.threads
S.world = bpy.data.worlds.new("noir")
S.world.use_nodes = True
BG = S.world.node_tree.nodes.get("Background") or S.world.node_tree.nodes.new("ShaderNodeBackground")
BG.inputs[0].default_value = (0, 0, 0, 1)


def bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def setp(m, **kw):
    """Fixe des entrees du Principled en coupant les textures branchees dessus."""
    b = bsdf(m)
    for k, v in kw.items():
        i = b.inputs[k.replace("_", " ")]
        for l in list(i.links):
            m.node_tree.links.remove(l)
        i.default_value = v


def load_car():
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=A.car)
    objs = [o for o in bpy.data.objects if o not in before]
    M = {m.name: m for m in bpy.data.materials}
    # Livree FA Motors : bleu nuit laque, bas de caisse carbone satine. Logos tiers retires.
    setp(M["Paint 1 Carmine"], Base_Color=(0.006, 0.017, 0.05, 1), Metallic=0.55, Roughness=0.26, Coat_Weight=1.0, Coat_Roughness=0.02)
    setp(M["Paint 2 Carmine"], Base_Color=(0.004, 0.005, 0.008, 1), Metallic=0.2, Roughness=0.32, Coat_Weight=0.35)
    setp(M["Brake"], Base_Color=(0.02, 0.10, 0.62, 1), Roughness=0.25, Emission_Strength=0.0)
    for n in ("Interior 3 Carmine",):
        setp(M[n], Base_Color=(0.012, 0.03, 0.09, 1))
    for n in ("License", "Hardware", "Mirror", "Rim1", "Rim2"):
        if n in M:
            setp(M[n], Emission_Strength=0.0)
    setp(M["Tireside"], Base_Color=(0.007, 0.0075, 0.009, 1), Roughness=0.5)
    if "License" in M:
        setp(M["License"], Base_Color=(0.01, 0.012, 0.016, 1))
    for o in objs:
        if o.name.startswith("InteriorSteeringEmblem"):
            o.hide_render = True
    return objs, M


def area(name, loc, size, target=None, power=100, color=(1, 1, 1), rot=None, spread=180):
    d = bpy.data.lights.new(name, "AREA")
    d.shape = "RECTANGLE"
    d.size, d.size_y = size
    d.energy = power
    d.color = color
    d.spread = math.radians(spread)
    o = bpy.data.objects.new(name, d)
    S.collection.objects.link(o)
    o.location = loc
    if target is not None:
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if rot:
        o.rotation_euler = rot
    o.visible_camera = False
    return o


def only_on(light, objs):
    """Light linking : la lampe n'eclaire que `objs` (pas de reflet parasite au sol)."""
    c = bpy.data.collections.new(light.name + "_cible")
    for o in objs:
        if o.type == "MESH":
            c.objects.link(o)
    light.light_linking.receiver_collection = c


def spot(name, loc, target, power, angle=50, blend=0.8, color=(1, 1, 1), radius=0.05):
    d = bpy.data.lights.new(name, "SPOT")
    d.energy, d.spot_size, d.spot_blend, d.color, d.shadow_soft_size = power, math.radians(angle), blend, color, radius
    o = bpy.data.objects.new(name, d)
    S.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def floor(rough=0.22, size=60):
    bpy.ops.mesh.primitive_plane_add(size=size)
    p = bpy.context.object
    m = bpy.data.materials.new("sol")
    m.use_nodes = True
    nt = m.node_tree
    b = bsdf(m)
    b.inputs["Base Color"].default_value = (0.006, 0.007, 0.01, 1)
    b.inputs["Specular IOR Level"].default_value = 0.22
    # Beton cire : la rugosite varie, les reflets se cassent comme sur un vrai sol d'atelier.
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 2.6
    n1.inputs["Detail"].default_value = 10
    r = nt.nodes.new("ShaderNodeMapRange")
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.35, 0.68
    r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = rough * 0.8, rough * 1.35
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    nt.links.new(n1.outputs[0], r.inputs["Value"])
    nt.links.new(r.outputs[0], b.inputs["Roughness"])
    p.data.materials.append(m)
    return p


def camera(loc, target, lens, w, h, shift=(0, 0), fstop=None, focus=None):
    c = bpy.data.cameras.new("cam")
    o = bpy.data.objects.new("cam", c)
    S.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    c.lens = lens
    c.shift_x, c.shift_y = shift
    if fstop:
        c.dof.use_dof = True
        c.dof.aperture_fstop = fstop
        c.dof.focus_distance = (Vector(focus or target) - Vector(loc)).length
    S.camera = o
    S.render.resolution_x, S.render.resolution_y = int(w * A.scale), int(h * A.scale)
    S.render.resolution_percentage = 100
    return o


GLOW = {}


def glow_init(M):
    for n in ("Headlight", "Brakelight", "Signallight", "Dashboard"):
        i = bsdf(M[n]).inputs["Emission Strength"]
        GLOW[n] = (i, i.default_value)


def solo(lights, name, glow=()):
    """Allume une seule source (ou groupe) et rend l'image en EXR lineaire."""
    if A.only and name not in A.only.split(","):
        return
    for o in S.objects:
        if o.type == "LIGHT":
            o.hide_render = o not in lights
    for n, (i, v) in GLOW.items():
        i.default_value = v * dict(glow).get(n, 0)
    f = S.render.image_settings
    if hasattr(f, "media_type"):
        f.media_type = "IMAGE"
    f.file_format, f.color_mode, f.color_depth = "OPEN_EXR", "RGB", "16"
    S.render.filepath = os.path.join(A.out, name + ".exr")
    bpy.ops.render.render(write_still=True)
    print("OK", name, flush=True)


def matte(objs, name="matte"):
    """Silhouette (alpha) de la voiture, pour glisser le titre derriere elle."""
    if A.only and name not in A.only.split(","):
        return
    keep = {o: o.hide_render for o in S.objects}
    for o in S.objects:
        if o not in objs and o.type != "CAMERA":
            o.hide_render = True
    S.render.film_transparent = True
    n, S.cycles.samples = S.cycles.samples, 16
    f = S.render.image_settings
    f.file_format, f.color_mode, f.color_depth = "PNG", "RGBA", "8"
    S.render.filepath = os.path.join(A.out, name + ".png")
    bpy.ops.render.render(write_still=True)
    S.render.film_transparent = False
    S.cycles.samples = n
    for o, v in keep.items():
        o.hide_render = v


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import scenes

    scenes.run(A.scene, sys.modules["__main__"])
