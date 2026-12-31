"""Bake the card imagery: Coptic / Nubian Christian art, or non-figurative
ornament, architecture, textile and manuscript. PD or CC0 only.

Each entry: output name -> (source url, vertical centering for the 1200x800 crop).
Run from assets/cards/ (or anywhere; paths are relative to this file).
"""
import os, subprocess, sys
from PIL import Image, ImageOps, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src")
OUT = os.path.join(HERE, "v2")

MAP = {
 # العقيدة
 "creed-anthony": ("https://commons.wikimedia.org/wiki/Special:FilePath/Anthony%20the%20Great%20(coptic%20icon,%2019-20%20c.,%20priv.%20coll).jpg?width=1600", 0.30),
 "creed-lunette-cross": ("https://openaccess-cdn.clevelandart.org/1955.63/1955.63_web.jpg", 0.50),
 "creed-frieze-grapes": ("https://openaccess-cdn.clevelandart.org/1955.60/1955.60_web.jpg", 0.50),
 # البدع والطوائف
 "heresy-knots": ("https://openaccess-cdn.clevelandart.org/1983.140.c/1983.140.c_web.jpg", 0.50),
 "heresy-panel": ("https://openaccess-cdn.clevelandart.org/1954.799/1954.799_web.jpg", 0.50),
 "heresy-capital": ("https://openaccess-cdn.clevelandart.org/1955.64/1955.64_web.jpg", 0.50),
 # الكتاب المقدس
 "bible-ambrosiano": ("https://commons.wikimedia.org/wiki/Special:FilePath/Ambrosiano%20O39%20sup.jpg?width=1600", 0.50),
 "bible-cbl813": ("https://commons.wikimedia.org/wiki/Special:FilePath/Page%20from%20Coptic%20manuscript%20of%20the%20'Pauline%20Epistles%20%26%20Gospel%20of%20John'%20(CBL%20Cpt%20813,%20f.3r).jpg?width=1600", 0.40),
 "bible-homily": ("https://openaccess-cdn.clevelandart.org/1954.590/1954.590_web.jpg", 0.50),
 # الطقس والأسرار
 "liturgy-isaac-band": ("https://commons.wikimedia.org/wiki/Special:FilePath/Band,%20The%20Sacrifice%20of%20Isaac,%206th%E2%80%938th%20century%20(CH%2018130281).jpg?width=1600", 0.50),
 "liturgy-baptism": ("https://commons.wikimedia.org/wiki/Special:FilePath/Baptism%20(coptic%20icon).jpg?width=1600", 0.40),
 "liturgy-feeding": ("https://commons.wikimedia.org/wiki/Special:FilePath/Christ%20feeding%20the%20multitude.jpg?width=1600", 0.40),
 # اللاهوت الروحي
 "spirit-ammonios": ("https://commons.wikimedia.org/wiki/Special:FilePath/Faras%20Hermit%20Ammonios.jpg?width=1600", 0.35),
 "spirit-convent": ("https://commons.wikimedia.org/wiki/Special:FilePath/LOWTH(1855)%20-%201.329%20COPT%20CONVENT%20ON%20THE%20AFRICAN%20DESERT%20BYABYDOS.jpg?width=1600", 0.55),
 # القديسون والعذراء
 "saints-michael": ("https://commons.wikimedia.org/wiki/Special:FilePath/Coptic%20Icon%20of%20the%20Archangel%20Michael.jpg?width=1600", 0.30),
 "saints-john": ("https://commons.wikimedia.org/wiki/Special:FilePath/John%20baptist%20coptic.jpg?width=1600", 0.30),
 "saints-menas": ("https://openaccess-cdn.clevelandart.org/1999.230/1999.230_web.jpg", 0.50),
 "saints-virgin": ("https://openaccess-cdn.clevelandart.org/1967.144/1967.144_web.jpg", 0.45),
 # اللاهوت المقارن
 "comp-kalabsha": ("https://commons.wikimedia.org/wiki/Special:FilePath/Christian%20wall%20painting%20from%20Kalabsha,%20Nubia.png?width=1600", 0.50),
 "comp-capital-figures": ("https://openaccess-cdn.clevelandart.org/1955.61/1955.61_web.jpg", 0.50),
}

os.makedirs(SRC, exist_ok=True); os.makedirs(OUT, exist_ok=True)

curve = []
for i in range(256):
    x = i / 255.0
    y = x + 0.32 * (x - 0.5) * (1 - abs(2 * x - 1))
    curve.append(int(round(max(0.0, min(1.0, y)) * 255)))

only = set(sys.argv[1:])
for name, (url, cy) in MAP.items():
    if only and name not in only:
        continue
    raw = os.path.join(SRC, name + ".img")
    if not os.path.exists(raw) or os.path.getsize(raw) < 5000:
        subprocess.run(["curl", "-sL", "--max-time", "90", "-A", "InstinctSiteBuild/1.0", "-o", raw, url], check=False)
    if not os.path.exists(raw) or os.path.getsize(raw) < 5000:
        print("FAIL", name); continue
    im = Image.open(raw); im = ImageOps.exif_transpose(im).convert("RGB")
    im = ImageOps.fit(im, (1200, 800), method=Image.LANCZOS, centering=(0.5, cy))
    g = ImageOps.autocontrast(im.convert("L"), cutoff=1).point(curve)
    g = ImageEnhance.Brightness(g).enhance(1.06)
    duo = ImageOps.colorize(g, black=(26, 9, 15), white=(232, 199, 146))
    duo = Image.blend(duo, im, 0.10)
    duo.save(os.path.join(OUT, name + ".jpg"), "JPEG", quality=84, optimize=True, progressive=True)
    print(name, os.path.getsize(os.path.join(OUT, name + ".jpg")) // 1024, "KB")
