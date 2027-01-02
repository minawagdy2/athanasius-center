# -*- coding: utf-8 -*-
"""
يبني صفحات الموقع الثابتة من البيانات (publications.json / audio.json + المحاضرات).
كل صفحة HTML كاملة المحتوى من غير جافاسكريبت، عشان الزاحف يشوف النص.
"""
import json, os, html, re, subprocess

BASE = "https://athanasius-center.github.io/"
HERE = os.path.dirname(os.path.abspath(__file__))
NAME_AR = "مركز القديس البابا اثناسيوس الرسولي"
NAME_FULL = "مركز القديس البابا اثناسيوس الرسولي للتعليم المسيحي بالإسكندرية"
CITY = "الإسكندرية"
YT = "https://www.youtube.com/@popeathanasiustheapostolic"
FB = "https://www.facebook.com/61567858445755"
TG = "https://t.me/+9pUen6F3wlQzYzA0"

AR = list("٠١٢٣٤٥٦٧٨٩")
def ar(n):
    return "".join(AR[int(d)] if d.isdigit() else d for d in str(n))

def ardec(s):
    return ar(str(s)).replace(".", "٫")

def ar_size(raw):
    if not raw:
        return ""
    m = re.match(r"\s*([\d.]+)\s*(B|KB|MB|GB)?", str(raw), re.I)
    if not m:
        return ""
    n = float(m.group(1))
    unit = (m.group(2) or "KB").upper()
    names = {"B": "بايت", "KB": "كيلوبايت", "MB": "ميجابايت", "GB": "جيجابايت"}
    txt = str(round(n)) if n >= 100 else ("%g" % round(n, 1))
    return (ardec(txt) + " " + names.get(unit, "")).strip()

def fmt_dur(secs):
    m = round(secs / 60); h = m // 60; mm = m % 60
    return (ar(h) + ":" + ar(str(mm).zfill(2)) + " س") if h else (ar(m) + " دقيقة")

def fmt_clock(secs):
    m = secs // 60; s = secs % 60
    return ar(m) + ":" + ar(str(s).zfill(2))

SERIES = {
    "basic": {"name": "أساسيات الإيمان المسيحي", "short": "Basic", "order": 1},
    "bida": {"name": "بدع حديثة", "short": "بدع حديثة", "order": 2},
    "event": {"name": "مناسبات المركز", "short": "مناسبات", "order": 3},
}

LECTURES = [
    {"id": "KtRAymWf-us", "series": "basic", "no": 1, "title": "مصادر الإيمان المسيحي", "speaker": "ميصائيل ميخائيل", "secs": 2096},
    {"id": "1THSr12X9aE", "series": "basic", "no": 2, "title": "صحة الكتاب المقدس", "speaker": "مينا وجدي", "secs": 1814},
    {"id": "hj4sA0IPIsw", "series": "basic", "no": 3, "title": "الثالوث (١)", "speaker": "أندرو وجدي", "secs": 3065},
    {"id": "Io19CxA-5JE", "series": "basic", "no": 4, "title": "الثالوث (٢)", "speaker": "مينا مختار", "secs": 1938},
    {"id": "V_NBuDCwBR4", "series": "basic", "no": 5, "title": "وجود الله والخليقة والسقوط", "speaker": "مينا وجدي", "secs": 1541},
    {"id": "0nnEJP2IgBg", "series": "basic", "no": 6, "title": "طبيعة المسيح", "speaker": "ميصائيل ميخائيل", "secs": 1423},
    {"id": "4cjijOIZLHQ", "series": "basic", "no": 7, "title": "التجسد والصلب والفداء", "speaker": "مينا وجدي", "secs": 1465},
    {"id": "2h3QJWDA0mM", "series": "basic", "no": 8, "title": "مقدمات في اللاهوت الروحي", "speaker": "أبانوب ميلاد", "secs": 2423},
    {"id": "rS92e5Wk7TQ", "series": "bida", "no": 1, "title": "مقدمة في البدع الحديثة", "speaker": "مينا مختار", "secs": 3267},
    {"id": "gtIxx_ZDc0I", "series": "event", "no": 1, "title": "كلمة الأنبا بافلي في حفل التخرج ٢٠٢٦", "speaker": "الأنبا بافلي", "secs": 1003},
]

def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return [i for i in json.load(f).get("items", []) if i and i.get("title")]

PUBS = [p for p in load("publications.json") if p.get("file") or p.get("post")]
# الإصدارات المدرسية: الكتب اللي عليها "stage" بتظهر على رف مجسّم فوق صفحة الإصدارات
STAGES = {"prep": "إعدادي", "sec": "ثانوي"}
def is_staged(p):
    return (p.get("stage") or "").strip() in STAGES
FEATURED = [p for p in PUBS if is_staged(p)]
GRID_PUBS = [p for p in PUBS if not is_staged(p)]
AUDS = [a for a in load("audio.json") if a.get("file") or a.get("post")]
TOTAL_SECS = sum(l["secs"] for l in LECTURES)

e = html.escape


# ---------------------------------------------------------------- card imagery
import hashlib
CARD_IMGS = {
 "العقيدة": ["creed-anthony.jpg","creed-lunette-cross.jpg","creed-frieze-grapes.jpg","creed-cross-square.jpg","creed-cross-niche.jpg","creed-hanging.jpg","creed-roundel.jpg","creed-tabula.jpg","creed-leaf-1.jpg","creed-leaf-2.jpg"],
 "البدع والطوائف": ["heresy-knots.jpg","heresy-panel.jpg","heresy-capital.jpg","heresy-tapestry.jpg","heresy-lowe.jpg","heresy-neck.jpg"],
 "الكتاب المقدس": ["bible-ambrosiano.jpg","bible-cbl813.jpg","bible-homily.jpg","bible-leaf-3.jpg","bible-leaf-4.jpg"],
 "الطقس والأسرار": ["liturgy-isaac-band.jpg","liturgy-baptism.jpg","liturgy-feeding.jpg","liturgy-curtain.jpg","liturgy-resist.jpg","liturgy-shawl.jpg"],
 "اللاهوت الروحي": ["spirit-ammonios.jpg","spirit-convent.jpg","spirit-monastery.jpg"],
 "القديسون والعذراء": ["saints-michael.jpg","saints-john.jpg","saints-menas.jpg","saints-virgin.jpg","saints-archangel-faras.jpg","saints-khurus-michael.jpg","saints-nativity-faras.jpg"],
 "اللاهوت المقارن": ["comp-kalabsha.jpg","comp-capital-figures.jpg","comp-madonna-faras.jpg"],
}
# Per-section default image, set from the dashboard (card-defaults.json).
# Missing or deleted images fall back to the section rotation, and if that is
# empty the card renders with no image at all (the plain typographic card).
DEFAULTS = {}
try:
    _d = json.load(open(os.path.join(HERE, "card-defaults.json"), encoding="utf-8"))
    DEFAULTS = {r["section"]: r["image"] for r in _d.get("defaults", []) if r.get("section") and r.get("image")}
except Exception:
    DEFAULTS = {}

def _img_ok(name):
    if not name: return ""
    base = os.path.basename(str(name))
    return base if os.path.exists(os.path.join(HERE, "assets", "cards", "v2", base)) else ""

_ROT = {}
# موضع الصورة داخل شريط الكارت (١٥٠ بكسل ارتفاع). القيمة الافتراضية زي ما هي في CSS
# (center 40%)، فالكروت اللي من غير اختيار مش بتتغير.
IMGPOS = {"top": "center 0%", "upper": "center 25%", "middle": "center 50%",
          "lower": "center 75%", "bottom": "center 100%"}
def _imgpos(v):
    return IMGPOS.get(str(v or "").strip().lower(), "")

def card_bg(sec, key, image=None, pos=None):
    imgs = CARD_IMGS.get(sec or "") or CARD_IMGS["اللاهوت الروحي"]
    i = _ROT.get(sec, 0); _ROT[sec] = i + 1
    f = _img_ok(image) or _img_ok(DEFAULTS.get(sec or ""))
    if not f:
        if not imgs: return "", ""
        f = imgs[i % len(imgs)]
    _p = _imgpos(pos)
    _st = f' style="object-position:{_p}"' if _p else ""
    return " has-bg", f'<span class="card-bg" aria-hidden="true"><img src="assets/cards/v2/{f}"{_st} alt="" loading="lazy" decoding="async" width="1200" height="800"></span>'

# ---------------------------------------------------------------- cards
def lecture_card(l):
    s = SERIES[l["series"]]
    sub = s["name"] + (" · المحاضرة " + ar(l["no"]) if l["series"] == "basic" else "")
    return f'''<a class="card" href="https://www.youtube.com/watch?v={l["id"]}" data-id="{l["id"]}" data-series="{l["series"]}" aria-label="{e(l["title"])}">
        <span class="thumb">
          <img src="https://i.ytimg.com/vi/{l["id"]}/hqdefault.jpg" alt="" loading="lazy" width="480" height="360">
          <span class="play"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg></span>
          <span class="dur">{fmt_clock(l["secs"])}</span>
        </span>
        <span class="card-body">
          <span class="card-series">{e(sub)}</span>
          <span class="card-title">{e(l["title"])}</span>
          <span class="card-meta"><span>{e(l["speaker"])}</span><span class="dot"></span><span>{fmt_dur(l["secs"])}</span></span>
        </span>
      </a>'''

def pub_card(p):
    href = p.get("file") or p.get("post") or "#"
    meta = " · ".join([x for x in [p.get("author") or "", ar_size(p.get("size"))] if x])
    desc = f'<span class="pub-desc">{e(p["desc"])}</span>' if p.get("desc") else ""
    if p.get("file"):
        tag = '<span class="card-tag live">افتح PDF</span>'
        extra = f' data-pdf="{e(p["file"])}" data-title="{e(p["title"])}"'
        if p.get("imgdir") and p.get("pages"):
            extra += f' data-pdf-img="{e(p["imgdir"])}" data-pages="{p["pages"]}"'
    else:
        tag = '<span class="card-tag">على التليجرام</span>'
        extra = ""
    sec = p.get("section")
    bgcls, bgimg = card_bg(sec, p["title"], p.get("image"), p.get("imgpos"))
    return f'''<a class="card pub in{bgcls}" href="{e(href)}"{extra} data-section="{e(sec or "")}" target="_blank" rel="noopener">
        {bgimg}
        <span class="card-body">
          <span class="card-series">{e(sec or p.get("category") or "إصدار")}</span>
          <span class="card-title">{e(p["title"])}</span>
          {desc}
          <span class="card-meta">{f"<span>{e(meta)}</span>" if meta else ""}</span>
          {tag}
        </span>
      </a>'''

def audio_card(a):
    href = a.get("file") or a.get("post") or "#"
    meta = " · ".join([x for x in [a.get("speaker") or "", fmt_dur(a["secs"]) if a.get("secs") else ""] if x])
    desc = f'<span class="pub-desc">{e(a["desc"])}</span>' if a.get("desc") else ""
    if a.get("file"):
        body = f'''<span class="pl">
          <button class="pp" type="button" aria-label="تشغيل"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg></button>
          <span class="track"><input type="range" min="0" max="1" value="0" step="0.1" aria-label="موضع التشغيل"></span>
          <span class="ptime"><span class="cur">٠:٠٠</span><span class="sep">/</span><span class="tot">٠:٠٠</span></span>
          <button class="prate" type="button" dir="ltr" aria-label="سرعة التشغيل">1×</button>
        </span>'''
        bgcls, bgimg = card_bg(a.get("section"), a["title"], a.get("image"), a.get("imgpos"))
        return f'''<div class="card audio-card in{bgcls}" data-src="{e(a["file"])}" data-title="{e(a["title"])}" data-section="{e(a.get("section") or "")}">
        {bgimg}
        <span class="card-body">
          <span class="card-series">{e(a.get("section") or a.get("series") or "محاضرة صوتية")}</span>
          <span class="card-title">{e(a["title"])}</span>
          {desc}
          <span class="card-meta">{f"<span>{e(meta)}</span>" if meta else ""}</span>
          {body}
        </span>
      </div>'''
    bgcls, bgimg = card_bg(a.get("section"), a["title"], a.get("image"), a.get("imgpos"))
    return f'''<a class="card audio-card in{bgcls}" href="{e(href)}" target="_blank" rel="noopener" data-section="{e(a.get("section") or "")}">
        {bgimg}
        <span class="card-body">
          <span class="card-series">{e(a.get("section") or a.get("series") or "محاضرة صوتية")}</span>
          <span class="card-title">{e(a["title"])}</span>
          {desc}
          <span class="card-meta">{f"<span>{e(meta)}</span>" if meta else ""}</span>
          <span class="card-tag">اسمعها على التليجرام</span>
        </span>
      </a>'''


SECTIONS = ["العقيدة","البدع والطوائف","الكتاب المقدس","الطقس والأسرار","اللاهوت الروحي","القديسون والعذراء","اللاهوت المقارن"]

def section_chips(items, label="تصفية حسب القسم"):
    counts = {}
    for it in items:
        s = it.get("section")
        if s: counts[s] = counts.get(s, 0) + 1
    chips = ['<button class="chip" type="button" data-sec="all" aria-pressed="true">الكل <b>%s</b></button>' % ar(len(items))]
    for s in SECTIONS:
        if counts.get(s):
            chips.append('<button class="chip" type="button" data-sec="%s" aria-pressed="false">%s <b>%s</b></button>' % (e(s), e(s), ar(counts[s])))
    return '<div class="chips sec-chips" role="group" aria-label="%s">%s</div>' % (label, ''.join(chips))

# ---------------------------------------------------------------- page shell
PAGES = [
    ("index.html", "عن المركز"),
    ("lectures.html", "المحاضرات"),
    ("audio.html", "الصوتيات"),
    ("publications.html", "الإصدارات"),
    ("contact.html", "تواصل"),
]

ORG_LD = {
    "@context": "https://schema.org",
    "@type": "EducationalOrganization",
    "@id": BASE + "#organization",
    "name": NAME_FULL,
    "alternateName": [NAME_AR, "Pope Athanasius the Apostolic Center", "Pope Athanasius the Apostolic Center, Alexandria"],
    "url": BASE,
    "logo": {"@type": "ImageObject", "url": BASE + "logo.png", "width": 625, "height": 760},
    "image": BASE + "og.png",
    "description": "الموقع الرسمي لمركز القديس البابا اثناسيوس الرسولي للتعليم المسيحي بالإسكندرية: محاضرات المركز بالفيديو، وتسجيلات صوتية، وإصدارات PDF.",
    "address": {"@type": "PostalAddress", "addressLocality": CITY, "addressRegion": "الإسكندرية", "addressCountry": "EG"},
    "areaServed": {"@type": "City", "name": CITY},
    "inLanguage": "ar",
    "sameAs": [YT, FB],
}

WEBSITE_LD = {
    "@context": "https://schema.org",
    "@type": "WebSite",
    "@id": BASE + "#website",
    "url": BASE,
    "name": NAME_FULL,
    "inLanguage": "ar",
    "publisher": {"@id": BASE + "#organization"},
}

def jsonld(obj):
    return '<script type="application/ld+json">\n' + json.dumps(obj, ensure_ascii=False, indent=2) + "\n</script>"

def head(title, desc, canonical, extra_ld=""):
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canonical}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#4a1414">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(NAME_AR)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{BASE}og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(NAME_FULL)}">
<meta property="og:locale" content="ar_EG">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{BASE}og.png">
<link rel="icon" href="favicon.png">
<link rel="apple-touch-icon" href="favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&family=Cairo:wght@300;400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css?v=53">
{jsonld(ORG_LD)}
{jsonld(WEBSITE_LD)}
{extra_ld}
</head>'''

def header(active):
    tabs = []
    for href, label in PAGES:
        cur = ' aria-current="page"' if href == active else ""
        tabs.append(f'<a class="tab" href="{href}"{cur}>{label}</a>')
    return f'''<body>

<div class="cross-field" aria-hidden="true"></div>
<div class="cross-shimmer" aria-hidden="true"></div>

<a class="skip" href="#main">تخطَّ إلى المحتوى</a>

<header class="site-head">
  <div class="wrap head-inner">
    <a class="crest-link" href="index.html" aria-label="{e(NAME_AR)}">
      <img class="crest" src="logo.png" alt="شعار {e(NAME_AR)}" width="625" height="760">
    </a>
    <div class="wordmark">
      <a class="wordmark-ar" href="index.html">{e(NAME_AR)}</a>
      <div class="wordmark-sub">للتعليم المسيحي · بالإسكندرية</div>
      <div class="wordmark-lat">POPE ATHANASIUS THE APOSTOLIC CENTER &middot; ALEXANDRIA</div>
    </div>
  </div>
</header>

<nav class="navbar" aria-label="أقسام الموقع">
  <div class="wrap">
    <div class="tabbar">
      {''.join(tabs)}
    </div>
  </div>
</nav>'''

def footer():
    links = "".join(f'<a href="{href}">{label}</a>' for href, label in PAGES)
    return f'''<footer class="foot">
  <div class="wrap foot-in">
    <img src="logo.png" alt="" class="foot-crest" width="625" height="760">
    <p class="foot-name">{e(NAME_AR)} · للتعليم المسيحي</p>
    <p class="foot-lat">POPE ATHANASIUS THE APOSTOLIC CENTER &middot; ALEXANDRIA</p>
    <nav class="foot-nav" aria-label="أقسام الموقع">{links}</nav>
  </div>
</footer>

<div class="pdf-ov hidden" id="pdfOv" role="dialog" aria-modal="true" aria-label="عارض الإصدار">
  <div class="pdf-bar">
    <b id="pdfTitle"></b>
    <div class="pdf-tools">
      <button type="button" data-pdf-prev aria-label="الصفحة السابقة">‹</button>
      <span class="pdf-count" id="pdfCount">١ / ١</span>
      <button type="button" data-pdf-next aria-label="الصفحة التالية">›</button>
      <button type="button" data-pdf-zoom-out aria-label="تصغير">−</button>
      <button type="button" data-pdf-zoom-in aria-label="تكبير">+</button>
      <a id="pdfDl" href="#" download aria-label="تنزيل الملف">تنزيل</a>
      <button type="button" id="pdfClose" aria-label="إغلاق">✕</button>
    </div>
  </div>
  <div class="pdf-stage" id="pdfStage"><canvas id="pdfCanvas"></canvas></div>
</div>

<div class="modal hidden" id="modal" role="dialog" aria-modal="true" aria-label="مشغّل المحاضرة">
  <div class="modal-box">
    <div class="player" id="player"></div>
    <div class="modal-meta">
      <b id="modalTitle"></b>
      <span id="modalSub"></span>
      <a id="modalLink" class="tiny-link" href="#" target="_blank" rel="noopener">افتح على يوتيوب</a>
      <button class="modal-close" id="modalClose" aria-label="إغلاق">✕</button>
    </div>
  </div>
</div>

<script src="app.js?v=35"></script>
</body>
</html>
'''

def orn(small=True):
    cls = "ornament small" if small else "ornament"
    return f'<div class="{cls}"><span></span><i>✦</i><span></span></div>'

def sec_head(h2, sub=None):
    s = f'<p class="sec-sub">{sub}</p>' if sub else ""
    return f'<div class="sec-head reveal"><h2>{h2}</h2>{orn()}{s}</div>'

def crumbs(label):
    return (f'<nav class="crumbs" aria-label="مسار التصفح"><a href="index.html">{e(NAME_AR)}</a>'
            f'<span aria-hidden="true">›</span><span>{label}</span></nav>')

CONTACT_LINKS = f'''<div class="links">
        <a class="link-card reveal" href="{YT}" target="_blank" rel="noopener">
          <span class="lc-ico"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M23 12s0-3.2-.4-4.7a2.5 2.5 0 0 0-1.7-1.8C19.4 5 12 5 12 5s-7.4 0-8.9.5A2.5 2.5 0 0 0 1.4 7.3C1 8.8 1 12 1 12s0 3.2.4 4.7a2.5 2.5 0 0 0 1.7 1.8C4.6 19 12 19 12 19s7.4 0 8.9-.5a2.5 2.5 0 0 0 1.7-1.8C23 15.2 23 12 23 12ZM9.8 15.3V8.7l6 3.3-6 3.3Z"/></svg></span>
          <span class="lc-txt"><b>يوتيوب</b><span>محاضرات المركز كاملة بالفيديو</span></span>
        </a>
        <a class="link-card reveal" href="{TG}" target="_blank" rel="noopener">
          <span class="lc-ico"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21.9 4.3 18.6 20c-.2 1-.9 1.3-1.7.8l-4.7-3.5-2.3 2.2c-.3.3-.5.5-1 .5l.4-4.8 8.7-7.9c.4-.3-.1-.5-.6-.2L6.7 13.2 2 11.7c-1-.3-1-1 .2-1.5l18.3-7c.9-.3 1.6.2 1.4 1.1Z"/></svg></span>
          <span class="lc-txt"><b>تليجرام</b><span>المحاضرات الصوتية والإصدارات PDF</span></span>
        </a>
        <a class="link-card reveal" href="{FB}" target="_blank" rel="noopener">
          <span class="lc-ico"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 9h3V6h-3c-2.2 0-4 1.8-4 4v2H8v3h2v7h3v-7h3l1-3h-4v-2c0-.6.4-1 1-1Z"/></svg></span>
          <span class="lc-txt"><b>فيسبوك</b><span>صفحة المركز</span></span>
        </a>
      </div>'''

ABOUT_CARD = '''<div class="about-card reveal">
        <p>مركز القديس البابا أثناسيوس الرسولي للتعليم المسيحي بالإسكندرية بيت تعليم كنسي أرثوذكسي، يحمل اسم القديس أثناسيوس الرسولي، بابا الإسكندرية. يقوم عمل المركز على محاضرات منتظمة في العقيدة والكتاب المقدس واللاهوت الروحي واللاهوت المقارن والطقس والأسرار والرد على البدع والطوائف، يتولاها آباء كهنة وباحثون وخدام متخصصون، ويُخرجها المركز على قناته في يوتيوب.</p>
        <p>وتُقدَّم هذه المحاضرات في سلاسل متتابعة، تبدأ من مصادر الإيمان المسيحي وصحة الكتاب المقدس، وتمضي إلى الثالوث والتجسد والصلب والفداء وطبيعة المسيح، ثم إلى مقدمات اللاهوت الروحي والبدع الحديثة. وإلى جانب المحاضرات ينشر المركز كتبًا وملازم دراسية بصيغة PDF وتسجيلات صوتية محفوظة في أرشيفه. وغاية المركز أن يبقى هذا العلم في متناول كل من يطلبه، من الطلبة والخدام ومحبي العلم الكنسي، وأن يجده في مكان واحد يفتح على الهاتف والكمبيوتر.</p>
      </div>'''

# ---------------------------------------------------------------- pages
def build_home():
    lect = "\n".join(lecture_card(l) for l in sorted(LECTURES, key=lambda x: (SERIES[x["series"]]["order"], x["no"])))
    pubs = "\n".join(pub_card(p) for p in PUBS[:6])
    auds = "\n".join(audio_card(a) for a in AUDS[:6])
    hours = fmt_dur(TOTAL_SECS)
    title = NAME_FULL
    desc = ("الموقع الرسمي لمركز القديس البابا اثناسيوس الرسولي للتعليم المسيحي بالإسكندرية: "
            "محاضرات المركز بالفيديو، وتسجيلات صوتية، وإصدارات PDF، وروابط قنواته الرسمية.")
    body = f'''<main id="main">

  <section class="panel" id="tab-about">
    <div class="hero">
      <div class="wrap hero-in">
        <div class="hero-copy">
        <img class="hero-mark reveal" src="logo.png" alt="شعار {e(NAME_AR)}" width="625" height="760">
        <div class="eyebrow reveal">الموقع الرسمي للمركز</div>
        <h1 class="hero-title reveal">{e(NAME_AR)}<br><span>للتعليم المسيحي بالإسكندرية</span></h1>
        {orn(False)}
        <p class="lead reveal">محاضرات المركز وإصداراته في مكان واحد: تسمع المحاضرة كاملة، وتفتح الإصدار، وتوصل لأي محاضرة بالبحث.</p>
        <div class="cta reveal">
          <a class="btn primary" href="lectures.html">المحاضرات</a>
          <a class="btn ghost" href="publications.html">الإصدارات</a>
          <a class="btn ghost" href="{TG}" target="_blank" rel="noopener">قناة التليجرام</a>
        </div>
        </div>
      </div>
    </div>

    <div class="wrap">
      <ul class="stats reveal" id="stats">
        <li><b data-count="{len(LECTURES)}">{ar(len(LECTURES))}</b><span>محاضرة</span></li>
        <li><b data-count="{len(SERIES)}">{ar(len(SERIES))}</b><span>سلسلة</span></li>
        <li><b data-hours="{TOTAL_SECS}">{hours}</b><span>ساعة من المحاضرات</span></li>
        <li><b data-count="{len(PUBS)}">{ar(len(PUBS))}</b><span>إصدار</span></li>
      </ul>
    </div>

    <div class="wrap section-block">
      {sec_head("كلمة عن المركز")}
      {ABOUT_CARD}
    </div>

    <div class="wrap section-block">
      {sec_head("الموقع في سطور")}
      <div class="about-card reveal">
        <p>الموقع بيجمع اللي المركز بينشره على قنواته، في مكان واحد بيتفتح على الموبايل والكمبيوتر:</p>
        <ul class="facts">
          <li><b>{ar(len(LECTURES))}</b> محاضرة فيديو كاملة على قناة المركز على يوتيوب، في {ar(len(SERIES))} سلاسل، بإجمالي {hours} من التسجيل.</li>
          <li><b>{ar(len(AUDS))}</b> تسجيل صوتي من أرشيف قناة التليجرام.</li>
          <li><b>{ar(len(PUBS))}</b> إصدار من كتب وملازم المركز بصيغة PDF.</li>
          <li>المحاضرات الصوتية والإصدارات موجودة على <a href="{TG}" target="_blank" rel="noopener">قناة التليجرام</a>، والفيديو على <a href="{YT}" target="_blank" rel="noopener">يوتيوب</a>.</li>
        </ul>
      </div>
    </div>

    <div class="wrap section-block">
      {sec_head("أحدث المحاضرات", "محاضرات المركز كاملة بالفيديو، وتتفتح في مشغّل جوه الصفحة.")}
      <div class="grid">
      {lect}
      </div>
      <p class="more"><a class="btn ghost" href="lectures.html">كل المحاضرات والبحث فيها</a></p>
    </div>

    <div class="wrap section-block">
      {sec_head("أحدث الإصدارات", "كتب وملازم المركز بصيغة PDF.")}
      <div class="grid pub-grid">
      {pubs}
      </div>
      <p class="more"><a class="btn ghost" href="publications.html">كل الإصدارات ({ar(len(PUBS))})</a></p>
    </div>

    <div class="wrap section-block">
      {sec_head("أحدث الصوتيات", "تسجيلات صوتية من أرشيف المركز.")}
      <div class="grid">
      {auds}
      </div>
      <p class="more"><a class="btn ghost" href="audio.html">كل التسجيلات ({ar(len(AUDS))})</a></p>
    </div>

    <div class="wrap section-block">
      {sec_head("تواصل", "قنوات المركز الرسمية.")}
      {CONTACT_LINKS}
    </div>
  </section>
</main>
'''
    return head(title, desc, BASE) + header("index.html") + body + footer()

def build_lectures():
    cards = "\n".join(lecture_card(l) for l in sorted(LECTURES, key=lambda x: (SERIES[x["series"]]["order"], x["no"])))
    chips = ['<button class="chip" type="button" data-key="all" aria-pressed="true">الكل</button>']
    for k in sorted(SERIES, key=lambda x: SERIES[x]["order"]):
        if any(l["series"] == k for l in LECTURES):
            chips.append(f'<button class="chip" type="button" data-key="{k}" aria-pressed="false">{e(SERIES[k]["short"])}</button>')
    title = "المحاضرات | " + NAME_AR
    desc = ("محاضرات مركز القديس البابا اثناسيوس الرسولي للتعليم المسيحي بالإسكندرية كاملة بالفيديو: "
            "أساسيات الإيمان المسيحي، بدع حديثة، ومناسبات المركز.")
    body = f'''<main id="main">
  <section class="panel" id="tab-lectures">
    <div class="wrap section-block">
      {crumbs("المحاضرات")}
      {sec_head("المحاضرات", "كل محاضرات المركز المنشورة على قناته، مسجّلة كاملة. المحاضرات الصوتية كمان موجودة على قناة التليجرام.")}
      <div class="tools">
        <div class="search">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10 4a6 6 0 1 0 3.9 10.6l4.4 4.4 1.4-1.4-4.4-4.4A6 6 0 0 0 10 4Zm0 2a4 4 0 1 1 0 8 4 4 0 0 1 0-8Z"/></svg>
          <input id="q" type="search" placeholder="دوّر باسم المحاضرة أو المحاضر" aria-label="بحث في المحاضرات" autocomplete="off">
        </div>
        <div class="chips" id="filters" role="group" aria-label="تصفية حسب السلسلة">
          {''.join(chips)}
        </div>
      </div>
      <div class="grid" id="lectureGrid">
      {cards}
      </div>
      <p class="empty hidden" id="lectureEmpty">مفيش محاضرة بالاسم ده. جرّب كلمة تانية.</p>
    </div>
  </section>
</main>
'''
    return head(title, desc, BASE + "lectures.html") + header("lectures.html") + body + footer()

def build_audio():
    cards = "\n".join(audio_card(a) for a in AUDS)
    title = "الصوتيات | " + NAME_AR
    desc = ("تسجيلات صوتية لمركز القديس البابا اثناسيوس الرسولي للتعليم المسيحي بالإسكندرية، "
            "من أرشيف قناة المركز على التليجرام.")
    body = f'''<main id="main">
  <section class="panel" id="tab-audio">
    <div class="wrap section-block">
      {crumbs("الصوتيات")}
      {sec_head("الصوتيات", "المحاضرات الصوتية للمركز، من أرشيف قناة التليجرام.")}
      <div class="filter-wrap">{section_chips(AUDS)}</div>
      <div class="grid" id="audioGrid">
      {cards}
      </div>
    </div>
  </section>
</main>
'''
    return head(title, desc, BASE + "audio.html") + header("audio.html") + body + footer()


def _pdf_pages(src):
    try:
        out = subprocess.run(["pdfinfo", src], capture_output=True, text=True).stdout
        for line in out.splitlines():
            if line.lower().startswith("pages:"):
                return int(line.split()[1])
    except Exception:
        pass
    return 0

def _pdf_face(p, which):
    """يطلع صورة غلاف من الـ PDF نفسه: which=front (أول صفحة) أو back (آخر صفحة).
    بتتحفظ في assets/cards/v2 وبتبقى مخزّنة، فمش بتترسم كل بناء."""
    f = str(p.get("file") or "")
    if not f.lower().endswith(".pdf"):
        return ""
    src = os.path.join(HERE, f)
    if not os.path.exists(src):
        return ""
    n = int(p.get("pages") or 0) or _pdf_pages(src)
    if not n:
        return ""
    page = 1 if which == "front" else n
    stem = os.path.splitext(os.path.basename(f))[0]
    try:
        tag = os.path.getsize(src)
    except Exception:
        tag = 0
    name = "%s-%s-%d-%d.jpg" % (stem, which, n, tag)
    out = os.path.join(HERE, "assets", "cards", "v2", name)
    if not os.path.exists(out):
        try:
            subprocess.run(["pdftoppm", "-jpeg", "-r", "110", "-f", str(page), "-l", str(page),
                            "-singlefile", src, out[:-4]], capture_output=True, timeout=120)
        except Exception:
            return ""
        if not os.path.exists(out):
            return ""
        try:
            from PIL import Image
            im = Image.open(out).convert("RGB")
            w, h = im.size
            if max(w, h) > 1200:
                k = 1200.0 / max(w, h)
                im = im.resize((int(w * k), int(h * k)), Image.LANCZOS)
            im.save(out, "JPEG", quality=86, optimize=True)
        except Exception:
            pass
    return name

def _book_faces(p):
    """(وش، ظهر، كعب) الكتاب من صورة واحدة.
    لو الصورة سبريد (أعرض من طولها) بتتقسم نصين: شمال وش، يمين ظهر،
    والكعب بيتاخد من الشريط اللي في النص نفسه — من رسوماته مش مرسوم عندنا."""
    img = _img_ok(p.get("image"))
    if img:
        src = os.path.join(HERE, "assets", "cards", "v2", img)
        try:
            from PIL import Image
            im = Image.open(src).convert("RGB")
            w, h = im.size
            if w >= h * 1.2:
                stem = os.path.splitext(img)[0]
                base = os.path.join(HERE, "assets", "cards", "v2", stem)
                f, bk, sp = base + "-front.jpg", base + "-back.jpg", base + "-spine.jpg"
                if not (os.path.exists(f) and os.path.exists(bk) and os.path.exists(sp)):
                    mid = w // 2
                    band = max(24, int(w * 0.02))
                    im.crop((0, 0, mid, h)).save(f, "JPEG", quality=90, optimize=True)
                    im.crop((mid, 0, w, h)).save(bk, "JPEG", quality=90, optimize=True)
                    im.crop((mid - band, 0, mid + band, h)).save(sp, "JPEG", quality=90, optimize=True)
                return stem + "-front.jpg", stem + "-back.jpg", stem + "-spine.jpg"
        except Exception:
            pass
        return img, _pdf_face(p, "back"), ""
    return _pdf_face(p, "front"), _pdf_face(p, "back"), ""

def book_card(p):
    """كتاب مجسّم ثلاثي الأبعاد: الغلاف اللي يرفعه هو الوجه الأمامي."""
    cover, backc, spinec = _book_faces(p)
    stage = STAGES[(p.get("stage") or "").strip()]
    if cover:
        front = f'<span class="bk-face bk-front" style="background-image:url(assets/cards/v2/{cover})"></span>'
    else:
        front = ('<span class="bk-face bk-front noimg"><b>' + e(p["title"]) +
                 '</b><span class="bk-orn" aria-hidden="true">✦</span></span>')
    if backc:
        back = f'<span class="bk-face bk-back" style="background-image:url(assets/cards/v2/{backc})"></span>'
    else:
        back = '<span class="bk-face bk-back"></span>'
    if spinec:
        spine_style = f' style="background-image:url(assets/cards/v2/{spinec})"'
    else:
        spine_style = ""
    if p.get("file"):
        extra = f' data-pdf="{e(p["file"])}"'
        if p.get("imgdir") and p.get("pages"):
            extra += f' data-pdf-img="{e(p["imgdir"])}" data-pages="{p["pages"]}"'
        extra += f' data-title="{e(p["title"])}"'
        btn = f'<a class="btn primary bk-open" href="{e(p["file"])}"{extra} target="_blank" rel="noopener">افتح الكتاب</a>'
    else:
        btn = f'<a class="btn ghost bk-open" href="{e(p.get("post") or "#")}" target="_blank" rel="noopener">على التليجرام</a>'
    meta = " · ".join([x for x in [p.get("author") or "", ar_size(p.get("size")),
                                   ("%s صفحة" % ar(p["pages"])) if p.get("pages") else ""] if x])
    depth = max(6, min(10, round(4 + (p.get("pages") or 0) * 0.12)))
    return f'''<article class="bk" data-stage="{e(p.get("stage"))}" style="--bd:{depth}px">
        <button class="bk-btn" type="button" aria-pressed="false" aria-label="اقلب الكتاب: {e(p["title"])}">
          <span class="bk3d">
            {front}
            {back}
            <span class="bk-face bk-spine"{spine_style}></span>
            <span class="bk-face bk-pages"></span>
            <span class="bk-face bk-top"></span>
          </span>
        </button>
        <div class="bk-info">
          <span class="bk-stage">{e(stage)}</span>
          <h3 class="bk-title">{e(p["title"])}</h3>
          <span class="bk-meta">{f"<span>{e(meta)}</span>" if meta else ""}</span>
          {btn}
        </div>
      </article>'''

def shelf_band():
    if not FEATURED:
        return ""
    books = "\n".join(book_card(p) for p in FEATURED)
    n = len(FEATURED)
    return f'''<div class="shelf-band reveal" id="shelf">
        <div class="shelf-head">
          <h2>رف الكتب المدرسية</h2>
          <p>إصدارات إعدادي وثانوي، على رفّها الخاص. دوس على أي كتاب يلفّ، وتقدر تفتحه من الزرار اللي تحته.</p>
        </div>
        <div class="shelf">
          <div class="shelf-books">
            {books}
          </div>
          <span class="shelf-rail" aria-hidden="true"></span>
        </div>
      </div>'''

def build_publications():
    cards = "\n".join(pub_card(p) for p in GRID_PUBS)
    title = "الإصدارات | " + NAME_AR
    desc = ("إصدارات مركز القديس البابا اثناسيوس الرسولي للتعليم المسيحي بالإسكندرية من الكتب والملازم، "
            "PDF يتفتح ويتقرأ على الموبايل أو الكمبيوتر.")
    body = f'''<main id="main">
  <section class="panel" id="tab-publications">
    <div class="wrap section-block">
      {crumbs("الإصدارات")}
      {sec_head("الإصدارات", "إصدارات المركز من الكتب والملازم، PDF يتفتح ويتقرأ على الموبايل أو الكمبيوتر.")}
      {shelf_band()}
      <div class="filter-wrap">{section_chips(GRID_PUBS)}</div>
      <div class="grid pub-grid" id="pubGrid">
      {cards}
      </div>
    </div>
  </section>
</main>
'''
    return head(title, desc, BASE + "publications.html") + header("publications.html") + body + footer()

def build_contact():
    title = "تواصل | " + NAME_AR
    desc = ("قنوات مركز القديس البابا اثناسيوس الرسولي للتعليم المسيحي بالإسكندرية الرسمية: "
            "يوتيوب، تليجرام، وفيسبوك.")
    body = f'''<main id="main">
  <section class="panel" id="tab-contact">
    <div class="wrap section-block">
      {crumbs("تواصل")}
      {sec_head("تواصل", "قنوات المركز الرسمية.")}
      {CONTACT_LINKS}
      <div class="about-card reveal">
        <p>مركز القديس البابا اثناسيوس الرسولي للتعليم المسيحي، الإسكندرية.</p>
        <p class="about-note">المحاضرات الجديدة والإصدارات بتنزل على القنوات اللي فوق، والموقع بيجمعها في مكان واحد.</p>
      </div>
    </div>
  </section>
</main>
'''
    return head(title, desc, BASE + "contact.html") + header("contact.html") + body + footer()

def write(name, text):
    with open(os.path.join(HERE, name), "w", encoding="utf-8") as f:
        f.write(text)
    print("wrote", name, len(text), "bytes")

write("index.html", build_home())
write("lectures.html", build_lectures())
write("audio.html", build_audio())
write("publications.html", build_publications())
write("contact.html", build_contact())

# ---------------------------------------------------------------- sitemap + robots
import datetime
today = datetime.date.today().isoformat()
urls = [("", "1.0"), ("lectures.html", "0.9"), ("publications.html", "0.9"), ("audio.html", "0.8"), ("contact.html", "0.6")]
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for path, prio in urls:
    sm.append(f"  <url><loc>{BASE}{path}</loc><lastmod>{today}</lastmod><priority>{prio}</priority></url>")
sm.append("</urlset>")
write("sitemap.xml", "\n".join(sm) + "\n")

write("robots.txt", f"""User-agent: *
Allow: /

Sitemap: {BASE}sitemap.xml
""")
