/* Theosis Library: the home page hero (a wall of documents lit by a lamp that follows the
   pointer, with dust in the light) and scroll reveals. No dependencies. */
(function () {
  'use strict';
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ---------- reveal on scroll ----------
  var rev = [].slice.call(document.querySelectorAll('.v-reveal'));
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (ents) {
      ents.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    rev.forEach(function (x) { io.observe(x); });
  } else rev.forEach(function (x) { x.classList.add('is-in'); });

  // ---------- the lamp ----------
  var hero = document.querySelector('.v-hero');
  if (!hero) return;
  // The lamp belongs to the wall-of-documents hero. A hero without the lamp layers (the glyph hero) has nothing to
  // light, so nothing is animated here: no per-frame style work for an effect that is not on the page.
  if (!hero.querySelector('.v-dark, .v-glow, .v-dust')) return;
  var canvas = hero.querySelector('.v-dust');
  var W = 0, H = 0, dpr = Math.min(window.devicePixelRatio || 1, 2);
  var lx = 0.5, ly = 0.42, tx = 0.5, ty = 0.42, following = false, lastMove = 0, t0 = performance.now(), visible = true;
  var finePointer = window.matchMedia && window.matchMedia('(pointer: fine)').matches;
  function size() {
    var r = hero.getBoundingClientRect(); W = r.width; H = r.height;
    if (canvas) { canvas.width = W * dpr; canvas.height = H * dpr; }
    hero.style.setProperty('--tr', Math.max(170, Math.min(300, W * 0.17)) + 'px');
  }
  size();
  window.addEventListener('resize', size);
  if (finePointer) {
    hero.addEventListener('pointermove', function (ev) {
      var r = hero.getBoundingClientRect();
      tx = (ev.clientX - r.left) / r.width; ty = (ev.clientY - r.top) / r.height;
      following = true; lastMove = performance.now();
    });
    hero.addEventListener('pointerleave', function () { following = false; });
  }
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (ents) { visible = ents[0].isIntersecting; if (visible) loop(); }, { threshold: 0 }).observe(hero);
  }

  var ctx = canvas && canvas.getContext ? canvas.getContext('2d') : null;
  var motes = [];
  for (var i = 0; i < 70; i++) motes.push({ x: Math.random(), y: Math.random(), r: Math.random() * 1.6 + 0.4, vx: (Math.random() - 0.5) * 0.00012, vy: -Math.random() * 0.00016 - 0.00003, p: Math.random() * 6.28 });

  var raf = 0;
  function loop() {
    if (raf) return;
    raf = requestAnimationFrame(frame);
  }
  function frame(now) {
    raf = 0;
    var t = (now - t0) / 1000;
    if (!following || now - lastMove > 5000) {
      following = false;
      tx = 0.5 + 0.36 * Math.sin(t * 0.11) * Math.cos(t * 0.037);
      ty = 0.46 + 0.3 * Math.sin(t * 0.17 + 1.3);
    }
    var k = following ? 0.14 : 0.025;
    lx += (tx - lx) * k; ly += (ty - ly) * k;
    var flicker = 1 + Math.sin(t * 7.3) * 0.012 + Math.sin(t * 13.1) * 0.008;
    hero.style.setProperty('--mx', (lx * 100).toFixed(2) + '%');
    hero.style.setProperty('--my', (ly * 100).toFixed(2) + '%');
    hero.style.setProperty('--fl', flicker.toFixed(3));
    if (ctx) {
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, W, H);
      var cx = lx * W, cy = ly * H, rad = Math.max(170, Math.min(300, W * 0.17)) * 1.25;
      for (var j = 0; j < motes.length; j++) {
        var m = motes[j];
        m.x += m.vx + Math.sin(t * 0.6 + m.p) * 0.00005; m.y += m.vy;
        if (m.y < -0.02) { m.y = 1.02; m.x = Math.random(); }
        if (m.x < -0.02) m.x = 1.02; if (m.x > 1.02) m.x = -0.02;
        var px = m.x * W, py = m.y * H, d = Math.hypot(px - cx, py - cy);
        if (d > rad) continue;
        var a = (1 - d / rad) * (0.55 + 0.45 * Math.sin(t * 2 + m.p));
        ctx.beginPath();
        ctx.fillStyle = 'rgba(255,226,170,' + (a * 0.75).toFixed(3) + ')';
        ctx.arc(px, py, m.r, 0, 6.283);
        ctx.fill();
      }
    }
    if (visible && !reduce) loop();
  }
  if (reduce) { hero.style.setProperty('--mx', '50%'); hero.style.setProperty('--my', '40%'); }
  else loop();
})();
