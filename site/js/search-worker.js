// Theosis Library: home page search, off the main thread. The index is tens of megabytes of text; building it here
// keeps the page (and the hero) smooth while it loads. Messages: {type:'start'} | {type:'search', id, q, limit}
// in; {type:'stage', stage} | {type:'result', id, q, total, stage, res} | {type:'error'} out.
import { createEngine } from '/js/search-core.js';

const engine = createEngine(stage => postMessage({ type: 'stage', stage }));
self.onmessage = e => {
  const d = e.data || {};
  if (d.type === 'start') engine.start().catch(() => postMessage({ type: 'error' }));
  else if (d.type === 'search') {
    try { postMessage(Object.assign({ type: 'result', id: d.id, q: d.q }, engine.search(d.q, d.limit))); }
    catch (err) { postMessage({ type: 'error' }); }
  }
};
