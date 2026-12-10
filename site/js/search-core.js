// Theosis Library: the passage search engine behind the home page search box (runs in a worker, see search-worker.js).
// Two indexes instead of one: English (with titles and authors) is ready in about a quarter of the time the old
// single index took, so the first results arrive early; the original-language index follows and is merged in.
// Scores are the same as one combined index: MiniSearch scores each field on its own and adds them up.
import MiniSearch from '/js/vendor/minisearch.js';

const norm = t => t.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const MATCH = { prefix: true, fuzzy: 0.15 };

export function createEngine(onStage) {
  let en = null, orig = null, byPid = null, started = null;

  function start() {
    if (started) return started;
    started = (async () => {
      const m = await (await fetch('/data/search/manifest.json')).json();
      const all = urls => Promise.all(urls.map(u => fetch(u).then(r => r.json())));
      const passages = [].concat(...await all(m.en));
      const origP = all(m.orig);                     // downloads while the English index is being built
      origP.catch(() => {});
      byPid = new Map(passages.map(p => [p.pid, p]));
      const a = new MiniSearch({ fields: ['en', 'title', 'author'], idField: 'pid', processTerm: norm });
      await a.addAllAsync(passages, { chunkSize: 500 });
      en = a; onStage(1);
      const parts = Object.assign({}, ...await origP);
      const b = new MiniSearch({ fields: ['orig'], idField: 'pid', processTerm: norm });
      await b.addAllAsync(passages.map(p => ({ pid: p.pid, orig: parts[p.pid] || '' })), { chunkSize: 500 });
      orig = b; onStage(2);
    })();
    return started;
  }

  // best `limit` passages for q, with the total; stage 1 = English only so far, 2 = everything.
  // MiniSearch multiplies a passage's summed score by how many of the query's words it matched, so the two
  // indexes are merged on the raw sums and the union of matched words, which gives the single-index score exactly.
  function search(q, limit) {
    const hit = new Map();
    const add = (results) => {
      for (const r of results) {
        const n = r.queryTerms.length || 1, h = hit.get(r.id);
        if (h) { h.sum += r.score / n; r.queryTerms.forEach(t => h.terms.add(t)); }
        else hit.set(r.id, { sum: r.score / n, terms: new Set(r.queryTerms) });
      }
    };
    add(en.search(q, { ...MATCH, boost: { title: 3, en: 2 } }));
    if (orig) add(orig.search(q, { ...MATCH, boost: { orig: 1.5 } }));
    const ranked = [...hit.entries()].map(([id, h]) => [id, h.sum * (h.terms.size || 1)]).sort((x, y) => y[1] - x[1]);
    return {
      total: ranked.length, stage: orig ? 2 : 1,
      res: ranked.slice(0, limit).map(([id, sc]) => { const p = byPid.get(id); return { pid: id, score: sc, tid: p.tid, s: p.s, en: (p.en || '').slice(0, 171), title: p.title, author: p.author }; })
    };
  }

  return { start, search };
}
