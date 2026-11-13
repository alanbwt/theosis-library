// Theosis Library: home page search over every passage (sharded index in /data/search/).
import MiniSearch from 'https://esm.sh/minisearch@7.1.1';

const input = document.getElementById('v-search');
const resultsEl = document.getElementById('v-results');
const suggestEl = document.getElementById('v-suggest');
let mini = null, loading = null, questionMap = null;

fetch('/data/question-map.json').then(r => r.json()).then(d => { questionMap = d; }).catch(() => {});

function expand(q) {
  if (!questionMap) return q;
  const lower = q.toLowerCase();
  for (const qm of questionMap.questions) for (const p of qm.patterns) if (lower.includes(p)) return qm.search;
  return q;
}
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

function load() {
  if (loading) return loading;
  loading = fetch('/data/search/manifest.json').then(r => r.json()).then(m => {
    const all = urls => Promise.all(urls.map(u => fetch(u).then(r => r.json())));
    return Promise.all([all(m.en), all(m.orig)]);
  }).then(([en, origParts]) => {
    const passages = [].concat(...en);
    const orig = Object.assign({}, ...origParts);
    passages.forEach(p => { p.orig = orig[p.pid] || ''; });
    mini = new MiniSearch({
      fields: ['en', 'orig', 'title', 'author'],
      storeFields: ['pid', 'tid', 's', 'en', 'title', 'author'],
      idField: 'pid',
      searchOptions: { boost: { title: 3, en: 2, orig: 1.5 }, prefix: true, fuzzy: 0.15 },
      processTerm: t => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase()
    });
    return mini.addAllAsync(passages, { chunkSize: 1200 });
  });
  loading = loading.catch(err => { loading = null; mini = null; throw err; });
  return loading;
}

function render(q) {
  const all = mini.search(expand(q));
  const res = all.slice(0, 60);
  if (!res.length) {
    resultsEl.innerHTML = '<div class="v-wrap"><p class="v-small" style="text-align:center;padding:2rem 0">No passages found. Try another word, in English or the original language.</p></div>';
  } else {
    resultsEl.innerHTML = '<div class="v-wrap"><h2>' + all.length.toLocaleString('en-US') + (all.length === 1 ? ' passage' : ' passages') + ' for “' + esc(q) + '”' + (all.length > res.length ? ' <span class="v-small">(the best ' + res.length + ' shown; <a href="/library/?q=' + encodeURIComponent(q) + '">see all in the library</a>)</span>' : '') + '</h2><div class="v-res-grid">' +
      res.map(r => {
        const anchor = String(r.s).replace(/[.:]/g, '-').replace(/\s+/g, '-');
        const snip = (r.en || '').slice(0, 170) + ((r.en || '').length > 170 ? '…' : '');
        return '<a class="v-res" href="/library/' + r.tid + '#s' + esc(anchor) + '"><div class="v-res-q">' + esc(snip) + '</div><div class="v-res-m">' + esc(r.author) + ' · ' + esc(r.title) + ' · §' + esc(r.s) + '</div></a>';
      }).join('') + '</div></div>';
  }
  resultsEl.hidden = false;
}

let timer;
input.addEventListener('input', () => {
  const q = input.value.trim();
  clearTimeout(timer);
  if (q.length < 2) { resultsEl.hidden = true; return; }
  timer = setTimeout(() => load().then(() => { render(q); }).catch(() => {
    resultsEl.innerHTML = '<div class="v-wrap"><p class="v-small" style="text-align:center;padding:2rem 0">The search index could not be loaded. Check the connection and try again.</p></div>';
    resultsEl.hidden = false;
  }), 220);
});
input.addEventListener('focus', () => { if (!input.value) suggestEl.style.display = 'flex'; });
const box = input.closest('.v-hero-in') || document.body;
box.addEventListener('focusout', e => {
  const to = e.relatedTarget;
  if (!to || !(input.contains(to) || suggestEl.contains(to))) setTimeout(() => {
    if (!suggestEl.contains(document.activeElement) && document.activeElement !== input) suggestEl.style.display = 'none';
  }, 150);
});
input.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); const q = input.value.trim(); if (q.length > 1) load().then(() => { render(q); resultsEl.scrollIntoView({ behavior: 'smooth', block: 'start' }); }); } });
suggestEl.addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return;
  input.value = b.textContent; input.dispatchEvent(new Event('input'));
});
