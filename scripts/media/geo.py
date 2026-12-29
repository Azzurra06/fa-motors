"""Construit les donnees de la carte (Herault + Gard) depuis geo.api.gouv.fr (Licence Ouverte 2.0).

Sorties : apps/website/public/media/data/communes.json (recherche) et content/geo.json (contours SVG).
Aucun appel externe n'est fait par le site en production.
"""
import json, math, urllib.request, sys
from shapely.geometry import shape
from shapely.ops import unary_union

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
get = lambda u: json.load(urllib.request.urlopen(u, timeout=60))
W = 1000
polys, communes = {}, []
for dep in ("34", "30"):
    d = get(f"https://geo.api.gouv.fr/departements/{dep}/communes?fields=nom,code,codesPostaux,centre,population&format=geojson&geometry=contour")
    polys[dep] = unary_union([shape(f["geometry"]).buffer(0.0004) for f in d["features"]])
    for f in d["features"]:
        p = f["properties"]
        c = shape(f["geometry"]).representative_point()
        communes.append((p["nom"], p["codesPostaux"], c.x, c.y, p.get("population", 0), dep))
x0, y0, x1, y1 = unary_union(list(polys.values())).bounds
k = math.cos(math.radians((y0 + y1) / 2))
s = W / ((x1 - x0) * k)
P = lambda x, y: (round((x - x0) * k * s, 1), round((y1 - y) * s, 1))
def path(g):
    out = []
    for poly in (g.geoms if g.geom_type == "MultiPolygon" else [g]):
        if poly.area < 0.0005: continue
        pts = [P(*q) for q in poly.exterior.simplify(0.004).coords]
        out.append("M" + "L".join(f"{a} {b}" for a, b in pts[:-1]) + "Z")
    return "".join(out)
H = round((y1 - y0) * s, 1)
json.dump({"largeur": W, "hauteur": H, "kmParUnite": round((x1 - x0) * k * 111.32 / W, 5), "departements": {d: path(g) for d, g in polys.items()}},
          open(f"{ROOT}/content/geo.json", "w"), indent=1)
communes.sort(key=lambda c: -c[4])
json.dump([[n, cp, *P(x, y), d] for n, cp, x, y, _, d in communes],
          open(f"{ROOT}/apps/website/public/media/data/communes.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(len(communes), "communes", H)
