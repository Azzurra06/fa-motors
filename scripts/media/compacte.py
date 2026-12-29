"""Photo de l'accompagnement a la vente : une vraie Golf 8, un parvis rendu dans Blender, un telephone au premier plan.

Sources (dossier passe en parametre) :
  golf.jpg      « 2024 Volkswagen Golf R-Line TSI, Grey », Harvey Bold, Wikimedia Commons, CC0
  golf-a.png    silhouette obtenue par segmentation (IS-Net)
  fond.png, telephone.png   rendus de scripts/render/parvis.py
Usage : python3 scripts/media/compacte.py <sources> [ecran.png]   (ecran.png : image montree par le telephone)
"""
import json, os, sys
import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from photos import OUT, ROOT, variants

SRC = sys.argv[1]; k = 4433 / 1500  # les contours sont releves sur la photo reduite a 1500 px
i = cv2.imread(f"{SRC}/golf.jpg"); a = cv2.imread(f"{SRC}/golf-a.png", 0).astype("f") / 255; H, W = a.shape
P=lambda l:[(np.array(l)*k*16).astype(int)]
def poly(l,flou=0):
    m=np.zeros((H,W),'u1');cv2.fillPoly(m,P(l),255,cv2.LINE_AA,4);return cv2.GaussianBlur(m,(0,0),flou) if flou else m
C=[(51,508),(60,497),(62,480),(72,464),(81,453),(85,445),(87,422),(94,411),(102,400),(115,385),(135,372),(175,345),(215,329),(257,320),(300,307),(340,299),(380,294),(480,226),(555,185),(605,159),(625,153),(665,143),(710,135),(755,130),(800,126),(867,123),(935,121.5),(1002,121.5),(1070,123.5),(1137,127.5),(1182,133.5),(1227,142),(1259,150),(1290,162),(1309,170),(1327,180),(1338,193),(1346,208),(1351,222),(1361,234.5),(1375,251),(1388,270),(1405,288),(1416,298),(1427,306),(1430,317),(1432,333),(1435,347),(1436,361),(1439,379),(1443,400),(1445,436),(1445,472),(1449,481),(1445,502),(1444,539),(1439,545),(1433,541)]
m=poly(C+[(1433,780),(45,780),(45,520)],1.2).astype('f')/255
y=np.arange(H)[:,None]/k; h=np.clip((520-y)/40,0,1)
xx=np.arange(W)[None]/k
coeur=np.maximum(a,h*(xx<1500)); alpha=np.minimum(m,coeur)
# autocollants
z=np.zeros((H,W),'u1')
for l in ([(832,150),(862,146),(922,150),(916,172),(886,180),(834,168)],[(468,276),(548,266),(550,276),(478,292),(466,286)]): z|=poly(l)
pt=cv2.resize(i,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); zt=(cv2.resize(z,pt.shape[1::-1])>0).astype('u1'); f=cv2.resize(cv2.inpaint(pt,cv2.dilate(zt,np.ones((5,5))),7,cv2.INPAINT_TELEA),(W,H),interpolation=3)
g=cv2.GaussianBlur(z,(0,0),4)[...,None]/255.; x=i*(1-g)+f*g
# plaque muette
p=poly([(110,499),(265,506),(265,561),(110,550)],2)[...,None]/255.; t=poly([(140,502),(210,504),(210,558),(140,554)],3)[...,None]/255.
c1=x[int(530*k),int(125*k)];c2=x[int(530*k),int(235*k)]; r=np.clip((np.arange(W)/k-125)/110,0,1)[None,:,None]; x=x*(1-t)+(c1*(1-r)+c2*r)*t
x=x/255.; L=(x@[.114,.587,.299])[...,None]
x=L+(x-L)*np.where((x[...,2:]-x[...,1:2]>.13)&(xx[...,None]>1405),.8,.06)      # le reflet chaud des arbres disparait, le feu reste rouge
# peinture : anthracite ; vitrages : reflet de ciel calme
v=np.zeros((H,W),'f')
for l in ([(405,292),(500,232),(640,160),(720,150),(932,150),(900,200),(796,292)],[(898,240),(950,195),(1010,165),(1082,149),(1105,290),(970,303),(900,300)],[(1108,150),(1230,168),(1258,276),(1145,284)],[(1240,170),(1270,190),(1312,270),(1266,275)]): v=np.maximum(v,poly(l,3)/255.)
haut=np.clip((L[...,0]-.10)/.25,0,1)
pe=x*(1-.42*haut[...,None]*(1-np.clip((L-.78)/.2,0,1)))
douce=cv2.GaussianBlur(L[...,0].astype('f'),(0,0),3); vit=np.clip(np.where(douce>.5,.34+(douce-.5)*.25,douce*.68),0,1)
x=pe*(1-v[...,None])+(x-L+vit[...,None]*.85)*v[...,None]
x=x*np.array([1.07,1.0,.955]); x=np.clip(x,0,1)

# Assemblage sur le parvis : cadre de parvis.py (origine -270, -740, largeur 1860 en unites de la photo reduite)
fond = cv2.imread(f"{SRC}/fond.png").astype("f") / 255; s = fond.shape[1] / 1860; r = 1500 / 4433 * s
c = np.clip(x * 1.06, 0, 1); c = c + (3 * c ** 2 - 2 * c ** 3 - c) * 0.25; g = np.dstack([c * alpha[..., None], alpha]).astype("f")
g = cv2.warpAffine(cv2.GaussianBlur(g, (0, 0), max(0.5, 0.45 / r)), np.float32([[r, 0, 270 * s], [0, r, 740 * s]]), fond.shape[1::-1], flags=cv2.INTER_LINEAR)
z = fond * (1 - g[..., 3:]) + g[..., :3]
if len(sys.argv) > 2:
    h, l = z.shape[:2]; y0 = int(h * 0.447); cv2.imwrite(sys.argv[2], (np.clip(z[y0:y0 + int(l * 65 / 124)], 0, 1) * 255).astype("u1"))
if os.path.exists(f"{SRC}/telephone.png"):
    t = cv2.imread(f"{SRC}/telephone.png", -1).astype("f") / 255; n = t[..., :3].mean(2, keepdims=True); t[..., :3] = (n + (t[..., :3] - n) * 0.62) * 0.94; z = z * (1 - t[..., 3:]) + t[..., :3] * t[..., 3:]
# Etalonnage : contraste doux, dominante froide, leger grain commun a la voiture et au decor
z = np.clip(z, 0, 1); z = z + (3 * z ** 2 - 2 * z ** 3 - z) * 0.45; z = z * np.array([1.045, 1.0, 0.965]) + np.random.default_rng(1).normal(0, 0.006, z.shape[:2])[..., None]
im = Image.fromarray((np.clip(z[..., ::-1], 0, 1) * 255 + 0.5).astype("u1")); p = f"{ROOT}/content/media.json"; m = json.load(open(p)); m["compacte"] = variants(im, "compacte", OUT) | {"dossier": "photos"}; json.dump(m, open(p, "w"), indent=1)
