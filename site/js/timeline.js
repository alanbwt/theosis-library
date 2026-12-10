/* Theosis Library: the Timeline. Every collection as a tile of its document, in lanes by land,
   placed by when its text was written or by when the copy shown was made. No dependencies. */
(function () {
  'use strict';
  var roots = [].slice.call(document.querySelectorAll('[data-timeline]'));
  if (!roots.length) return;
  whenNeeded(function () {
    fetch('/data/atlas.json').then(function (r) { return r.json(); }).then(function (D) {
      roots.forEach(function (root) { init(root, D); });
      if (window.TLVerify) window.TLVerify.init(D, roots[0]._verifyHooks);
    }).catch(function () {});
  });

  // On the home page this section sits a screen or more below the first one. Its data, its tiles and their images
  // wait until the reader is within a screen of it, or until the page has been open and idle for a few seconds,
  // so the first screen is never competing with work that cannot be seen yet. Other pages start at once.
  function whenNeeded(go) {
    var home = roots.every(function (r) { return r.getAttribute('data-mode') === 'home'; }), done = false, io = null;
    function run() { if (done) return; done = true; if (io) io.disconnect(); go(); }
    if (!home || !('IntersectionObserver' in window)) return run();
    io = new IntersectionObserver(function (es) { if (es.some(function (e) { return e.isIntersecting; })) run(); }, { rootMargin: '100% 0px' });
    roots.forEach(function (r) { io.observe(r); });
    var idle = function () { setTimeout(function () { (window.requestIdleCallback || setTimeout)(run); }, 4000); };
    if (document.readyState === 'complete') idle(); else window.addEventListener('load', idle);
  }

  var Y0 = -3300, Y1 = 1900, RPAD = 60, TOP = 62, BOTTOM = 58;
  // a cover thumbnail: the JPEG stays as the fallback; the browser picks a WebP 100 or 200 px wide for a slot w px wide
  function cov(src, w, alt, more) {
    var b = String(src).replace(/-s\.jpg$/, '');
    return '<img src="' + src + '" srcset="' + b + '-t.webp 100w, ' + b + '-s.webp 200w" sizes="' + w + 'px" alt="' + (alt || '') + '"' + (more || '') + '>';
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function mid(p) { return (p[0] + p[1]) / 2; }
  function yl(y) { return y < 0 ? (-y) + ' BCE' : (y === 0 ? 'BCE / AD' : y + ' AD'); }

  function init(root, D) {
    var scroller = root.querySelector('.tline-scroll');
    var canvas = root.querySelector('.tline-canvas');
    var labels = root.querySelector('.tline-labels');
    var ov = root.querySelector('.tline-ov');
    var tip = root.querySelector('.tl-tip');
    var note = root.querySelector('.tline-note');
    var R = {};
    D.regions.forEach(function (r) { R[r.key] = r; });
    var lanes = D.regions.map(function (r) { return r.key; });
    var compact = root.getAttribute('data-mode') !== 'page';
    var narrow = window.innerWidth < 640;
    var LPAD = narrow ? 104 : 150;
    function labelOf(k) { return narrow ? (R[k].short || R[k].label) : R[k].label; }
    var TW = compact ? 40 : 48, TH = compact ? 51 : 60, LANE_PAD = compact ? 8 : 10, ROW = compact ? 25 : 25, MIN_GAP = compact ? 24 : 27, MAXROWS = compact ? 2 : 3, FAN = compact ? 24 : 26;
    var mode = 'written', ppy = compact ? (narrow ? 0.55 : 0.62) : (narrow ? 0.7 : 0.9);
    root.style.setProperty('--tw', TW + 'px'); root.style.setProperty('--th', TH + 'px');

    function X(y) { return LPAD + (y - Y0) * ppy; }
    function width() { return X(Y1) + RPAD; }

    // ---------- era jumps ----------
    var erasBar = root.querySelector('.tline-eras');
    if (erasBar) {
      erasBar.innerHTML = D.eras.map(function (e) { return '<button type="button" data-era="' + e.from + '">' + esc(e.label) + '</button>'; }).join('');
      erasBar.addEventListener('click', function (ev) {
        var b = ev.target.closest('[data-era]'); if (!b) return;
        scroller.scrollTo({ left: Math.max(0, X(+b.dataset.era) - LPAD - 10), behavior: 'smooth' });
      });
    }

    // ---------- static layers ----------
    var eraWrap = document.createElement('div'), ruler = document.createElement('div'), evWrap = document.createElement('div');
    ruler.className = 'tl-ruler';
    canvas.appendChild(eraWrap); canvas.appendChild(ruler); canvas.appendChild(evWrap);
    var laneEls = {}, labEls = {};
    lanes.forEach(function (k) {
      var l = document.createElement('div'); l.className = 'tl-lane'; l.style.setProperty('--c', R[k].color); canvas.appendChild(l); laneEls[k] = l;
      var b = document.createElement('div'); b.className = 'tl-lab'; b.style.setProperty('--c', R[k].color); b.innerHTML = '<i></i>' + esc(labelOf(k)); labels.appendChild(b); labEls[k] = b;
    });
    var items = D.colls.map(function (c) {
      var a = document.createElement('a');
      a.className = 'tl-tile'; a.href = c.u; a.draggable = false;
      a.style.setProperty('--c', R[c.r].color);
      a.setAttribute('aria-label', c.t + ', ' + c.cl);
      a.innerHTML = cov(c.cv, TW, '', ' loading="lazy" draggable="false"');
      var th = document.createElement('div'); th.className = 'tl-thread'; th.style.setProperty('--c', R[c.r].color);
      canvas.appendChild(th); canvas.appendChild(a);
      a._c = c; a._th = th;
      return { c: c, el: a, th: th };
    });

    function drawStatic() {
      var w = width();
      canvas.style.width = w + 'px';
      eraWrap.innerHTML = D.eras.map(function (e) {
        return '<div class="tl-era" style="left:' + X(e.from) + 'px;width:' + (X(e.to) - X(e.from)) + 'px"><span>' + esc(e.label) + '</span></div>';
      }).join('');
      var steps = [100, 250, 500, 1000], L = 1000;
      for (var i = 0; i < steps.length; i++) { if (steps[i] * ppy >= 96) { L = steps[i]; break; } }
      var minor = L / 5, h = '';
      for (var y = Math.ceil(Y0 / minor) * minor; y <= Y1; y += minor) {
        if (y % L === 0) h += '<div class="tl-tick" style="left:' + X(y) + 'px"><span>' + yl(y) + '</span></div>';
        else h += '<div class="tl-tick tl-tick--minor" style="left:' + X(y) + 'px"></div>';
      }
      ruler.innerHTML = h;
      ruler.style.width = w + 'px';
      var lastX = -1e9, alt = false;
      evWrap.innerHTML = D.events.map(function (ev) {
        var x = X(ev.year);
        alt = (x - lastX < 170) ? !alt : false; lastX = x;
        return '<div class="tl-event' + (alt ? ' alt' : '') + '" style="left:' + x + 'px"><span>' + esc(ev.label) + ' · ' + yl(ev.year) + '</span></div>';
      }).join('');
    }

    // ---------- layout ----------
    function layout() {
      var top = TOP, laneTop = {}, laneH = {};
      lanes.forEach(function (k) {
        var its = items.filter(function (it) { return it.c.r === k; });
        its.forEach(function (it) { it.x = X(mid(mode === 'written' ? it.c.c : it.c.m)) - TW / 2; it.xc = X(mid(it.c.c)); });
        its.sort(function (a, b) { return a.x - b.x; });
        var rows = [];
        its.forEach(function (it) {
          var r = 0;
          while (r < rows.length && rows[r] > it.x - MIN_GAP) r++;
          if (r >= MAXROWS) { // lane full here: fan onto the row that ends first, like a deck of cards
            r = 0;
            for (var q = 1; q < rows.length; q++) if (rows[q] < rows[r]) r = q;
            it.x = Math.max(it.x, rows[r] + FAN);
          }
          rows[r] = it.x;
          it.row = r;
        });
        var n = Math.max(rows.length, 1);
        laneTop[k] = top;
        laneH[k] = LANE_PAD * 2 + TH + (n - 1) * ROW;
        its.forEach(function (it, i) {
          it.y = top + LANE_PAD + it.row * ROW;
          it.z = 2 + it.row * 0 + i;
        });
        top += laneH[k];
      });
      lanes.forEach(function (k) {
        laneEls[k].style.top = laneTop[k] + 'px'; laneEls[k].style.height = laneH[k] + 'px';
        labEls[k].style.top = laneTop[k] + 'px'; labEls[k].style.height = laneH[k] + 'px';
      });
      items.forEach(function (it) {
        it.el.style.left = it.x + 'px'; it.el.style.top = it.y + 'px'; it.el.style.zIndex = it.z;
        var cy = it.y + TH / 2, x1 = it.xc, x2 = it.x + TW / 2;
        it.th.style.left = Math.min(x1, x2) + 'px';
        it.th.style.width = Math.abs(x2 - x1) + 'px';
        it.th.style.top = cy + 'px';
        it.th.classList.toggle('rev', x2 < x1);
      });
      canvas.style.height = (top + BOTTOM) + 'px';
      labels.style.height = (top + BOTTOM) + 'px';
      drawOverview();
    }

    // ---------- overview strip ----------
    var ovDots = null, win = document.createElement('div'); win.className = 'tov-win';
    function drawOverview() {
      var w = ov.clientWidth, h = ov.clientHeight;
      if (!ovDots) {
        ovDots = items.map(function (it) { var d = document.createElement('span'); d.className = 'tov-dot'; d.style.background = R[it.c.r].color; ov.appendChild(d); return d; });
        var lb = '';
        [-3000, -2000, -1000, 0, 1000].forEach(function (y) { lb += '<span class="tov-lbl" style="left:' + ((y - Y0) / (Y1 - Y0) * 100) + '%">' + yl(y) + '</span>'; });
        ov.insertAdjacentHTML('beforeend', lb);
        ov.appendChild(win);
      }
      items.forEach(function (it, i) {
        var y = mid(mode === 'written' ? it.c.c : it.c.m);
        ovDots[i].style.left = ((y - Y0) / (Y1 - Y0) * 100) + '%';
        ovDots[i].style.top = (6 + lanes.indexOf(it.c.r) * ((h - 22) / (lanes.length - 1))) + 'px';
      });
      syncWin();
    }
    function syncWin() {
      var w = ov.clientWidth, cw = width();
      var a = scroller.scrollLeft / cw, b = (scroller.scrollLeft + scroller.clientWidth) / cw;
      win.style.left = (a * w) + 'px'; win.style.width = Math.max(10, (b - a) * w) + 'px';
    }
    scroller.addEventListener('scroll', syncWin, { passive: true });
    function ovTo(clientX, smooth) {
      var rect = ov.getBoundingClientRect(), f = (clientX - rect.left) / rect.width;
      var target = f * width() - scroller.clientWidth / 2;
      scroller.scrollTo({ left: target, behavior: smooth ? 'smooth' : 'auto' });
    }
    var ovDrag = false;
    ov.addEventListener('pointerdown', function (ev) { ovDrag = true; ov.setPointerCapture(ev.pointerId); ovTo(ev.clientX, ev.target !== win); });
    ov.addEventListener('pointermove', function (ev) { if (ovDrag) ovTo(ev.clientX, false); });
    ov.addEventListener('pointerup', function () { ovDrag = false; });
    ov.addEventListener('pointercancel', function () { ovDrag = false; });

    // drag to scroll with the mouse
    var drag = null;
    scroller.addEventListener('pointerdown', function (ev) {
      if (ev.pointerType !== 'mouse' || ev.button !== 0) return;
      drag = { x: ev.clientX, l: scroller.scrollLeft, moved: false };
    });
    canvas.addEventListener('dragstart', function (ev) { ev.preventDefault(); });
    window.addEventListener('pointercancel', function () { drag = null; scroller.classList.remove('is-drag'); });
    window.addEventListener('pointermove', function (ev) {
      if (!drag) return;
      if (!(ev.buttons & 1)) { drag = null; scroller.classList.remove('is-drag'); return; }
      var dx = ev.clientX - drag.x;
      if (!drag.moved && Math.abs(dx) < 5) return;
      drag.moved = true; scroller.classList.add('is-drag'); hideTip();
      scroller.scrollLeft = drag.l - dx;
    });
    window.addEventListener('pointerup', function () {
      if (drag && drag.moved) { var stop = function (e) { e.preventDefault(); e.stopPropagation(); scroller.removeEventListener('click', stop, true); }; scroller.addEventListener('click', stop, true); setTimeout(function () { scroller.removeEventListener('click', stop, true); }, 50); }
      drag = null; scroller.classList.remove('is-drag');
    });

    // ---------- tooltip ----------
    function hideTip() { tip.classList.remove('show'); items.forEach(function (it) { it.th.classList.remove('hl'); }); }
    canvas.addEventListener('mouseover', function (ev) {
      var a = ev.target.closest('.tl-tile'); if (!a) return;
      var c = a._c, r = R[c.r];
      tip.innerHTML = cov(c.cv, 74) + '<div><div class="tl-tip-t">' + esc(c.t) + '</div><div class="tl-tip-r" style="color:' + r.color + '">' + esc(r.label) + ' · ' + esc(c.pn) + '</div>' +
        '<div class="tl-tip-d"><b>Written</b> ' + esc(c.cl) + '<br><b>This copy</b> ' + esc(c.ml) + '<br>' + esc(c.lg) + ' · ' + c.n.toLocaleString('en-US') + (c.n === 1 ? ' text' : ' texts') + '</div></div>';
      var rr = root.getBoundingClientRect(), ar = a.getBoundingClientRect();
      var left = ar.right - rr.left + 12, top = ar.top - rr.top - 10;
      if (left + 290 > rr.width) left = ar.left - rr.left - 292;
      top = Math.max(8, Math.min(rr.height - 130, top));
      tip.style.left = left + 'px'; tip.style.top = top + 'px';
      tip.classList.add('show');
      a._th.classList.add('hl');
    });
    canvas.addEventListener('mouseout', function (ev) { if (ev.target.closest('.tl-tile')) hideTip(); });

    // ---------- verify: click any document to open its photograph, original and English right here ----------
    canvas.addEventListener('click', function (ev) {
      var a = ev.target.closest('.tl-tile'); if (!a || !window.TLVerify) return;
      if (ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey || ev.button > 0) return;   // new-tab clicks still open the page
      ev.preventDefault(); hideTip();
      window.TLVerify.open(a._c);
    });
    var lastOn = null;
    root._verifyHooks = {
      focus: function (c) {
        var it = items.filter(function (x) { return x.c === c; })[0]; if (!it) return;
        if (lastOn) lastOn.classList.remove('is-verify');
        it.el.classList.add('is-verify'); lastOn = it.el;
        scroller.scrollTo({ left: Math.max(0, it.x + TW / 2 - scroller.clientWidth / 2), behavior: 'smooth' });
      },
      closed: function () { if (lastOn) { var el = lastOn; setTimeout(function () { el.classList.remove('is-verify'); }, 1600); try { el.focus({ preventScroll: true }); } catch (e) {} } }
    };

    // ---------- controls ----------
    function setMode(m) {
      if (m === mode) return;
      mode = m;
      root.classList.toggle('mode-copy', m === 'copy');
      root.classList.toggle('mode-written', m === 'written');
      [].forEach.call(root.querySelectorAll('[data-tm]'), function (b) { b.setAttribute('aria-pressed', b.dataset.tm === m ? 'true' : 'false'); });
      if (note) note.textContent = note.getAttribute('data-note-' + m);
      layout();
      if (window.TLVerify) window.TLVerify.setMode(m);
    }
    function setZoom(f) {
      var centerYear = Y0 + (scroller.scrollLeft + scroller.clientWidth / 2 - LPAD) / ppy;
      ppy = Math.max(0.3, Math.min(4, ppy * f));
      root.classList.add('no-anim');
      drawStatic(); layout();
      scroller.scrollLeft = X(centerYear) - scroller.clientWidth / 2;
      requestAnimationFrame(function () { root.classList.remove('no-anim'); });
    }
    root.addEventListener('click', function (ev) {
      var b = ev.target.closest('button'); if (!b) return;
      if (b.dataset.tm) setMode(b.dataset.tm);
      if (b.dataset.tz === 'in') setZoom(1.5);
      if (b.dataset.tz === 'out') setZoom(1 / 1.5);
    });
    var rz;
    var lastW = window.innerWidth;
    window.addEventListener('resize', function () {
      clearTimeout(rz);
      rz = setTimeout(function () {
        if (window.innerWidth === lastW) return; // height-only changes (phone URL bars) need no relayout
        lastW = window.innerWidth;
        var centerYear = Y0 + (scroller.scrollLeft + scroller.clientWidth / 2 - LPAD) / ppy;
        narrow = window.innerWidth < 640;
        LPAD = narrow ? 104 : 150;
        lanes.forEach(function (k) { labEls[k].innerHTML = '<i></i>' + esc(labelOf(k)); });
        root.classList.add('no-anim'); drawStatic(); layout();
        scroller.scrollLeft = X(centerYear) - scroller.clientWidth / 2;
        requestAnimationFrame(function () { root.classList.remove('no-anim'); });
      }, 150);
    });

    root.classList.add('no-anim');
    drawStatic(); layout();
    var start = parseFloat(root.getAttribute('data-start') || (compact ? '-1500' : '-3300'));
    scroller.scrollLeft = Math.max(0, X(start) - LPAD - 10);
    syncWin();
    requestAnimationFrame(function () { requestAnimationFrame(function () { root.classList.remove('no-anim'); }); });
  }
})();
