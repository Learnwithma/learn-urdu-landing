#!/usr/bin/env python3
"""Assemble les lots traduits (i18n/lots/lot_X_fr.json) dans i18n/fr.json après contrôle.
    python3 i18n/fusion_lots.py            contrôle seulement
    python3 i18n/fusion_lots.py ecrire     contrôle puis écrit dans fr.json (sans écraser l'existant)"""
import json, os, re, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import I18N
from traductions_fr_accueil import espaces

VIRGULE = re.compile(r",\s+(et|ou|mais|ni|car|donc|puis)\b")
ANGLAIS = re.compile(r"\b(the|and|your|with|you|our|from|learn|which|that|this|are|will)\b", re.I)
PRENOM = re.compile(r"Maryam")

def balises(s): return re.findall(r"<[^>]+>", s)

if __name__ == "__main__":
    cat = json.load(open(os.path.join(I18N, "en.json"), encoding="utf-8"))
    fr = json.load(open(os.path.join(I18N, "fr.json"), encoding="utf-8"))
    total = 0; pb = []; pret = {}
    for f in sorted(glob.glob(os.path.join(I18N, "lots", "lot_*_en.json"))):
        nom = os.path.basename(f)[4]; src = json.load(open(f, encoding="utf-8"))
        g = f.replace("_en.json", "_fr.json")
        if not os.path.exists(g):
            if src: pb.append((nom, "-", "lot non traduit (%d textes)" % len(src)))
            continue
        tr = json.load(open(g, encoding="utf-8"))
        for k in src:
            if k not in tr: pb.append((nom, k, "manquant")); continue
            v = tr[k]; en = src[k]["en"]
            if not isinstance(v, str) or not v.strip(): pb.append((nom, k, "vide")); continue
            if k not in cat: pb.append((nom, k, "id inconnu du site")); continue
            if balises(en) != balises(v): pb.append((nom, k, "balises différentes : %s | %s" % (balises(en)[:3], balises(v)[:3]))); continue
            if VIRGULE.search(re.sub(r"<[^>]+>", " ", v)): pb.append((nom, k, "virgule devant et/ou : " + v[:90])); continue
            if PRENOM.search(v): pb.append((nom, k, "Maryam")); continue
            txt = re.sub(r"<[^>]+>", " ", v)
            if v == en and len(ANGLAIS.findall(txt)) >= 2: pb.append((nom, k, "resté en anglais : " + v[:80])); continue
            if len(txt) > 40 and len(ANGLAIS.findall(txt)) >= 4: pb.append((nom, k, "semble anglais : " + txt[:80])); continue
            if src[k]["genre"] != "html" and "<" in v: pb.append((nom, k, "balise dans un texte brut")); continue
            pret[k] = espaces(v) if src[k]["genre"] in ("html", "js") else espaces(v)
            total += 1
        for k in tr:
            if k not in src: pb.append((nom, k, "id en trop"))
    print(total, "traductions valides ·", len(pb), "écarts")
    for p in pb[:60]: print("  ", p)
    if len(sys.argv) > 1 and sys.argv[1] == "ecrire":
        n = 0
        for k, v in pret.items():
            if k not in fr: fr[k] = v; n += 1
        json.dump(fr, open(os.path.join(I18N, "fr.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
        print(n, "ajoutées ·", len(fr), "au total dans fr.json")
