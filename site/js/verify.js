/* Theosis Library: the Verify panel.
   One tap on any document, passage, material, language, reading path or search result opens it here, on the same
   page: the photograph of the actual tablet, papyrus, scroll or codex, the original words as written on it, and the
   English. No page loads in between. Step passage by passage, or Next / Previous through whatever you tapped into:
   the whole library oldest first, every clay tablet, every Sumerian text, or a reading path step by step.
   Passages are read live from each text's library page (pre-loaded on hover / touch), so every one of the 5,350
   texts is one tap away. Deep link: #verify=<collection>[/<text-slug>[/<section-id>]].
   Keys: left / right = previous / next, [ and ] = previous / next passage, Esc closes. */
(function () {
  'use strict';
  var D = null, Dp = null, byKey = {}, R = {}, mode = 'written', hooks = null, PATHS = null;
  var dlg, els = {}, pages = {}, idxCache = {}, token = 0;
  var cur = { c: null, idx: null, slug: null, secs: [], si: 0 };
  var seq = { label: '', kind: 'time', stops: [], i: 0 };   // what Next / Previous walks through
  var Y0 = -3300, Y1 = 1900;

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function mid(p) { return (p[0] + p[1]) / 2; }
  function when(c) { return mid(mode === 'copy' ? c.m : c.c); }
  function byTime(list) { return list.slice().sort(function (a, b) { return when(a) - when(b) || a.t.localeCompare(b.t); }); }

  function data() {
    if (D) return Promise.resolve(D);
    if (!Dp) Dp = fetch('/data/atlas.json').then(function (r) { return r.json(); }).then(function (d) { setData(d); return d; });
    return Dp;
  }
  function setData(d) {
    if (D) return; D = d;
    D.regions.forEach(function (r) { R[r.key] = r; });
    D.colls.forEach(function (c) { byKey[c.k] = c; });
  }

  // ------------------------------------------------------------------ panel
  function build() {
    if (dlg) return;
    var fl = document.createElement('link'); fl.rel = 'stylesheet';
    fl.href = 'https://fonts.googleapis.com/css2?family=Gentium+Plus:ital,wght@0,400;0,700;1,400&display=swap';
    document.head.appendChild(fl);
    dlg = document.createElement('dialog');
    dlg.className = 'tv';
    dlg.setAttribute('aria-label', 'Verify a document');
    dlg.innerHTML =
      '<div class="tv-in">' +
      '<header class="tv-top">' +
        '<div class="tv-when"><div class="tv-track" aria-hidden="true"><div class="tv-dots"></div><div class="tv-here"></div></div>' +
        '<div class="tv-ticks" aria-hidden="true"><span>3000 BCE</span><span>2000 BCE</span><span>1000 BCE</span><span>BCE / AD</span><span>1000 AD</span></div></div>' +
        '<button type="button" class="tv-x" aria-label="Close">Close <span aria-hidden="true">&times;</span></button>' +
        '<div class="tv-head"><p class="tv-ctx" hidden></p><p class="tv-eyebrow"></p><h2 class="tv-title"></h2><dl class="tv-facts"></dl></div>' +
        '<div class="tv-pick"><label class="tv-sel-l"><span>Text</span><select class="tv-sel"></select></label>' +
        '<div class="tv-step"><button type="button" class="tv-prev" aria-label="Previous passage">&lsaquo;</button><span class="tv-ref"></span><button type="button" class="tv-next" aria-label="Next passage">&rsaquo;</button></div></div>' +
      '</header>' +
      '<div class="tv-body">' +
        '<figure class="tv-scan"><div class="tv-scan-frame"><img alt="" draggable="false"></div><figcaption class="tv-cap"></figcaption><p class="tv-zoom-hint">Click the photograph to zoom, drag to look around</p></figure>' +
        '<div class="tv-text"><p class="tv-note" hidden></p><div class="tv-layers"><div class="tv-orig"></div><div class="tv-en"></div></div><details class="tv-where"><summary>Where on the photograph</summary><div></div></details></div>' +
      '</div>' +
      '<footer class="tv-foot">' +
        '<button type="button" class="tv-time tv-earlier"><small>&larr; Earlier</small><b></b></button>' +
        '<a class="tv-open" href="#">Open the full text</a>' +
        '<button type="button" class="tv-time tv-later"><small>Later &rarr;</small><b></b></button>' +
      '</footer></div>';
    document.body.appendChild(dlg);
    ['tv-dots', 'tv-here', 'tv-ctx', 'tv-eyebrow', 'tv-title', 'tv-facts', 'tv-sel', 'tv-ref', 'tv-prev', 'tv-next', 'tv-scan', 'tv-scan-frame', 'tv-cap', 'tv-note', 'tv-orig', 'tv-en', 'tv-where', 'tv-earlier', 'tv-later', 'tv-open', 'tv-body']
      .forEach(function (c) { els[c.slice(3)] = dlg.querySelector('.' + c); });
    els.img = dlg.querySelector('.tv-scan img');
    els.inner = dlg.querySelector('.tv-in'); els.inner.tabIndex = -1;

    els.dots.innerHTML = D.colls.map(function (c) {
      return '<button type="button" tabindex="-1" data-k="' + c.k + '" title="' + esc(c.t) + '" style="--c:' + R[c.r].color + '"></button>';
    }).join('');
    placeDots();
    els.dots.addEventListener('click', function (e) { var b = e.target.closest('[data-k]'); if (b) { timeSeq(byKey[b.dataset.k]); go(0); } });

    dlg.querySelector('.tv-x').addEventListener('click', close);
    dlg.addEventListener('click', function (e) { if (e.target === dlg) close(); });
    dlg.addEventListener('close', function () { document.documentElement.classList.remove('tv-lock'); clearHash(); if (hooks && hooks.closed) hooks.closed(); });
    els.prev.addEventListener('click', function () { stepSec(-1); });
    els.next.addEventListener('click', function () { stepSec(1); });
    els.earlier.addEventListener('click', function () { go(-1); });
    els.later.addEventListener('click', function () { go(1); });
    els.sel.addEventListener('change', function () { loadText(els.sel.value, null); });
    document.addEventListener('keydown', function (e) {
      if (!dlg.open || e.metaKey || e.ctrlKey || e.altKey) return;
      if (e.target.tagName === 'SELECT' && /^Arrow/.test(e.key)) return;
      if (e.key === 'ArrowLeft') { e.preventDefault(); go(-1); }
      else if (e.key === 'ArrowRight') { e.preventDefault(); go(1); }
      else if (e.key === '[') stepSec(-1);
      else if (e.key === ']') stepSec(1);
    });
    var sx = null, sy = 0;
    els.body.addEventListener('touchstart', function (e) { if (zoomed) return; sx = e.touches[0].clientX; sy = e.touches[0].clientY; }, { passive: true });
    els.body.addEventListener('touchend', function (e) {
      if (sx === null) return; var dx = e.changedTouches[0].clientX - sx, dy = e.changedTouches[0].clientY - sy; sx = null;
      if (Math.abs(dx) > 70 && Math.abs(dx) > Math.abs(dy) * 1.6) stepSec(dx < 0 ? 1 : -1);
    }, { passive: true });

    var zoomed = false, pan = null;
    function setZoom(on, e) {
      zoomed = on; els['scan-frame'].classList.toggle('is-zoom', on);
      if (on && e) { var r = els['scan-frame'].getBoundingClientRect(); origin((e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height); }
      if (!on) els.img.style.transformOrigin = '50% 50%';
    }
    function origin(fx, fy) { els.img.style.transformOrigin = (Math.max(0, Math.min(1, fx)) * 100) + '% ' + (Math.max(0, Math.min(1, fy)) * 100) + '%'; }
    els['scan-frame'].addEventListener('pointerdown', function (e) { pan = { x: e.clientX, y: e.clientY, moved: false }; });
    els['scan-frame'].addEventListener('pointermove', function (e) {
      if (!zoomed) return;
      var r = els['scan-frame'].getBoundingClientRect();
      if (e.pointerType === 'mouse' && !(e.buttons & 1)) { origin((e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height); return; }
      if (pan) { if (Math.abs(e.clientX - pan.x) + Math.abs(e.clientY - pan.y) > 4) pan.moved = true; origin((e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height); }
    });
    els['scan-frame'].addEventListener('pointerup', function (e) { var p = pan; pan = null; if (p && !p.moved) setZoom(!zoomed, e); });
    els.resetZoom = function () { setZoom(false); };
  }

  function placeDots() {
    var bs = els.dots.children, lanes = D.regions.map(function (r) { return r.key; });
    for (var i = 0; i < bs.length; i++) {
      var c = byKey[bs[i].dataset.k];
      bs[i].style.left = ((when(c) - Y0) / (Y1 - Y0) * 100) + '%';
      bs[i].style.top = (lanes.indexOf(c.r) / (lanes.length - 1) * 100) + '%';
    }
  }

  function setHash() {
    var h = '#verify=' + cur.c.k + (cur.slug ? '/' + cur.slug + (cur.secs[cur.si] ? '/' + encodeURIComponent(cur.secs[cur.si].id) : '') : '');
    try { history.replaceState(null, '', h); } catch (e) {}
  }
  function clearHash() { if (/^#verify=/.test(location.hash)) try { history.replaceState(null, '', location.pathname + location.search); } catch (e) {} }

  function openPanel() {
    build();
    if (!dlg.open) { dlg.showModal(); document.documentElement.classList.add('tv-lock'); els.inner.focus({ preventScroll: true }); }
  }
  function close() { if (dlg && dlg.open) dlg.close(); }

  // ------------------------------------------------------------------ sequences
  function timeSeq(c) {   // the whole library, oldest first, positioned on c
    var o = byTime(D.colls);
    seq = { label: '', kind: 'time', stops: o.map(function (x) { return { k: x.k }; }), i: Math.max(0, o.indexOf(c)) };
  }
  function setSeq(label, kind, stops) { seq = { label: label, kind: kind, stops: stops, i: 0 }; }
  function go(d) {
    var n = seq.i + d;
    if (n < 0 || n >= seq.stops.length) return;
    seq.i = n; showStop(seq.stops[n]);
  }

  function stopTitle(s) {
    if (s.head) return s.head;
    var c = byKey[s.k]; return c ? c.t : '';
  }

  function showStop(st) {
    if (!st) return;
    if (st.k) { show(byKey[st.k], { slug: st.slug, sec: st.sec, stop: st }); return; }
    // a passage known only by its text: read the page first to learn its collection
    var t = ++token; loading(true);
    getPage(st.slug).then(function (pg) {
      if (t !== token) return;
      st.k = pg.k && byKey[pg.k] ? pg.k : null;
      if (st.k) show(byKey[st.k], { slug: st.slug, sec: st.sec, stop: st }); else failed('/library/' + st.slug);
    }).catch(function () { if (t === token) failed('/library/' + st.slug); });
  }

  function show(c, opts) {
    if (!c) return;
    opts = opts || {};
    cur.c = c; cur.idx = null;
    var r = R[c.r], st = opts.stop || {};
    els.ctx.hidden = !seq.label;
    els.ctx.innerHTML = seq.label ? esc(seq.label) + ' <b>' + (seq.i + 1) + ' of ' + seq.stops.length + '</b>' : '';
    els.eyebrow.innerHTML = '<i style="background:' + r.color + '"></i>' + esc(r.label) + ' · ' + esc(c.pn);
    els.title.textContent = c.t;
    els.facts.innerHTML = '<div><dt>Written</dt><dd>' + esc(c.cl) + '</dd></div><div><dt>This copy</dt><dd>' + esc(c.ml) + '</dd></div>' +
      '<div><dt>Language</dt><dd>' + esc(c.lg) + '</dd></div><div><dt>On</dt><dd>' + esc(c.md) + '</dd></div>' +
      '<div><dt>In the library</dt><dd>' + c.n.toLocaleString('en-US') + (c.n === 1 ? ' text' : ' texts') + ', ' + c.s.toLocaleString('en-US') + ' passages</dd></div>';
    els.note.hidden = !st.head; els.note.innerHTML = st.head ? '<b>' + esc(st.head) + '</b>' + (st.meta ? '<span>' + esc(st.meta) + '</span>' : '') : '';
    // Next / Previous
    var prev = seq.stops[seq.i - 1], next = seq.stops[seq.i + 1], time = seq.kind === 'time';
    els.earlier.hidden = !prev; els.later.hidden = !next;
    els.earlier.querySelector('small').innerHTML = time ? '&larr; Earlier' : '&larr; Previous';
    els.later.querySelector('small').innerHTML = time ? 'Later &rarr;' : 'Next &rarr;';
    els.earlier.querySelector('b').textContent = prev ? stopTitle(prev) : '';
    els.later.querySelector('b').textContent = next ? stopTitle(next) : '';
    els.here.style.left = ((when(c) - Y0) / (Y1 - Y0) * 100) + '%';
    [].forEach.call(els.dots.children, function (b) { b.classList.toggle('on', b.dataset.k === c.k); });
    if (hooks && hooks.focus) hooks.focus(c);
    // the cover shows at once while the passage loads
    if (!opts.keepImg) { els.scan.hidden = false; els.img.src = c.cv.replace('-s.jpg', '.webp'); els.img.alt = c.t; els.orig.innerHTML = ''; els.en.innerHTML = ''; els.cap.textContent = ''; }
    var t = ++token;
    els.sel.innerHTML = ''; els.sel.disabled = true;
    loading(true);
    (idxCache[c.k] ? Promise.resolve(idxCache[c.k]) : fetch('/data/verify/' + c.k + '.json').then(function (r) { return r.json(); }))
      .then(function (ix) {
        if (t !== token) return;
        idxCache[c.k] = ix; cur.idx = ix;
        els.sel.innerHTML = ix.texts.map(function (x) { return '<option value="' + esc(x[0]) + '">' + esc(x[1]) + '</option>'; }).join('');
        els.sel.disabled = ix.texts.length < 2;
        els.sel.parentNode.classList.toggle('is-one', ix.texts.length < 2);
        var slug = opts.slug && ix.texts.some(function (x) { return x[0] === opts.slug; }) ? opts.slug : (opts.slug && !ix.texts.length ? opts.slug : (opts.slug || ix.start));
        if (!ix.texts.some(function (x) { return x[0] === slug; })) slug = opts.slug || ix.start;
        loadText(slug, opts.sec || (slug === ix.start && !opts.slug ? ix.sec : null), opts.last);
        warm(seq.stops[seq.i + 1]);
      })
      .catch(function () { if (t === token) failed(c.u); });
  }

  function loading(on) { if (dlg) dlg.classList.toggle('is-loading', on); }
  function failed(href) {
    loading(false);
    els.orig.innerHTML = '<p class="tv-fail">This passage could not be loaded just now. <a href="' + esc(href) + '">Open it on its own page</a>.</p>';
    els.en.innerHTML = '';
  }

  function getPage(slug) {
    if (pages[slug]) return pages[slug];
    pages[slug] = fetch('/library/' + slug).then(function (r) { if (!r.ok) throw 0; return r.text(); }).then(function (html) {
      var doc = new DOMParser().parseFromString(html, 'text/html');
      var crumb = doc.querySelector('.reading-breadcrumb a[href^="/collections/"]');
      var secs = [].map.call(doc.querySelectorAll('.parallel-section'), function (s) {
        var img = s.querySelector('.parallel-scan img'), o = s.querySelector('.parallel-original'), en = s.querySelector('.parallel-translation'), note = s.querySelector('.scan-note p');
        function clean(el) {
          if (!el) return '';
          var c = el.cloneNode(true);
          [].forEach.call(c.querySelectorAll('script,button,[onclick]'), function (x) { if (x.tagName === 'SCRIPT' || x.tagName === 'BUTTON') x.remove(); else x.removeAttribute('onclick'); });
          return c.innerHTML;
        }
        return { id: s.id, ref: (s.querySelector('.section-ref') || {}).textContent || '', img: img ? img.getAttribute('src') : '', alt: img ? img.getAttribute('alt') : '',
          o: clean(o), ol: o ? o.getAttribute('lang') || '' : '', en: clean(en), note: note ? note.textContent : '', url: s.getAttribute('data-url-path') || ('/library/' + slug + '#' + s.id) };
      });
      return { secs: secs, k: crumb ? crumb.getAttribute('href').replace('/collections/', '').replace(/[#?].*$/, '') : null };
    });
    pages[slug].catch(function () { delete pages[slug]; });
    return pages[slug];
  }
  function warm(st) {   // pre-load the next stop so Next is instant
    if (!st) return;
    if (st.slug) { getPage(st.slug); return; }
    if (st.k && !idxCache[st.k]) fetch('/data/verify/' + st.k + '.json').then(function (r) { return r.json(); }).then(function (ix) { idxCache[st.k] = ix; getPage(ix.start); }).catch(function () {});
  }

  function loadText(slug, secId, last) {
    var t = ++token;
    cur.slug = slug; els.sel.value = slug; loading(true);
    getPage(slug).then(function (pg) {
      if (t !== token) return;
      var secs = pg.secs; cur.secs = secs;
      var si = last ? secs.length - 1 : 0;
      if (secId) {
        var want = [secId, 's' + secId];
        for (var i = 0; i < secs.length; i++) if (want.indexOf(secs[i].id) > -1) { si = i; break; }
        if (si === 0) for (var j = 0; j < secs.length; j++) if (secs[j].id.indexOf(secId) === 0 || secs[j].id.indexOf('s' + secId) === 0) { si = j; break; }
      }
      renderSec(si);
      var ix = cur.idx, p = ix ? ix.texts.findIndex(function (x) { return x[0] === slug; }) : -1;
      if (ix && p > -1 && ix.texts[p + 1]) getPage(ix.texts[p + 1][0]);
    }).catch(function () { if (t === token) failed('/library/' + slug); });
  }

  function renderSec(si) {
    var s = cur.secs[si]; if (!s) { failed('/library/' + cur.slug); return; }
    cur.si = si; loading(false);
    els.resetZoom();
    var ix = cur.idx, ti = ix ? ix.texts.findIndex(function (x) { return x[0] === cur.slug; }) : 0;
    els.ref.innerHTML = '<b>' + (si + 1) + ' / ' + cur.secs.length + '</b> ' + esc(s.ref.replace(/^§/, '§ '));
    els.prev.disabled = si === 0 && ti <= 0;
    els.next.disabled = si === cur.secs.length - 1 && (!ix || ti >= ix.texts.length - 1);
    if (s.img) { els.scan.hidden = false; if (els.img.getAttribute('src') !== s.img) els.img.src = s.img; els.img.alt = s.alt || ('Photograph of the document for ' + s.ref); }
    else els.scan.hidden = true;
    els.cap.textContent = s.ref;
    els.orig.innerHTML = s.o; if (s.ol) els.orig.setAttribute('lang', s.ol); else els.orig.removeAttribute('lang');
    els.en.innerHTML = s.en;
    els.where.hidden = !s.note; els.where.open = false; els.where.querySelector('div').textContent = s.note;
    els.open.href = s.url;
    dlg.querySelector('.tv-text').scrollTop = 0;
    els.body.classList.remove('tv-swap'); void els.body.offsetWidth; els.body.classList.add('tv-swap');
    setHash();
  }

  function stepSec(d) {
    var n = cur.si + d;
    if (n >= 0 && n < cur.secs.length) { renderSec(n); return; }
    var ix = cur.idx; if (!ix) return;
    var ti = ix.texts.findIndex(function (x) { return x[0] === cur.slug; }) + d;
    if (ti >= 0 && ti < ix.texts.length) loadText(ix.texts[ti][0], null, d < 0);
  }

  // ------------------------------------------------------------------ every link on the page opens here
  var MED = { clay: 'Clay tablets', stone: 'Stone', metal: 'Metal', papyrus: 'Papyrus', silk: 'Silk', scroll: 'Scrolls', codex: 'Codices', folio: 'Folios', print: 'Early printed books' };
  function route(href) {
    var u; try { u = new URL(href, location.href); } catch (e) { return null; }
    if (u.origin !== location.origin) return null;
    var p = u.pathname.replace(/\.html$/, ''), m;
    if ((m = /^\/library\/(verified-[^/]+)$/.exec(p))) return { type: 'text', slug: m[1], sec: u.hash ? decodeURIComponent(u.hash.slice(1)) : null };
    if ((m = /^\/collections\/([^/]+)$/.exec(p))) return { type: 'coll', k: m[1] };
    if ((p === '/library/' || p === '/library') && !/^\/library\/?$/.test(location.pathname)) {   // on the library page these are its own filters
      if (u.searchParams.get('medium')) return { type: 'medium', v: u.searchParams.get('medium') };
      if (u.searchParams.get('lang')) return { type: 'lang', v: u.searchParams.get('lang') };
    }
    if ((m = /^\/paths\/([^/]+)$/.exec(p)) && m[1] !== 'index') return { type: 'path', slug: m[1] };
    return null;
  }
  function openRoute(rt) {
    return data().then(function () {
      if (rt.type === 'coll') { var c = byKey[rt.k]; if (!c) return false; openPanel(); timeSeq(c); show(c); return true; }
      if (rt.type === 'text') { openPanel(); seq = { label: '', kind: 'time', stops: [{ slug: rt.slug, sec: rt.sec }], i: 0 };
        getPage(rt.slug).then(function (pg) { var c = byKey[pg.k]; if (c) { timeSeq(c); seq.stops[seq.i] = { k: c.k, slug: rt.slug, sec: rt.sec }; show(c, { slug: rt.slug, sec: rt.sec }); } else failed('/library/' + rt.slug); }).catch(function () { failed('/library/' + rt.slug); });
        return true; }
      if (rt.type === 'medium' || rt.type === 'lang') {
        var list = byTime(D.colls.filter(function (c) { return rt.type === 'medium' ? c.md === rt.v : c.lg === rt.v; }));
        if (!list.length) return false;
        openPanel(); setSeq(rt.type === 'medium' ? (MED[rt.v] || rt.v) : 'Written in ' + rt.v, 'set', list.map(function (c) { return { k: c.k }; })); showStop(seq.stops[0]); return true;
      }
      if (rt.type === 'path') {
        return (PATHS ? Promise.resolve(PATHS) : fetch('/data/verify/_paths.json').then(function (r) { return r.json(); }).then(function (p) { PATHS = p; return p; })).then(function (P) {
          var pa = P[rt.slug]; if (!pa || !pa.steps.length) return false;
          openPanel(); setSeq('Reading path: ' + pa.t, 'path', pa.steps.map(function (s) { return { slug: s[0], sec: s[1], head: s[2], meta: s[3] }; })); showStop(seq.stops[0]); return true;
        });
      }
      return false;
    });
  }
  document.addEventListener('click', function (e) {
    if (e.defaultPrevented || e.button > 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a || a.target === '_blank' || a.hasAttribute('download') || a.closest('dialog.tv, .tl-header, .tl-footer, [data-noverify]')) return;
    var rt = route(a.getAttribute('href')); if (!rt) return;
    e.preventDefault();
    openRoute(rt).then(function (ok) { if (!ok) location.href = a.href; }).catch(function () { location.href = a.href; });
  });
  // pre-load on intent: hovering or touching a link fetches its passage before the tap lands
  function intent(e) {
    var a = e.target.closest && e.target.closest('a[href]'); if (!a || a._warm) return;
    var rt = route(a.getAttribute('href')); if (!rt) return;
    a._warm = 1; data();
    if (rt.type === 'text') getPage(rt.slug);
    else if (rt.type === 'coll') warm({ k: rt.k });
  }
  document.addEventListener('pointerover', intent, { passive: true });
  document.addEventListener('touchstart', intent, { passive: true });

  window.TLVerify = {
    init: function (d, h) {
      setData(d); if (h) hooks = h;
      var m = /^#verify=([^/]+)(?:\/([^/]+))?(?:\/(.+))?$/.exec(location.hash);
      if (m && byKey[m[1]] && !(dlg && dlg.open)) { openPanel(); timeSeq(byKey[m[1]]); show(byKey[m[1]], { slug: m[2], sec: m[3] ? decodeURIComponent(m[3]) : null }); }
    },
    open: function (c) { data().then(function () { openPanel(); timeSeq(c); show(c); }); },
    setMode: function (m) { mode = m; if (D && dlg) { placeDots(); if (seq.kind === 'time' && cur.c) { timeSeq(cur.c); } } }
  };
  // pages without a timeline still honour deep links
  if (/^#verify=/.test(location.hash)) setTimeout(function () { if (!D) data().then(function (d) { window.TLVerify.init(d); }); }, 400);
})();
