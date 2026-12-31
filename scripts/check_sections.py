"""Fail the build loudly if a section name was mistyped in the dashboard.

A wrong section would silently move a card to another section's images, so the
build stops instead. The seven names are the site's own section names.
"""
import json, sys

SECTIONS = {"العقيدة", "البدع والطوائف", "الكتاب المقدس", "الطقس والأسرار",
            "اللاهوت الروحي", "القديسون والعذراء", "اللاهوت المقارن"}

bad = []
for path in ("publications.json", "audio.json"):
    data = json.load(open(path, encoding="utf-8"))
    for i, item in enumerate(data.get("items", []), 1):
        sec = item.get("section")
        if sec is None or sec == "":
            bad.append(f"{path} row {i}: no section ({item.get('title','')[:40]})")
        elif sec not in SECTIONS:
            bad.append(f"{path} row {i}: unknown section {sec!r} ({item.get('title','')[:40]})")

for row in bad:
    print("SECTION ERROR:", row)
sys.exit(1 if bad else 0)
