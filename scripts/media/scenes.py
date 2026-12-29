"""Transforme les rendus EXR en ressources web.

- plans « relight » : 3 lampes par image (R, V, B) + carte de teinte + silhouette
- images fixes : declinaisons AVIF / WebP comme les photographies
Usage : python3 scripts/media/scenes.py <dossier_exr> [plan ...]
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exr import load, save, tone
from photos import ROOT, variants

SRC, only = sys.argv[1], sys.argv[2:]
OUT = f"{ROOT}/apps/website/public/media/scenes"
GAMMA = 3.0
LUM = np.array([0.2126, 0.7152, 0.0722], np.float32)
TINT = {"feux": (0.80, 0.90, 1.10), "contre": (0.84, 0.94, 1.10)}
RELIGHT = {
    "hero_d": ["tube1", "tube2", "tube3", "tube4", "halo", "contre", "flanc", "griffes", "phares"],
    "hero_m": ["tube1", "tube2", "tube3", "tube4", "halo", "contre", "flanc", "griffes", "phares"],
    "final": ["tube1", "tube2", "tube3", "contre", "flanc", "feux"],
}
# Melange « lumieres installees » : sert d'image fixe (LCP, sans JS, mouvement reduit).
POSE = {"tube1": 0.35, "tube2": 0.3, "tube3": 0.34, "tube4": 0.3, "tube5": 0.2, "contre": 0.9, "flanc": 0.55, "face": 0.16, "feux": 0.75}
POSE_HERO = {"tube1": 0.5, "tube2": 0.42, "tube3": 0.4, "tube4": 0.3, "halo": 0.62, "contre": 0.9, "flanc": 1.0, "griffes": 1.6, "phares": 2.0}
STILLS = {"aa-disque": ("disque", 1.1), "multimedia": ("multimedia", 1.0),
          "detail-carrosserie": ("detail_carrosserie", 1.0), "detail-frein": ("detail_frein", 1.0), "detail-valise": ("detail_valise", 1.0),
          "detail-echappement": ("detail_echappement", 1.9)}
# Diptyque : lampes par groupe (fond, corps, eclat), image au repos puis image allumee pour le survol.
DUO = {"trouvee": {"repos": (1.0, 1.0, 0.42), "eclat": (1.45, 1.15, 1.15)}, "cherchee": {"repos": (1.0, 0.72, 0.4), "eclat": (1.45, 0.95, 0.85)}}
CARBONE = np.array([8, 9, 12], np.float32) / 255
os.makedirs(OUT, exist_ok=True)


def fond(x):
    """Le noir du rendu devient le noir carbone de la page : aucune couture visible."""
    return Image.fromarray((np.clip(CARBONE + x * (1 - CARBONE), 0, 1) * 255 + 0.5).astype(np.uint8))


def relight(plan, lamps):
    POSE = POSE_HERO if plan.startswith("hero") else globals()["POSE"]
    X = {n: load(f"{SRC}/{plan}/{n}.exr") for n in lamps}
    Y = {n: x @ LUM for n, x in X.items()}
    # Assez de marge pour que les reflets et les phares saturent vraiment, sans gaspiller la précision des ombres.
    expo = {n: min(float(np.percentile(y, 99.995)), 2.6 / POSE[n]) for n, y in Y.items()}
    enc = [np.clip(Y[n] / expo[n], 0, 1) ** (1 / GAMMA) for n in lamps]
    while len(enc) % 3:
        enc.append(enc[0] * 0)
    for i in range(0, len(enc), 3):
        save(np.stack(enc[i:i + 3], -1), f"{OUT}/{plan}-l{i // 3}.webp", quality=84, method=6)
    tot = sum(X[n] * POSE[n] for n in lamps)
    chroma = tot / np.maximum((tot @ LUM)[..., None], 1e-4)
    dark = np.clip((tot @ LUM)[..., None] / 0.004, 0, 1)
    chroma = chroma * dark + np.array([0.75, 0.95, 1.6]) * (1 - dark)
    im = Image.fromarray((np.clip(chroma / 4, 0, 1) ** 0.5 * 255).astype(np.uint8))
    im.resize((im.width // 2, im.height // 2), Image.BOX).filter(ImageFilter.GaussianBlur(0.6)).save(f"{OUT}/{plan}-c.webp", quality=78, method=6)
    poster = fond(tone(tot))
    media[plan.replace("_", "-")] = variants(poster, plan.replace("_", "-"), OUT, (480, 900, 1400, 2200)) | {"dossier": "scenes"}
    meta = {"gamma": GAMMA, "lampes": [{"nom": n, "expo": round(expo[n], 4), "pose": POSE[n]} for n in lamps]}
    m = f"{SRC}/{plan}/matte.png"
    if os.path.exists(m):
        a = Image.open(m).getchannel("A")
        # Tout ce qui est SOUS la ligne de toit est masque pour le titre, colonne par colonne.
        z = Image.new("RGBA", a.size, (255, 255, 255, 255)); z.putalpha(Image.eval(a, lambda v: 255 - v))
        z.save(f"{OUT}/{plan}-masque.webp", quality=60, method=6, alpha_quality=85)
    return meta


path, scenes_path = f"{ROOT}/content/media.json", f"{ROOT}/apps/website/src/scenes/plans.json"
media = json.load(open(path))
os.makedirs(os.path.dirname(scenes_path), exist_ok=True)
plans = json.load(open(scenes_path)) if os.path.exists(scenes_path) else {}
for plan, lamps in RELIGHT.items():
    if (not only or plan in only) and all(os.path.exists(f"{SRC}/{plan}/{n}.exr") for n in lamps):
        plans[plan] = relight(plan, lamps); print(plan)
for name, (d, e) in STILLS.items():
    f = f"{SRC}/{d}/{name}.exr"
    if (not only or name in only) and os.path.exists(f):
        im = fond(tone(load(f) * e))
        if name == "aa-disque":
            w, h = im.size
            im = im.crop((int(w * .2), 0, int(w * .85), int(h * .8)))
        media[name] = variants(im, name, OUT) | {"dossier": "scenes"}
        print(name)
for cote in ("trouvee", "cherchee"):
    for suffixe in ("", "-m"):
        nom, d = f"duo-{cote}{suffixe}", f"{SRC}/duo_{cote}{suffixe.replace('-', '_')}"
        if (only and nom not in only) or not os.path.exists(f"{d}/eclat.exr"):
            continue
        X = [load(f"{d}/{n}.exr") for n in ("fond", "corps", "eclat")]
        for etat, poids in DUO[cote].items():
            if etat == "eclat" and suffixe:
                continue  # pas de survol sur mobile
            n = nom + ("-eclat" if etat == "eclat" else "")
            media[n] = variants(fond(tone(sum(x * p for x, p in zip(X, poids)))), n, OUT) | {"dossier": "scenes"}
            print(n)
json.dump(media, open(path, "w"), indent=1); json.dump(plans, open(scenes_path, "w"), indent=1)
