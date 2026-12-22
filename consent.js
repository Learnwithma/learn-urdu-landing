/* Urdu Academy · accord pour la mesure d'audience (Google Analytics 4).
   Rien n'est chargé chez Google tant que le visiteur n'a pas accepté.
   Le choix est gardé 6 mois dans un cookie commun à la vitrine et à l'école. */
(function () {
    var ID = 'G-8YNEGFN3D7';                      /* identifiant de mesure, de la forme G-XXXXXXXXXX. Vide = rien ne se passe. */
    if (!ID || window.__uaConsent) return;
    window.__uaConsent = true;
    var NOM = 'ua_consent';
    var fr = /^fr/i.test(document.documentElement.lang || '') || /[?&]lang=fr/.test(location.search) || /(^|;\s*)ua_lang=fr/.test(document.cookie);
    var T = fr
        ? { texte: 'Nous aimerions mesurer la fréquentation du site avec Google Analytics pour l\u2019améliorer. Rien n\u2019est mesuré sans votre accord.', oui: 'Accepter', non: 'Refuser', lien: 'En savoir plus', regler: 'Cookies' }
        : { texte: 'We would like to measure visits with Google Analytics to improve the site. Nothing is measured without your consent.', oui: 'Accept', non: 'Decline', lien: 'Learn more', regler: 'Cookies' };
    function lire() { var m = document.cookie.match(new RegExp('(?:^|;\\s*)' + NOM + '=(\\w+)')); return m ? m[1] : ''; }
    function ecrire(v) {
        var dom = /(^|\.)learn-urdu\.online$/.test(location.hostname) ? '; domain=.learn-urdu.online' : '';
        document.cookie = NOM + '=' + v + '; max-age=' + (60 * 60 * 24 * 182) + '; path=/' + dom + '; SameSite=Lax';
    }
    function mesurer() {
        if (window.__uaGA) return; window.__uaGA = true;
        window.dataLayer = window.dataLayer || [];
        window.gtag = function () { window.dataLayer.push(arguments); };
        window.gtag('js', new Date());
        window.gtag('config', ID, { anonymize_ip: true });
        var s = document.createElement('script'); s.async = true; s.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(ID);
        document.head.appendChild(s);
    }
    function bandeau() {
        if (document.getElementById('ua-consent')) return;
        var b = document.createElement('div'); b.id = 'ua-consent'; b.setAttribute('role', 'dialog'); b.setAttribute('aria-label', 'Cookies');
        b.style.cssText = 'position:fixed;left:16px;right:16px;bottom:16px;z-index:99999;max-width:560px;margin:0 auto;background:#12121a;color:#f3ede2;border:1px solid rgba(212,168,83,.45);border-radius:14px;padding:18px 20px;box-shadow:0 12px 40px rgba(0,0,0,.45);font:400 14px/1.55 Outfit,system-ui,sans-serif;direction:ltr;text-align:left';
        var p = document.createElement('p'); p.style.cssText = 'margin:0 0 14px;font:inherit;color:inherit;line-height:1.55';
        p.appendChild(document.createTextNode(T.texte + ' '));
        var a = document.createElement('a'); a.href = 'https://learn-urdu.online/' + (fr ? 'fr/' : '') + 'privacy/'; a.textContent = T.lien; a.style.cssText = 'color:#d4a853;text-decoration:underline'; p.appendChild(a);
        var r = document.createElement('div'); r.style.cssText = 'display:flex;gap:10px;flex-wrap:wrap;justify-content:flex-end';
        function bouton(txt, plein, fn) {
            var x = document.createElement('button'); x.type = 'button'; x.textContent = txt;
            x.style.cssText = 'cursor:pointer;border-radius:8px;padding:9px 20px;font:600 14px/1.2 Outfit,system-ui,sans-serif;border:1px solid #d4a853;' + (plein ? 'background:#d4a853;color:#12121a' : 'background:transparent;color:#d4a853');
            x.onclick = fn; return x;
        }
        r.appendChild(bouton(T.non, true, function () { ecrire('no'); b.remove(); }));
        r.appendChild(bouton(T.oui, true, function () { ecrire('yes'); b.remove(); mesurer(); }));
        b.appendChild(p); b.appendChild(r); document.body.appendChild(b);
    }
    window.uaCookies = function () { bandeau(); };          /* pour rouvrir le choix depuis un lien « Cookies » */
    function demarrer() { var c = lire(); if (c === 'yes') mesurer(); else if (c !== 'no') bandeau(); }
    if (document.body) demarrer(); else document.addEventListener('DOMContentLoaded', demarrer);
})();
