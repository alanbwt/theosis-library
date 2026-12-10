// Theosis Library: home page search over every passage (sharded index in /data/search/).
// The index is built in a worker (js/search-worker.js, js/search-core.js) so the page stays smooth while it loads,
// English first: results appear as soon as the English index is ready and the original languages are merged in after.

const input = document.getElementById('v-search');
const resultsEl = document.getElementById('v-results');
const suggestEl = document.getElementById('v-suggest');
let questionMap = null;

fetch('/data/question-map.json').then(r => r.json()).then(d => { questionMap = d; }).catch(() => {});

function expand(q) {
  if (!questionMap) return q;
  const lower = q.toLowerCase();
  for (const qm of questionMap.questions) for (const p of qm.patterns) if (lower.includes(p)) return qm.search;
  return q;
}
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

// ---------------------------------------------------------------- the engine: a worker, or this thread if workers fail
let post = null, stage = 0, failed = false, seq = 0;
let want = null;      // the query waiting for an answer: { q, scroll }
let shown = null;     // what is on the page: { q, stage, touched }

function boot() {
  if (post || failed) return;
  const inThread = () => {
    post = () => {};   // queue nothing until the module is in
    import('/js/search-core.js').then(({ createEngine }) => {
      const engine = createEngine(s => onMessage({ type: 'stage', stage: s }));
      post = d => {
        if (d.type === 'start') engine.start().catch(() => onMessage({ type: 'error' }));
        else if (d.type === 'search') setTimeout(() => { try { onMessage(Object.assign({ type: 'result', id: d.id, q: d.q }, engine.search(d.q, d.limit))); } catch (e) { onMessage({ type: 'error' }); } }, 0);
      };
      post({ type: 'start' });
    }).catch(() => onMessage({ type: 'error' }));
  };
  try {
    const w = new Worker('/js/search-worker.js', { type: 'module' });
    let alive = false;
    w.onmessage = e => { alive = true; onMessage(e.data); };
    w.onerror = () => { if (!alive && !stage) { w.terminate(); post = null; inThread(); } else onMessage({ type: 'error' }); };   // no module workers here: same engine, this thread
    post = d => w.postMessage(d);
    post({ type: 'start' });
  } catch (e) { inThread(); }
}

function onMessage(d) {
  if (d.type === 'stage') {
    stage = d.stage;
    if (want) send();
    else if (stage === 2 && shown && shown.stage < 2 && !shown.touched) { want = { q: shown.q, scroll: false }; send(); }   // settle the list on the full index, unless it is being read
  } else if (d.type === 'result') {
    if (d.id !== seq || !want) return;                                        // an older question
    const waitForAll = d.stage < 2 && (!d.total || /[^\x00-\x7f]/.test(d.q));  // original-language words, or nothing in English yet: answer once everything is in
    if (waitForAll) return;
    const w = want; want = null;
    render(w.q, d.total, d.res);
    shown = { q: w.q, stage: d.stage, touched: false };
    if (w.scroll) resultsEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
  } else if (d.type === 'error') {
    failed = true; post = null; want = null;
    resultsEl.innerHTML = '<div class="v-wrap"><p class="v-small" style="text-align:center;padding:2rem 0">The search index could not be loaded. Check the connection and try again.</p></div>';
    resultsEl.hidden = false;
    setTimeout(() => { failed = false; stage = 0; }, 1500);                    // the next try starts again
  }
}
function send() { post({ type: 'search', id: ++seq, q: expand(want.q), limit: 60 }); }
function ask(q, scroll) {
  want = { q, scroll: !!scroll || !!(want && want.scroll) };
  boot();
  if (stage) send();
}

function render(q, total, res) {
  if (!res.length) {
    resultsEl.innerHTML = '<div class="v-wrap"><p class="v-small" style="text-align:center;padding:2rem 0">No passages found. Try another word, in English or the original language.</p></div>';
  } else {
    resultsEl.innerHTML = '<div class="v-wrap"><h2>' + total.toLocaleString('en-US') + (total === 1 ? ' passage' : ' passages') + ' for “' + esc(q) + '”' + (total > res.length ? ' <span class="v-small">(the best ' + res.length + ' shown; <a href="/library/?q=' + encodeURIComponent(q) + '">see all in the library</a>)</span>' : '') + '</h2><div class="v-res-grid">' +
      res.map(r => {
        const anchor = String(r.s).replace(/[.:]/g, '-').replace(/\s+/g, '-');
        const snip = (r.en || '').slice(0, 170) + ((r.en || '').length > 170 ? '…' : '');
        return '<a class="v-res" href="/library/' + r.tid + '#s' + esc(anchor) + '"><div class="v-res-q">' + esc(snip) + '</div><div class="v-res-m">' + esc(r.author) + ' · ' + esc(r.title) + ' · §' + esc(r.s) + '</div></a>';
      }).join('') + '</div></div>';
  }
  resultsEl.hidden = false;
}
// once the reader is in the results, the list is left alone
['pointerdown', 'keydown', 'touchstart'].forEach(t => resultsEl.addEventListener(t, () => { if (shown) shown.touched = true; }, { passive: true }));
window.addEventListener('scroll', () => { if (shown && resultsEl.getBoundingClientRect().top < window.innerHeight * 0.6) shown.touched = true; }, { passive: true });

let timer;
input.addEventListener('input', () => {
  const q = input.value.trim();
  clearTimeout(timer);
  if (q.length < 2) { resultsEl.hidden = true; want = null; shown = null; return; }
  timer = setTimeout(() => ask(q), 220);
});
// the index starts loading the moment the box is touched, not after the second letter
input.addEventListener('focus', boot);
input.addEventListener('pointerdown', boot);
input.addEventListener('focus', () => { if (!input.value) suggestEl.style.display = 'flex'; });
const box = input.closest('.v-hero-in') || document.body;
box.addEventListener('focusout', e => {
  const to = e.relatedTarget;
  if (!to || !(input.contains(to) || suggestEl.contains(to))) setTimeout(() => {
    if (!suggestEl.contains(document.activeElement) && document.activeElement !== input) suggestEl.style.display = 'none';
  }, 150);
});
input.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); clearTimeout(timer); const q = input.value.trim(); if (q.length > 1) ask(q, true); } });
suggestEl.addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return;
  input.value = b.textContent; input.dispatchEvent(new Event('input'));
});
