/**
 * Theosis Library: Compare pages.
 * Above each manuscript's column sits the photograph of the page that carries the highlighted verse.
 * Scrolling the table, or tapping a verse, changes the verse and with it the photographs.
 * On narrow screens the English of each verse is repeated under its number, so photograph, original and
 * English are on screen together without scrolling sideways.
 */
(function () {
  'use strict';
  var box = document.querySelector('.cmp-scroll'), table = document.querySelector('.cmp-table');
  if (!box || !table) return;
  var head = table.tHead, rows = [].slice.call(table.tBodies[0].rows);
  var photos = [].slice.call(head.querySelectorAll('.cmp-photo'));
  var now = head.querySelector('.cmp-now');
  var active = null, pinned = false, timer = 0, raf = 0;

  // column index of each photograph's manuscript
  var cols = photos.map(function (b) { return b.parentNode.cellIndex; });

  photos.forEach(function (b) {
    b.addEventListener('click', function () {
      var img = b.querySelector('img');
      if (img && img.getAttribute('src') && window.openScan) window.openScan(img.getAttribute('src'));
    });
  });

  // Narrow screens: the English of each verse under its number.
  var narrow = window.matchMedia('(max-width: 900px)');
  function english() {
    var have = table.classList.contains('cmp-inline-en');
    if (narrow.matches && !have) {
      rows.forEach(function (r) {
        var k = r.querySelector('.cmp-kjv');
        if (!k || !k.textContent) return;
        var tr = document.createElement('tr'); tr.className = 'cmp-en-row'; tr.setAttribute('data-for', r.getAttribute('data-v'));
        var th = document.createElement('th'); th.className = 'cmp-v'; th.textContent = r.getAttribute('data-v');
        var td = document.createElement('td'); td.colSpan = r.cells.length - 1;
        var d = document.createElement('div'); d.className = 'cmp-en-inline'; d.lang = 'en'; d.textContent = k.textContent;
        td.appendChild(d); tr.appendChild(th); tr.appendChild(td);
        r.parentNode.insertBefore(tr, r);
      });
      table.classList.add('cmp-inline-en');
    } else if (!narrow.matches && have) {
      [].forEach.call(table.querySelectorAll('.cmp-en-row'), function (x) { x.remove(); });
      table.classList.remove('cmp-inline-en');
    }
  }
  english();
  if (narrow.addEventListener) narrow.addEventListener('change', english);

  function show(row) {
    if (!row || row === active) return;
    if (active) active.classList.remove('cmp-active');
    active = row; row.classList.add('cmp-active');
    var en = row.previousElementSibling;
    [].forEach.call(table.querySelectorAll('.cmp-en-row.cmp-active'), function (x) { x.classList.remove('cmp-active'); });
    if (en && en.classList.contains('cmp-en-row')) en.classList.add('cmp-active');
    if (now) now.textContent = 'v. ' + row.getAttribute('data-v');
    clearTimeout(timer);
    timer = setTimeout(function () {
      photos.forEach(function (b, i) {
        var cell = row.cells[cols[i]], src = cell && cell.getAttribute('data-scan'), img = b.querySelector('img');
        b.classList.toggle('cmp-photo--none', !src);
        b.title = src ? 'The page that carries verse ' + row.getAttribute('data-v') + '. Tap to enlarge.' : 'No page of this manuscript carries verse ' + row.getAttribute('data-v') + ' in the library.';
        if (src && img.getAttribute('src') !== src) img.setAttribute('src', src);
      });
    }, 140);
  }

  function fromScroll() {
    raf = 0;
    if (pinned) return;
    var line = head.rows[0].cells[0].getBoundingClientRect().bottom + 2;  // the cells are sticky, the thead box is not
    for (var i = 0; i < rows.length; i++) {
      if (rows[i].getBoundingClientRect().bottom > line + 8) { show(rows[i]); return; }
    }
  }
  function onScroll() { pinned = false; if (!raf) raf = requestAnimationFrame(fromScroll); }
  box.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);

  table.tBodies[0].addEventListener('click', function (e) {
    if (e.target.closest('a')) return;
    var tr = e.target.closest('tr');
    if (!tr) return;
    if (tr.classList.contains('cmp-en-row')) tr = tr.nextElementSibling;
    pinned = true; show(tr);
  });

  // a link to #v12 opens on that verse
  var m = /^#v(\d+)$/.exec(location.hash || '');
  if (m) {
    var target = rows.filter(function (r) { return r.getAttribute('data-v') === m[1]; })[0];
    if (target) { target.scrollIntoView({ block: 'center' }); pinned = true; show(target); return; }
  }
  fromScroll();
})();
