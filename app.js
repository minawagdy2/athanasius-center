/* =====================================================================
   بيانات المحاضرات والإصدارات + عرض الصفحة
   كل البيانات هنا حقيقية من قناة المركز على يوتيوب.
   الإصدارات (PDF) لسه موصلة: تتضاف في PUBLISHING تحت وتظهر لوحدها.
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

/* ---------------- الإصدارات (PDF) ----------------
   كل الإصدارات بتتقرا من ملف publications.json في نفس المجلد.
   شكل الملف:
   {
     "items": [
       {
         "title": "اسم الإصدار",            // مطلوب
         "file":  "publications/name.pdf",  // مطلوب، مسار الـPDF في الموقع
         "author": "المؤلف أو المحاضر",      // اختياري
         "date": "2026-11-01",              // اختياري، تاريخ الإصدار
         "pages": 48,                        // اختياري
         "size_mb": 3.4,                     // اختياري
         "category": "كتاب",                 // اختياري
         "desc": "وصف قصير"                  // اختياري
       }
     ]
   }
   ------------------------------------------------------------------ */

let PUBLISHING = [];

/* ---------------- helpers ---------------- */
const AR_DIGITS = ['٠','١','٢','٣','٤','٥','٦','٧','٨','٩'];
const ar = n => String(n).replace(/[0-9]/g, d => AR_DIGITS[+d]);

function fmtDur(secs){
  const m = Math.round(secs / 60);
  const h = Math.floor(m / 60);
  const mm = m % 60;
  if (h) return ar(h) + ':' + String(mm).padStart(2, '0') + ' س';
  return ar(m) + ' دقيقة';
}
function fmtClock(secs){
  const m = Math.floor(secs / 60), s = secs % 60;
  return ar(m) + ':' + ar(String(s).padStart(2, '0'));
}
const thumb = id => `https://i.ytimg.com/vi/${id}/hqdefault.jpg`;

/* ---------------- stats ---------------- */
const totalSecs = LECTURES.reduce((a, l) => a + l.secs, 0);
const seriesCount = new Set(LECTURES.map(l => l.series)).size;
document.getElementById('statLectures').textContent = ar(LECTURES.length);
document.getElementById('statSeries').textContent = ar(seriesCount);
const totalH = Math.floor(totalSecs / 3600), totalM = Math.round((totalSecs % 3600) / 60);
document.getElementById('statHours').textContent = ar(totalH) + ':' + ar(String(totalM).padStart(2, '0'));
document.getElementById('statPubs').textContent = ar(0);

/* ---------------- filters ---------------- */
const filtersEl = document.getElementById('filters');
const chips = [{ key: 'all', label: 'الكل' }].concat(
  Object.keys(SERIES).filter(k => LECTURES.some(l => l.series === k))
    .map(k => ({ key: k, label: SERIES[k].short }))
);
filtersEl.innerHTML = chips.map((c, i) =>
  `<button class="chip" type="button" data-key="${c.key}" aria-pressed="${i === 0}">${c.label}</button>`
).join('');

/* ---------------- lecture cards ---------------- */
const gridEl = document.getElementById('lectureGrid');
const emptyEl = document.getElementById('lectureEmpty');
const qEl = document.getElementById('q');
let activeSeries = 'all';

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

function render(){
  const q = qEl.value.trim();
  const list = sorted.filter(l =>
    (activeSeries === 'all' || l.series === activeSeries) &&
    (!q || (l.title + ' ' + l.speaker + ' ' + SERIES[l.series].name).includes(q))
  );
  gridEl.innerHTML = list.map(cardHTML).join('');
  emptyEl.classList.toggle('hidden', list.length > 0);
}

filtersEl.addEventListener('click', e => {
  const b = e.target.closest('.chip');
  if (!b) return;
  activeSeries = b.dataset.key;
  [...filtersEl.children].forEach(c => c.setAttribute('aria-pressed', String(c === b)));
  render();
});
qEl.addEventListener('input', render);
render();

/* ---------------- publications ---------------- */
function pubCard(p){
  const meta = [p.author, p.pages ? ar(p.pages) + ' صفحة' : '', p.size_mb ? ar(p.size_mb) + ' ميجا' : '']
    .filter(Boolean).join(' · ');
  return `<a class="card pub" href="${p.file}" target="_blank" rel="noopener">
    <span class="card-body">
      <span class="card-series">${p.category || 'إصدار'}</span>
      <span class="card-title">${p.title}</span>
      ${p.desc ? `<span class="pub-desc">${p.desc}</span>` : ''}
      <span class="card-meta">${meta ? `<span>${meta}</span>` : ''}</span>
    </span>
  </a>`;
}

async function loadPublications(){
  try{
    const res = await fetch('publications.json', { cache: 'no-store' });
    if (!res.ok) return;
    const data = await res.json();
    PUBLISHING = (data.items || []).filter(p => p && p.title && p.file);
  }catch(e){ PUBLISHING = []; }

  const n = PUBLISHING.length;
  document.getElementById('statPubs').textContent = ar(n);
  document.getElementById('pubEmpty').classList.toggle('hidden', n > 0);
  const pg = document.getElementById('pubGrid');
  pg.classList.toggle('hidden', n === 0);
  if (n) pg.innerHTML = PUBLISHING.map(pubCard).join('');
}
loadPublications();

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
  if (c) openPlayer(c.dataset.id);
});
document.getElementById('modalClose').addEventListener('click', closePlayer);
modal.addEventListener('click', e => { if (e.target === modal) closePlayer(); });
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && !modal.classList.contains('hidden')) closePlayer();
});
