/* Theosis Library: Verify panel for the Timeline.
   Click any document on the timeline and it opens here, on the same page: the photograph of the actual page,
   tablet or scroll, the original words as written on it, and the English, passage by passage. Step through every
   passage and every text of the collection, or move earlier and later through history, oldest first.
   Passages are read live from each text's library page, so all 5,350 texts are one click away.
   Deep link: #verify=<collection>[/<text-slug>[/<section-id>]]. Keys: left/right = earlier/later in time,
   [ and ] = previous/next passage, Esc closes. */
(function () {
  'use strict';
  var D = null, order = [], byKey = {}, R = {}, mode = 'written', hooks = null;
  var dlg, els = {}, cur = { c: null, idx: null, slug: null, secs: [], si: 0 }, pages = {}, idxCache = {}, token = 0;
  var Y0 = -3300, Y1 = 1900;

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function mid(p) { return (p[0] + p[1]) / 2; }
  function when(c) { return mid(mode === 'copy' ? c.m : c.c); }

  function sortOrder() { order = D.colls.slice().sort(function (a, b) { return when(a) - when(b) || a.t.localeCompare(b.t); }); }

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
        '<div class="tv-head"><p class="tv-eyebrow"></p><h2 class="tv-title"></h2><dl class="tv-facts"></dl></div>' +
        '<div class="tv-pick"><label class="tv-sel-l"><span>Text</span><select class="tv-sel"></select></label>' +
        '<div class="tv-step"><button type="button" class="tv-prev" aria-label="Previous passage">&lsaquo;</button><span class="tv-ref"></span><button type="button" class="tv-next" aria-label="Next passage">&rsaquo;</button></div></div>' +
      '</header>' +
      '<div class="tv-body">' +
        '<figure class="tv-scan"><div class="tv-scan-frame"><img alt="" draggable="false"></div><figcaption class="tv-cap"></figcaption><p class="tv-zoom-hint">Click the photograph to zoom, drag to look around</p></figure>' +
        '<div class="tv-text"><div class="tv-orig"></div><div class="tv-en"></div><details class="tv-where"><summary>Where on the photograph</summary><div></div></details></div>' +
      '</div>' +
      '<footer class="tv-foot">' +
        '<button type="button" class="tv-time tv-earlier"><small>&larr; Earlier</small><b></b></button>' +
        '<a class="tv-open" href="#">Open the full text</a>' +
        '<button type="button" class="tv-time tv-later"><small>Later &rarr;</small><b></b></button>' +
      '</footer></div>';
    document.body.appendChild(dlg);
    ['tv-dots', 'tv-here', 'tv-eyebrow', 'tv-title', 'tv-facts', 'tv-sel', 'tv-ref', 'tv-prev', 'tv-next', 'tv-scan', 'tv-scan-frame', 'tv-cap', 'tv-orig', 'tv-en', 'tv-where', 'tv-earlier', 'tv-later', 'tv-open', 'tv-body', 'tv-track']
      .forEach(function (c) { els[c.slice(3)] = dlg.querySelector('.' + c); });
    els.img = dlg.querySelector('.tv-scan img');

    // the whole span of the library as dots; click one to jump there
    els.dots.innerHTML = D.colls.map(function (c) {
      return '<button type="button" tabindex="-1" data-k="' + c.k + '" title="' + esc(c.t) + '" style="--c:' + R[c.r].color + '"></button>';
    }).join('');
    placeDots();
    els.dots.addEventListener('click', function (e) { var b = e.target.closest('[data-k]'); if (b) show(byKey[b.dataset.k]); });

    dlg.querySelector('.tv-x').addEventListener('click', close);
    dlg.addEventListener('click', function (e) { if (e.target === dlg) close(); });
    dlg.addEventListener('close', function () { document.documentElement.classList.remove('tv-lock'); clearHash(); if (hooks && hooks.closed) hooks.closed(); });
    els.prev.addEventListener('click', function () { stepSec(-1); });
    els.next.addEventListener('click', function () { stepSec(1); });
    els.earlier.addEventListener('click', function () { stepTime(-1); });
    els.later.addEventListener('click', function () { stepTime(1); });
    els.sel.addEventListener('change', function () { loadText(els.sel.value, null); });
    dlg.querySelector('.tv-in').tabIndex = -1;
    document.addEventListener('keydown', function (e) {
      if (!dlg.open || e.metaKey || e.ctrlKey || e.altKey) return;
      if (e.target.tagName === 'SELECT' && (e.key === 'ArrowUp' || e.key === 'ArrowDown' || e.key === 'ArrowLeft' || e.key === 'ArrowRight')) return;
      if (e.key === 'ArrowLeft') { e.preventDefault(); stepTime(-1); }
      else if (e.key === 'ArrowRight') { e.preventDefault(); stepTime(1); }
      else if (e.key === '[') stepSec(-1);
      else if (e.key === ']') stepSec(1);
    });
    // swipe between documents on touch screens
    var sx = null, sy = 0;
    els.body.addEventListener('touchstart', function (e) { if (zoomed) return; sx = e.touches[0].clientX; sy = e.touches[0].clientY; }, { passive: true });
    els.body.addEventListener('touchend', function (e) {
      if (sx === null) return; var dx = e.changedTouches[0].clientX - sx, dy = e.changedTouches[0].clientY - sy; sx = null;
      if (Math.abs(dx) > 70 && Math.abs(dx) > Math.abs(dy) * 1.6) stepSec(dx < 0 ? 1 : -1);
    }, { passive: true });

    // zoom and pan the photograph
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

  function open(c, opts) {
    build();
    if (!dlg.open) { dlg.showModal(); document.documentElement.classList.add('tv-lock'); dlg.querySelector('.tv-in').focus({ preventScroll: true }); }
    show(c, opts);
  }
  function close() { if (dlg && dlg.open) dlg.close(); }

  function show(c, opts) {
    if (!c) return;
    opts = opts || {};
    cur.c = c; cur.idx = null;
    var r = R[c.r], i = order.indexOf(c);
    els.eyebrow.innerHTML = '<i style="background:' + r.color + '"></i>' + esc(r.label) + ' · ' + esc(c.pn);
    els.title.textContent = c.t;
    els.facts.innerHTML = '<div><dt>Written</dt><dd>' + esc(c.cl) + '</dd></div><div><dt>This copy</dt><dd>' + esc(c.ml) + '</dd></div>' +
      '<div><dt>Language</dt><dd>' + esc(c.lg) + '</dd></div><div><dt>On</dt><dd>' + esc(c.md) + '</dd></div>' +
      '<div><dt>In the library</dt><dd>' + c.n.toLocaleString('en-US') + (c.n === 1 ? ' text' : ' texts') + ', ' + c.s.toLocaleString('en-US') + ' passages</dd></div>';
    var prev = order[i - 1], next = order[i + 1];
    els.earlier.hidden = !prev; els.later.hidden = !next;
    els.earlier.querySelector('b').textContent = prev ? prev.t : '';
    els.later.querySelector('b').textContent = next ? next.t : '';
    els.here.style.left = ((when(c) - Y0) / (Y1 - Y0) * 100) + '%';
    [].forEach.call(els.dots.children, function (b) { b.classList.toggle('on', b.dataset.k === c.k); });
    if (hooks && hooks.focus) hooks.focus(c);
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
        var slug = opts.slug && ix.texts.some(function (x) { return x[0] === opts.slug; }) ? opts.slug : ix.start;
        loadText(slug, opts.sec || (slug === ix.start ? ix.sec : null), opts.last);
      })
      .catch(function () { if (t === token) failed(c.u); });
  }

  function loading(on) { dlg.classList.toggle('is-loading', on); }
  function failed(href) {
    loading(false);
    els.orig.innerHTML = '<p class="tv-fail">This passage could not be loaded just now. <a href="' + esc(href) + '">Open the collection</a>.</p>';
    els.en.innerHTML = ''; els.img.removeAttribute('src');
  }

  function getPage(slug) {
    if (pages[slug]) return pages[slug];
    pages[slug] = fetch('/library/' + slug).then(function (r) { if (!r.ok) throw 0; return r.text(); }).then(function (html) {
      var doc = new DOMParser().parseFromString(html, 'text/html');
      return [].map.call(doc.querySelectorAll('.parallel-section'), function (s) {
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
    });
    pages[slug].catch(function () { delete pages[slug]; });
    return pages[slug];
  }

  function loadText(slug, secId, last) {
    var t = ++token, c = cur.c;
    cur.slug = slug; els.sel.value = slug; loading(true);
    getPage(slug).then(function (secs) {
      if (t !== token) return;
      cur.secs = secs;
      var si = 0;
      if (last) si = secs.length - 1;
      if (secId) { for (var i = 0; i < secs.length; i++) if (secs[i].id === secId || secs[i].id.indexOf(secId) === 0) { si = i; break; } }
      renderSec(si);
      // warm the next text so stepping feels instant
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
    if (s.img) { els.scan.hidden = false; els.img.src = s.img; els.img.alt = s.alt || ('Photograph of the document for ' + s.ref); }
    else { els.scan.hidden = true; els.img.removeAttribute('src'); }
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
  function stepTime(d) { var i = order.indexOf(cur.c) + d; if (order[i]) show(order[i]); }

  window.TLVerify = {
    init: function (data, h) {
      if (D) { if (h) hooks = h; return; }
      D = data; hooks = h || null;
      D.regions.forEach(function (r) { R[r.key] = r; });
      D.colls.forEach(function (c) { byKey[c.k] = c; });
      sortOrder();
      var m = /^#verify=([^/]+)(?:\/([^/]+))?(?:\/(.+))?$/.exec(location.hash);
      if (m && byKey[m[1]]) open(byKey[m[1]], { slug: m[2], sec: m[3] ? decodeURIComponent(m[3]) : null });
    },
    open: function (c) { open(c); },
    setMode: function (m) { mode = m; if (D) { sortOrder(); if (dlg) { placeDots(); if (dlg.open && cur.c) show(cur.c, { slug: cur.slug, sec: cur.secs[cur.si] && cur.secs[cur.si].id }); } } }
  };
})();
