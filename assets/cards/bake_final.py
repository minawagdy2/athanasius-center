import os, subprocess
from PIL import Image, ImageOps, ImageEnhance
MAP = {
 "doc-3":"Garofalo","doc-4":"Juvenkus","doc-5":"Anthony the Great (coptic icon",
 "heresy-6":"Ariusz","heresy-19":"Constantine burning Arian books","heresy-20":"Ulfilas",
 "bible-0":"Bibbia Bassetti","bible-1":"Ambrosiano O39","bible-2":"Biblia Latina New Testament",
 "liturgy-7":"Faras Bishop Marianos","liturgy-8":"Band, The Sacrifice of Isaac","liturgy-17":"Clevelandart 1955.64",
 "spirit-9":"Faras Hermit Ammonios","spirit-16":"LOWTH(1855)",
 "saints-10":"Dormition of Virgin Mary","saints-11":"Archangel Michael","saints-12":"John baptist coptic",
 "saints-13":"Baptism (coptic icon)","saints-15":"Christ feeding the multitude",
 "comp-18":"Christian wall painting from Kalabsha","comp-21":"Frontispiece for Vindicae",
}
cands=[l.rstrip("\n").split("\t") for l in open("/tmp/cands.tsv",encoding="utf-8") if l.strip()]
def url_for(k):
    for r in cands:
        if len(r)>=5 and k.lower() in r[1].lower(): return r[3], r[4]
    raise SystemExit("no url "+k)
os.makedirs("src",exist_ok=True)
# S-curve for mid-tone structure
curve=[]
for i in range(256):
    x=i/255.0
    y = x + 0.32*(x-0.5)*(1-abs(2*x-1))  # lift contrast in mids
    y = max(0.0,min(1.0,y))
    curve.append(int(round(y*255)))
for name,key in MAP.items():
    url,desc=url_for(key)
    raw=f"src/{name}.jpg"
    if not os.path.exists(raw) or os.path.getsize(raw)<5000:
        subprocess.run(["curl","-sL","--max-time","60","-A","InstinctSiteBuild/1.0","-o",raw,url],check=False)
    if not os.path.exists(raw) or os.path.getsize(raw)<5000:
        print("FAIL",name); continue
    im=Image.open(raw); im=ImageOps.exif_transpose(im).convert("RGB")
    im=ImageOps.fit(im,(1200,800),method=Image.LANCZOS,centering=(0.5,0.42))
    g=ImageOps.autocontrast(im.convert("L"),cutoff=1)
    g=g.point(curve)
    g=ImageEnhance.Brightness(g).enhance(1.06)
    duo=ImageOps.colorize(g,black=(26,9,15),white=(232,199,146))
    duo=Image.blend(duo,im,0.10)
    out=f"v2/{name}.jpg"
    duo.save(out,"JPEG",quality=84,optimize=True,progressive=True)
    print(name, os.path.getsize(out)//1024,"KB")
