"""Ecran affiche par la valise de diagnostic. Usage : python3 ecran.py <police_titre.ttf> <police_mesure.ttf> <sortie.png>"""
import sys
from PIL import Image, ImageDraw, ImageFont

T, P, OUT = sys.argv[1:]
im = Image.new("RGB", (1240, 800), "#091426")
d = ImageDraw.Draw(im)
f = lambda c, t: ImageFont.truetype(c, t)
d.rectangle((0, 0, 1240, 118), fill="#102447")
d.text((48, 30), "Lecture des défauts", font=f(T, 60), fill="#f7f9fc")
d.polygon([(958, 32), (1192, 32), (1172, 88), (958, 88)], fill="#397bff")
d.text((984, 38), "3 défauts", font=f(T, 42), fill="#08090c")
for i, (code, nom) in enumerate([("P0301", "Raté d'allumage, cylindre 1"), ("P0420", "Rendement du catalyseur"), ("P0562", "Tension batterie basse")]):
    y = 160 + i * 172
    d.rectangle((48, y, 1192, y + 146), fill="#0d1d38")
    d.rectangle((48, y, 58, y + 146), fill="#397bff" if i == 0 else "#a1a8b5")
    d.text((92, y + 40), code, font=f(P, 58), fill="#f7f9fc")
    d.text((350, y + 38), nom, font=f(T, 58), fill="#f7f9fc")
d.text((48, 706), "Kilométrage calculateur", font=f(T, 46), fill="#a1a8b5")
d.text((820, 706), "68 000 km", font=f(P, 46), fill="#f7f9fc")
im.save(OUT)
