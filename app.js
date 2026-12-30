/* =====================================================================
   بيانات المحاضرات + التبويبات والحركة
   كل بيانات المحاضرات هنا حقيقية من قناة المركز على يوتيوب.
   الإصدارات بتتقرا من publications.json، والصوتيات من audio.json.
   ===================================================================== */

const SERIES = {
  basic: { name: 'أساسيات الإيمان المسيحي', short: 'Basic', order: 1 },
  bida:  { name: 'بدع حديثة', short: 'بدع حديثة', order: 2 },
  event: { name: 'مناسبات المركز', short: 'مناسبات', order: 3 }
};

const LECTURES = [
  { id: 'KtRAymWf-us', series: 'basic', no: 1, title: 'مصادر الإيمان المسيحي',            speaker: 'ميصائيل ميخائيل', secs: 2096 },
  { id: '1THSr12X9aE', series: 'basic', no: 2, title: 'صحة الكتاب المقدس',                  speaker: 'مينا وجدي',       secs: 1814 },
  { id: 'hj4sA0IPIsw', series: 'basic', no: 3, title: 'الثالوث (١)',                       speaker: 'أندرو وجدي',      secs: 3065 },
  { id: 'Io19CxA-5JE', series: 'basic', no: 4, title: 'الثالوث (٢)',                       speaker: 'مينا مختار',      secs: 1938 },
  { id: 'V_NBuDCwBR4', series: 'basic', no: 5, title: 'وجود الله والخليقة والسقوط',        speaker: 'مينا وجدي',       secs: 1541 },
  { id: '0nnEJP2IgBg', series: 'basic', no: 6, title: 'طبيعة المسيح',                      speaker: 'ميصائيل ميخائيل', secs: 1423 },
  { id: '4cjijOIZLHQ', series: 'basic', no: 7, title: 'التجسد والصلب والفداء',             speaker: 'مينا وجدي',       secs: 1465 },
  { id: '2h3QJWDA0mM', series: 'basic', no: 8, title: 'مقدمات في اللاهوت الروحي',          speaker: 'أبانوب ميلاد',    secs: 2423 },
  { id: 'rS92e5Wk7TQ', series: 'bida',  no: 1, title: 'مقدمة في البدع الحديثة',            speaker: 'مينا مختار',      secs: 3267 },
  { id: 'gtIxx_ZDc0I', series: 'event', no: 1, title: 'كلمة الأنبا بافلي في حفل التخرج ٢٠٢٦', speaker: 'الأنبا بافلي',  secs: 1003 }
];

/* الإصدارات (PDF): كلها في publications.json، والملفات في مجلد publications/.
   شكل العنصر:
   { "title": "...", "file": "publications/x.pdf", "author": "...", "date": "2026-11-01",
     "pages": 48, "size_mb": 3.4, "category": "كتاب", "desc": "..." }
   المطلوب: title و file. الباقي اختياري. */

/* الصوتيات: audio.json، والملفات في مجلد audio/.
   شكل العنصر:
   { "title": "...", "file": "audio/x.mp3", "speaker": "...", "date": "2026-11-01",
     "secs": 2430, "desc": "..." }  */

/* ---------------- helpers ---------------- */
const AR = ['٠','١','٢','٣','٤','٥','٦','٧','٨','٩'];
const ar = n => String(n).replace(/[0-9]/g, d => AR[+d]);
const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const arDec = s => ar(String(s)).replace(/\./g, '٫');
/* حجم الملف بالحروف العربية، عشان مايتقلبش في الاتجاه من اليمين للشمال */
function arSize(raw){
  if (!raw) return '';
  const m = String(raw).match(/([\d.]+)\s*(B|KB|MB|GB)?/i);
  if (!m) return '';
  const n = parseFloat(m[1]);
  const unit = (m[2] || 'KB').toUpperCase();
  const names = { B: 'بايت', KB: 'كيلوبايت', MB: 'ميجابايت', GB: 'جيجابايت' };
  const txt = n >= 100 ? String(Math.round(n)) : n.toFixed(1).replace(/\.0$/, '');
  return `${arDec(txt)} ${names[unit] || ''}`.trim();
}

function fmtDur(secs){
  const m = Math.round(secs / 60), h = Math.floor(m / 60), mm = m % 60;
  return h ? ar(h) + ':' + ar(String(mm).padStart(2,'0')) + ' س' : ar(m) + ' دقيقة';
}
function fmtClock(secs){
  const m = Math.floor(secs / 60), s = secs % 60;
  return ar(m) + ':' + ar(String(s).padStart(2,'0'));
}
const thumb = id => `https://i.ytimg.com/vi/${id}/hqdefault.jpg`;

/* ---------------- tabs ---------------- */
const TABS = ['about','lectures','audio','publications','contact'];
const pill = document.getElementById('tabPill');
const tabbar = document.querySelector('.tabbar');

function movePill(btn){
  if (!btn) return;
  const r = btn.getBoundingClientRect(), p = tabbar.getBoundingClientRect();
  pill.style.width = r.width + 'px';
  pill.style.transform = `translateX(${r.left - p.left - 4}px)`;
}

function showTab(name, push){
  if (!TABS.includes(name)) name = 'about';
  TABS.forEach(t => {
    const btn = document.getElementById('tb-' + t);
    const panel = document.getElementById('tab-' + t);
    const on = t === name;
    btn.setAttribute('aria-selected', String(on));
    panel.hidden = !on;
    if (on){
      panel.classList.remove('entering');
      void panel.offsetWidth;
      panel.classList.add('entering');
      requestAnimationFrame(() => staggerCards(panel));
    }
  });
  movePill(document.getElementById('tb-' + name));
  if (push) history.replaceState(null, '', '#' + name);
  window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' });
  const active = document.getElementById('tb-' + name);
  if (active.scrollIntoView && tabbar.scrollWidth > tabbar.clientWidth){
    active.scrollIntoView({ inline: 'center', block: 'nearest', behavior: 'smooth' });
  }
  observeReveals();
}

document.querySelectorAll('[data-tab]').forEach(el => {
  el.addEventListener('click', e => {
    e.preventDefault();
    showTab(el.dataset.tab, true);
  });
});

/* keyboard: arrows move between tabs */
document.querySelectorAll('.tab').forEach(btn => {
  btn.addEventListener('keydown', e => {
    const i = TABS.indexOf(btn.dataset.tab);
    let j = null;
    if (e.key === 'ArrowLeft') j = (i + 1) % TABS.length;
    if (e.key === 'ArrowRight') j = (i - 1 + TABS.length) % TABS.length;
    if (j === null) return;
    e.preventDefault();
    document.getElementById('tb-' + TABS[j]).focus();
    showTab(TABS[j], true);
  });
});

/* ---------------- reveal on scroll ---------------- */
let io;
function observeReveals(){
  if (!('IntersectionObserver' in window) || reduce){
    document.querySelectorAll('.reveal').forEach(el => el.classList.add('shown'));
    return;
  }
  if (!io){
    io = new IntersectionObserver(entries => {
      entries.forEach(en => {
        if (en.isIntersecting){ en.target.classList.add('shown'); io.unobserve(en.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
  }
  document.querySelectorAll('.reveal:not(.shown)').forEach(el => io.observe(el));
}

function staggerCards(root){
  const cards = (root || document).querySelectorAll('.card:not(.in)');
  cards.forEach((c, i) => { c.style.setProperty('--i', Math.min(i, 8)); c.classList.add('in'); });
}

/* ---------------- counters ---------------- */
function animateCount(el, to, isHours){
  if (reduce){ el.textContent = isHours ? hoursText(to) : ar(to); return; }
  const dur = 900, t0 = performance.now();
  (function step(t){
    const p = Math.min(1, (t - t0) / dur);
    const eased = 1 - Math.pow(1 - p, 3);
    el.textContent = isHours ? hoursText(to * eased) : ar(Math.round(to * eased));
    if (p < 1) requestAnimationFrame(step);
  })(t0);
}
function hoursText(totalSecs){
  const h = Math.floor(totalSecs / 3600), m = Math.round((totalSecs % 3600) / 60);
  return ar(h) + ':' + ar(String(m).padStart(2,'0'));
}

const totalSecs = LECTURES.reduce((a, l) => a + l.secs, 0);
let counted = false;
function runCounters(){
  if (counted) return;
  counted = true;
  const s = document.getElementById('stats');
  if (!s) return;
  const go = () => {
    s.querySelectorAll('[data-count]').forEach(b => animateCount(b, +b.dataset.count, false));
    const hb = s.querySelector('[data-hours]');
    if (hb) animateCount(hb, totalSecs, true);
  };
  if ('IntersectionObserver' in window && !reduce){
    const o = new IntersectionObserver(es => {
      if (es.some(e => e.isIntersecting)){ go(); o.disconnect(); }
    }, { threshold: 0.3 });
    o.observe(s);
  } else go();
}

/* ---------------- parallax on the icon ---------------- */
const heroLogo = document.getElementById('heroLogo');
if (heroLogo && !reduce){
  let ticking = false;
  window.addEventListener('scroll', () => {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(() => {
      const y = Math.min(window.scrollY, 600);
      heroLogo.style.transform = `translateY(${y * 0.07}px) scale(${1 - y * 0.00004})`;
      ticking = false;
    });
  }, { passive: true });
}

/* ---------------- filters + lecture cards ---------------- */
const filtersEl = document.getElementById('filters');
const gridEl = document.getElementById('lectureGrid');
const emptyEl = document.getElementById('lectureEmpty');
const qEl = document.getElementById('q');
let activeSeries = 'all';

const chips = [{ key: 'all', label: 'الكل' }].concat(
  Object.keys(SERIES).filter(k => LECTURES.some(l => l.series === k))
    .map(k => ({ key: k, label: SERIES[k].short }))
);
filtersEl.innerHTML = chips.map((c, i) =>
  `<button class="chip" type="button" data-key="${c.key}" aria-pressed="${i === 0}">${c.label}</button>`
).join('');

const sorted = LECTURES.slice().sort((a, b) =>
  (SERIES[a.series].order - SERIES[b.series].order) || (a.no - b.no));

function cardHTML(l){
  const s = SERIES[l.series];
  return `<button class="card" type="button" data-id="${l.id}" aria-label="${l.title}">
    <span class="thumb">
      <img src="${thumb(l.id)}" alt="" loading="lazy">
      <span class="play"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg></span>
      <span class="dur">${fmtClock(l.secs)}</span>
    </span>
    <span class="card-body">
      <span class="card-series">${s.name}${l.series === 'basic' ? ' · المحاضرة ' + ar(l.no) : ''}</span>
      <span class="card-title">${l.title}</span>
      <span class="card-meta"><span>${l.speaker}</span><span class="dot"></span><span>${fmtDur(l.secs)}</span></span>
    </span>
  </button>`;
}

function renderLectures(){
  const q = qEl.value.trim();
  const list = sorted.filter(l =>
    (activeSeries === 'all' || l.series === activeSeries) &&
    (!q || (l.title + ' ' + l.speaker + ' ' + SERIES[l.series].name).includes(q))
  );
  gridEl.innerHTML = list.map(cardHTML).join('');
  emptyEl.classList.toggle('hidden', list.length > 0);
  staggerCards(gridEl);
}

filtersEl.addEventListener('click', e => {
  const b = e.target.closest('.chip');
  if (!b) return;
  activeSeries = b.dataset.key;
  [...filtersEl.children].forEach(c => c.setAttribute('aria-pressed', String(c === b)));
  renderLectures();
});
qEl.addEventListener('input', renderLectures);
renderLectures();

/* ---------------- publications + audio from JSON ---------------- */
function pubCard(p){
  const href = p.file || p.post || '#';
  const meta = [p.author || '', arSize(p.size)].filter(Boolean).join(' · ');
  const tag = p.file ? 'تحميل PDF' : 'على التليجرام';
  return `<a class="card pub in" href="${href}" target="_blank" rel="noopener">
    <span class="card-body">
      <span class="card-series">${p.category || 'إصدار'}</span>
      <span class="card-title">${p.title}</span>
      ${p.desc ? `<span class="pub-desc">${p.desc}</span>` : ''}
      <span class="card-meta">${meta ? `<span>${meta}</span>` : ''}</span>
      <span class="card-tag${p.file ? ' live' : ''}">${tag}</span>
    </span>
  </a>`;
}
function audioCard(a){
  const href = a.file || a.post || '#';
  const meta = [a.speaker || '', a.secs ? fmtDur(a.secs) : ''].filter(Boolean).join(' · ');
  const body = a.file
    ? `<audio controls preload="none" src="${a.file}"></audio>`
    : `<span class="card-tag">اسمعها على التليجرام</span>`;
  return `<a class="card audio-card in" href="${href}" target="_blank" rel="noopener">
    <span class="card-body">
      <span class="card-series">${a.series || 'محاضرة صوتية'}</span>
      <span class="card-title">${a.title}</span>
      ${a.desc ? `<span class="pub-desc">${a.desc}</span>` : ''}
      <span class="card-meta">${meta ? `<span>${meta}</span>` : ''}</span>
      ${body}
    </span>
  </a>`;
}

async function loadJSON(path){
  try{
    const r = await fetch(path, { cache: 'no-store' });
    if (!r.ok) return [];
    const d = await r.json();
    return (d.items || []).filter(Boolean);
  }catch(e){ return []; }
}

(async function loadContent(){
  const pubs = (await loadJSON('publications.json')).filter(p => p.title && (p.file || p.post));
  const auds = (await loadJSON('audio.json')).filter(a => a.title && (a.file || a.post));

  const sp = document.getElementById('statPubs');
  if (sp){ sp.dataset.count = pubs.length; sp.textContent = ar(pubs.length); }
  document.getElementById('pubEmpty').classList.toggle('hidden', pubs.length > 0);
  const pg = document.getElementById('pubGrid');
  pg.classList.toggle('hidden', pubs.length === 0);
  if (pubs.length) pg.innerHTML = pubs.map(pubCard).join('');

  document.getElementById('audioEmpty').classList.toggle('hidden', auds.length > 0);
  const ag = document.getElementById('audioGrid');
  if (auds.length) ag.innerHTML = auds.map(audioCard).join('');
})();

/* ---------------- player modal ---------------- */
const modal = document.getElementById('modal');
const player = document.getElementById('player');
const mTitle = document.getElementById('modalTitle');
const mSub = document.getElementById('modalSub');
const mLink = document.getElementById('modalLink');

function openPlayer(id){
  const l = LECTURES.find(x => x.id === id);
  if (!l) return;
  player.innerHTML = `<iframe src="https://www.youtube-nocookie.com/embed/${id}?autoplay=1&rel=0"
    title="${l.title}" allow="accelerometer;autoplay;clipboard-write;encrypted-media;gyroscope;picture-in-picture"
    allowfullscreen></iframe>`;
  mTitle.textContent = l.title;
  mSub.textContent = l.speaker + ' · ' + SERIES[l.series].name;
  mLink.href = 'https://www.youtube.com/watch?v=' + id;
  modal.classList.remove('hidden');
  document.body.style.overflow = 'hidden';
  document.getElementById('modalClose').focus();
}
function closePlayer(){
  modal.classList.add('hidden');
  player.innerHTML = '';
  document.body.style.overflow = '';
}
gridEl.addEventListener('click', e => {
  const c = e.target.closest('.card');
  if (c && c.dataset.id) openPlayer(c.dataset.id);
});
document.getElementById('modalClose').addEventListener('click', closePlayer);
modal.addEventListener('click', e => { if (e.target === modal) closePlayer(); });
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && !modal.classList.contains('hidden')) closePlayer();
});

/* ---------------- boot ---------------- */
showTab((location.hash || '#about').slice(1), false);
window.addEventListener('resize', () => movePill(document.querySelector('.tab[aria-selected="true"]')));
window.addEventListener('load', () => movePill(document.querySelector('.tab[aria-selected="true"]')));
observeReveals();
runCounters();
