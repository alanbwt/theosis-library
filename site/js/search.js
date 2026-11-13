/**
 * Theosis Library — Full-text search with MiniSearch
 * Searches across English, Greek, Latin at the passage level.
 * Faceted filtering by era, tradition, language, category.
 */

import MiniSearch from 'https://esm.sh/minisearch@7.1.1';

(function () {
  'use strict';

  var searchInput = document.getElementById('search-input');
  var resultsInfo = document.getElementById('search-results-info');
  var resultsContainer = document.getElementById('search-results');
  if (!searchInput) return;

  // Create results container if it doesn't exist
  if (!resultsContainer) {
    resultsContainer = document.createElement('div');
    resultsContainer.id = 'search-results';
    resultsContainer.className = 'search-results';
    searchInput.parentElement.after(resultsContainer);
  }

  var miniSearch = null;
  var indexLoaded = false;
  var indexLoading = false;
  var metaData = null;
  var questionMap = null;

  // Load question map for natural language queries
  fetch('/data/question-map.json')
    .then(function (r) { return r.json(); })
    .then(function (data) { questionMap = data; })
    .catch(function () {});

  function expandQuery(q) {
    if (!questionMap) return q;
    var lower = q.toLowerCase();
    for (var i = 0; i < questionMap.questions.length; i++) {
      var qm = questionMap.questions[i];
      for (var j = 0; j < qm.patterns.length; j++) {
        if (lower.indexOf(qm.patterns[j]) !== -1) {
          return qm.search;
        }
      }
    }
    return q;
  }

  // Load metadata immediately (small file)
  fetch('/data/texts-meta.json')
    .then(function (r) { return r.json(); })
    .then(function (data) { metaData = data; })
    .catch(function () {});

  var loadingPromise = null;
  function esc(v) { return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function loadSearchIndex() {
    if (indexLoaded) return Promise.resolve();
    if (loadingPromise) return loadingPromise;
    indexLoading = true;
    loadingPromise = (function () {

    return fetch('/data/search/manifest.json').then(function (r) { return r.json(); }).then(function (m) { function all(urls) { return Promise.all(urls.map(function (u) { return fetch(u).then(function (r) { return r.json(); }); })); } return Promise.all([all(m.en), all(m.orig)]).then(function (x) { var en = [].concat.apply([], x[0]); var orig = {}; x[1].forEach(function (o) { for (var k in o) orig[k] = o[k]; }); return [en, orig]; }); })
      .then(function (parts) { var passages = parts[0], orig = parts[1]; for (var i = 0; i < passages.length; i++) { passages[i].orig = orig[passages[i].pid] || ''; passages[i].slug = passages[i].tid; } return passages; })
      .then(function (passages) {
        miniSearch = new MiniSearch({
          fields: ['en', 'orig', 'title', 'author'],
          storeFields: ['pid', 'tid', 's', 'en', 'orig', 'title', 'author', 'slug'],
          idField: 'pid',
          searchOptions: {
            boost: { title: 3, en: 2, orig: 1.5, author: 1 },
            prefix: true,
            fuzzy: 0.2,
          },
          // Normalize Greek diacritics for search
          processTerm: function (term) {
            return term
              .normalize('NFD')
              .replace(/[\u0300-\u036f]/g, '')
              .toLowerCase();
          }
        });

        return miniSearch.addAllAsync(passages, { chunkSize: 1200 }).then(function () {
          indexLoaded = true;
          indexLoading = false;
        });
      })
      .catch(function (err) {
        console.error('Search index failed to load:', err);
        indexLoading = false;
        miniSearch = null;
        loadingPromise = null; // allow a retry on the next query
      });
    })();
    return loadingPromise;
  }

  function highlightMatch(text, terms) {
    if (!text || !terms.length) return esc(text || '');
    // Truncate to ~200 chars around first match
    var lowerText = text.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
    var firstMatch = -1;
    for (var i = 0; i < terms.length; i++) {
      var pos = lowerText.indexOf(terms[i].normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase());
      if (pos !== -1 && (firstMatch === -1 || pos < firstMatch)) firstMatch = pos;
    }

    if (firstMatch === -1) return '';
    var start = Math.max(0, firstMatch - 80);
    var end = Math.min(text.length, firstMatch + 150);
    var snippet = esc((start > 0 ? '...' : '') + text.slice(start, end) + (end < text.length ? '...' : ''));

    // Bold the matching terms (on the escaped text, with escaped terms)
    for (var i = 0; i < terms.length; i++) {
      var t = esc(terms[i]);
      if (!t) continue;
      var re = new RegExp('(' + t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'gi');
      snippet = snippet.replace(re, '<mark>$1</mark>');
    }
    return snippet;
  }

  function renderResults(results, query) {
    if (!results.length) {
      resultsContainer.innerHTML = '<div class="search-no-results">No passages found for \u201c' + esc(query) + '\u201d</div>';
      resultsInfo.textContent = '0 results';
      resultsInfo.style.display = 'block';
      return;
    }

    var terms = query.trim().split(/\s+/);
    var html = '';

    // Group by text
    var grouped = {};
    results.forEach(function (r) {
      if (!grouped[r.tid]) grouped[r.tid] = { title: r.title, author: r.author, slug: r.slug, passages: [] };
      grouped[r.tid].passages.push(r);
    });

    var textIds = Object.keys(grouped);
    for (var i = 0; i < textIds.length; i++) {
      var group = grouped[textIds[i]];
      html += '<div class="search-group">';
      html += '<div class="search-group-title">' + esc(group.author) + ', <em>' + esc(group.title) + '</em></div>';

      for (var j = 0; j < group.passages.length; j++) {
        var p = group.passages[j];
        var snippet = highlightMatch(p.en, terms) || highlightMatch(p.orig, terms) || esc((p.en || '').slice(0, 200));
        var sectionAnchor = String(p.s).replace(/[.:]/g, '-').replace(/\s+/g, '-');
        html += '<a href="/library/' + encodeURIComponent(group.slug) + '#s' + encodeURIComponent(sectionAnchor) + '" class="search-result">';
        html += '<span class="search-result-ref">§' + esc(p.s) + '</span>';
        html += '<span class="search-result-snippet">' + snippet + '</span>';
        html += '</a>';
      }

      html += '</div>';
    }

    resultsContainer.innerHTML = html;
    resultsInfo.textContent = results.length + ' passage' + (results.length !== 1 ? 's' : '') + ' across ' + textIds.length + ' text' + (textIds.length !== 1 ? 's' : '');
    resultsInfo.style.display = 'block';
  }

  // Also keep the basic DOM filtering for the library view tabs
  var textItems = document.querySelectorAll('.text-item');

  function domFilter(query) {
    if (!query) {
      for (var i = 0; i < textItems.length; i++) textItems[i].style.display = '';
      resultsContainer.innerHTML = '';
      resultsInfo.style.display = 'none';
      return;
    }

    var terms = query.toLowerCase().split(/\s+/);
    var visible = 0;
    for (var i = 0; i < textItems.length; i++) {
      var item = textItems[i];
      var searchable = (
        (item.getAttribute('data-author') || '') + ' ' +
        (item.getAttribute('data-title') || '') + ' ' +
        (item.getAttribute('data-themes') || '') + ' ' +
        (item.querySelector('.text-description') || {}).textContent || ''
      ).toLowerCase();

      var match = terms.every(function (t) { return searchable.indexOf(t) !== -1; });
      item.style.display = match ? '' : 'none';
      if (match) visible++;
    }
  }

  var debounceTimer;
  searchInput.addEventListener('input', function () {
    var query = this.value.trim();

    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(function () {
      // DOM filter for the text list
      domFilter(query);

      // Full-text passage search
      if (query.length < 2) {
        resultsContainer.innerHTML = '';
        resultsInfo.style.display = 'none';
        return;
      }

      if (!indexLoaded) {
        resultsInfo.textContent = 'Loading search index...';
        resultsInfo.style.display = 'block';
        loadSearchIndex().then(function () {
          if (miniSearch) {
            var results = miniSearch.search(expandQuery(query)).slice(0, 50);
            renderResults(results, query);
          }
        });
      } else if (miniSearch) {
        var results = miniSearch.search(expandQuery(query)).slice(0, 50);
        renderResults(results, query);
      }
    }, 200);
  });
  // Auto-search from URL ?q= param
  var urlQ = new URLSearchParams(window.location.search).get('q');
  if (urlQ && searchInput) {
    searchInput.value = urlQ;
    searchInput.dispatchEvent(new Event('input'));
  }
})();
