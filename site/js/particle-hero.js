/**
 * Theosis Library: the Glyph Theatre (home hero, Round 5).
 * Seven works of art, oldest subject first, each drawn edge to edge in tens of thousands of letters of its own
 * script: Gilgamesh in cuneiform, Moses and Leviathan in Hebrew, Socrates, Christ and Paul in Greek, Augustine in
 * Latin. Each portrait burns away along an organic front into drifting glyph dust while the next one is written in
 * behind it. The cursor is a lens: it lights the letters and parts them. Around the portrait, a faint field of every
 * alphabet in the library.
 *
 * Rendering: every letter is a tile from a pre-drawn atlas (glyph x gold tone). The portrait lives in two cached
 * layers (resting and lit); a frame is a handful of layer copies plus only the cells that are changing.
 */
(function () {
  'use strict';
  var host = document.getElementById('particle-hero');
  var E = window.TheosisGlyphs;
  if (!host || !E) return;

  var HOLD = 6400, DUR = 3000, TONES = 18;
  var EMBER = 0.045, GAP = 0.055, SCR = 0.06;        // per-cell phases of a dissolve, as fractions of DUR
  var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var cap = host.parentNode.querySelector('.v-art-cap');
  var dotsEl = host.parentNode.querySelector('.v-art-dots');

  var canvas = document.createElement('canvas'); canvas.className = 'glyph-hero'; canvas.setAttribute('aria-hidden', 'true');
  host.appendChild(canvas);
  var ctx = canvas.getContext('2d');
  function layer() { var c = document.createElement('canvas'); return { c: c, x: c.getContext('2d') }; }
  var AMB = layer(), BASE = layer(), LIT = layer(), MASK = layer(), BLOOM = layer();
  var LENS = {};   // high-resolution atlases for the magnifier

  var art = null, imgs = {}, grids = {}, A = {}, idx = 0;
  var W, H, dpr, cw, ch, cols, rows, N, box, phone;
  var cur = null, curScript = null;                  // current portrait (tone+1 per cell, 0 = empty)
  var showT, showG, showS;                           // what each cell shows now (for the lens)
  var ambT, ambG, ambS;                              // ambient field
  var tr = null;                                     // active transition
  var P = { n: 0, max: 0 };                          // dust particles
  var mouse = { x: -1e4, y: -1e4, on: false, sx: -1e4, sy: -1e4 };
  var visible = true, running = false, holdTimer = null, ready = false, lastFrame = 0;
  var SCRIPT_IDS = ['cuneiform', 'hebrew', 'greek', 'latin'];

  function atlases(name) {
    if (!A[name]) A[name] = { base: E.atlas(name, cw, ch, TONES, 0), lit: E.atlas(name, cw, ch, TONES, 1) };
    return A[name];
  }

  // ------------------------------------------------------------------ geometry
  function measure() {
    var r = host.getBoundingClientRect();
    W = Math.max(320, Math.round(r.width)); H = Math.max(480, Math.round(r.height));
    phone = W < 760;
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (W * H * dpr * dpr > 5.4e6) dpr = Math.max(1, Math.sqrt(5.4e6 / (W * H)));
    cw = Math.max(4, Math.round((phone ? 2.6 : 3.0) * dpr));
    ch = Math.round(cw * 1.62);
    cols = Math.ceil(W * dpr / cw); rows = Math.ceil(H * dpr / ch); N = cols * rows;
    [canvas, AMB.c, BASE.c, LIT.c, MASK.c].forEach(function (c) { c.width = cols * cw; c.height = rows * ch; });
    BLOOM.c.width = Math.ceil(cols * cw / 4); BLOOM.c.height = Math.ceil(rows * ch / 4); LENS = {};
    canvas.style.width = (cols * cw / dpr) + 'px'; canvas.style.height = (rows * ch / dpr) + 'px';
    showT = new Uint8Array(N); showG = new Uint8Array(N); showS = new Uint8Array(N);
    ambT = new Uint8Array(N); ambG = new Uint8Array(N); ambS = new Uint8Array(N);
    A = {}; grids = {};
    P = { n: 0, max: phone ? 3500 : 9000 };
    ['x', 'y', 'vx', 'vy', 'life'].forEach(function (k) { P[k] = new Float32Array(P.max); });
    P.g = new Uint8Array(P.max); P.t = new Uint8Array(P.max); P.s = new Uint8Array(P.max);
  }

  // where the portrait sits, in cells, for an artwork of aspect a (width / height)
  function boxFor(a) {
    var bw, bh, top, left, navH = phone ? 10 : 0;
    if (phone) { bw = W; bh = Math.min(W / a, H * 0.7); bw = Math.min(W, bh * a); top = navH; }
    else { bh = H; bw = bh * a; if (bw > W * 0.94) { bw = W * 0.94; bh = bw / a; } top = (H - bh) * 0.42; }
    left = (W - bw) / 2;
    var c0 = Math.round(left * dpr / cw), r0 = Math.round(top * dpr / ch);
    return { c0: c0, r0: r0, bc: Math.max(8, Math.round(bw * dpr / cw)), br: Math.max(8, Math.round(bh * dpr / ch)) };
  }

  // sample a plate into a full-grid tone array (0 = empty, 1..TONES)
  function gridFor(a) {
    if (grids[a.id]) return grids[a.id];
    var img = imgs[a.id], b = boxFor(phone ? a.am : a.ad);
    var oc = document.createElement('canvas'); oc.width = b.bc; oc.height = b.br;
    var ox = oc.getContext('2d', { willReadFrequently: true }); ox.imageSmoothingEnabled = true; ox.imageSmoothingQuality = 'high';
    ox.drawImage(img, 0, 0, b.bc, b.br);
    var px = ox.getImageData(0, 0, b.bc, b.br).data, out = new Uint8Array(N), g = new Uint8Array(N);
    var R = E.rank(a.script), G = R.chars.length;
    for (var y = 0; y < b.br; y++) {
      var gy = y + b.r0; if (gy < 0 || gy >= rows) continue;
      var v = y / (b.br - 1), ev = Math.min(1, Math.min(v, 1 - v) / (phone ? 0.08 : 0.06)), evB = phone ? Math.min(1, (1 - v) / 0.18) : 1;
      for (var x = 0; x < b.bc; x++) {
        var gx = x + b.c0; if (gx < 0 || gx >= cols) continue;
        var u = x / (b.bc - 1), eu = Math.min(1, Math.min(u, 1 - u) / 0.07);
        var f = eu * ev * evB; f = f * f * (3 - 2 * f);
        var d = px[(y * b.bc + x) * 4] / 255;
        d = (0.45 * d + 0.55 * d * d * (3 - 2 * d)) * f;   // S-curve: richer lights, cleaner darks
        if (d < 0.07) continue;
        var i = gy * cols + gx, jit = (E.hash(gx, gy) - 0.5) * 2.2;
        out[i] = 1 + Math.min(TONES - 1, Math.round(Math.pow(d, 0.72) * (TONES - 1)));
        g[i] = Math.max(R.chars.length > 20 ? 2 : 1, Math.min(G - 1, Math.round(Math.pow(d, 0.85) * (G - 1) + jit)));
      }
    }
    grids[a.id] = { t: out, g: g, b: b, count: 0 };
    for (var k = 0; k < N; k++) if (out[k]) grids[a.id].count++;
    return grids[a.id];
  }

  // ------------------------------------------------------------------ drawing cells
  function put(L, at, i, g, t) { L.x.drawImage(at.canvas, g * cw, t * ch, cw, ch, (i % cols) * cw, ((i / cols) | 0) * ch, cw, ch); }
  function clearCell(L, i) { L.x.clearRect((i % cols) * cw, ((i / cols) | 0) * ch, cw, ch); }
  function setCell(i, g, t, sname, ember) {   // t: 0 = empty, else tone 1..TONES
    clearCell(BASE, i); clearCell(LIT, i);
    showT[i] = t; showG[i] = g; showS[i] = SCRIPT_IDS.indexOf(sname);
    if (!t) return;
    var at = atlases(sname);
    if (ember) { put(BASE, at.lit, i, g, Math.min(TONES - 1, t + 6)); put(LIT, at.lit, i, g, TONES - 1); }
    else { put(BASE, at.base, i, g, t - 1); put(LIT, at.lit, i, g, t - 1); }
  }
  function paintAll(gr, sname) {
    BASE.x.clearRect(0, 0, BASE.c.width, BASE.c.height); LIT.x.clearRect(0, 0, LIT.c.width, LIT.c.height);
    showT.fill(0);
    var at = atlases(sname), si = SCRIPT_IDS.indexOf(sname);
    for (var i = 0; i < N; i++) {
      var t = gr.t[i]; if (!t) continue;
      put(BASE, at.base, i, gr.g[i], t - 1); put(LIT, at.lit, i, gr.g[i], t - 1);
      showT[i] = t; showG[i] = gr.g[i]; showS[i] = si;
    }
  }
  // a soft glow under the gold, rebuilt from the lit layer at quarter size
  function bloom() {
    var b = BLOOM.x; b.clearRect(0, 0, BLOOM.c.width, BLOOM.c.height);
    b.filter = 'blur(' + Math.max(2, Math.round(3 * dpr)) + 'px)';
    b.drawImage(LIT.c, 0, 0, BLOOM.c.width, BLOOM.c.height);
    b.filter = 'none';
  }
  function paintAmbient() {
    AMB.x.clearRect(0, 0, AMB.c.width, AMB.c.height);
    for (var i = 0; i < N; i++) ambient(i, false);
  }
  function ambient(i, redraw) {
    var x = i % cols, y = (i / cols) | 0;
    if (redraw) clearCell(AMB, i);
    var h = E.hash(x * 1.31 + (redraw ? Math.random() * 99 : 0), y * 0.77);
    var n = E.fbm(x * 0.02, y * 0.035);
    if (h > 0.07 + n * 0.09) { ambT[i] = 0; return; }
    var s = SCRIPT_IDS[(E.hash(x * 0.05 | 0, y * 0.08 | 0) * 4) | 0], at = atlases(s);
    var t = (E.hash(y, x) * 2.2) | 0;
    var g = 2 + ((E.hash(x + 7, y + 3) * (at.base.G - 3)) | 0);
    ambT[i] = t; ambG[i] = g; ambS[i] = SCRIPT_IDS.indexOf(s);
    put(AMB, at.base, i, g, t);
  }

  // ------------------------------------------------------------------ frame
  function compose(now) {
    ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
    ctx.fillStyle = '#050403'; ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(AMB.c, 0, 0);
    ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = 0.62;
    ctx.drawImage(BLOOM.c, 0, 0, canvas.width, canvas.height);
    ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
    ctx.drawImage(BASE.c, 0, 0);
    // the light: follows the cursor, or wanders slowly over the portrait
    var b = cur ? cur.b : { c0: 0, r0: 0, bc: cols, br: rows };
    var cx, cy;
    if (mouse.on) { mouse.sx += (mouse.x * dpr - mouse.sx) * 0.25; mouse.sy += (mouse.y * dpr - mouse.sy) * 0.25; cx = mouse.sx; cy = mouse.sy; }
    else { cx = (b.c0 + b.bc * (0.5 + Math.sin(now / 3100) * 0.3)) * cw; cy = (b.r0 + b.br * (0.42 + Math.cos(now / 4300) * 0.24)) * ch; mouse.sx = cx; mouse.sy = cy; }
    var rad = Math.max(b.bc * cw, b.br * ch) * (mouse.on ? 0.22 : 0.3);
    var m = MASK.x;
    m.globalCompositeOperation = 'source-over'; m.clearRect(0, 0, MASK.c.width, MASK.c.height);
    var lg = m.createRadialGradient(cx, cy, 0, cx, cy, rad);
    lg.addColorStop(0, 'rgba(0,0,0,1)'); lg.addColorStop(0.5, 'rgba(0,0,0,0.5)'); lg.addColorStop(1, 'rgba(0,0,0,0)');
    m.fillStyle = lg; m.fillRect(Math.max(0, cx - rad), Math.max(0, cy - rad), rad * 2, rad * 2);
    m.globalCompositeOperation = 'source-in'; m.drawImage(LIT.c, 0, 0);
    ctx.drawImage(MASK.c, 0, 0);
    if (mouse.on && !still) lens(cx, cy);
    if (P.n) dust(now);
  }

  // the lens: a reading glass. Letters under the cursor swell to a readable size and brighten.
  var LZ = 4;
  function lensAtlas(name) {
    if (!LENS[name]) LENS[name] = E.atlas(name, cw * LZ, ch * LZ, TONES, 1);
    return LENS[name];
  }
  function lens(cx, cy) {
    var R = (phone ? 80 : 128) * dpr, R2 = R * R, AMP = 2.3;
    var c0 = Math.max(0, Math.floor((cx - R) / cw)), c1 = Math.min(cols - 1, Math.ceil((cx + R) / cw));
    var r0 = Math.max(0, Math.floor((cy - R) / ch)), r1 = Math.min(rows - 1, Math.ceil((cy + R) / ch));
    ctx.save();
    ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2);
    ctx.fillStyle = 'rgba(5,4,3,0.94)'; ctx.fill(); ctx.clip();
    var list = [];
    for (var y = r0; y <= r1; y++) {
      for (var x = c0; x <= c1; x++) {
        var px = x * cw + cw / 2, py = y * ch + ch / 2, dx = px - cx, dy = py - cy, d2 = dx * dx + dy * dy;
        if (d2 > R2) continue;
        var i = y * cols + x;
        if (showT[i]) list.push(d2, i, showT[i] - 1, showG[i], showS[i]);
        else if (ambT[i]) list.push(d2, i, ambT[i], ambG[i], ambS[i]);
      }
    }
    // far letters first, so the magnified centre sits on top
    var n = list.length / 5, ord = new Array(n);
    for (var k = 0; k < n; k++) ord[k] = k;
    ord.sort(function (p, q) { return list[q * 5] - list[p * 5]; });
    for (var o = 0; o < n; o++) {
      var b = ord[o] * 5, ii = list[b + 1], xx = ii % cols, yy = (ii / cols) | 0;
      var ddx = xx * cw + cw / 2 - cx, ddy = yy * ch + ch / 2 - cy, dd = Math.sqrt(list[b]) / R, q = 1 - dd;
      var sc = 1 + AMP * q * q;
      var at = lensAtlas(SCRIPT_IDS[list[b + 4]]);
      var tone = Math.min(TONES - 1, list[b + 2] + Math.round(q * 6));
      var w = cw * sc, hgt = ch * sc;
      ctx.globalAlpha = Math.min(1, 0.35 + q * 1.4);
      ctx.drawImage(at.canvas, list[b + 3] * at.cw, tone * at.ch, at.cw, at.ch, cx + ddx * sc - w / 2, cy + ddy * sc - hgt / 2, w, hgt);
    }
    ctx.globalAlpha = 1;
    ctx.restore();
    // the rim of the glass
    ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2);
    ctx.strokeStyle = 'rgba(241,203,127,0.35)'; ctx.lineWidth = Math.max(1, dpr); ctx.stroke();
  }

  function spawn(i, g, t, s) {
    if (P.n >= P.max) return;
    var k = P.n++;
    P.x[k] = (i % cols) * cw; P.y[k] = ((i / cols) | 0) * ch;
    P.vx[k] = (Math.random() - 0.3) * 0.6 * dpr; P.vy[k] = (-0.3 - Math.random() * 0.8) * dpr;
    P.life[k] = 0.75 + Math.random() * 0.5; P.g[k] = g; P.t[k] = t; P.s[k] = s;
  }
  function dust(now) {
    var tt = now * 0.00025, n = P.n, w = 0;
    for (var k = 0; k < n; k++) {
      var life = P.life[k] - 0.011;
      if (life <= 0) continue;
      var a = E.noise(P.x[k] * 0.004 / dpr + tt, P.y[k] * 0.004 / dpr) * 6.283 * 1.6;
      var vx = P.vx[k] * 0.965 + (Math.cos(a) * 0.09 + 0.05) * dpr, vy = P.vy[k] * 0.965 + (Math.sin(a) * 0.09 - 0.06) * dpr;
      P.x[w] = P.x[k] + vx; P.y[w] = P.y[k] + vy; P.vx[w] = vx; P.vy[w] = vy; P.life[w] = life; P.g[w] = P.g[k]; P.t[w] = P.t[k]; P.s[w] = P.s[k];
      w++;
    }
    P.n = w;
    for (var j = 0; j < w; j++) {
      var at = atlases(SCRIPT_IDS[P.s[j]]);
      ctx.globalAlpha = Math.min(1, P.life[j] * 1.3);
      ctx.drawImage(at.lit.canvas, P.g[j] * cw, Math.min(TONES - 1, P.t[j] + 4) * ch, cw, ch, P.x[j], P.y[j], cw, ch);
    }
    ctx.globalAlpha = 1;
  }

  // ------------------------------------------------------------------ dissolve
  function begin(nextIdx) {
    var a = art[nextIdx], ng = gridFor(a), og = cur;
    var ox = ng.b.c0 + ng.b.bc * (0.3 + Math.random() * 0.4), oy = ng.b.r0 + ng.b.br * (0.25 + Math.random() * 0.5);
    var span = Math.hypot(Math.max(cols, 1), Math.max(rows * 1.62, 1));
    var cells = [], when = new Float32Array(N), seed = Math.random() * 50;
    for (var i = 0; i < N; i++) {
      if (!(og && og.t[i]) && !ng.t[i]) continue;
      var x = i % cols, y = (i / cols) | 0;
      var dist = Math.hypot(x - ox, (y - oy) * 1.62) / span;
      when[i] = 0.02 + 0.7 * Math.min(1, E.fbm(x * 0.028 + seed, y * 0.045) * 0.75 + dist * 0.9 - 0.12);
      cells.push(i);
    }
    cells.sort(function (p, q) { return when[p] - when[q]; });
    tr = { a: a, ng: ng, og: og, os: curScript, cells: cells, when: when, phase: new Uint8Array(N), lo: 0, hi: 0, t0: performance.now(), frame: 0 };
    idx = nextIdx; caption(a, ng, true);
  }
  function step(now) {
    if (!tr) return;
    var p = (now - tr.t0) / DUR, cells = tr.cells, when = tr.when, ph = tr.phase, og = tr.og, ng = tr.ng, os = tr.os, ns = tr.a.script;
    var osi = SCRIPT_IDS.indexOf(os);
    tr.frame++;
    if (tr.frame % 5 === 0) bloom();
    while (tr.hi < cells.length && when[cells[tr.hi]] - EMBER <= p) tr.hi++;
    for (var k = tr.lo; k < tr.hi; k++) {
      var i = cells[k], w = when[i], s = ph[i];
      if (s === 4) { if (k === tr.lo) tr.lo++; continue; }
      if (p < w) {                                             // ember: the old letter flares before it goes
        if (s === 0) { ph[i] = 1; if (og && og.t[i]) setCell(i, og.g[i], og.t[i], os, true); }
      } else if (p < w + GAP) {                                // gone: it lifts away as dust
        if (s < 2) { ph[i] = 2; if (og && og.t[i]) { if (E.hash(i, 3) < (phone ? 0.3 : 0.42)) spawn(i, og.g[i], og.t[i], osi); } setCell(i, 0, 0, ns); }
      } else if (p < w + GAP + SCR) {                          // the new letter is written in, scrambling
        if (ng.t[i] && (s < 3 || (k + tr.frame) % 3 === 0)) { ph[i] = 3; setCell(i, 1 + ((Math.random() * (atlases(ns).base.G - 2)) | 0), Math.min(TONES, ng.t[i] + 3), ns); }
        else if (s < 3) ph[i] = 3;
      } else {
        ph[i] = 4; setCell(i, ng.g[i], ng.t[i], ns);
        if (k === tr.lo) tr.lo++;
      }
    }
    if (p > 1 + EMBER + GAP + SCR) {
      for (var j = 0; j < cells.length; j++) if (ph[cells[j]] !== 4) setCell(cells[j], ng.g[cells[j]], ng.t[cells[j]], ns);
      cur = ng; curScript = ns; tr = null; bloom(); schedule();
    }
  }

  function caption(a, g, anim) {
    if (cap) {
      cap.innerHTML = '<span class="v-art-t">' + a.title + '</span><span class="v-art-n">' + a.note + '</span><span class="v-art-c">Drawn in ' + g.count.toLocaleString('en-US') + ' ' + a.word + '</span>';
      if (anim) { cap.classList.remove('is-in'); void cap.offsetWidth; cap.classList.add('is-in'); }
    }
    if (dotsEl) [].forEach.call(dotsEl.children, function (d, k) { d.setAttribute('aria-current', k === idx ? 'true' : 'false'); });
  }

  // ------------------------------------------------------------------ loop and control
  function loop(now) {
    if (!visible) { running = false; return; }
    if (now - lastFrame > 12) { step(now); compose(now); twinkle(); lastFrame = now; }
    requestAnimationFrame(loop);
  }
  function twinkle() {
    var n = phone ? 40 : 110;
    for (var k = 0; k < n; k++) { var i = (Math.random() * N) | 0; if (!showT[i]) ambient(i, true); }
  }
  function start() { if (!running && ready && !still) { running = true; requestAnimationFrame(loop); } }
  function schedule() { clearTimeout(holdTimer); if (!still) holdTimer = setTimeout(advance, HOLD); }
  function advance(to) {
    if (!ready || tr) return;
    var n = typeof to === 'number' ? to : (idx + 1) % art.length;
    if (n === idx) return;
    ensure(n).then(function () {
      if (!visible || document.hidden) { holdTimer = setTimeout(advance, 1500); return; }
      if (still) { var g = gridFor(art[n]); idx = n; paintAll(g, art[n].script); bloom(); cur = g; curScript = art[n].script; caption(art[n], g); compose(0); return; }
      begin(n); start();
      ensure((n + 1) % art.length);
    });
  }
  function ensure(i) {
    var a = art[i];
    if (imgs[a.id]) return Promise.resolve();
    return new Promise(function (res) {
      var im = new Image(); im.decoding = 'async';
      im.onload = function () {
        var done = function () { imgs[a.id] = im; res(); };
        if (im.decode) im.decode().then(done, done); else done();   // decoded off the main thread, so sampling it costs nothing later
      };
      im.onerror = function () { res(); };
      im.src = '/assets/glyph/' + a.id + '-' + (phone ? 'm' : 'd') + '.webp?v=5';
    });
  }

  function build() {
    measure();
    paintAmbient();
    var a = art[idx], g = gridFor(a);
    paintAll(g, a.script); cur = g; curScript = a.script; tr = null;
    bloom(); caption(a, g);
    compose(performance.now());
  }

  /**
   * The first build, in short slices. It paints exactly what build() paints, in the same order, but hands the main
   * thread back every few milliseconds, so the page stays responsive on a slow phone while ~30,000 letters are laid.
   */
  var SLICE = 7;
  function buildSliced() {
    var a, g, at, si;
    var steps = [
      function () { measure(); AMB.x.clearRect(0, 0, AMB.c.width, AMB.c.height); },
      function () { atlases('cuneiform'); },
      function () { atlases('hebrew'); },
      function () { atlases('greek'); },
      function () { atlases('latin'); },
      ranged(function (i) { ambient(i, false); }, [AMB]),
      function () {
        a = art[idx]; g = gridFor(a); at = atlases(a.script); si = SCRIPT_IDS.indexOf(a.script);
        BASE.x.clearRect(0, 0, BASE.c.width, BASE.c.height); LIT.x.clearRect(0, 0, LIT.c.width, LIT.c.height); showT.fill(0);
      },
      ranged(function (i) {
        var t = g.t[i]; if (!t) return;
        put(BASE, at.base, i, g.g[i], t - 1); put(LIT, at.lit, i, g.g[i], t - 1);
        showT[i] = t; showG[i] = g.g[i]; showS[i] = si;
      }, [BASE, LIT]),
      function () { cur = g; curScript = a.script; tr = null; bloom(); },
      function () { caption(a, g); compose(performance.now()); }
    ];
    // a step over every cell, resumable: returns true while there is more to do
    function ranged(fn, layers) {
      var i = 0;
      return function (deadline) {
        while (i < N) {
          var end = Math.min(N, i + 400);
          for (; i < end; i++) fn(i);
          if (performance.now() > deadline) break;
        }
        settle(layers);
        return i < N;
      };
    }
    // Canvas drawing is recorded and only turned into pixels when the layer is next read. Reading one pixel of each
    // layer after every slice makes that happen a little at a time, instead of all at once on the first frame.
    var probe = document.createElement('canvas'); probe.width = probe.height = 1;
    var px = probe.getContext('2d');
    function settle(layers) { for (var j = 0; j < layers.length; j++) px.drawImage(layers[j].c, 0, 0, 1, 1, 0, 0, 1, 1); }
    return new Promise(function (res) {
      var k = 0;
      (function run() {
        var deadline = performance.now() + SLICE;
        while (k < steps.length) {
          if (!steps[k](deadline)) k++;
          if (performance.now() > deadline) break;
        }
        if (k < steps.length) setTimeout(run, 0); else res();
      })();
    });
  }

  // ------------------------------------------------------------------ boot
  var hero = host.closest('.v-hero') || host.parentNode;
  hero.addEventListener('pointermove', function (e) {
    if (e.pointerType === 'touch') return;
    var r = canvas.getBoundingClientRect(); mouse.x = e.clientX - r.left; mouse.y = e.clientY - r.top;
    if (!mouse.on) { mouse.sx = mouse.x * dpr; mouse.sy = mouse.y * dpr; }
    mouse.on = true;
  });
  hero.addEventListener('pointerleave', function () { mouse.on = false; });
  host.addEventListener('click', function () { clearTimeout(holdTimer); advance(); });
  if (dotsEl) dotsEl.addEventListener('click', function (e) { var b = e.target.closest('[data-i]'); if (b) { clearTimeout(holdTimer); advance(+b.dataset.i); } });
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { visible = es[0].isIntersecting; if (visible) start(); }, { threshold: 0.02 }).observe(host);
  document.addEventListener('visibilitychange', function () { visible = !document.hidden; if (visible) start(); });
  var lastW = 0, rz;
  window.addEventListener('resize', function () {
    clearTimeout(rz);
    rz = setTimeout(function () { if (!ready || Math.abs(host.clientWidth - lastW) < 2) return; lastW = host.clientWidth; build(); }, 200);
  }, { passive: true });

  // The data, the fonts and the first plate are requested as soon as this script runs (network only); the letters are
  // laid once the page has loaded and painted, so the headline and the search box are never held up by the portrait.
  var early = Promise.all([fetch('/data/glyph-art.json?v=5').then(function (r) { return r.json(); }), E.loadFonts()]).then(function (res) {
    art = res[0];
    return ensure(0);
  });
  early.catch(function () {});
  function boot() {
    early.then(function () {
      if (dotsEl) dotsEl.innerHTML = art.map(function (a, k) { return '<button type="button" data-i="' + k + '" aria-label="Show ' + a.title + '"></button>'; }).join('');
      lastW = host.clientWidth;
      return buildSliced();
    }).then(function () {
      if (Math.abs(host.clientWidth - lastW) >= 2) { lastW = host.clientWidth; build(); }   // the window changed size while the letters were being laid
      ready = true;
      host.classList.add('is-ready');
      ensure(1); schedule(); start();
    }).catch(function () {});
  }
  function afterPaint() { requestAnimationFrame(function () { setTimeout(boot, 30); }); }
  if (document.readyState === 'complete') afterPaint(); else window.addEventListener('load', afterPaint);
})();
