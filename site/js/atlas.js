/* Theosis Library: the Atlas. Pins, labels and the side panel are drawn from /data/atlas.json
   over the server-rendered map (scripts/atlas_geo.py). No dependencies. */
(function () {
  'use strict';
  var roots = [].slice.call(document.querySelectorAll('[data-atlas]'));
  if (!roots.length) return;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  whenNeeded(function () {
    fetch('/data/atlas.json').then(function (r) { return r.json(); }).then(function (D) {
      roots.forEach(function (root) { init(root, D); });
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

  // a cover thumbnail: the JPEG stays as the fallback; the browser picks a WebP 100 or 200 px wide for a slot w px wide
  function cov(src, w, alt, more) {
    var b = String(src).replace(/-s\.jpg$/, '');
    return '<img src="' + src + '" srcset="' + b + '-t.webp 100w, ' + b + '-s.webp 200w" sizes="' + w + 'px" alt="' + (alt || '') + '"' + (more || '') + '>';
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function fmt(n) { return n.toLocaleString('en-US'); }
  function el(tag, cls, html) { var x = document.createElement(tag); if (cls) x.className = cls; if (html != null) x.innerHTML = html; return x; }
  function mid(p) { return (p[0] + p[1]) / 2; }

  function init(root, D) {
    var mode = root.getAttribute('data-mode') || 'home';
    var stage = root.querySelector('.atlas-stage');
    var world = root.querySelector('.atlas-world');
    var pinsEl = root.querySelector('.atlas-pins');
    var tip = root.querySelector('.atlas-tip');
    var panel = root.querySelector('.atlas-panel');
    var panelIn = root.querySelector('.atlas-panel-in');
    var hint = root.querySelector('.atlas-hint');
    var W = D.w, H = D.h;
    var R = {}, C = {}, P = {};
    D.regions.forEach(function (r) { R[r.key] = r; });
    D.colls.forEach(function (c) { C[c.k] = c; });
    D.places.forEach(function (p) {
      p.cs = p.colls.map(function (k) { return C[k]; }).sort(function (a, b) { return mid(a.c) - mid(b.c); });
      p.sections = p.cs.reduce(function (s, c) { return s + c.s; }, 0);
      p.entries = p.cs.reduce(function (s, c) { return s + c.n; }, 0);
      p.oldest = mid(p.cs[0].c);
      P[p.id] = p;
    });

    world.style.width = W + 'px';
    world.style.height = H + 'px';

    // ---------- view state ----------
    var s = 1, s0 = 1, tx = 0, ty = 0, sw = 0, sh = 0;
    var sel = null; // {type:'region'|'place'|'myth', key}
    function overlay() { return panel && !panel.hidden && getComputedStyle(panel).position === 'absolute'; }
    function visW() { return sw - (overlay() ? panel.offsetWidth : 0); }
    var mvT;
    function moving() { world.classList.add('is-moving'); clearTimeout(mvT); mvT = setTimeout(function () { world.classList.remove('is-moving'); }, 260); }
    function apply(anim) {
      if (!anim) moving();
      world.classList.toggle('is-anim', !!anim && !reduce);
      world.style.transform = 'translate(' + tx.toFixed(1) + 'px,' + ty.toFixed(1) + 'px) scale(' + s.toFixed(4) + ')';
      world.style.setProperty('--ik', (1 / s).toFixed(4));
      var z = s / s0;
      root.classList.toggle('show-labels', z >= 2.1);
      root.classList.toggle('is-zoomed', z >= 1.6);
      root.classList.toggle('show-sites', z >= 2.6 || (sel && sel.type === 'region' && sel.key === 'india'));
      clearTimeout(dcT);
      dcT = setTimeout(declutter, anim && !reduce ? 900 : 60);
    }
    var dcT;
    function declutter() {
      if (!root.classList.contains('show-labels')) return;
      var placed = [];
      var order = D.places.slice().sort(function (a, b) { return (pinEls[b.id].classList.contains('is-on') - pinEls[a.id].classList.contains('is-on')) || b.sections - a.sections; });
      order.forEach(function (p) {
        var pe = pinEls[p.id];
        var size = parseFloat(pe.style.getPropertyValue('--s')) || 14;
        var cx = tx + p.x * s, cy = ty + p.y * s + size / 2 + 13;
        var w = p.name.length * 6.6 + 8, h = 17;
        var box = [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2];
        var hit = placed.some(function (q) { return !(box[2] < q[0] || box[0] > q[2] || box[3] < q[1] || box[1] > q[3]); });
        pe.classList.toggle('lbl-hide', hit);
        if (!hit) placed.push(box);
      });
    }
    function clamp() {
      var vw = visW();
      var minS = s0 * 0.85, maxS = s0 * 9;
      if (s < minS) s = minS;
      if (s > maxS) s = maxS;
      var mw = W * s, mh = H * s;
      tx = Math.min(vw * 0.55, Math.max(vw * 0.45 - mw, tx));
      ty = Math.min(sh * 0.55, Math.max(sh * 0.45 - mh, ty));
    }
    function measure() {
      sw = stage.clientWidth; sh = stage.clientHeight;
      s0 = Math.min(sw / W, sh / H);
    }
    function home(anim) {
      measure();
      if (sw / sh < 1.25) { // tall or narrow stage (phones): fill the height and centre on the Near East
        s = Math.min(sh / H * 0.98, s0 * 3);
        var fx = P.babylon && P.jerusalem ? (P.babylon.x * 0.6 + P.jerusalem.x * 0.4) : W / 2;
        tx = sw / 2 - fx * s; ty = (sh - H * s) / 2;
        clamp();
      } else { s = s0; tx = (sw - W * s) / 2; ty = (sh - H * s) / 2; }
      apply(anim);
    }
    function fitBox(x0, y0, x1, y1, anim, maxZ) {
      measure();
      var vw = visW(), pad = Math.min(70, sw * 0.08);
      var bw = Math.max(x1 - x0, 1), bh = Math.max(y1 - y0, 1);
      var ns = Math.min((vw - 2 * pad) / bw, (sh - 2 * pad) / bh);
      ns = Math.max(s0, Math.min(ns, s0 * (maxZ || 5)));
      s = ns;
      tx = (vw - bw * s) / 2 - x0 * s;
      ty = (sh - bh * s) / 2 - y0 * s;
      apply(anim);
    }
    function zoomAt(f, px, py, anim) {
      var ns = Math.max(s0 * 0.85, Math.min(s0 * 9, s * f));
      var k = ns / s;
      tx = px - (px - tx) * k; ty = py - (py - ty) * k; s = ns;
      clamp(); apply(anim);
    }

    // ---------- draw ----------
    var pinEls = {}, regionEls = {};
    var maxSec = Math.max.apply(null, D.places.map(function (p) { return p.sections; }));
    var byAge = D.places.slice().sort(function (a, b) { return a.oldest - b.oldest; });
    byAge.forEach(function (p, i) {
      var r = R[p.region];
      var size = 11 + 15 * Math.sqrt(p.sections / maxSec);
      var b = el('button', 'ap');
      b.type = 'button';
      b.style.left = p.x + 'px'; b.style.top = p.y + 'px';
      b.style.setProperty('--s', size.toFixed(1) + 'px');
      b.style.setProperty('--c', r.color);
      if (!reduce) b.style.animationDelay = (0.25 + i * 0.045).toFixed(2) + 's';
      b.setAttribute('aria-label', p.name + ': ' + p.cs.map(function (c) { return c.t; }).join('; '));
      b.innerHTML = '<span class="ap-dot"></span>' + (p.cs.length > 1 ? '<span class="ap-n">' + p.cs.length + '</span>' : '') + '<span class="ap-label">' + esc(p.name) + '</span>';
      b.dataset.place = p.id;
      pinsEl.appendChild(b);
      pinEls[p.id] = b;
    });
    D.sites.forEach(function (st) {
      var b = el('button', 'as');
      b.type = 'button';
      b.style.left = st.x + 'px'; b.style.top = st.y + 'px';
      b.setAttribute('aria-label', st.title);
      b.dataset.site = st.id;
      pinsEl.appendChild(b);
      st.el = b;
    });
    D.seas.forEach(function (sea) {
      var t = el('span', 'asea', esc(sea[0]));
      t.style.left = sea[1] + 'px'; t.style.top = sea[2] + 'px';
      t.style.setProperty('--rot', sea[3] + 'deg');
      pinsEl.insertBefore(t, pinsEl.firstChild);
    });
    D.regions.forEach(function (r) {
      var b = el('button', 'ar' + (r.key === 'north' ? ' ar--sea' : ''));
      b.type = 'button';
      b.style.left = r.x + 'px'; b.style.top = r.y + 'px';
      b.style.setProperty('--rc', r.color);
      b.innerHTML = esc(r.label) + '<small>' + esc(r.sub) + '</small>';
      b.dataset.region = r.key;
      pinsEl.appendChild(b);
      regionEls[r.key] = b;
    });
    D.mythic.forEach(function (m) {
      var b = el('button', 'amy' + (m.key === 'hyperborea' ? ' amy--north' : ''));
      b.type = 'button';
      b.style.left = m.x + 'px'; b.style.top = m.y + 'px';
      b.innerHTML = '<span class="amy-ring"></span>' + esc(m.label) + '<small>legend</small>';
      b.dataset.myth = m.key;
      pinsEl.appendChild(b);
    });

    // ---------- tooltip ----------
    function showTip(html, x, y) {
      tip.innerHTML = html;
      var tw = tip.offsetWidth || 270, th = tip.offsetHeight || 160;
      var sx = tx + x * s, sy = ty + y * s;
      var left = sx + 18, top = sy - th / 2;
      if (left + tw > visW() - 8) left = sx - tw - 18;
      top = Math.max(8, Math.min(sh - th - 8, top));
      tip.style.left = left + 'px'; tip.style.top = top + 'px';
      tip.classList.add('show');
    }
    function hideTip() { tip.classList.remove('show'); }
    function placeTip(p) {
      var imgs = p.cs.slice(0, 4).map(function (c) { return cov(c.cv, 62); }).join('');
      var list = p.cs.slice(0, 6).map(function (c) { return '<li>' + esc(c.t) + '</li>'; }).join('') + (p.cs.length > 6 ? '<li>and ' + (p.cs.length - 6) + ' more</li>' : '');
      var note = p.cs.length === 1 ? '<div class="atlas-tip-n">' + esc(p.cs[0].note) + '</div>' : '';
      return '<div class="atlas-tip-imgs">' + imgs + '</div><div class="atlas-tip-t">' + esc(p.name) + '</div><div class="atlas-tip-m" style="color:' + R[p.region].color + '">' + esc(R[p.region].label) + ' · ' + p.cs.length + (p.cs.length === 1 ? ' collection' : ' collections') + ' · ' + fmt(p.entries) + ' texts</div><ul class="atlas-tip-l">' + list + '</ul>' + note;
    }

    // ---------- panel ----------
    function card(c) {
      return '<a class="apc" href="' + c.u + '" data-k="' + c.k + '">' + cov(c.cv, 58, esc(c.t) + ': photograph of the document', ' loading="lazy" width="58" height="72"') + '<span><span class="apc-t">' + esc(c.t) + '</span><span class="apc-m">' + esc(c.cl) + ' · ' + esc(c.lg) + ' · ' + fmt(c.n) + (c.n === 1 ? ' text' : ' texts') + '</span><span class="apc-n">' + esc(c.note) + '</span></span></a>';
    }
    function openPanel(html, focus) {
      panelIn.innerHTML = html;
      panel.hidden = false;
      panel.scrollTop = 0;
      root.classList.add('has-panel');
      var h = panelIn.querySelector('.atp-t');
      if (h && focus !== false) { h.setAttribute('tabindex', '-1'); try { h.focus({ preventScroll: true }); } catch (e) { h.focus(); } }
    }
    function closePanel() {
      panel.hidden = true;
      root.classList.remove('has-panel', 'is-filtered');
      clearOn();
      sel = null;
      setBar(null);
      if (mode === 'page' && history.replaceState) history.replaceState(null, '', location.pathname);
    }
    function clearOn() {
      [].forEach.call(pinsEl.querySelectorAll('.is-on, .in-region'), function (x) { x.classList.remove('is-on', 'in-region'); });
    }
    function setBar(key) {
      [].forEach.call(root.querySelectorAll('.atb'), function (b) { b.setAttribute('aria-pressed', b.dataset.region === key ? 'true' : 'false'); });
    }
    function hash(h) { if (mode === 'page' && history.replaceState) history.replaceState(null, '', '#' + h); }

    function selectRegion(key, anim, refitOnly) {
      var r = R[key]; if (!r) return;
      sel = { type: 'region', key: key };
      clearOn();
      root.classList.add('is-filtered');
      regionEls[key].classList.add('is-on');
      var ps = D.places.filter(function (p) { return p.region === key; }).sort(function (a, b) { return a.oldest - b.oldest; });
      ps.forEach(function (p) { pinEls[p.id].classList.add('in-region'); });
      if (refitOnly) { fitRegion(key, ps, false); return; }
      var groups = ps.map(function (p) {
        return '<div class="atp-place"><button type="button" class="atp-place-h" data-place="' + p.id + '">' + esc(p.name) + '<span>' + p.cs.length + '</span></button>' + p.cs.map(card).join('') + '</div>';
      }).join('');
      var sites = key === 'india' ? '<div class="atp-place"><div class="atp-place-h atp-place-h--static">Ashoka\'s edicts, site by site<span>' + D.sites.length + '</span></div>' +
        D.sites.map(function (st) { return '<a class="apc" href="' + st.url + '">' + cov(st.cover_s, 58, esc(st.name) + ': photograph of the inscription', ' loading="lazy" width="58" height="72"') + '<span><span class="apc-t">' + esc(st.name) + '</span><span class="apc-n">' + esc(st.title) + '</span></span></a>'; }).join('') + '</div>' : '';
      openPanel('<div class="atp-k" style="color:' + r.color + '">' + esc(r.sub) + '</div><h3 class="atp-t">' + esc(r.label) + '</h3><p class="atp-d">' + esc(r.desc) + '</p>' +
        '<div class="atp-stats"><span><b>' + r.n_coll + '</b>' + (r.n_coll === 1 ? 'collection' : 'collections') + '</span><span><b>' + fmt(r.n_entries) + '</b>texts</span><span><b>' + fmt(r.n_sections) + '</b>passages</span></div>' + groups + sites);
      setBar(key);
      fitRegion(key, ps, anim !== false);
      hash(key);
    }
    function fitRegion(key, ps, anim) {
      var xs = [], ys = [];
      ps.forEach(function (p) { xs.push(p.x); ys.push(p.y); });
      if (key === 'india') D.sites.forEach(function (st) { xs.push(st.x); ys.push(st.y); });
      var x0 = Math.min.apply(null, xs), x1 = Math.max.apply(null, xs), y0 = Math.min.apply(null, ys), y1 = Math.max.apply(null, ys);
      var cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, bw = Math.max(x1 - x0, 170), bh = Math.max(y1 - y0, 120);
      fitBox(cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2, anim, 4.2);
    }
    function selectPlace(id, anim) {
      var p = P[id]; if (!p) return;
      var r = R[p.region];
      sel = { type: 'place', key: id };
      clearOn();
      root.classList.add('is-filtered');
      D.places.forEach(function (q) { if (q.region === p.region) pinEls[q.id].classList.add('in-region'); });
      pinEls[id].classList.add('is-on', 'in-region');
      openPanel('<button class="atp-back" type="button" data-region="' + p.region + '">&larr; All of ' + esc(r.label) + '</button>' +
        '<div class="atp-k" style="color:' + r.color + '">' + esc(r.label) + '</div><h3 class="atp-t">' + esc(p.name) + '</h3>' +
        '<div class="atp-stats"><span><b>' + p.cs.length + '</b>' + (p.cs.length === 1 ? 'collection' : 'collections') + '</span><span><b>' + fmt(p.entries) + '</b>texts</span><span><b>' + fmt(p.sections) + '</b>passages</span></div>' +
        p.cs.map(card).join(''));
      setBar(p.region);
      measure();
      s = Math.max(s0 * 2.6, Math.min(s, s0 * 6));
      var vw = visW();
      tx = vw / 2 - p.x * s; ty = sh / 2 - p.y * s;
      apply(anim !== false);
      hash('place-' + id);
    }
    function selectMyth(key) {
      var m = D.mythic.filter(function (x) { return x.key === key; })[0]; if (!m) return;
      sel = { type: 'myth', key: key };
      clearOn();
      root.classList.remove('is-filtered');
      openPanel('<div class="atp-k">A legendary place</div><h3 class="atp-t">' + esc(m.label) + '</h3><p class="atp-d">' + esc(m.desc) + '</p><ul class="atp-links">' +
        m.links.map(function (l) { return '<li><a href="' + l[1] + '">' + esc(l[0]) + ' &rarr;</a></li>'; }).join('') + '</ul>');
      setBar(null);
      fitBox(m.x - 160, m.y - 100, m.x + 160, m.y + 100, true, 3);
      hash(key);
    }

    // ---------- events ----------
    pinsEl.addEventListener('mouseover', function (ev) {
      var b = ev.target.closest('.ap, .as, .amy');
      if (!b) return;
      if (b.dataset.place) showTip(placeTip(P[b.dataset.place]), parseFloat(b.style.left), parseFloat(b.style.top));
      else if (b.dataset.site) {
        var st = D.sites.filter(function (x) { return x.id === b.dataset.site; })[0];
        showTip('<div class="atlas-tip-imgs">' + cov(st.cover_s, 62) + '</div><div class="atlas-tip-t">' + esc(st.name) + '</div><div class="atlas-tip-m">Edicts of Ashoka</div><div class="atlas-tip-n">' + esc(st.title) + '</div>', st.x, st.y);
      } else if (b.dataset.myth) {
        var m = D.mythic.filter(function (x) { return x.key === b.dataset.myth; })[0];
        showTip('<div class="atlas-tip-t">' + esc(m.label) + '</div><div class="atlas-tip-m">A legendary place</div><div class="atlas-tip-n">' + esc(m.desc) + '</div>', m.x, m.y);
      }
    });
    pinsEl.addEventListener('mouseout', function (ev) { if (ev.target.closest('.ap, .as, .amy')) hideTip(); });

    var moved = false;
    function onActivate(ev) {
      if (moved) return;
      var b = ev.target.closest('button');
      if (!b || !root.contains(b)) return;
      hideTip();
      if (b.dataset.place) selectPlace(b.dataset.place);
      else if (b.dataset.site) { var st = D.sites.filter(function (x) { return x.id === b.dataset.site; })[0]; location.href = st.url; }
      else if (b.dataset.myth) selectMyth(b.dataset.myth);
      else if (b.dataset.region) selectRegion(b.dataset.region);
      else if (b.dataset.z === 'in') zoomAt(1.6, visW() / 2, sh / 2, true);
      else if (b.dataset.z === 'out') zoomAt(1 / 1.6, visW() / 2, sh / 2, true);
      else if (b.dataset.z === 'reset') { closePanel(); home(true); }
      else if (b.classList.contains('atp-close')) { closePanel(); home(true); }
    }
    root.addEventListener('click', onActivate);
    panelIn.addEventListener('click', function (ev) {
      var h = ev.target.closest('.atp-place-h[data-place]');
      if (h) selectPlace(h.dataset.place);
    });
    panelIn.addEventListener('mouseover', function (ev) {
      var a = ev.target.closest('.apc[data-k]');
      [].forEach.call(pinsEl.querySelectorAll('.ap.is-hl'), function (x) { x.classList.remove('is-hl', 'is-on'); });
      if (!a) return;
      var c = C[a.dataset.k], pe = pinEls[c.p];
      if (pe && !pe.classList.contains('is-on')) pe.classList.add('is-on', 'is-hl');
    });
    panelIn.addEventListener('mouseleave', function () {
      [].forEach.call(pinsEl.querySelectorAll('.ap.is-hl'), function (x) { x.classList.remove('is-hl', 'is-on'); });
    });

    // drag, pinch, wheel
    var pts = {}, last = null, pinch = null, downAt = null;
    stage.addEventListener('pointerdown', function (ev) {
      if (ev.target.closest('.atlas-ctrl, .atlas-panel')) return;
      if (ev.pointerType === 'mouse' && ev.button !== 0) return;
      pts[ev.pointerId] = { x: ev.clientX, y: ev.clientY };
      moved = false;
      downAt = { x: ev.clientX, y: ev.clientY };
      var ids = Object.keys(pts);
      if (ids.length === 1) last = { x: ev.clientX, y: ev.clientY };
      if (ids.length === 2) {
        var a = pts[ids[0]], b = pts[ids[1]];
        pinch = { d: Math.hypot(a.x - b.x, a.y - b.y), s: s };
        moved = true;
      }
    });
    window.addEventListener('pointermove', function (ev) {
      if (!pts[ev.pointerId]) return;
      pts[ev.pointerId] = { x: ev.clientX, y: ev.clientY };
      var ids = Object.keys(pts);
      var rect = stage.getBoundingClientRect();
      if (ids.length === 2 && pinch) {
        var a = pts[ids[0]], b = pts[ids[1]];
        var d = Math.hypot(a.x - b.x, a.y - b.y);
        var cx = (a.x + b.x) / 2 - rect.left, cy = (a.y + b.y) / 2 - rect.top;
        zoomAt((pinch.s * d / pinch.d) / s, cx, cy, false);
        moved = true;
        ev.preventDefault();
        return;
      }
      if (!last) return;
      var dx = ev.clientX - last.x, dy = ev.clientY - last.y;
      if (!moved && Math.hypot(ev.clientX - downAt.x, ev.clientY - downAt.y) < 4) return;
      if (!moved) { stage.classList.add('is-drag'); hideTip(); try { stage.setPointerCapture(ev.pointerId); } catch (e) {} }
      moved = true;
      tx += dx; ty += dy; last = { x: ev.clientX, y: ev.clientY };
      clamp(); apply(false);
    }, { passive: false });
    function up(ev) {
      delete pts[ev.pointerId];
      var rest = Object.keys(pts);
      if (rest.length < 2) pinch = null;
      if (rest.length === 1) last = { x: pts[rest[0]].x, y: pts[rest[0]].y };
      if (!Object.keys(pts).length) { last = null; stage.classList.remove('is-drag'); setTimeout(function () { moved = false; }, 0); }
    }
    window.addEventListener('pointerup', up);
    window.addEventListener('pointercancel', up);
    var hintT;
    stage.addEventListener('wheel', function (ev) {
      if (ev.target.closest('.atlas-panel')) return;
      if (mode !== 'page' && !ev.ctrlKey && !ev.metaKey) {
        hint.classList.add('show'); clearTimeout(hintT); hintT = setTimeout(function () { hint.classList.remove('show'); }, 1100);
        return;
      }
      ev.preventDefault();
      var rect = stage.getBoundingClientRect();
      var f = Math.exp(-ev.deltaY * (ev.deltaMode === 1 ? 0.05 : 0.0022));
      zoomAt(f, ev.clientX - rect.left, ev.clientY - rect.top, false);
    }, { passive: false });
    stage.addEventListener('dblclick', function (ev) {
      if (ev.target.closest('button, .atlas-panel')) return;
      var rect = stage.getBoundingClientRect();
      zoomAt(1.8, ev.clientX - rect.left, ev.clientY - rect.top, true);
    });
    document.addEventListener('keydown', function (ev) {
      if (ev.key === 'Escape' && sel && root.getBoundingClientRect().top < innerHeight) { closePanel(); home(true); }
    });
    var rz, lastW = stage.clientWidth, lastH = stage.clientHeight;
    window.addEventListener('resize', function () {
      clearTimeout(rz);
      rz = setTimeout(function () {
        var w = stage.clientWidth, h = stage.clientHeight;
        if (w === lastW && Math.abs(h - lastH) < 80) return;
        // keep the same map point in the centre at the same relative zoom
        var cxm = (visW() / 2 - tx) / s, cym = (sh / 2 - ty) / s, z = s / s0;
        lastW = w; lastH = h;
        measure();
        s = s0 * z; tx = visW() / 2 - cxm * s; ty = sh / 2 - cym * s;
        clamp(); apply(false);
      }, 150);
    });

    // keyboard: the stage never scrolls itself; tabbing to a pin brings it into view
    stage.addEventListener('scroll', function () { if (stage.scrollLeft || stage.scrollTop) { stage.scrollLeft = 0; stage.scrollTop = 0; } });
    stage.addEventListener('focusin', function (ev) {
      var b = ev.target.closest('.ap, .ar, .amy, .as');
      if (!b) return;
      var x = parseFloat(b.style.left), y = parseFloat(b.style.top), sx = tx + x * s, sy = ty + y * s, m = 40;
      if (sx < m || sx > visW() - m || sy < m || sy > sh - m) { tx = visW() / 2 - x * s; ty = sh / 2 - y * s; clamp(); apply(true); }
    });

    // Safari trackpad pinch arrives as gesture events, not ctrl+wheel
    var g0 = null;
    stage.addEventListener('gesturestart', function (ev) { ev.preventDefault(); g0 = s; });
    stage.addEventListener('gesturechange', function (ev) {
      ev.preventDefault();
      if (g0 == null) return;
      var rect = stage.getBoundingClientRect();
      zoomAt((g0 * ev.scale) / s, (ev.clientX || rect.left + rect.width / 2) - rect.left, (ev.clientY || rect.top + rect.height / 2) - rect.top, false);
    });
    stage.addEventListener('gestureend', function (ev) { ev.preventDefault(); g0 = null; });

    // first view, and the pins appear oldest first when the map scrolls into view
    home(false);
    root.classList.add('is-ready');
    if ('IntersectionObserver' in window && !reduce) {
      root.classList.add('pins-wait');
      var io = new IntersectionObserver(function (ents) {
        if (ents[0].isIntersecting) { root.classList.remove('pins-wait'); io.disconnect(); }
      }, { threshold: 0.25 });
      io.observe(stage);
    }
    var h = (location.hash || '').slice(1);
    if (mode === 'page' && h) {
      var hit = true;
      if (R[h]) selectRegion(h, false);
      else if (h.indexOf('place-') === 0 && P[h.slice(6)]) selectPlace(h.slice(6), false);
      else if (D.mythic.some(function (m) { return m.key === h; })) selectMyth(h);
      else hit = false;
      if (hit) { root.classList.remove('pins-wait'); window.scrollTo(0, Math.max(0, root.getBoundingClientRect().top + window.pageYOffset - 8)); }
    }
  }
})();
