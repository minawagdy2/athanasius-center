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


/* ---------------- لمعة الكروت عند أول ظهور (موبايل) ---------------- */
function shineCards(){
  const cards = document.querySelectorAll('.card.has-bg:not(.seen)');
  if (!cards.length) return;
  if (!('IntersectionObserver' in window) || reduce){
    cards.forEach(c => c.classList.add('seen'));
    return;
  }
  const so = new IntersectionObserver(es => {
    es.forEach(en => {
      if (en.isIntersecting){ en.target.classList.add('seen'); so.unobserve(en.target); }
    });
  }, { threshold: 0.45 });
  cards.forEach(c => so.observe(c));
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
  shineCards();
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

/* =====================================================================
   مشغّل صوت واحد لكل الصفحة، وعارض PDF جوه الصفحة.
   ===================================================================== */

/* ---------------- audio player ---------------- */
const audio = new Audio();
audio.preload = 'metadata';
let currentCard = null;
let rate = 1;

const RATES = [1, 1.25, 1.5, 2];
const rateLabel = r => (r === 1 ? '1×' : String(r).replace('.', '٫') + '×');

function fmt(sec){
  if (!isFinite(sec) || sec < 0) sec = 0;
  const m = Math.floor(sec / 60), s = Math.floor(sec % 60);
  return ar(m) + ':' + ar(String(s).padStart(2, '0'));
}

function setIcon(card, playing){
  const b = card.querySelector('.pp');
  b.innerHTML = playing
    ? '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 5h4v14H7zM13 5h4v14h-4z"/></svg>'
    : '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>';
  b.setAttribute('aria-label', playing ? 'إيقاف مؤقت' : 'تشغيل');
  card.classList.toggle('playing', playing);
}

function updateTime(card){
  const r = card.querySelector('input[type=range]');
  const t = card.querySelector('.ptime');
  const d = isFinite(audio.duration) ? audio.duration : 0;
  if (r){
    r.max = d || 0;
    if (document.activeElement !== r) r.value = audio.currentTime || 0;
    r.style.setProperty('--p', (d ? (100 * (audio.currentTime || 0) / d) : 0) + '%');
  }
  if (t){ const cur = t.querySelector('.cur'), tot = t.querySelector('.tot');
    if (cur) cur.textContent = fmt(audio.currentTime);
    if (tot) tot.textContent = fmt(d);
    else t.textContent = fmt(audio.currentTime) + ' / ' + fmt(d); }
}

function playCard(card){
  const src = card.dataset.src;
  if (!src) return;
  if (currentCard === card){
    if (audio.paused){ audio.play().catch(()=>{}); setIcon(card, true); }
    else { audio.pause(); setIcon(card, false); }
    return;
  }
  if (currentCard){ setIcon(currentCard, false); }
  currentCard = card;
  audio.src = src;
  audio.playbackRate = rate;
  audio.play().catch(()=>{});
  setIcon(card, true);
  updateTime(card);
  if ('mediaSession' in navigator){
    const title = card.querySelector('.card-title')?.textContent || '';
    const artist = card.querySelector('.card-meta')?.textContent || 'مركز القديس البابا اثناسيوس الرسولي';
    navigator.mediaSession.metadata = new MediaMetadata({
      title, artist, album: 'محاضرات المركز',
      artwork: [{ src: 'logo.png', sizes: '512x512', type: 'image/png' }]
    });
    navigator.mediaSession.setActionHandler('play', () => { audio.play(); setIcon(card, true); });
    navigator.mediaSession.setActionHandler('pause', () => { audio.pause(); setIcon(card, false); });
    navigator.mediaSession.setActionHandler('seekbackward', () => { audio.currentTime = Math.max(0, audio.currentTime - 15); });
    navigator.mediaSession.setActionHandler('seekforward', () => { audio.currentTime = Math.min(audio.duration || 0, audio.currentTime + 30); });
    navigator.mediaSession.setActionHandler('seekto', e => { if (e.seekTime != null) audio.currentTime = e.seekTime; });
  }
}

document.addEventListener('click', e => {
  const pp = e.target.closest('.pp');
  if (pp){ e.preventDefault(); playCard(pp.closest('.audio-card')); return; }
  const rt = e.target.closest('.prate');
  if (rt){
    e.preventDefault();
    const i = (RATES.indexOf(rate) + 1) % RATES.length;
    rate = RATES[i];
    audio.playbackRate = rate;
    document.querySelectorAll('.prate').forEach(b => { b.textContent = rateLabel(rate); });
    return;
  }
});

document.addEventListener('input', e => {
  const r = e.target.closest('.audio-card input[type=range]');
  if (!r) return;
  const card = r.closest('.audio-card');
  const d = audio.duration || 0;
  if (currentCard !== card) playCard(card);
  if (d) audio.currentTime = (r.value / r.max) * d;
  r.style.setProperty('--p', (100 * r.value / (r.max || 1)) + '%');
});

['loadedmetadata','durationchange','seeked','play','pause'].forEach(ev =>
  audio.addEventListener(ev, () => { if (currentCard) updateTime(currentCard); }));
audio.addEventListener('timeupdate', () => { if (currentCard) updateTime(currentCard); });
audio.addEventListener('ended', () => { if (currentCard){ setIcon(currentCard, false); updateTime(currentCard); } });

/* ---------------- pdf viewer ---------------- */
let pdfjsReady = null;
function loadPdfjs(){
  if (pdfjsReady) return pdfjsReady;
  pdfjsReady = new Promise((res, rej) => {
    const s = document.createElement('script');
    s.src = 'https://unpkg.com/pdfjs-dist@3.11.174/build/pdf.min.js';
    s.onload = () => {
      window.pdfjsLib.GlobalWorkerOptions.workerSrc =
        'https://unpkg.com/pdfjs-dist@3.11.174/build/pdf.worker.min.js';
      res(window.pdfjsLib);
    };
    s.onerror = rej;
    document.head.appendChild(s);
  });
  return pdfjsReady;
}

const ov = document.getElementById('pdfOv');
const stage = document.getElementById('pdfStage');
const canvas = document.getElementById('pdfCanvas');
const cnt = document.getElementById('pdfCount');
const pdfTitle = document.getElementById('pdfTitle');
const pdfDl = document.getElementById('pdfDl');
let pdfDoc = null, pdfPage = 1, pdfScale = 1.15, pdfKey = '';
let imgMode = false, imgDir = '', imgCount = 0, imgZoom = 1;

function pdfStore(key, page){ try{ localStorage.setItem('pdf:' + key, page); }catch(e){} }
function pdfLoad(key){ try{ return +localStorage.getItem('pdf:' + key) || 1; }catch(e){ return 1; } }

async function pdfRender(){
  if (!pdfDoc) return;
  const page = await pdfDoc.getPage(pdfPage);
  const vp = page.getViewport({ scale: pdfScale * (window.devicePixelRatio > 1 ? Math.min(window.devicePixelRatio, 2) : 1) });
  canvas.width = vp.width; canvas.height = vp.height;
  canvas.style.width = (vp.width / (window.devicePixelRatio > 1 ? Math.min(window.devicePixelRatio, 2) : 1)) + 'px';
  await page.render({ canvasContext: canvas.getContext('2d'), viewport: vp }).promise;
  cnt.textContent = ar(pdfPage) + ' / ' + ar(pdfDoc.numPages);
  pdfStore(pdfKey, pdfPage);
}

async function openPdf(url, title){
  if (!ov) return;
  ov.classList.remove('hidden');
  document.body.style.overflow = 'hidden';
  pdfKey = url;
  pdfTitle.textContent = title || '';
  pdfDl.href = url;
  cnt.textContent = '…';
  stage.querySelector('.pdf-loading')?.remove();
  canvas.style.display = 'none';
  const note = document.createElement('div');
  note.className = 'pdf-loading';
  note.textContent = 'بيتفتح…';
  stage.appendChild(note);
  try{
    const lib = await loadPdfjs();
    pdfDoc = await lib.getDocument({
      url,
      cMapUrl: 'https://unpkg.com/pdfjs-dist@3.11.174/cmaps/',
      cMapPacked: true,
      standardFontDataUrl: 'https://unpkg.com/pdfjs-dist@3.11.174/standard_fonts/'
    }).promise;
    pdfPage = Math.min(Math.max(1, pdfLoad(url)), pdfDoc.numPages);
    note.remove();
    canvas.style.display = 'block';
    await pdfRender();
    stage.scrollTop = 0;
  }catch(err){
    note.textContent = 'الملف مش راضي يتفتح. جرّب تنزّله.';
  }
}

function showImg(){
  let img = document.getElementById('pdfImg');
  if (!img){ img = document.createElement('img'); img.id = 'pdfImg'; img.alt = ''; stage.appendChild(img); }
  img.style.display = 'block';
  img.style.width = (imgZoom * 100) + '%';
  img.style.maxWidth = 'none';
  img.src = imgDir + pdfPage + '.jpg';
  cnt.textContent = ar(pdfPage) + ' / ' + ar(imgCount);
  pdfStore(imgDir, pdfPage);
  stage.scrollTop = 0;
}

function openImg(dir, count, title, dl){
  if (!ov) return;
  ov.classList.remove('hidden');
  document.body.style.overflow = 'hidden';
  imgMode = true; imgDir = dir; imgCount = count; imgZoom = 1;
  pdfDoc = null;
  pdfTitle.textContent = title || '';
  pdfDl.href = dl || '#';
  canvas.style.display = 'none';
  stage.querySelector('.pdf-loading')?.remove();
  pdfPage = Math.min(Math.max(1, pdfLoad(dir)), count);
  showImg();
}

function closePdf(){
  if (!ov) return;
  ov.classList.add('hidden');
  document.body.style.overflow = '';
  pdfDoc = null;
  imgMode = false;
  const im = document.getElementById('pdfImg'); if (im) im.style.display = 'none';
}

document.addEventListener('click', e => {
  const openImgEl = e.target.closest('[data-pdf-img]');
  if (openImgEl){
    if (e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault();
    openImg(openImgEl.dataset.pdfImg, +openImgEl.dataset.pages || 1,
            openImgEl.dataset.title || openImgEl.textContent.trim(), openImgEl.dataset.pdf || '');
    return;
  }
  const open = e.target.closest('[data-pdf]');
  if (open){
    if (e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault();
    openPdf(open.dataset.pdf, open.dataset.title || open.textContent.trim());
    return;
  }
  if (e.target.closest('#pdfClose')) { e.preventDefault(); closePdf(); return; }
  if (e.target.closest('[data-pdf-next]')) { e.preventDefault(); if (imgMode){ if (pdfPage < imgCount){ pdfPage++; showImg(); } } else if (pdfDoc && pdfPage < pdfDoc.numPages){ pdfPage++; pdfRender(); stage.scrollTop = 0; } return; }
  if (e.target.closest('[data-pdf-prev]')) { e.preventDefault(); if (imgMode){ if (pdfPage > 1){ pdfPage--; showImg(); } } else if (pdfDoc && pdfPage > 1){ pdfPage--; pdfRender(); stage.scrollTop = 0; } return; }
  if (e.target.closest('[data-pdf-zoom-in]')) { e.preventDefault(); if (imgMode){ imgZoom = Math.min(3, imgZoom + .2); showImg(); } else { pdfScale = Math.min(3, pdfScale + .2); pdfRender(); } return; }
  if (e.target.closest('[data-pdf-zoom-out]')) { e.preventDefault(); if (imgMode){ imgZoom = Math.max(.5, imgZoom - .2); showImg(); } else { pdfScale = Math.max(.5, pdfScale - .2); pdfRender(); } return; }
});

document.addEventListener('keydown', e => {
  if (!ov || ov.classList.contains('hidden')) return;
  if (e.key === 'Escape') closePdf();
  if (e.key === 'ArrowLeft'){ if (imgMode && pdfPage < imgCount){ pdfPage++; showImg(); } else if (pdfDoc && pdfPage < pdfDoc.numPages){ pdfPage++; pdfRender(); } }
  if (e.key === 'ArrowRight'){ if (imgMode && pdfPage > 1){ pdfPage--; showImg(); } else if (pdfDoc && pdfPage > 1){ pdfPage--; pdfRender(); } }
});

/* ---------------- 3D books on the featured shelf ---------------- */
document.addEventListener('click', e => {
  const b = e.target.closest('.bk-btn');
  if (!b) return;
  const art = b.closest('.bk');
  if (!art) return;
  const on = art.classList.toggle('turned');
  b.setAttribute('aria-pressed', String(on));
});

/* ---------------- section filters (publications + audio) ---------------- */
document.querySelectorAll('.sec-chips').forEach(bar => {
  const grid = (bar.closest('.section-block') || document).querySelector('.grid');
  if (!grid) return;
  bar.addEventListener('click', e => {
    const b = e.target.closest('.chip');
    if (!b) return;
    [...bar.querySelectorAll('.chip')].forEach(c => c.setAttribute('aria-pressed', String(c === b)));
    const sec = b.dataset.sec;
    const shelf = document.getElementById('shelf');
    if (shelf) shelf.hidden = sec !== 'all';
    grid.querySelectorAll('[data-section]').forEach(card => {
      card.hidden = sec !== 'all' && card.dataset.section !== sec;
    });
    staggerCards(grid);
  });
});
