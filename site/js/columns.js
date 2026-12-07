/**
 * Theosis Library: the Columns (Round 5).
 * A pair of Corinthian columns drawn in Latin capitals stand at the edges of every page: abacus, acanthus capital
 * with volutes, fluted shaft with entasis, Attic base and plinth, lit from the left and weathered. As you read down,
 * they break from the top like Gibbon's Decline and Fall, shedding letters that fall away as dust; scroll back up
 * and they stand whole again. Hidden on phones, where every pixel belongs to the text.
 */
(function () {
  'use strict';
  var E = window.TheosisGlyphs;
  if (!E) return;
  var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var TONES = 16, SCRIPT = 'latin';
  var sides = [], colW = 0, dpr = 1, cw, ch, cc, rr, cache = null, atl = null, prevBreak = null, P = null, raf = 0, frac = 0, shown = 0;

  function widthFor(w) { return w >= 1280 ? 84 : w >= 900 ? 64 : w >= 600 ? 44 : 0; }

  // stone: luminance of the column at (u across, v down), or -1 outside it
  function stone(u, v) {
    var x = u - 0.5, w, lum, sh;
    function cyl(half, ax) { var t = Math.max(-1, Math.min(1, ax / half)); var th = Math.asin(t); return { th: th, l: 0.22 + 0.78 * Math.max(0, Math.cos(th + 0.75)) }; }
    if (v < 0.024) {                                          // abacus, concave sides
      w = 0.5 - 0.035 * Math.sin(Math.min(1, v / 0.024) * Math.PI);
      if (Math.abs(x) > w) return -1;
      lum = 0.7 - Math.abs(x) * 0.5 + (v < 0.004 || v > 0.02 ? 0.22 : 0);
      return lum;
    }
    if (v < 0.15) {                                           // Corinthian capital: flared bell, two rows of acanthus, volutes, rosette
      var cv = (v - 0.024) / 0.126;                           // 0 at the abacus, 1 at the astragal
      w = 0.47 - cv * 0.085;
      var ax = Math.abs(x);
      // volutes: bright spirals curling out under the corners of the abacus
      var vx = ax - (w - 0.035), vy = (cv - 0.13) * 0.62, vr = Math.sqrt(vx * vx + vy * vy);
      if (cv < 0.34 && vr < 0.075) { var sp = Math.sin(Math.atan2(vy, vx) + vr * 150); return sp > -0.2 ? 0.98 - vr * 4 : 0.12; }
      // rosette at the centre of the abacus
      if (cv < 0.2 && ax < 0.06) { var rr2 = Math.sqrt(x * x + Math.pow((cv - 0.1) * 0.6, 2)); return rr2 < 0.045 ? (Math.sin(Math.atan2(cv - 0.1, x) * 8) > 0 ? 0.95 : 0.55) : 0.15; }
      if (ax > w) return -1;
      sh = cyl(w, x);
      var s2 = x / w;                                          // -1..1 across the bell
      var lower = cv > 0.56, lv = lower ? (cv - 0.56) / 0.44 : (cv - 0.22) / 0.34;
      if (!lower && cv < 0.22) {                              // stalks (caulicoli) rising to the volutes
        var stalk = Math.abs(Math.abs(s2) - 0.55 + cv * 0.9) < 0.11;
        return stalk ? sh.l * 0.95 : sh.l * 0.22;
      }
      var n = lower ? 4 : 3, off = lower ? 0 : 0.5;            // leaves across the visible face
      var fr = (s2 * n / 2 + off + 10) % 1;
      var half = 0.46 * (0.35 + 0.65 * Math.pow(Math.max(0, lv), 0.6));  // leaves narrow toward their curling tips
      var inLeaf = Math.abs(fr - 0.5) < half;
      if (!inLeaf) return sh.l * 0.16;                        // dark gaps between the leaves
      var rib = Math.abs(fr - 0.5) < 0.05 ? 0.25 : 0;         // the central rib catches the light
      var lobe = Math.sin(lv * 26) * 0.12;                    // serrated edges
      var tip = lv < 0.15 ? 0.25 : 0;                         // the curled tip is brightest
      return Math.min(1, sh.l * (0.72 + lobe) + rib + tip);
    }
    if (v < 0.162) { w = 0.39; if (Math.abs(x) > w) return -1; return cyl(w, x).l * 1.1 + 0.08; }   // astragal
    if (v < 0.885) {                                          // fluted shaft with entasis
      var sv = (v - 0.162) / 0.723;
      w = 0.36 + 0.022 * Math.sin(Math.min(1, sv * 1.15) * Math.PI) + sv * 0.03;
      if (Math.abs(x) > w) return -1;
      sh = cyl(w, x);
      var flute = Math.cos(sh.th * 12);
      var groove = flute > 0.2 ? 1 : 0.4 + 0.6 * Math.max(0, (flute + 0.8) / 1.0);
      var edge = Math.abs(flute - 0.2) < 0.12 ? 0.18 : 0;    // the fillet catches the light
      lum = sh.l * (0.42 + 0.58 * groove) + edge * sh.l;
      return lum;
    }
    var bv = (v - 0.885) / 0.115;                             // Attic base: torus, scotia, torus, plinth
    if (bv < 0.18) w = 0.4 + Math.sin(bv / 0.18 * Math.PI) * 0.03;
    else if (bv < 0.32) w = 0.38;
    else if (bv < 0.58) w = 0.43 + Math.sin((bv - 0.32) / 0.26 * Math.PI) * 0.04;
    else w = 0.49;
    if (Math.abs(x) > w) return -1;
    if (bv >= 0.58) return 0.55 - Math.abs(x) * 0.4 + (bv < 0.62 ? 0.25 : 0);
    sh = cyl(w, x);
    return bv >= 0.18 && bv < 0.32 ? sh.l * 0.35 : sh.l * 1.05;
  }

  function build() {
    var vw = window.innerWidth;
    colW = widthFor(vw);
    document.body.style.paddingLeft = colW ? colW + 'px' : '';
    document.body.style.paddingRight = colW ? colW + 'px' : '';
    sides.forEach(function (s) { s.c.style.display = colW ? 'block' : 'none'; });
    if (!colW) return;
    var vh = window.innerHeight;
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    cw = Math.max(3, Math.round(2.3 * dpr)); ch = Math.round(cw * 1.62);
    cc = Math.ceil(colW * dpr / cw); rr = Math.ceil(vh * dpr / ch);
    atl = { base: E.atlas(SCRIPT, cw, ch, TONES, 0), lit: E.atlas(SCRIPT, cw, ch, TONES, 1) };
    cache = document.createElement('canvas'); cache.width = cc * cw; cache.height = rr * ch;
    var x = cache.getContext('2d'), G = atl.base.G;
    x.fillStyle = '#070605'; x.fillRect(0, 0, cache.width, cache.height);
    for (var r = 0; r < rr; r++) {
      for (var c = 0; c < cc; c++) {
        var u = (c + 0.5) / cc, v = (r + 0.5) / rr, l = stone(u, v);
        if (l < 0) continue;
        var weather = 0.78 + 0.34 * E.fbm(c * 0.18, r * 0.09), crack = E.fbm(c * 0.35 + 9, r * 0.04) > 0.71 ? 0.35 : 1;
        l = Math.max(0, Math.min(1, l * weather * crack));
        if (l < 0.05) continue;
        var g = Math.max(3, Math.min(G - 1, Math.round(Math.pow(l, 0.8) * (G - 1) + (E.hash(c, r) - 0.5) * 2)));
        x.drawImage(atl.base.canvas, g * cw, Math.round(l * (TONES - 1)) * ch, cw, ch, c * cw, r * ch, cw, ch);
      }
    }
    sides.forEach(function (s) {
      s.c.width = cc * cw; s.c.height = rr * ch;
      s.c.style.width = colW + 'px'; s.c.style.height = (rr * ch / dpr) + 'px';
    });
    P = { n: 0, max: 1600, x: new Float32Array(1600), y: new Float32Array(1600), vx: new Float32Array(1600), vy: new Float32Array(1600), life: new Float32Array(1600), g: new Uint8Array(1600), t: new Uint8Array(1600), side: new Uint8Array(1600) };
    prevBreak = null;
    draw();
  }

  // the broken top edge for this scroll position, in rows, one value per cell column
  function breakRows(f) {
    var out = new Float32Array(cc);
    if (f < 0.004) return out;
    var depth = Math.pow(f, 0.9) * 0.74;
    for (var c = 0; c < cc; c++) {
      var j = (E.fbm(c * 0.32, f * 2.5) - 0.5) * 0.09 + (E.hash(c, Math.floor(f * 40)) - 0.5) * 0.012;
      out[c] = Math.max(0, (depth + j * Math.min(1, f * 8)) * rr);
    }
    return out;
  }

  function draw() {
    raf = 0;
    if (!colW || !cache) return;
    var br = breakRows(frac);
    sides.forEach(function (s, si) {
      var x = s.x;
      x.clearRect(0, 0, s.c.width, s.c.height);
      x.save(); x.beginPath();
      for (var c = 0; c < cc; c++) { var top = Math.ceil(br[c]); x.rect(c * cw, top * ch, cw, (rr - top) * ch); }
      x.clip(); x.drawImage(cache, 0, 0); x.restore();
      // letters breaking off the edge fall away
      if (prevBreak && !still) {
        for (var cc2 = 0; cc2 < cc; cc2++) {
          var a = Math.ceil(prevBreak[cc2]), b = Math.ceil(br[cc2]);
          for (var r = a; r < b && r < rr; r++) {
            if (E.hash(cc2 + si * 31, r) > 0.55 || P.n >= P.max) continue;
            var l = stone((cc2 + 0.5) / cc, (r + 0.5) / rr); if (l < 0.08) continue;
            var k = P.n++;
            P.x[k] = cc2 * cw; P.y[k] = r * ch; P.vx[k] = (Math.random() - 0.5) * 0.8 * dpr; P.vy[k] = (Math.random() * 0.6 - 0.2) * dpr;
            P.life[k] = 1; P.g[k] = 3 + ((E.hash(r, cc2) * (atl.lit.G - 4)) | 0); P.t[k] = Math.round(Math.min(1, l) * (TONES - 1)); P.side[k] = si;
          }
        }
      }
    });
    prevBreak = br;
    if (P.n) {
      var w = 0;
      for (var k = 0; k < P.n; k++) {
        var life = P.life[k] - 0.018; if (life <= 0 || P.y[k] > rr * ch) continue;
        P.vy[k] += 0.16 * dpr; P.vx[k] *= 0.99;
        P.x[w] = P.x[k] + P.vx[k]; P.y[w] = P.y[k] + P.vy[k]; P.vx[w] = P.vx[k]; P.vy[w] = P.vy[k]; P.life[w] = life; P.g[w] = P.g[k]; P.t[w] = P.t[k]; P.side[w] = P.side[k]; w++;
      }
      P.n = w;
      for (var j = 0; j < w; j++) {
        var cx = sides[P.side[j]].x; cx.globalAlpha = Math.min(1, P.life[j] * 1.4);
        cx.drawImage(atl.lit.canvas, P.g[j] * cw, Math.min(TONES - 1, P.t[j] + 3) * ch, cw, ch, P.x[j], P.y[j], cw, ch);
      }
      sides.forEach(function (s) { s.x.globalAlpha = 1; });
      if (P.n) raf = requestAnimationFrame(draw);
    }
  }

  function onScroll() {
    var max = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
    frac = Math.min(1, Math.max(0, (window.pageYOffset || document.documentElement.scrollTop) / max));
    if (!raf) raf = requestAnimationFrame(draw);
  }

  function init() {
    ['left', 'right'].forEach(function (side) {
      var c = document.createElement('canvas');
      c.className = 'v-column v-column--' + side; c.setAttribute('aria-hidden', 'true');
      c.style.cssText = 'position:fixed;top:0;' + side + ':0;z-index:100;pointer-events:none;display:none;' + '';
      document.body.appendChild(c);
      sides.push({ c: c, x: c.getContext('2d') });
    });
    build(); onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
    var lw = window.innerWidth, lh = window.innerHeight, t;
    window.addEventListener('resize', function () {
      clearTimeout(t);
      t = setTimeout(function () { if (window.innerWidth === lw && Math.abs(window.innerHeight - lh) < 120) return; lw = window.innerWidth; lh = window.innerHeight; build(); onScroll(); }, 200);
    }, { passive: true });
  }
  // reserve the column space at once (no layout jump), draw when the fonts are in
  var w0 = widthFor(window.innerWidth);
  if (w0) { document.body.style.paddingLeft = w0 + 'px'; document.body.style.paddingRight = w0 + 'px'; }
  E.loadFonts().then(init);
})();
