"""Recompose les photographies du vehicule de demonstration dans le studio FA Motors.

Photographies : Alexander-93, Wikimedia Commons, CC BY-SA 4.0 (voir docs/MEDIAS.md). Pour chaque lampe :
image = photo detouree et repeinte x eclairement calcule + reflets calcules sur la laque et les vitres.
Marques, plaques et inscriptions sont retirees. Le resultat remplace les fichiers <plan>/<lampe>.exr
attendus par scripts/media/scenes.py.

Usage : python3 scripts/media/photo2008.py <dossier_photos> <dossier_rendus> <sortie> [cadre ...]
Photos attendues : avant.jpg, droite.jpg, arriere.jpg (1920 px) et leurs detourages *-a.png.
"""
import os, re, sys
import cv2
import numpy as np
import OpenEXR

PHOTOS, RENDUS, SORTIE, seuls = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from exr import load
import appareil
for bloc in ("CADRES", "APPAREILS"): exec(re.search(rf"^{bloc} = \{{.*?^\}}", open(f"{ICI}/../render/scenes.py").read(), re.S | re.M).group(0))
LAMPES = {
    "hero_d": ["tube1", "tube2", "tube3", "tube4", "halo", "contre", "flanc", "feux"],
    "final": ["tube1", "tube2", "tube3", "contre", "flanc", "feux"],
    "duo_trouvee": ["fond", "corps", "eclat"],
}
LAMPES["hero_m"], LAMPES["duo_trouvee_m"] = LAMPES["hero_d"], LAMPES["duo_trouvee"]
DOSSIER = {"duo_trouvee": "p_duo", "duo_trouvee_m": "p_duo_m"}
BLEU = np.array([0.0032, 0.0115, 0.040], np.float32)  # laque bleu nuit, lineaire RVB

# Retouches, en unites photo (largeur 500). plaque : aplat sombre ; efface : reconstruit par le voisinage ;
# hors / plein : detourage force ; mat : sans reflet calcule ; laque : zone peinte oubliee ; garde : relief de la photo conserve.
# copie : (zone, decalage) motif repris a cote ; sombre : contenu de la vitre attenue.
RETOUCHES = {
    "avant": {
        "griffes": [[(160, 160), (228, 148), (236, 160), (224, 224), (160, 216)], [(0, 160), (38, 160), (38, 216), (0, 216)]],
        "plaque": [[(44.5, 175.5), (117, 180), (114, 205), (45.5, 198)]],
        "copie": [([(76, 141), (93, 141), (94, 158), (84, 167), (75, 158)], (19.5, 1.0))],
        "efface": [[(78, 129.5), (99.5, 130.5), (99.5, 135), (78, 134)], [(300, 100), (308, 100), (308, 106.5), (300, 106.5)], [(133, 77), (152, 77), (149, 86), (133, 86)],
                   [(276, 211), (285, 211), (285, 221), (276, 221)], [(271.5, 252.5), (277, 252.5), (277, 256), (271.5, 256)], [(257.5, 191), (261, 184), (270, 171), (275, 171), (274, 176), (264.5, 187), (261, 192)], [(456, 170), (463, 170), (463, 178), (456, 178)]],
        "hors": [[(100, 10), (340, 10), (340, 23.8), (217, 25), (202, 31.8), (196, 34.6), (186, 43.4), (165.5, 58.4), (143, 76), (140, 72.5), (126, 72.5), (100, 75)], [(482, 60), (500, 60), (500, 200), (480, 200), (482, 150)], [(0, 100), (16, 140), (17.5, 178), (0, 178)]],
        "plein": [[(198, 36), (187.5, 45), (167.5, 60), (146, 78), (140, 90), (300, 90), (300, 30), (219, 27.5)]],
        "mat": [[(120, 70), (147, 70), (140, 95), (120, 95)], [(303, 38), (352, 36), (332, 90), (314, 96), (296, 101), (285, 92)]],
        "laque": [[(224, 152), (254, 151), (248, 164), (240, 192), (233, 231), (222, 231), (222, 200)], [(311, 150), (324, 150), (326, 202), (321, 202), (319.5, 177)]],
        "garde": [[(374, 101), (394, 101), (394, 115), (374, 115)], [(429, 87), (447, 87), (447, 101), (429, 101)]],
        "vitre": [[(196, 36), (300, 37), (308, 60), (284, 92), (130, 91), (131, 77), (143, 76), (166, 58.5)], [(310, 45), (372, 42), (440, 60), (370, 84), (312, 92)]],
    },
    "droite": {
        "plaque": [[(384, 178), (454, 175), (453.5, 198), (385, 202)]],
        "copie": [([(403, 141), (420, 141), (422, 155), (413, 167), (404, 155)], (-20, 1.0))],
        "efface": [[(398, 128), (420, 127), (420, 132), (398, 133)], [(212, 78), (227, 78), (227, 98), (212, 98)], [(192, 101), (203, 101), (203, 108), (192, 108)], [(251, 58), (298, 60), (298, 82), (228, 90), (228, 78), (251, 76)],
                   [(202, 178), (210, 169), (226, 166), (227, 171), (213, 175), (206, 181)], [(216, 212), (226, 212), (226, 223), (216, 223)], [(35, 172), (43, 172), (43, 180), (35, 180)], [(60, 123), (70, 123), (70, 130), (60, 130)], [(314, 188), (322, 188), (322, 204), (314, 204)]],
        "hors": [[(260, 10), (500, 10), (500, 110), (466, 112), (458, 106), (421, 93), (380, 88), (379, 78), (366, 74), (340, 57.5), (307.5, 38), (298, 27.5), (262, 25.5)], [(0, 20), (62, 30), (64, 40), (47, 63), (24, 78), (14, 100), (0, 100)]],
        "plein": [[(180, 40), (297, 30), (306, 40), (338, 60), (362, 79), (376, 90), (200, 92)]],
        "mat": [[(150, 38), (196, 38), (214, 92), (196, 96), (170, 88)], [(355, 70), (384, 70), (384, 92), (358, 92)]],
        "laque": [[(228, 137), (250, 138), (275, 150), (277, 205), (266, 221), (264, 200), (258, 175), (246.5, 153)], [(172, 160), (190, 146), (188, 155), (181.5, 173), (183.5, 203), (172, 201)]],
        "garde": [[(106, 107), (126, 107), (126, 121), (106, 121)], [(52, 93), (70, 93), (70, 107), (52, 107)]],
        "vitre": [[(186, 41), (297, 31), (306, 41), (337, 60), (360, 78), (370, 91), (204, 93)], [(122, 42), (172, 41), (186, 92), (118, 88)], [(50, 58), (84, 43), (122, 42), (110, 86), (62, 68)]],
    },
    "arriere": {
        "plaque": [[(358, 143.5), (434, 140.5), (436, 163), (360, 170.5)]],
        "copie": [],
        "efface": [[(364, 109), (438, 105), (438, 113), (364, 117)], [(309, 174), (349, 173), (349, 182), (309, 183)], [(452, 165), (464, 165), (464, 172), (452, 172)], [(195, 227), (206, 227), (206, 239), (195, 239)], [(26, 162), (34, 162), (34, 172), (26, 172)]],
        "hors": [[(326, 0), (500, 0), (500, 240), (486.5, 222), (487.5, 182), (485.5, 176), (485, 140), (478, 108), (477, 98), (460, 91), (438, 65.5), (417, 41.5), (390, 33.5), (326, 24)], [(0, 0), (170, 0), (170, 22), (140, 25), (128, 31), (100, 55), (77, 74), (70, 71), (55, 76), (51, 82), (54, 90), (26, 98), (10, 120), (0, 120)]],
        "laque": [[(155, 158), (173, 156), (167, 167), (163, 182), (161, 203), (153, 203)], [(50, 150), (60, 150), (62, 186), (56, 184), (53, 165)], [(228, 165), (240, 165), (247, 205), (242, 212), (236, 190)]],
        "comble": [[(437, 139), (463, 137), (463, 166), (437, 168)], [(446, 131), (472, 128), (472, 137), (446, 139)]],
        "garde": [[(95, 108), (114, 108), (114, 124), (95, 124)], [(162, 108), (188, 108), (188, 125), (162, 125)]],
        "vitre": [[(277, 58), (300, 62), (345, 65), (395, 62), (412, 55), (458, 92), (440, 97), (350, 101), (292, 97)], [(80, 88), (118, 60), (150, 40), (218, 45), (224, 80), (180, 92)], [(222, 46), (250, 50), (270, 78), (224, 82)]],
    },
}


def lin(x): return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4).astype(np.float32)


def poly(f, zones, e, flou=0):
    m = np.zeros(f, np.uint8)
    for z in zones: cv2.fillPoly(m, [np.int32(np.array(z) * e * 8)], 255, cv2.LINE_AA, 3)
    return cv2.GaussianBlur(m, (0, 0), flou) if flou else m


def detourer(nom):
    """Photo sans marque, detourage et masque des vitres, a la definition d'origine."""
    im = cv2.imread(f"{PHOTOS}/{nom}.jpg"); a = cv2.imread(f"{PHOTOS}/{nom}-a.png", 0)
    e = im.shape[1] / 500; R = RETOUCHES[nom]; f = im.shape[:2]
    for z, (dx, dy) in R["copie"]:
        T = cv2.warpAffine(im, np.float32([[1, 0, -dx * e], [0, 1, -dy * e]]), f[::-1], flags=cv2.INTER_CUBIC)
        m = poly(f, [z], e, 1.5)[..., None] / 255.0; im = (im * (1 - m) + T * m).astype(np.uint8)
    im = cv2.inpaint(im, poly(f, R["efface"], e), 9, cv2.INPAINT_TELEA)
    m = poly(f, R["plaque"], e)[..., None] / 255.0
    im = (im * (1 - m) + np.array([26, 24, 23]) * m).astype(np.uint8)
    a = np.minimum(a, 255 - poly(f, R.get("hors", []), e, 1)); a = np.maximum(a, poly(f, R.get("plein", []), e, 1))
    return im, a, *(poly(f, R.get(c, []), e, 3) for c in ("vitre", "mat", "laque", "garde", "comble", "plaque"))


def cadrer(x, cadre, w, h):
    _, _, _, e, ox, oy = CADRES[cadre]; s = x.shape[1] / 500; k = e / s
    if k < 1: x = cv2.GaussianBlur(x, (0, 0), 0.35 / k)
    r = w / CADRES[cadre][1]
    return cv2.warpAffine(x, np.float32([[k * r, 0, ox * r], [0, k * r, oy * r]]), (w, h), flags=cv2.INTER_CUBIC)


def exr(f, taille=None):
    x = load(f)
    return x if taille is None or x.shape[1::-1] == taille else cv2.resize(x, taille, interpolation=cv2.INTER_LINEAR)


def traiter(cadre):
    d = f"{RENDUS}/{DOSSIER.get(cadre, 'p_' + cadre)}"; nom = CADRES[cadre][0]
    ident = exr(f"{d}/id.exr").clip(0, 1); h, w = ident.shape[:2]; r = w / CADRES[cadre][1]
    q = APPAREILS[nom]; nom = q.get("photo", nom)
    im, a, *zones = detourer(nom); griffes = poly(im.shape[:2], RETOUCHES[nom].get("griffes", []), im.shape[1] / 500, 6)
    if "photo" in q:  # autre point de vue que la photo
        s = im.shape[1] / 500; lu = appareil.deplacement(load(f"{RENDUS}/releve/position.exr"), APPAREILS[nom], q) * s - 0.5
        im, a, griffes, *zones = (cv2.remap(x, lu[..., 0], lu[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT) for x in (im, a, griffes, *zones))
    P = cadrer(im, cadre, w, h); a = cadrer(a, cadre, w, h).astype(np.float32) / 255; vitre, mat, peint, garde, comble, plaque = (cadrer(z, cadre, w, h).astype(np.float32) / 255 for z in zones)
    guide = P.astype(np.float32) / 255; L8 = P.max(2).astype(np.float32) / 255; sat = guide.max(2) - guide.min(2)
    P = lin(guide[..., ::-1])
    n = lambda px: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * max(1, int(px * r)) + 1,) * 2)
    voiture = (ident.max(2) > 0.5).astype(np.float32)
    a = np.minimum(a, cv2.dilate(voiture, n(9))); a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, n(16))
    a = np.clip((a - 0.38) / 0.3, 0, 1); a = cv2.GaussianBlur(a, (0, 0), 0.7 * r)
    # Masques de matiere : pris sur le modele, cales sur les contours de la photo.
    laque = (ident[..., 0] > 0.5) & (ident[..., 1] < 0.5); verre = (ident[..., 1] > 0.5) & (ident[..., 0] < 0.5); noir = (ident[..., 2] > 0.5) & (ident[..., 0] < 0.5)
    laque = cv2.dilate(laque.astype(np.float32), n(3))
    clair = np.clip((L8 - 0.20) / 0.10, 0, 1) * np.clip((0.30 - sat) / 0.1, 0, 1)
    affine = lambda m, rr, eps: np.clip(cv2.ximgproc.guidedFilter(guide, m.astype(np.float32), int(rr * r), eps), 0, 1) if hasattr(cv2, "ximgproc") else guide_gris(L8, m.astype(np.float32), int(rr * r), eps)
    ml = np.clip((affine(laque, 10, 1e-3) - 0.3) / 0.4, 0, 1)
    mv = np.maximum(affine(verre, 8, 1e-3), vitre); mn = affine(noir, 8, 1e-3) * (1 - ml) * (1 - mv)
    ml = np.maximum(np.maximum(ml * (1 - mv), peint), comble)
    if nom == "arriere": ml, mv, mn = (m * (1 - plaque) for m in (ml, mv, mn))
    # Laque : la photo donne le modele et les joints, pas les reflets de la rue.
    Y = P @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    ly = np.log(Y + 0.004); base = cv2.GaussianBlur(ly * ml, (0, 0), 40 * r) / (cv2.GaussianBlur(ml, (0, 0), 40 * r) + 1e-3)
    joints = np.minimum(0, ly - cv2.morphologyEx(cv2.GaussianBlur(ly, (0, 0), 0.6 * r), cv2.MORPH_CLOSE, n(5)))
    # Seuls comptent les traits proches des jours du modele : les autres sont des reflets de facades.
    brut = ((ident[..., 0] > 0.5) & (ident[..., 1] < 0.5)).astype(np.float32)
    pres = cv2.GaussianBlur(cv2.dilate(cv2.morphologyEx(brut, cv2.MORPH_CLOSE, n(5)) - brut, n(6)), (0, 0), 2 * r).clip(0, 1)
    joints = np.where(joints < -0.8, joints + 0.6, 0) * pres
    forme = np.exp(np.clip(0.55 * (base - np.log(0.21)) + (0.10 + 0.6 * garde) * (ly - joints - base) + 1.2 * joints, -3.2, 0.7))[..., None]
    diffus = P * 1.0
    gris = diffus.mean(2, keepdims=True); froid = gris * np.array([0.90, 0.98, 1.12])  # le reste est refroidi, sans dominante de rue
    rouge = np.clip((sat - 0.25) / 0.2, 0, 1)[..., None] * (P[..., :1] > 1.6 * P[..., 1:2])
    diffus = diffus * rouge + froid * (1 - rouge)
    diffus = diffus * (1 - ml[..., None]) + BLEU * {"duo": 0.65, "fin": 0.7, "her": 0.6}.get(cadre[:3], 1) * forme * ml[..., None]
    diffus = diffus * (1 - 0.96 * mv[..., None]) * (1 - 0.85 * mn[..., None])
    S = {}
    for l in LAMPES[cadre]:
        R, E, F = (exr(f"{d}/{l}-{s}.exr", (w, h)) for s in "res")
        if comble.any(): R, E = combler(R, comble, 14 * r), combler(E, np.maximum(comble, plaque), 40 * r)
        if "photo" in q:  # le bandeau lateral se boucle dans le creux des portes : on l'eteint a cet endroit
            _, _, _, e, ox, oy = CADRES[cadre]; z = np.zeros((h, w), np.uint8); pts = np.array([(308, 176), (420, 150), (428, 168), (420, 186), (322, 200), (306, 194)], np.float32) * e + (ox, oy)
            cv2.fillPoly(z, [(pts * r).astype(np.int32)], 255); z = cv2.GaussianBlur(z, (0, 0), 9 * r).astype(np.float32)[..., None] / 255; R = combler(R, z[..., 0], 26 * r)
        if "photo" in q: F = F * {"flanc": 0.3, "contre": 0.3, "halo": 1}.get(l, 0.6)
        E = cv2.GaussianBlur(E, (0, 0), 3 * r) / 0.8
        spec = cv2.GaussianBlur(R, (0, 0), 0.8 * r); doux = spec / (1 + 1.6 * spec.max(2, keepdims=True)) * np.array([0.92, 0.98, 1.08], np.float32)
        ombre = np.clip(forme, 0, 1.15)
        reflet = (1 - mat[..., None]) * (spec * ml[..., None] * ombre * 0.85 + doux * (mv[..., None] * 0.7 + mn[..., None] * 0.36))
        X = diffus * E * 1.25 + reflet
        if l in ("feux", "corps") and nom != "arriere" or l == "feux":
            # Sources : la photo garde ses griffes et ses optiques, le modele leur donne la lumiere.
            autre = (1 - ml - mv - mn).clip(0, 1)[..., None]; lum = spec * autre
            source = np.clip((lum.max(2, keepdims=True) - 0.15) / 0.5, 0, 1) if nom != "arriere" else 1
            X = X + lum * source * (0.35 + 0.65 * np.clip(L8 / 0.55, 0, 1)[..., None] if nom != "arriere" else 1)
            X = X + 0.10 * cv2.GaussianBlur(lum * source, (0, 0), 22 * r)
        S[l] = X * a[..., None] + F * (1 - a[..., None])
    if griffes.any():  # les griffes s'allument avant les phares
        g = cadrer(griffes, cadre, w, h).astype(np.float32)[..., None] / 255; feux = S.pop("feux")
        S["griffes"] = feux * g + cv2.GaussianBlur(feux * g, (0, 0), 60 * r) * 0.25; S["phares"] = feux * (1 - g)
    os.makedirs(f"{SORTIE}/{cadre}", exist_ok=True)
    for l, X in S.items(): OpenEXR.File({"compression": OpenEXR.ZIP_COMPRESSION, "type": OpenEXR.scanlineimage}, {"RGB": np.ascontiguousarray(np.maximum(X, 0), np.float16)}).write(f"{SORTIE}/{cadre}/{l}.exr")
    al = (np.clip(a, 0, 1) * 255).astype(np.uint8); cv2.imwrite(f"{SORTIE}/{cadre}/matte.png", np.dstack([al, al, al, al]))
    print("OK", cadre, flush=True)


def combler(x, m, s):
    """Prolonge la lumiere alentour dans une zone ou le modele porte autre chose que de la laque."""
    v = 1 - np.clip(m * 4, 0, 1); f = lambda y: cv2.GaussianBlur(y, (0, 0), s)
    autour = f(x * v[..., None]) / (f(v) + 1e-3)[..., None]
    return x * v[..., None] + autour * (1 - v[..., None])


def guide_gris(I, p, r, eps):
    b = lambda x: cv2.blur(x, (2 * r + 1, 2 * r + 1)); mi, mp = b(I), b(p); c = (b(I * p) - mi * mp) / (b(I * I) - mi * mi + eps)
    return np.clip(b(c) * I + b(mp - c * mi), 0, 1)


for cadre in seuls or CADRES: traiter(cadre)
