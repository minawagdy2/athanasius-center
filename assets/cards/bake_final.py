"""Bake the card imagery: Coptic or Nubian Christian art, or non-figurative
ornament, architecture, textile and manuscript. PD or CC0 only.

Entry: output name -> (source, vertical centering for the 3:2 crop).
A source starting with "c:" is a Wikimedia Commons file name; "u:" is a direct
image URL (the Cleveland Museum of Art open-access CDN).
"""
import os, subprocess, sys, urllib.parse
from PIL import Image, ImageOps, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src")
OUT = os.path.join(HERE, "v2")
CV = "u:https://openaccess-cdn.clevelandart.org/"

MAP = {
 # العقيدة
 "creed-anthony": ("c:Anthony the Great (coptic icon, 19-20 c., priv. coll).jpg", 0.30),
 "creed-lunette-cross": (CV + "1955.63/1955.63_web.jpg", 0.50),
 "creed-frieze-grapes": (CV + "1955.60/1955.60_web.jpg", 0.50),
 "creed-cross-square": ("c:Square (Egypt), 3rd–4th century (CH 18130195).jpg", 0.50),
 "creed-cross-niche": ("c:Church of Saint Anthony, Monastery of Saint Anthony, Egypt - Deesis chapel, niche of the Precious Cross - MSBZ004 B150 - Dumbarton Oaks.jpg", 0.45),
 "creed-hanging": (CV + "1982.73/1982.73_web.jpg", 0.50),
 "creed-roundel": ("c:Roundel - Google Art Project.jpg", 0.50),
 "creed-tabula": ("c:Tabula, BK-NM-11836.jpg", 0.50),
 "creed-leaf-1": ("c:Leaf from a Coptic Manuscript MET sf21-148-4s1.jpg", 0.45),
 "creed-leaf-2": ("c:Leaves from a Coptic Manuscript MET sf21-148-1as1.jpg", 0.45),
 # البدع والطوائف
 "heresy-knots": (CV + "1983.140.c/1983.140.c_web.jpg", 0.50),
 "heresy-panel": (CV + "1954.799/1954.799_web.jpg", 0.50),
 "heresy-capital": (CV + "1955.64/1955.64_web.jpg", 0.50),
 "heresy-tapestry": ("c:Coptic tapestry MBA Rennes D.06.5.78.2.jpg", 0.50),
 "heresy-lowe": ("c:Coptic textile fragment, 4th or 5th century, Lowe Art Museum.JPG", 0.50),
 "heresy-neck": (CV + "1982.81/1982.81_web.jpg", 0.50),
 # الكتاب المقدس
 "bible-ambrosiano": ("c:Ambrosiano O39 sup.jpg", 0.50),
 "bible-cbl813": ("c:Page from Coptic manuscript of the 'Pauline Epistles & Gospel of John' (CBL Cpt 813, f.3r).jpg", 0.40),
 "bible-homily": (CV + "1954.590/1954.590_web.jpg", 0.50),
 "bible-leaf-3": ("c:Manuscript Leaf Fragment MET sf38-9-2s1.jpg", 0.45),
 "bible-leaf-4": ("c:Manuscript Leaf Fragment MET sf38-9-3s1.jpg", 0.45),
 # الطقس والأسرار
 "liturgy-isaac-band": ("c:Band, The Sacrifice of Isaac, 6th–8th century (CH 18130281).jpg", 0.50),
 "liturgy-baptism": ("c:Baptism (coptic icon).jpg", 0.40),
 "liturgy-feeding": ("c:Christ feeding the multitude.jpg", 0.40),
 "liturgy-curtain": ("c:Curtain - Google Art Project.jpg", 0.50),
 "liturgy-resist": (CV + "1951.400/1951.400_web.jpg", 0.50),
 "liturgy-shawl": ("c:Shawl fragment, Egypt, 4th century AD, linen tabby with wool tapestry insert - Patricia Harris Gallery of Textiles & Costume, Royal Ontario Museum - DSC09385.JPG", 0.50),
 # اللاهوت الروحي
 "spirit-ammonios": ("c:Faras Hermit Ammonios.jpg", 0.35),
 "spirit-convent": ("c:LOWTH(1855) - 1.329 COPT CONVENT ON THE AFRICAN DESERT BYABYDOS.jpg", 0.55),
 "spirit-monastery": ("c:Church of Saint Anthony, Monastery of Saint Anthony, Egypt - Corridor (Dahliz) - MSBZ004 A12 - Dumbarton Oaks.jpg", 0.45),
 # القديسون والعذراء
 "saints-michael": ("c:Coptic Icon of the Archangel Michael.jpg", 0.30),
 "saints-john": ("c:John baptist coptic.jpg", 0.30),
 "saints-menas": (CV + "1999.230/1999.230_web.jpg", 0.50),
 "saints-virgin": (CV + "1967.144/1967.144_web.jpg", 0.45),
 "saints-archangel-faras": ("c:Faras - Archangel Michael with a horn trumpet and an orb - Google Art Project.jpg", 0.30),
 "saints-khurus-michael": ("c:Church of Saint Anthony, Monastery of Saint Anthony, Egypt - Khurus, north wall, Saint George - MSBZ004 A3 - Dumbarton Oaks.jpg", 0.40),
 "saints-nativity-faras": ("c:Nativity of Jesus Christ from Faras Cathedral.jpg", 0.45),
 # اللاهوت المقارن
 "comp-kalabsha": ("c:Christian wall painting from Kalabsha, Nubia.png", 0.50),
 "comp-capital-figures": (CV + "1955.61/1955.61_web.jpg", 0.50),
 "comp-madonna-faras": ("c:Faras Madonna and Child.jpg", 0.35),
}

def url_for(src):
    if src.startswith("c:"):
        name = src[2:]
        return "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(name.replace(" ", "_")) + "?width=1600"
    return src[2:]

os.makedirs(SRC, exist_ok=True); os.makedirs(OUT, exist_ok=True)

curve = []
for i in range(256):
    x = i / 255.0
    y = x + 0.32 * (x - 0.5) * (1 - abs(2 * x - 1))
    curve.append(int(round(max(0.0, min(1.0, y)) * 255)))

only = set(sys.argv[1:])
for name, (src, cy) in MAP.items():
    if only and name not in only:
        continue
    raw = os.path.join(SRC, name + ".img")
    if not os.path.exists(raw) or os.path.getsize(raw) < 5000:
        subprocess.run(["curl", "-sL", "--max-time", "90", "-A", "InstinctSiteBuild/1.0", "-o", raw, url_for(src)], check=False)
    if not os.path.exists(raw) or os.path.getsize(raw) < 5000:
        print("FAIL", name, url_for(src)); continue
    im = Image.open(raw); im = ImageOps.exif_transpose(im).convert("RGB")
    im = ImageOps.fit(im, (1200, 800), method=Image.LANCZOS, centering=(0.5, cy))
    g = ImageOps.autocontrast(im.convert("L"), cutoff=1).point(curve)
    g = ImageEnhance.Brightness(g).enhance(1.06)
    duo = ImageOps.colorize(g, black=(26, 9, 15), white=(232, 199, 146))
    duo = Image.blend(duo, im, 0.10)
    duo.save(os.path.join(OUT, name + ".jpg"), "JPEG", quality=84, optimize=True, progressive=True)
    print(name, os.path.getsize(os.path.join(OUT, name + ".jpg")) // 1024, "KB")
