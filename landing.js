'use strict';
/**
 * The home page's behaviour:
 *   1. Two games on one page: body[data-game] says whose part is shown. The tabs in the top bar, the two tiles and the
 *      card at the end choose it; the address keeps it (#dp2), so a link to the second game opens the second game.
 *   2. The top bar's links lead to the section of the game that is shown.
 *   3. The newest release of each fix is read from GitHub: the version in the texts and the download buttons follow it.
 *   4. The language links keep the place in the page and remember the choice.
 *   5. Screenshots open over the page.
 */
(function () {
  // A release may hold other archives too (the second game's has the multiplayer server): the button takes the fix itself.
  var FILES = { dp1: /^UltimateFIXDP-.*\.zip$/i, dp2: /^UltimateFIXDP2-.*\.zip$/i };
  var REPOS = { dp1: 'LittleBitUA/UltimateFIXDP', dp2: 'LittleBitUA/UltimateFIXDP2' };

  function game() { return document.body.dataset.game === 'dp2' ? 'dp2' : 'dp1'; }

  function setGame(g) {
    if (g !== 'dp1' && g !== 'dp2') return;
    document.body.dataset.game = g;
    document.querySelectorAll('[data-pick][aria-pressed]').forEach(function (b) {
      b.setAttribute('aria-pressed', b.dataset.pick === g ? 'true' : 'false');
    });
  }

  // The id of a section for the game that is shown: "install" for the first game, "dp2-install" for the second.
  function sectionId(sec) { return game() === 'dp2' ? 'dp2-' + sec : sec; }

  function followHash() {
    var id = decodeURIComponent(location.hash.slice(1));
    if (!id) return;
    var el = document.getElementById(id);
    if (!el) return;
    var part = el.closest('.game');
    if (!part) return;
    var hidden = game() !== part.dataset.body;
    setGame(part.dataset.body);
    if (hidden && el !== part) el.scrollIntoView();
    if (hidden && el === part) window.scrollTo(0, 0);
  }

  function setupGames() {
    followHash();
    window.addEventListener('hashchange', followHash);
    document.querySelectorAll('[data-pick]').forEach(function (el) {
      el.addEventListener('click', function () {
        var g = el.dataset.pick;
        setGame(g);
        history.replaceState(null, '', g === 'dp2' ? '#dp2' : location.pathname + location.search);
        if (el.dataset.go === 'top') window.scrollTo({ top: 0, behavior: 'smooth' });
      });
    });
    document.querySelectorAll('a[data-sec]').forEach(function (a) {
      a.addEventListener('click', function (e) {
        var target = document.getElementById(sectionId(a.dataset.sec));
        if (!target) return;
        e.preventDefault();
        target.scrollIntoView({ behavior: 'smooth' });
        history.replaceState(null, '', '#' + target.id);
      });
    });
  }

  function setupLang() {
    document.querySelectorAll('a[data-lang-link]').forEach(function (a) {
      a.addEventListener('click', function () {
        try { localStorage.setItem('lang', a.dataset.langLink); } catch (e) {}
        a.href = a.getAttribute('href').split('#')[0] + (game() === 'dp2' ? '#dp2' : '');
      });
    });
  }

  function showRelease(g, rel) {
    if (!rel || !rel.tag) return;
    var version = rel.tag.replace(/^v/i, '');
    document.querySelectorAll('[data-version="' + g + '"]').forEach(function (el) { el.textContent = version; });
    if (rel.zip) document.querySelectorAll('[data-download="' + g + '"]').forEach(function (a) { a.href = rel.zip; });
  }

  function loadRelease(g) {
    var key = 'release2-' + g;
    try {
      var saved = JSON.parse(sessionStorage.getItem(key) || 'null');
      if (saved) { showRelease(g, saved); return; }
    } catch (e) {}
    fetch('https://api.github.com/repos/' + REPOS[g] + '/releases/latest', { headers: { Accept: 'application/vnd.github+json' } })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (data) {
        if (!data || !data.tag_name) return;
        var asset = (data.assets || []).filter(function (a) { return FILES[g].test(a.name); })[0];
        var rel = { tag: data.tag_name, zip: asset ? asset.browser_download_url : '' };
        showRelease(g, rel);
        try { sessionStorage.setItem(key, JSON.stringify(rel)); } catch (e) {}
      })
      .catch(function () {});
  }

  function setupLightbox() {
    var box = document.getElementById('lightbox');
    if (!box) return;
    var img = box.querySelector('img');
    function close() { box.hidden = true; img.removeAttribute('src'); }
    document.querySelectorAll('a.zoom').forEach(function (a) {
      a.addEventListener('click', function (e) {
        e.preventDefault();
        img.src = a.getAttribute('href');
        img.alt = (a.querySelector('img') || {}).alt || '';
        box.hidden = false;
      });
    });
    box.addEventListener('click', close);
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !box.hidden) close(); });
  }

  setupGames();
  setupLang();
  setupLightbox();
  loadRelease('dp1');
  loadRelease('dp2');
})();
