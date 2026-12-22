/* ============================================
   Urdu Academy — LANGUES (chargé en dernier sur chaque page)

   1. Traduit les textes posés par les scripts (menu, pied de page,
      libellés de prix, carte) grâce à window.I18N_DICT.
   2. Envoie les liens internes vers la version de la langue en cours,
      et les liens vers l'école avec la même langue.
   3. Ajoute le sélecteur de langue dans le menu et mémorise le choix.
   4. Ajoute la signature du logo dans le menu des versions traduites.

   Les pages fixes sont déjà traduites à la fabrication (i18n/build.py) :
   ce script ne s'occupe que de ce qui est écrit après coup.
============================================= */
(function () {
    var LANG = window.I18N_LANG || 'en';
    var LANGS = window.I18N_LANGS || { en: 'English' };
    var DICT = window.I18N_DICT || {};
    var PAGES = window.I18N_PAGES || [];
    var SITE_HOSTS = ['learn-urdu.online', 'www.learn-urdu.online', location.host];
    var ECOLE = 'class.learn-urdu.online';
    var ATTRS = ['aria-label', 'title', 'placeholder', 'alt'];

    function propre(s) { return s.replace(/\s+/g, ' ').replace(/^ | $/g, ''); }

    function texte(node) {
        var v = node.nodeValue; if (!v) return;
        var k = propre(v); if (!k) return;
        var t = DICT[k];
        if (t === undefined || t === k) return;
        var a = v.match(/^\s*/)[0], b = v.match(/\s*$/)[0];
        node.nodeValue = a + t + b;
    }

    function sansLangue(path) {            // '/fr/diaspora/' → '/diaspora/'
        var m = path.match(/^\/([a-z]{2})(\/.*)?$/);
        return (m && LANGS[m[1]] && m[1] !== 'en') ? (m[2] || '/') : path;
    }

    function lien(a) {
        var href = a.getAttribute('href');
        if (!href || href.charAt(0) === '#' || /^(mailto|tel|javascript):/.test(href)) return;
        var u; try { u = new URL(href, location.href); } catch (e) { return; }
        if (u.host === ECOLE) {
            // L'école reçoit la langue de la page. En anglais (langue par défaut de l'école) on ne l'ajoute que si la
            // personne a déjà choisi une langue à la main : sinon l'école garderait en mémoire son ancien choix.
            var choisi = null; try { choisi = localStorage.getItem('ua_lang'); } catch (e) {}
            if ((LANG !== 'en' || choisi) && !u.searchParams.has('lang')) { u.searchParams.set('lang', LANG); a.setAttribute('href', u.toString()); }
            return;
        }
        if (SITE_HOSTS.indexOf(u.host) === -1 || a.hasAttribute('data-lang')) return;
        var p = sansLangue(u.pathname), cible = p;
        if (LANG !== 'en' && PAGES.indexOf(p) > -1) cible = '/' + LANG + p;
        var nv = cible + u.search + u.hash;
        if (u.host !== location.host || u.pathname !== cible) a.setAttribute('href', nv);
    }

    function passe(racine) {
        if (!racine) return;
        if (racine.nodeType === 3) { texte(racine); return; }
        if (racine.nodeType !== 1 || /^(SCRIPT|STYLE)$/.test(racine.tagName)) return;
        var w = document.createTreeWalker(racine, NodeFilter.SHOW_TEXT, null), n, liste = [];
        while ((n = w.nextNode())) liste.push(n);
        liste.forEach(texte);
        var els = [racine].concat([].slice.call(racine.querySelectorAll('*')));
        els.forEach(function (el) {
            ATTRS.forEach(function (at) {
                var v = el.getAttribute && el.getAttribute(at);
                if (v && DICT[propre(v)] !== undefined) el.setAttribute(at, DICT[propre(v)]);
            });
            if (el.tagName === 'A') lien(el);
        });
    }

    function selecteur() {
        var codes = Object.keys(LANGS);
        if (codes.length < 2 || document.querySelector('.lang-switch')) return;
        var liens = document.querySelector('.nav-links');
        if (!liens) return;
        var box = document.createElement('span');
        box.className = 'lang-switch';
        var chemin = sansLangue(location.pathname);
        codes.forEach(function (c, i) {
            var a = document.createElement('a');
            a.setAttribute('data-lang', c);
            a.setAttribute('hreflang', c);
            a.setAttribute('title', LANGS[c]);
            a.href = (c === 'en' ? '' : '/' + c) + chemin + location.hash;
            a.textContent = c.toUpperCase();
            if (c === LANG) a.className = 'actif';
            a.addEventListener('click', function () { try { localStorage.setItem('ua_lang', c); } catch (e) {} });
            box.appendChild(a);
            if (i < codes.length - 1) box.appendChild(document.createTextNode(' · '));
        });
        var cta = liens.querySelector('.nav-cta');
        liens.insertBefore(box, cta || null);
        if (!document.getElementById('lang-switch-css')) {
            var st = document.createElement('style'); st.id = 'lang-switch-css';
            st.textContent = '.lang-switch{display:inline-flex;align-items:center;gap:4px;font-size:.78rem;letter-spacing:.08em;opacity:.9;white-space:nowrap}'
                + '.lang-switch a{padding:4px 2px;opacity:.55;text-decoration:none}'
                + '.lang-switch a.actif{opacity:1;font-weight:600;color:#d4a853}'
                + '.lang-switch a:hover{opacity:1}'
                + '@media (max-width:880px){.lang-switch{display:flex;justify-content:center;font-size:1rem;gap:10px;padding:10px 0}}';
            document.head.appendChild(st);
        }
    }

    /* Mention de la langue du cours sous chaque bouton d'achat (versions traduites seulement) */
    function noteCours() {
        var txt = DICT['__note_cours'];
        if (LANG === 'en' || !txt) return;
        [].forEach.call(document.querySelectorAll('.pricing-btn, .price-btn'), function (btn) {
            var suiv = btn.nextElementSibling;
            if (suiv && suiv.classList.contains('i18n-note-cours')) return;
            var p = document.createElement('p');
            p.className = 'i18n-note-cours';
            p.textContent = txt;
            btn.parentNode.insertBefore(p, btn.nextSibling);
        });
        if (!document.getElementById('i18n-note-css')) {
            var st = document.createElement('style'); st.id = 'i18n-note-css';
            st.textContent = '.i18n-note-cours{display:block;width:100%;margin:12px 0 0;padding:0 4px;font-size:.8rem;line-height:1.45;text-align:center;opacity:.72;font-weight:400;letter-spacing:0;text-transform:none}'
                + '@media (max-width:480px){.i18n-note-cours{font-size:.78rem;margin-top:10px}}';
            document.head.appendChild(st);
        }
    }

    /* Signature sous le nom de marque dans le menu (versions traduites seulement) : « Urdu Academy · cours d'ourdou en ligne ».
       Le texte vient de DICT['__logo_tagline'] (i18n/extra.<langue>.json). Les pages anglaises ne reçoivent rien.
       Grand écran : sur la même ligne après un point médian. Écran moyen et téléphone : sous le nom. Très petit écran : masquée. */
    function signature() {
        var txt = DICT['__logo_tagline'];
        if (LANG === 'en' || !txt) return;
        [].forEach.call(document.querySelectorAll('.nav-logo .logo-text'), function (nom) {
            if (nom.querySelector('.logo-tagline')) return;
            var s = document.createElement('span');
            s.className = 'logo-tagline';
            var pt = document.createElement('span');
            pt.className = 'logo-tagline-pt';
            pt.setAttribute('aria-hidden', 'true');
            pt.textContent = ' · ';
            s.appendChild(pt);
            s.appendChild(document.createTextNode(txt));
            nom.appendChild(s);
        });
        if (!document.getElementById('logo-tagline-css')) {
            var st = document.createElement('style'); st.id = 'logo-tagline-css';
            st.textContent = '.logo-tagline{font-family:"Outfit",system-ui,sans-serif;font-size:.74rem;font-weight:400;letter-spacing:.03em;opacity:.7;white-space:nowrap}'
                + '@media (max-width:1399px){.nav-logo .logo-text{line-height:1.15}.logo-tagline{display:block;font-size:.64rem;line-height:1.3;margin-top:1px}.logo-tagline-pt{display:none}}'
                + '@media (max-width:379px){.logo-tagline{display:none}}';
            document.head.appendChild(st);
        }
    }

    function tout() { passe(document.body); selecteur(); noteCours(); signature(); }

    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', tout); else tout();
    window.addEventListener('load', tout);

    if (window.MutationObserver) {
        new MutationObserver(function (muts) {
            muts.forEach(function (m) {
                if (m.type === 'characterData') texte(m.target);
                [].forEach.call(m.addedNodes || [], passe);
            });
            selecteur(); signature();
        }).observe(document.documentElement, { childList: true, subtree: true, characterData: true });
    }
})();

/* Accord pour la mesure d'audience : chargé sur toutes les pages (voir /consent.js). */
(function () {
    if (location.protocol === 'file:' || document.querySelector('script[data-ua-consent]')) return;
    var s = document.createElement('script'); s.src = '/consent.js?v=20261222'; s.defer = true; s.setAttribute('data-ua-consent', '1');
    document.head.appendChild(s);
})();
