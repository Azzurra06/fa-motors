"""Ecrans de la scene « multimedia ». Usage : python3 ecrans_bord.py <police_titre.ttf> <dossier_sortie>
Interface volontairement generique : aucun logo ni habillage d'une marque tierce."""
import math
import os
import sys
from PIL import Image, ImageDraw, ImageFont

T, OUT = sys.argv[1:]
os.makedirs(OUT, exist_ok=True)
f = lambda t: ImageFont.truetype(T, t)
E = 2
im = Image.new("RGB", (1376 * E, 800 * E), "#0b1a33")
d = ImageDraw.Draw(im)
P = lambda *p: [(x * E, y * E) for x, y in p]
# Carte
for i in range(-6, 22):
    d.line(P((i * 90, 0), (i * 90 + 290, 800)), fill="#15305c", width=(16 if i % 4 == 0 else 6) * E)
for i in range(-3, 14):
    d.line(P((0, i * 84 + 120), (1376, i * 84 - 160)), fill="#15305c", width=(18 if i % 3 == 0 else 6) * E)
d.polygon(P((820, 0), (1376, 0), (1376, 250), (1120, 190)), fill="#0f2f4d")
route = P((640, 800), (590, 612), (842, 548), (770, 270), (1080, 196), (1040, 0))
d.line(route, fill="#f7f9fc", width=34 * E, joint="curve")
d.line(route, fill="#397bff", width=22 * E, joint="curve")
d.polygon(P((590, 560), (630, 650), (590, 628), (550, 650)), fill="#f7f9fc")
# Barre laterale
d.rectangle((0, 0, 128 * E, 800 * E), fill="#08090c")
for i, c in enumerate(("#397bff", "#a1a8b5", "#a1a8b5", "#a1a8b5")):
    y = 60 + i * 150
    d.polygon(P((44, y), (108, y), (84, y + 64), (20, y + 64)), fill=c)
# Consigne
d.polygon(P((170, 40), (640, 40), (578, 212), (170, 212)), fill="#08090c")
d.line(P((210, 170), (210, 110), (262, 110)), fill="#397bff", width=14 * E, joint="curve")
d.polygon(P((254, 82), (300, 110), (254, 138)), fill="#397bff")
d.text((330 * E, 56 * E), "300 m", font=f(76 * E), fill="#f7f9fc")
d.text((330 * E, 142 * E), "Avenue de la Mer", font=f(40 * E), fill="#a1a8b5")
# Lecture en cours
d.polygon(P((170, 640), (760, 640), (712, 764), (170, 764)), fill="#08090c")
d.polygon(P((204, 672), (204, 732), (256, 702)), fill="#f7f9fc")
d.text((290 * E, 658 * E), "Sur la route", font=f(48 * E), fill="#f7f9fc")
d.rectangle((292 * E, 728 * E, 640 * E, 734 * E), fill="#33405a")
d.rectangle((292 * E, 728 * E, 450 * E, 734 * E), fill="#397bff")
d.text((1180 * E, 690 * E), "18:42", font=f(72 * E), fill="#f7f9fc")
im.resize((1376, 800), Image.LANCZOS).save(OUT + "/nav.png")
l = Image.new("RGB", (880, 240), "#1a0d02")
d = ImageDraw.Draw(l)
d.text((40, 20), "FM  98.4", font=f(190), fill="#ff8a1f")
d.text((690, 36), "ST", font=f(70), fill="#8a4a10")
l.save(OUT + "/lcd.png")
