"""Render page images for any publication that has none yet.

The site shows PDFs as page images inside its own viewer, so a new PDF added
from the dashboard needs its pages rendered before the build. Existing folders
are left alone.
"""
import json, os, subprocess

pubs = json.load(open("publications.json", encoding="utf-8")).get("items", [])
made = 0
for p in pubs:
    d = p.get("imgdir") or ""
    pdf = p.get("file") or ""
    if not d or not pdf or not os.path.exists(pdf):
        continue
    if os.path.isdir(d) and any(f.endswith(".jpg") for f in os.listdir(d)):
        continue
    os.makedirs(d, exist_ok=True)
    r = subprocess.run(["pdftoppm", "-jpeg", "-r", "110", "-jpegopt", "quality=72",
                        pdf, os.path.join(d, "p")], check=False)
    n = len([f for f in os.listdir(d) if f.endswith(".jpg")]) if os.path.isdir(d) else 0
    print(f"{d}: {n} pages" + ("" if r.returncode == 0 else f" (pdftoppm exit {r.returncode})"))
    made += 1
print("folders rendered:", made)
