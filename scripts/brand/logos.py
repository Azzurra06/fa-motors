"""Génère les fichiers de marque (SVG vectorisés) depuis content/entreprise.json.

Usage : python3 scripts/brand/logos.py   (dépendances : fonttools, brotli)
"""
import json, os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
E = json.load(open(f"{R}/content/entreprise.json"))
OUT = f"{R}/packages/ui/brand"
F = TTFont(f"{R}/apps/website/node_modules/@fontsource/barlow-condensed/files/barlow-condensed-latin-600-normal.woff2")
G, CMAP, HMTX, UPM = F.getGlyphSet(), F.getBestCmap(), F["hmtx"], F["head"].unitsPerEm
S, A = E["monogramme"]["structure"], E["monogramme"]["accent"]
C = E["couleurs"]


def texte(t, taille, x, y):
    k, d = taille / UPM, []
    for ch in t:
        g = CMAP[ord(ch)]
        pen = SVGPathPen(G, ntos=lambda v: f"{v:.1f}")
        G[g].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        d.append(pen.getCommands())
        x += HMTX[g][0] * k
    return "".join(d), x


def svg(nom, w, h, corps):
    open(f"{OUT}/{nom}.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h}" role="img" aria-label="{E["nom"]}">{corps}</svg>\n')


def mono(c, a, t=""):
    return f'<g{t}><path fill="{c}" d="{S}"/><path fill="{a}" d="{A}"/></g>'


P, N, B = C["polaire"], C["carbone"], C["accent"]
mot, fin = texte(E["nomLong"], 128, 196, 92)
for v, c, a in (("clair", P, B), ("sombre", N, B), ("mono-blanc", P, P), ("mono-noir", N, N)):
    svg(f"horizontal-{v}", fin + 4, 100, mono(c, a) + f'<path fill="{c}" d="{mot}"/>')
    svg(f"monogramme-{v}", 168, 100, mono(c, a))
l = texte(E["nomLong"], 78, 0, 0)[1]
bas, _ = texte(E["nomLong"], 78, (168 - l) / 2, 168)
for v, c, a in (("clair", P, B), ("sombre", N, B)):
    svg(f"compact-{v}", 168, 172, mono(c, a) + f'<path fill="{c}" d="{bas}"/>')
svg("favicon", 64, 64, f'<path fill="{N}" d="M0 0h64v64H0z"/>' + mono(P, B, ' transform="translate(6 16.4) scale(.31)"'))
os.system(f"cp {OUT}/favicon.svg {R}/apps/website/public/favicon.svg")
