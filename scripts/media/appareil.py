"""Deplace l'appareil d'une photographie apres coup.

Le modele 3D, aligne sur la photo, donne la position dans l'espace de chaque pixel (scene « releve » du studio).
On reprojette ces points vers le nouvel appareil : la photo garde sa matiere, le point de vue change.
Usage limite aux petits deplacements : ce que la photo ne montre pas n'est pas invente.
"""
import cv2
import numpy as np


def vue(q):
    c, t = (np.array(q[k], np.float64) for k in "ct"); z = (c - t) / np.linalg.norm(c - t)
    x = np.cross([0, 0, 1], z); x /= np.linalg.norm(x); y = np.cross(z, x); s, k = np.sin(q["a"]), np.cos(q["a"])
    return c, np.stack([k * x + s * y, k * y - s * x, z])


def projeter(P, q):
    """Points du studio vers la photo, en unites photo (largeur 500)."""
    c, R = vue(q); p = (P - c) @ R.T
    return np.stack([250 + q["f"] * p[..., 0] / -p[..., 2], q["h"] / 2 - q["f"] * p[..., 1] / -p[..., 2]], -1)


def etendre(f, m, sigmas=(2, 5, 14, 40, 120)):
    """Prolonge un champ connu sur `m` au reste de l'image, du plus proche au plus lointain."""
    r, connu = f * m[..., None], m.copy()
    for s in sigmas:
        g = cv2.GaussianBlur(m, (0, 0), s); v = cv2.GaussianBlur(f * m[..., None], (0, 0), s) / (g[..., None] + 1e-6)
        n = np.clip(g * 20, 0, 1) * (1 - connu); r += v * n[..., None]; connu += n
    return r + (1 - connu)[..., None] * v


def deplacement(position, ancien, nouveau, lissage=2.2):
    """Carte de remappage (unites photo) : pour chaque point de la nouvelle vue, ou lire dans l'ancienne."""
    H, W = position.shape[:2]; e = W / 500; P = position.astype(np.float64) - 4
    m = (position.max(2) > 1).astype(np.float32); m = cv2.erode(m, np.ones((3, 3), np.uint8))
    X, Y = np.meshgrid((np.arange(W) + .5) / e, (np.arange(H) + .5) / e); u = np.stack([X, Y], -1)
    ecart = np.abs(projeter(P, ancien) - u)[m > 0]; print("calage %.2f / %.2f unites (median, 99 %%)" % (np.median(ecart), np.percentile(ecart, 99)))
    f = etendre((projeter(P, nouveau) - projeter(P, ancien)).astype(np.float32) * m[..., None], m)
    f = cv2.GaussianBlur(f, (0, 0), lissage * e); lu = u.astype(np.float32)
    for _ in range(25):
        lu = u.astype(np.float32) - cv2.remap(f, (lu[..., 0] * e - .5).astype(np.float32), (lu[..., 1] * e - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return lu
