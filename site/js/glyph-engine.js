/**
 * Theosis Library: glyph engine shared by the hero portraits and the columns.
 * Ancient alphabets, each ranked by how much ink its letters carry, pre-drawn into sprite atlases
 * (one glyph x one gold tone per tile), so tens of thousands of letters cost one image copy each.
 */
(function () {
  'use strict';
  var SCRIPTS = {
    greek: { font: '"Gentium Plus", "Noto Serif", "Palatino Linotype", Georgia, serif',
      chars: 'ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩϹαβγδεζηθικλμνξοπρστυφχψω' },
    latin: { font: '"Gentium Plus", "Noto Serif", "Palatino Linotype", Georgia, serif',
      chars: 'ABCDEFGHIKLMNOPQRSTVXY' },
    hebrew: { font: '"Noto Serif Hebrew", "Times New Roman", serif',
      chars: 'אבגדהוזחטיכלמנסעפצקרשתךםןףץ' },
    cuneiform: { font: '"Noto Sans Cuneiform", "Segoe UI Historic", sans-serif',
      chars: '𒀀𒀭𒁀𒁍𒂗𒃻𒄀𒄑𒄭𒅆𒆠𒆳𒇻𒈗𒈠𒉺𒊏𒊕𒋗𒌋𒌓𒍪𒁹𒀸𒐊𒐋𒐌𒑱𒄿𒉌𒈾𒆷𒌑𒊭𒋛𒀜' }
  };
  var LIGHT = ['·', '˙', '.'];   // the faintest tones are dots in every script
  var fontReady = null;

  function loadFonts() {
    if (fontReady) return fontReady;
    // the three hero fonts, cut down to the letters used above, served from the site (scripts/fetch_fonts.py)
    var l = document.createElement('link');
    l.rel = 'stylesheet';
    l.href = '/css/fonts-glyph.css';
    document.head.appendChild(l);
    var wait = function (f, s) { return document.fonts && document.fonts.load ? document.fonts.load(f, s).catch(function () {}) : Promise.resolve(); };
    fontReady = new Promise(function (res) {
      var done = false, finish = function () { if (!done) { done = true; res(); } };
      // The stylesheet only names the faces; the letters are drawn on a canvas, which never waits for a font. So wait
      // for the three files themselves. Without this a first visit drew every portrait in whatever system fonts the
      // device had, and only return visits (fonts already cached) saw the real letters.
      l.onload = function () {
        Promise.all([
          wait('700 20px "Gentium Plus"', SCRIPTS.greek.chars + SCRIPTS.latin.chars + LIGHT.join('')),
          wait('700 20px "Noto Sans Cuneiform"', SCRIPTS.cuneiform.chars),
          wait('700 20px "Noto Serif Hebrew"', SCRIPTS.hebrew.chars)
        ]).then(finish, finish);
      };
      l.onerror = finish;
      setTimeout(finish, 3500);
    });
    return fontReady;
  }

  // rank a script's letters by ink coverage (light to heavy); falls back to Greek if its font did not load
  var ranked = {};
  function rank(name) {
    if (ranked[name]) return ranked[name];
    var s = SCRIPTS[name] || SCRIPTS.greek, c = document.createElement('canvas'), x = c.getContext('2d', { willReadFrequently: true });
    c.width = 40; c.height = 40;
    var chars = Array.from(s.chars), cov = [];
    chars.forEach(function (ch) {
      x.clearRect(0, 0, 40, 40); x.font = '700 30px ' + s.font; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = '#fff'; x.fillText(ch, 20, 21);
      var d = x.getImageData(0, 0, 40, 40).data, sum = 0;
      for (var i = 3; i < d.length; i += 4) sum += d[i];
      cov.push({ ch: ch, v: sum });
    });
    var vs = cov.map(function (o) { return o.v; }), mean = vs.reduce(function (a, b) { return a + b; }, 0) / vs.length;
    var spread = Math.sqrt(vs.reduce(function (a, b) { return a + (b - mean) * (b - mean); }, 0) / vs.length) / (mean || 1);
    if (name !== 'greek' && spread < 0.06) return (ranked[name] = rank('greek'));   // tofu boxes: the font is missing
    cov.sort(function (a, b) { return a.v - b.v; });
    ranked[name] = { font: s.font, chars: LIGHT.concat(cov.map(function (o) { return o.ch; })) };
    return ranked[name];
  }

  function gold(t) {   // deep bronze -> gold -> pale illumination
    t = Math.max(0, Math.min(1, t));
    return 'rgb(' + Math.round(40 + 215 * Math.pow(t, 0.8)) + ',' + Math.round(22 + 200 * Math.pow(t, 1.1)) + ',' + Math.round(8 + 140 * Math.pow(t, 1.9)) + ')';
  }

  /**
   * Atlas: TONES rows x glyph columns. Tile (g, t) is glyph g drawn in gold tone t (+lift for the lit layer),
   * fitted inside one cell (cw x ch device pixels) so neighbouring cells never overlap.
   */
  function atlas(name, cw, ch, tones, lift) {
    var r = rank(name), G = r.chars.length;
    var c = document.createElement('canvas'); c.width = G * cw; c.height = tones * ch;
    var x = c.getContext('2d');
    var fs = ch * 0.86;
    x.font = '700 ' + fs + 'px ' + r.font;
    var maxW = 1;
    r.chars.forEach(function (g) { maxW = Math.max(maxW, x.measureText(g).width); });
    var sx = Math.min(1, (cw * 1.02) / maxW);
    x.textAlign = 'center'; x.textBaseline = 'middle';
    for (var t = 0; t < tones; t++) {
      x.fillStyle = gold(t / (tones - 1) * (1 - lift * 0.15) + lift * 0.42);
      for (var g = 0; g < G; g++) {
        x.save(); x.beginPath(); x.rect(g * cw, t * ch, cw, ch); x.clip();
        x.translate(g * cw + cw / 2, t * ch + ch * 0.54); x.scale(sx, 1);
        x.fillText(r.chars[g], 0, 0);
        x.restore();
      }
    }
    return { canvas: c, G: G, T: tones, cw: cw, ch: ch };
  }

  // cheap smooth value noise for organic fronts and drifting dust
  function hash(x, y) { var h = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return h - Math.floor(h); }
  function noise(x, y) {
    var ix = Math.floor(x), iy = Math.floor(y), fx = x - ix, fy = y - iy;
    var u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy);
    var a = hash(ix, iy), b = hash(ix + 1, iy), c = hash(ix, iy + 1), d = hash(ix + 1, iy + 1);
    return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
  }
  function fbm(x, y) { return noise(x, y) * 0.55 + noise(x * 2.1, y * 2.1) * 0.28 + noise(x * 4.3, y * 4.3) * 0.17; }

  window.TheosisGlyphs = { loadFonts: loadFonts, rank: rank, atlas: atlas, gold: gold, noise: noise, fbm: fbm, hash: hash };
})();
