// Shows one language at a time. ?lang=ko|en wins; otherwise the browser language decides.
(function () {
  var titles = { ko: document.title, en: 'Dayseed — Everyday things, made a little easier' };
  // English value lives in the data attribute; the Korean value is the attribute's original value.
  var swaps = [['data-label-en', 'aria-label'], ['data-href-en', 'href'], ['data-alt-en', 'alt'], ['data-content-en', 'content']]
    .reduce(function (list, pair) {
      document.querySelectorAll('[' + pair[0] + ']').forEach(function (el) {
        list.push({ el: el, attr: pair[1], ko: el.getAttribute(pair[1]), en: el.getAttribute(pair[0]) });
      });
      return list;
    }, []);
  var buttons = document.querySelectorAll('[data-lang]');

  function setLang(lang) {
    document.documentElement.lang = lang;
    document.title = titles[lang];
    document.querySelectorAll('[data-ko]').forEach(function (el) { el.hidden = lang !== 'ko'; });
    document.querySelectorAll('[data-en]').forEach(function (el) { el.hidden = lang !== 'en'; });
    swaps.forEach(function (s) { s.el.setAttribute(s.attr, s[lang]); });
    buttons.forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.lang === lang)); });
  }

  buttons.forEach(function (b) {
    b.addEventListener('click', function () {
      var url = new URL(location.href);
      url.searchParams.set('lang', b.dataset.lang);
      history.replaceState(null, '', url);
      setLang(b.dataset.lang);
    });
  });

  var asked = new URLSearchParams(location.search).get('lang');
  setLang(asked === 'ko' || asked === 'en' ? asked
    : (navigator.language || '').toLowerCase().indexOf('ko') === 0 ? 'ko' : 'en');
})();
