/* =====================================================================
   الحركة والتفاعل. المحتوى نفسه مكتوب في HTML جاهز،
   فالصفحة بتتقرأ كاملة من غير جافاسكريبت.
   ===================================================================== */

const AR = ['٠','١','٢','٣','٤','٥','٦','٧','٨','٩'];
const ar = n => String(n).replace(/[0-9]/g, d => AR[+d]);
const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

/* روابط التبويبات القديمة (#audio …) تتحول للصفحة الحقيقية */
const HASH = {
  about: 'index.html', lectures: 'lectures.html', audio: 'audio.html',
  publications: 'publications.html', contact: 'contact.html'
};
if (location.hash) {
  const k = location.hash.slice(1).split('?')[0];
  if (HASH[k]) location.replace(HASH[k]);
}

/* ---------------- reveal on scroll ---------------- */
let io;
function observeReveals(){
  if (!('IntersectionObserver' in window) || reduce){
    document.querySelectorAll('.reveal').forEach(el => el.classList.add('shown'));
    document.querySelectorAll('.card').forEach(c => c.classList.add('in'));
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
  (root || document).querySelectorAll('.card:not(.in)').forEach((c, i) => {
    c.style.setProperty('--i', Math.min(i, 8));
    c.classList.add('in');
  });
}

/* ---------------- counters ---------------- */
function hoursText(totalSecs){
  const h = Math.floor(totalSecs / 3600), m = Math.round((totalSecs % 3600) / 60);
  return ar(h) + ':' + ar(String(m).padStart(2, '0'));
}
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
let counted = false;
function runCounters(){
  if (counted) return;
  counted = true;
  const s = document.getElementById('stats');
  if (!s) return;
  const go = () => {
    s.querySelectorAll('[data-count]').forEach(b => animateCount(b, +b.dataset.count, false));
    const hb = s.querySelector('[data-hours]');
    if (hb) animateCount(hb, +hb.dataset.hours, true);
  };
  if ('IntersectionObserver' in window && !reduce){
    const o = new IntersectionObserver(es => {
      if (es.some(e => e.isIntersecting)){ go(); o.disconnect(); }
    }, { threshold: 0.3 });
    o.observe(s);
  } else go();
}

/* ---------------- filters + search on the lectures page ---------------- */
const gridEl = document.getElementById('lectureGrid');
const filtersEl = document.getElementById('filters');
const emptyEl = document.getElementById('lectureEmpty');
const qEl = document.getElementById('q');
let activeSeries = 'all';

function cards(){
  return gridEl ? [...gridEl.querySelectorAll('.card')] : [];
}
function applyFilters(){
  if (!gridEl) return;
  const q = qEl ? qEl.value.trim() : '';
  let shown = 0;
  cards().forEach(c => {
    const okSeries = activeSeries === 'all' || c.dataset.series === activeSeries;
    const okText = !q || c.textContent.includes(q);
    const on = okSeries && okText;
    c.hidden = !on;
    if (on) shown++;
  });
  if (emptyEl) emptyEl.classList.toggle('hidden', shown > 0);
}
if (filtersEl){
  filtersEl.addEventListener('click', e => {
    const b = e.target.closest('.chip');
    if (!b) return;
    activeSeries = b.dataset.key;
    [...filtersEl.children].forEach(c => c.setAttribute('aria-pressed', String(c === b)));
    applyFilters();
  });
}
if (qEl) qEl.addEventListener('input', applyFilters);
applyFilters();

/* ---------------- player modal ---------------- */
const modal = document.getElementById('modal');
const player = document.getElementById('player');
const mTitle = document.getElementById('modalTitle');
const mSub = document.getElementById('modalSub');
const mLink = document.getElementById('modalLink');

function openPlayer(card){
  if (!modal || !player) return true;
  const id = card.dataset.id;
  if (!id) return true;
  player.innerHTML = `<iframe src="https://www.youtube-nocookie.com/embed/${id}?autoplay=1&rel=0"
    title="${card.querySelector('.card-title').textContent}"
    allow="accelerometer;autoplay;clipboard-write;encrypted-media;gyroscope;picture-in-picture"
    allowfullscreen></iframe>`;
  mTitle.textContent = card.querySelector('.card-title').textContent;
  mSub.textContent = (card.querySelector('.card-meta') || {}).textContent || '';
  mLink.href = 'https://www.youtube.com/watch?v=' + id;
  modal.classList.remove('hidden');
  document.body.style.overflow = 'hidden';
  document.getElementById('modalClose').focus();
  return false;
}
function closePlayer(){
  modal.classList.add('hidden');
  player.innerHTML = '';
  document.body.style.overflow = '';
}
if (gridEl){
  gridEl.addEventListener('click', e => {
    const c = e.target.closest('.card[data-id]');
    if (!c) return;
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
    e.preventDefault();
    openPlayer(c);
  });
}
if (modal){
  document.getElementById('modalClose').addEventListener('click', closePlayer);
  modal.addEventListener('click', e => { if (e.target === modal) closePlayer(); });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && !modal.classList.contains('hidden')) closePlayer();
  });
}

/* ---------------- boot ---------------- */
staggerCards(document);
observeReveals();
runCounters();
