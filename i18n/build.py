#!/usr/bin/env python3
"""Urdu Academy · vitrine multilingue.

L'anglais (pages à la racine) reste la version de référence. Cet outil :
  extract   relève tous les textes des pages anglaises et des scripts → i18n/en.json
            et écrit i18n/a_traduire.<langue>.json (ce qui manque dans i18n/<langue>.json)
  build     fabrique /<langue>/… pour chaque langue de LANGS, à partir des pages anglaises
            et des traductions, et pose dans les pages anglaises les balises hreflang,
            la redirection selon la langue du navigateur et le sélecteur de langue.

    python3 i18n/build.py extract
    python3 i18n/build.py build            (toutes les langues)
    python3 i18n/build.py build fr         (une seule)

Ajouter une langue = une entrée dans LANGS + un fichier i18n/<code>.json.
Les textes en ourdou ne sont jamais des unités à traduire (aucune lettre latine)."""
import sys, os, re, json, hashlib, html
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
I18N = os.path.join(ROOT, "i18n")
SITE = "https://learn-urdu.online"
ECOLE = "class.learn-urdu.online"
DEFAULT = "en"
LANGS = {            # code : (nom affiché, og:locale, pages prêtes — None = toutes)
    "fr": ("Français", "fr_FR", None),
}
JS_FILES = ["nav.js", "footer.js", "footer-light.js", "config.js", "map.js", "mascot.js", "script.js"]
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
INLINE = {"a", "abbr", "b", "bdi", "bdo", "br", "cite", "code", "data", "dfn", "em", "i", "kbd", "mark", "q", "s", "samp", "small",
          "span", "strong", "sub", "sup", "time", "u", "var", "wbr", "img", "del", "ins"}
SKIP = {"script", "style", "svg", "canvas", "template", "code", "pre"}
ATTRS = {"alt", "title", "aria-label", "placeholder"}
META_NAMES = {"description", "keywords", "twitter:title", "twitter:description"}
META_PROPS = {"og:title", "og:description"}
JSON_KEYS = {"coursePrerequisites", "educationalCredentialAwarded", "name", "description", "educationalLevel", "teaches", "headline", "text", "alternateName", "slogan"}
NE_PAS_TRADUIRE = {"Urdu Academy", "UrduAcademy", "TikTok", "Maria"}
DEBUT, FIN = "<!-- i18n:debut -->", "<!-- i18n:fin -->"


def norm(s):
    return re.sub(r"\s+", " ", s).strip()

def uid(s):
    return hashlib.sha1(norm(s).encode("utf-8")).hexdigest()[:10]

def a_des_lettres(s):
    t = re.sub(r"<[^>]*>", " ", s); t = html.unescape(t)
    return len(re.findall(r"[A-Za-zÀ-ÿ]", t)) >= 2

def pages():
    out = []
    if os.path.exists(os.path.join(ROOT, "index.html")): out.append("index.html")
    for d in sorted(os.listdir(ROOT)):
        if d in LANGS or d in ("i18n", ".git") or d.startswith("."): continue
        if os.path.isfile(os.path.join(ROOT, d, "index.html")): out.append(d + "/index.html")
    return out


class Arbre(HTMLParser):
    """Arbre minimal avec les positions exactes dans le fichier : on remplace des morceaux du texte d'origine, sans jamais reformater la page."""
    def __init__(self, src):
        super().__init__(convert_charrefs=True)
        self.src = src; self.lignes = [0]
        for m in re.finditer("\n", src): self.lignes.append(m.end())
        self.racine = {"tag": "#racine", "attrs": {}, "debut": 0, "ouv": 0, "ferm": len(src), "fin": len(src), "enfants": [], "brut": ""}
        self.pile = [self.racine]; self.feed(src); self.close()
        while len(self.pile) > 1: self._fermer(len(src), len(src))

    def pos(self):
        l, c = self.getpos(); return self.lignes[l - 1] + c

    def _fermer(self, a, b):
        n = self.pile.pop(); n["ferm"] = a; n["fin"] = b

    def handle_starttag(self, tag, attrs):
        p = self.pos(); brut = self.get_starttag_text()
        if tag in ("p", "li") and self.pile[-1]["tag"] == tag: self._fermer(p, p)
        n = {"tag": tag, "attrs": dict(attrs), "debut": p, "ouv": p + len(brut), "ferm": p + len(brut), "fin": p + len(brut), "enfants": [], "brut": brut}
        self.pile[-1]["enfants"].append(n)
        if tag not in VOID and not brut.rstrip().endswith("/>"): self.pile.append(n)

    def handle_startendtag(self, tag, attrs):
        p = self.pos(); brut = self.get_starttag_text()
        self.pile[-1]["enfants"].append({"tag": tag, "attrs": dict(attrs), "debut": p, "ouv": p + len(brut), "ferm": p + len(brut), "fin": p + len(brut), "enfants": [], "brut": brut})

    def handle_endtag(self, tag):
        p = self.pos(); q = self.src.find(">", p) + 1
        if tag not in [n["tag"] for n in self.pile[1:]]: return
        while self.pile[-1]["tag"] != tag: self._fermer(p, p)
        self._fermer(p, q)

    def handle_comment(self, data):
        p = self.pos(); self.pile[-1]["enfants"].append({"tag": "#commentaire", "attrs": {}, "debut": p, "ouv": p, "ferm": p, "fin": p + len(data) + 7, "enfants": [], "brut": ""})

    def handle_decl(self, decl):
        p = self.pos(); self.pile[-1]["enfants"].append({"tag": "#commentaire", "attrs": {}, "debut": p, "ouv": p, "ferm": p, "fin": self.src.find(">", p) + 1, "enfants": [], "brut": ""})


def phrase_seule(n):
    return all(e["tag"] in INLINE and phrase_seule(e) for e in n["enfants"] if e["tag"] != "#commentaire")

def unites_html(src):
    """[(début, fin, 'html'|'attr', texte source)] dans l'ordre du fichier."""
    arbre = Arbre(src); out = []

    def trous(n):
        a = n["ouv"]
        for e in n["enfants"]:
            if e["debut"] > a: yield a, e["debut"]
            a = e["fin"]
        if n["ferm"] > a: yield a, n["ferm"]

    def bloc(a, b):
        s = src[a:b]; g = len(s) - len(s.lstrip()); d = len(s.rstrip())
        if a_des_lettres(s): out.append((a + g, a + d, "html", s[g:d]))

    def marche(n):
        if n["tag"] in SKIP or n["tag"] == "#commentaire": return
        if n["tag"] != "#racine":
            for k, v in n["attrs"].items():
                cible = (k in ATTRS) or (n["tag"] == "meta" and k == "content" and (n["attrs"].get("name") in META_NAMES or n["attrs"].get("property") in META_PROPS))
                if cible and v and a_des_lettres(v):
                    m = re.search(r'\b' + re.escape(k) + r'\s*=\s*("([^"]*)"|\'([^\']*)\')', n["brut"], re.I)
                    if m:
                        g = 2 if m.group(2) is not None else 3
                        out.append((n["debut"] + m.start(g), n["debut"] + m.end(g), "attr", m.group(g)))
        if n["tag"] in VOID: return
        inner = src[n["ouv"]:n["ferm"]]
        nb = sum(1 for e in n["enfants"] if e["tag"] != "#commentaire")
        if n["tag"] != "#racine" and n["enfants"] is not None and phrase_seule(n) and len(inner) <= 700 and nb <= 8:
            bloc(n["ouv"], n["ferm"]); return
        for a, b in trous(n): bloc(a, b)
        for e in n["enfants"]: marche(e)

    marche(arbre.racine)
    return sorted(out), arbre


def scripts_inline(arbre, src):
    out = []
    def marche(n):
        if n["tag"] == "script" and "src" not in n["attrs"]: out.append((n["ouv"], n["ferm"], n["attrs"].get("type", "")))
        for e in n["enfants"]: marche(e)
    marche(arbre.racine); return out


def chaines_js(code):
    """Textes affichés par un script : morceaux de texte des fragments HTML, et libellés (au moins deux mots, ou valeur d'une clé de libellé)."""
    out = []
    for m in re.finditer(r"'((?:\\.|[^'\\\n])*)'|\"((?:\\.|[^\"\\\n])*)\"", code):
        lit = m.group(1) if m.group(1) is not None else m.group(2)
        lit = re.sub(r"\\u([0-9a-fA-F]{4})", lambda x: chr(int(x.group(1), 16)), lit).replace("\\'", "'").replace('\\"', '"').replace("\\\\", "\\")
        avant = code[max(0, m.start() - 40):m.start()]
        if "<" in lit or ">" in lit:
            t = lit                                   # morceau de HTML collé par des « + » : on écarte la fin de balise du début et le début de balise de la fin
            if ">" in t and ("<" not in t or t.index(">") < t.index("<")): t = t[t.index(">") + 1:]
            if "<" in t and t.rfind("<") > t.rfind(">"): t = t[:t.rfind("<")]
            for seg in re.split(r"<[^>]*>", t):
                seg = html.unescape(seg).strip()
                if a_des_lettres(seg) and not re.search(r"[{};]|^\s*[.#\[]", seg): out.append(seg)
        elif re.search(r"[{};=]|^\s*[.#\[/]|https?:|^\s*rgba?\(|px\b|!important|^[a-z0-9_.:#\[\]\"'=^$*-]+$", lit) or re.search(r"console\.\w+\(\s*$", avant) \
                or re.match(r"(use strict|top \d+%|play none.*|achat s|Erreur Paddle.*|Paddle\.js non charge.*)$", lit.strip()): continue
        elif " " in lit.strip() and a_des_lettres(lit) and re.search(r"[A-Za-z]{3}", lit): out.append(lit.strip())
        elif re.search(r"(Label|label|linkText|text|title|tagline|hook|phrase|stat)\s*:\s*$", avant) and a_des_lettres(lit): out.append(lit.strip())
    return [s for s in out if s not in NE_PAS_TRADUIRE]


def json_ld(texte, fn):
    try: d = json.loads(texte)
    except Exception: return None
    def marche(x, cle=None):
        if isinstance(x, dict): return {k: marche(v, k) for k, v in x.items()}
        if isinstance(x, list): return [marche(v, cle) for v in x]
        if isinstance(x, str) and cle in JSON_KEYS and a_des_lettres(x) and x not in NE_PAS_TRADUIRE: return fn(x)
        return x
    return marche(d)


def lire(f):
    return open(os.path.join(ROOT, f), encoding="utf-8").read()

def sans_bloc(src):
    return re.sub(re.escape(DEBUT) + r".*?" + re.escape(FIN) + r"\n?", "", src, flags=re.S)


# ─────────────────────────────── extract
def extract():
    cat = {}
    def note(s, genre, page):
        if norm(s) in NE_PAS_TRADUIRE: return
        e = cat.setdefault(uid(s), {"s": norm(s), "g": genre, "p": []})
        if page not in e["p"]: e["p"].append(page)
    for p in pages():
        src = sans_bloc(lire(p)); us, arbre = unites_html(src)
        for a, b, g, s in us: note(s, g, p)
        for a, b, typ in scripts_inline(arbre, src):
            if "ld+json" in typ: json_ld(src[a:b], lambda x: (note(x, "json", p), x)[1])
            else:
                for s in chaines_js(src[a:b]): note(s, "js", p)
    for f in JS_FILES:
        if os.path.exists(os.path.join(ROOT, f)):
            for s in chaines_js(lire(f)): note(s, "js", f)
    json.dump(cat, open(os.path.join(I18N, "en.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
    print(f"{len(cat)} textes relevés dans {len(pages())} pages et {len(JS_FILES)} scripts → i18n/en.json")
    for lang, (nom, og, pretes) in LANGS.items():
        f = os.path.join(I18N, lang + ".json"); tr = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}
        voulu = {k: v for k, v in cat.items() if pretes is None or any(p in pretes or not p.endswith(".html") for p in v["p"])}
        manque = {k: v["s"] for k, v in voulu.items() if k not in tr}
        perime = [k for k in tr if k not in cat]
        json.dump(manque, open(os.path.join(I18N, f"a_traduire.{lang}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"  {lang} ({nom}) : {len(voulu) - len(manque)}/{len(voulu)} traduits · {len(manque)} à traduire · {len(perime)} traductions devenues inutiles")


# ─────────────────────────────── build
def chemin_page(p):                       # 'index.html' → '/', 'diaspora/index.html' → '/diaspora/'
    return "/" if p == "index.html" else "/" + p[:-len("index.html")]

def reecrire_url(u, page, lang, pages_lang):
    """Liens internes → version de la langue si elle existe ; fichiers → chemin absolu ; école → même langue."""
    if not u or u.startswith(("#", "mailto:", "tel:", "data:", "javascript:")): return u
    m = re.match(r"https?://([^/]+)(/[^?#]*)?(.*)$", u)
    if m:
        hote, chemin, reste = m.group(1), m.group(2) or "/", m.group(3)
        if hote == ECOLE:
            return u if lang == DEFAULT or "lang=" in u else chemin_ecole(u, lang)
        if hote != SITE.split("//")[1]: return u
    elif u.startswith("//"): return u
    else:
        mm = re.match(r"([^?#]*)(.*)$", u); chemin, reste = mm.group(1), mm.group(2)
        if not chemin.startswith("/"):
            base = os.path.dirname(page); chemin = "/" + os.path.normpath(os.path.join(base, chemin)).replace(os.sep, "/")
            if u.split("?")[0].split("#")[0].endswith("/") and not chemin.endswith("/"): chemin += "/"
            if chemin == "/.": chemin = "/"
    cible = chemin if chemin.endswith("/") else chemin + ("/" if os.path.isdir(os.path.join(ROOT, chemin.strip("/"))) and chemin.strip("/") else "")
    fichier = "index.html" if cible == "/" else cible.strip("/") + "/index.html"
    if fichier in pages():
        return ("/" + lang if lang != DEFAULT and fichier in pages_lang else "") + cible + reste
    return chemin + reste

def chemin_ecole(u, lang):
    f = os.path.join(I18N, "ecole.json"); table = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}
    nu = table.get(lang, {}).get(u.split("?")[0].split("#")[0])
    if nu: return nu
    return u + ("&" if "?" in u else "?") + "lang=" + lang

def bloc_tete(page, lang):
    langs = [DEFAULT] + [l for l, v in LANGS.items() if v[2] is None or page in v[2]]
    ch = chemin_page(page); L = [DEBUT]
    for l in langs: L.append(f'<link rel="alternate" hreflang="{l}" href="{SITE}{"" if l == DEFAULT else "/" + l}{ch}">')
    L.append(f'<link rel="alternate" hreflang="x-default" href="{SITE}{ch}">')
    autres = [l for l in langs if l != DEFAULT]
    L.append("<script>window.I18N_LANG=" + json.dumps(lang) + ";window.I18N_LANGS=" + json.dumps({DEFAULT: "English", **{l: LANGS[l][0] for l in autres}}, ensure_ascii=False) + ";</script>")
    if lang == DEFAULT and autres:   # première visite : on suit la langue du navigateur ; un choix fait à la main est mémorisé et respecté
        L.append("<script>(function(){try{var s=localStorage.getItem('ua_lang'),ok=" + json.dumps(autres) + ",n=(s||navigator.language||'').slice(0,2).toLowerCase();"
                 "if(ok.indexOf(n)>-1&&!/bot|crawl|spider|slurp|lighthouse/i.test(navigator.userAgent)){location.replace('/'+n+location.pathname+location.search+location.hash);}}catch(e){}})();</script>")
    L.append(FIN); return "\n".join(L) + "\n"

def bloc_pied(lang):
    L = [DEBUT]
    if lang != DEFAULT: L.append(f'<script src="/i18n/dict.{lang}.js"></script>')
    L += ['<script src="/i18n/runtime.js"></script>', FIN]; return "\n".join(L) + "\n"

def poser_blocs(src, page, lang):
    src = sans_bloc(src)
    src = re.sub(r"(</head>)", lambda m: bloc_tete(page, lang) + m.group(1), src, count=1, flags=re.I)
    src = re.sub(r"(</body>)", lambda m: bloc_pied(lang) + m.group(1), src, count=1, flags=re.I)
    return src

def build(seul=None):
    cat = json.load(open(os.path.join(I18N, "en.json"), encoding="utf-8"))
    for lang, (nom, og, pretes) in LANGS.items():
        if seul and lang != seul: continue
        tr = json.load(open(os.path.join(I18N, lang + ".json"), encoding="utf-8"))
        pl = [p for p in pages() if pretes is None or p in pretes]; manque = set()
        def t(s):
            k = uid(s)
            if k in tr: return tr[k]
            if norm(s) not in NE_PAS_TRADUIRE: manque.add(norm(s))
            return None
        for p in pl:
            src = sans_bloc(lire(p)); us, arbre = unites_html(src); rempl = []; zones = []
            for a, b, g, s in us:
                v = t(s)
                if v is not None and g == "html":      # les liens écrits dans une traduction suivent la même règle que ceux de la page
                    v = re.sub(r'href="([^"]*)"', lambda m: 'href="' + html.escape(reecrire_url(html.unescape(m.group(1)), p, lang, pl), quote=True) + '"', v)
                if v is not None: rempl.append((a, b, v if g == "html" else html.escape(html.unescape(v), quote=True))); zones.append((a, b))
            for a, b, typ in scripts_inline(arbre, src):
                if "ld+json" not in typ:                      # chemins relatifs écrits dans un script de la page (image de la mascotte…)
                    for m in re.finditer(r"""(['"])(\.\.?/[^'"\s]+)\1""", src[a:b]):
                        nv = reecrire_url(m.group(2), p, lang, pl)
                        if nv != m.group(2): rempl.append((a + m.start(2), a + m.end(2), nv))
                if "ld+json" in typ:
                    d = json_ld(src[a:b], lambda x: t(x) or x)
                    if d is not None:
                        def langue(x):
                            if isinstance(x, dict): return {k: (lang if k == "inLanguage" else langue(v)) for k, v in x.items()}
                            if isinstance(x, list): return [langue(v) for v in x]
                            if isinstance(x, str) and x.startswith(SITE): return SITE + reecrire_url(x, p, lang, pl) if reecrire_url(x, p, lang, pl).startswith("/") else x
                            return x
                        rempl.append((a, b, "\n" + json.dumps(langue(d), ensure_ascii=False, indent=2) + "\n    "))
            # liens et fichiers : on réécrit la valeur des attributs href / src / content (canonical, og:url)
            def urls(n):
                if n["tag"] in ("#commentaire",): return
                if n["tag"] != "#racine" and n["brut"]:
                    for k in ("href", "src", "poster", "action"):
                        v = n["attrs"].get(k)
                        if v is None: continue
                        m = re.search(r'\b' + k + r'\s*=\s*("([^"]*)"|\'([^\']*)\')', n["brut"], re.I)
                        if not m: continue
                        g = 2 if m.group(2) is not None else 3; nv = reecrire_url(v, p, lang, pl)
                        if n["tag"] == "link" and n["attrs"].get("rel") == "canonical": nv = SITE + reecrire_url(v, p, lang, pl)
                        if nv != v: rempl.append((n["debut"] + m.start(g), n["debut"] + m.end(g), html.escape(nv, quote=True)))
                    if n["tag"] == "meta" and n["attrs"].get("property") in ("og:url", "og:locale"):
                        m = re.search(r'\bcontent\s*=\s*"([^"]*)"', n["brut"], re.I)
                        if m:
                            nv = og if n["attrs"]["property"] == "og:locale" else SITE + reecrire_url(m.group(1), p, lang, pl)
                            rempl.append((n["debut"] + m.start(1), n["debut"] + m.end(1), nv))
                    if n["tag"] == "html":
                        m = re.search(r'\blang\s*=\s*"([^"]*)"', n["brut"], re.I)
                        if m: rempl.append((n["debut"] + m.start(1), n["debut"] + m.end(1), lang))
                for e in n["enfants"]: urls(e)
            urls(arbre.racine)
            rempl = [r for r in rempl if (r[0], r[1]) in zones or not any(a <= r[0] and r[1] <= b for a, b in zones)]   # un lien situé dans un texte traduit est déjà traité avec lui
            out = src; dernier = len(src) + 1
            for a, b, v in sorted(set(rempl), reverse=True):
                if b > dernier: continue                      # chevauchement : on garde le remplacement le plus à droite
                out = out[:a] + v + out[b:]; dernier = a
            out = poser_blocs(out, p, lang)
            dest = os.path.join(ROOT, lang, p); os.makedirs(os.path.dirname(dest), exist_ok=True)
            open(dest, "w", encoding="utf-8").write(out)
        for f in os.listdir(ROOT):                             # données lues par les scripts avec un chemin relatif (carte)
            if f.endswith(".geojson"):
                import shutil; shutil.copyfile(os.path.join(ROOT, f), os.path.join(ROOT, lang, f))
        # dictionnaire pour les textes posés par les scripts (menu, pied de page, prix, carte)
        dico = {v["s"]: tr[k] for k, v in cat.items() if v["g"] in ("js", "html") and k in tr and "<" not in v["s"] and len(v["s"]) < 400}
        fx = os.path.join(I18N, f"extra.{lang}.json")          # textes que le relevé automatique ne voit pas (attributs écrits par un script)
        if os.path.exists(fx): dico.update(json.load(open(fx, encoding="utf-8")))
        for k, v in cat.items():
            if v["g"] == "js" and k not in tr and v["s"] not in NE_PAS_TRADUIRE: manque.add(v["s"])
        open(os.path.join(I18N, f"dict.{lang}.js"), "w", encoding="utf-8").write(
            "window.I18N_DICT=" + json.dumps(dico, ensure_ascii=False, sort_keys=True) + ";\nwindow.I18N_PAGES=" + json.dumps([chemin_page(p) for p in pl]) + ";\n")
        print(f"{lang} ({nom}) : {len(pl)} pages fabriquées dans /{lang}/ · {len(dico)} textes pour les scripts · {len(manque)} textes restés en anglais")
        for s in sorted(manque)[:12]: print("     non traduit :", s[:90])
    for p in pages():                                          # pages anglaises : hreflang, redirection, sélecteur
        src = lire(p); nv = poser_blocs(src, p, DEFAULT)
        if nv != src: open(os.path.join(ROOT, p), "w", encoding="utf-8").write(nv)
    print("pages anglaises : balises de langue et sélecteur posés")


if __name__ == "__main__":
    os.makedirs(I18N, exist_ok=True)
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "extract": extract()
    elif cmd == "build": build(sys.argv[2] if len(sys.argv) > 2 else None)
    else: print(__doc__)
