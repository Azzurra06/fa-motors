"""Etalonnage commun des photographies + declinaisons AVIF / WebP responsives.

Usage : python3 scripts/media/photos.py <dossier_sources>
Lit content/photos.json, ecrit apps/website/public/media/photos/* et content/media.json.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

SRC, ROOT = sys.argv[1], os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = f"{ROOT}/apps/website/public/media/photos"
WIDTHS = (480, 900, 1400, 2000)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def grade(im, expo=1.0, sat=0.42, contrast=1.25):
    """Ombres bleu nuit, demi-teintes desaturees, hautes lumieres froides."""
    x = np.asarray(im.convert("RGB"), np.float32) / 255
    x = np.clip(x * expo, 0, 1)
    l = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    x = l + (x - l) * sat
    x = np.clip((x - 0.42) * contrast + 0.36, 0, 1)
    l = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    nuit, froid = np.array([0.030, 0.052, 0.100]), np.array([0.93, 0.975, 1.03])
    sh = 1 - smooth(0.0, 0.42, l)
    x = x * froid * (1 - 0.35 * sh) + nuit * sh * 0.9
    return Image.fromarray((np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8))


def flouter(im, zones):
    """Rend illisibles les plaques d'immatriculation et les panneaux (fractions x0, y0, x1, y1)."""
    for a, b, c, d in zones:
        box = [int(a * im.width), int(b * im.height), int(c * im.width), int(d * im.height)]
        m = Image.new("L", im.size, 0)
        ImageDraw.Draw(m).rectangle(box, fill=255)
        r = im.width / 110
        im = Image.composite(im.filter(ImageFilter.GaussianBlur(r)), im, m.filter(ImageFilter.GaussianBlur(r / 5)))
    return im


def variants(im, name, out=OUT, widths=WIDTHS):
    os.makedirs(out, exist_ok=True)
    done = []
    for w in widths:
        w = min(w, im.width)
        if w in done:
            continue
        r = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        r.save(f"{out}/{name}-{w}.webp", quality=76, method=5)
        r.save(f"{out}/{name}-{w}.avif", quality=54, speed=6)
        done.append(w)
    return {"largeur": im.width, "hauteur": im.height, "declinaisons": done}


def unir(im, zones):
    """Etiquette de marque recouverte par la matiere voisine : degrade entre deux teintes, bords fondus, grain."""
    import numpy as np
    from PIL import ImageDraw, ImageFilter
    for z in zones:
        w, h = im.size
        masque = Image.new("L", im.size, 0)
        ImageDraw.Draw(masque).polygon([(x * w, y * h) for x, y in z["points"]], fill=255)
        masque = masque.filter(ImageFilter.GaussianBlur(w * 0.0035))
        g = np.linspace(0, 1, h)[:, None, None]
        (y0, a), (y1, b) = ((q["y"], np.array(q["teinte"], float)) for q in (z["haut"], z["bas"]))
        t = np.clip((g - y0) / (y1 - y0), 0, 1)
        plat = np.repeat(a * (1 - t) + b * t, w, 1) + np.random.default_rng(1).normal(0, 2.2, (h, w, 1))
        im = Image.composite(Image.fromarray(np.clip(plat, 0, 255).astype("uint8")), im, masque)
    return im


if __name__ == "__main__":
    path = f"{ROOT}/content/media.json"
    manifest = json.load(open(path)) if os.path.exists(path) else {}
    for name, p in json.load(open(f"{ROOT}/content/photos.json")).items():
        if not p.get("actif", True):
            continue
        im = ImageOps.exif_transpose(Image.open(f"{SRC}/{p['source']}.jpg"))
        im = flouter(im.convert("RGB"), p.get("flouter", []))
        im = unir(im, p.get("unir", []))
        if "cadre" in p:  # x0, y0, x1, y1 en fractions
            a, b, c, d = p["cadre"]
            im = im.crop((int(a * im.width), int(b * im.height), int(c * im.width), int(d * im.height)))
        if im.width > 2000:
            im = im.resize((2000, round(im.height * 2000 / im.width)), Image.LANCZOS)
        manifest[name] = variants(grade(im, **p.get("etalonnage", {})), name)
        manifest[name]["dossier"] = "photos"
    json.dump(manifest, open(path, "w"), indent=1)
    print(len(manifest), "medias")
