#!/usr/bin/env python3
"""Traductions françaises : page d'accueil, menu, pied de page, libellés de prix et carte.
Vouvoiement. Les clés sont les textes anglais tels qu'ils apparaissent dans i18n/en.json.
    python3 i18n/traductions_fr_accueil.py      → complète i18n/fr.json (sans écraser ce qui a été corrigé à la main)"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import uid, norm, I18N

T = {
 # ───── en-tête de page, référencement
 "Urdu Academy · Learn Urdu Online": "Urdu Academy · Apprendre l'ourdou en ligne",
 "Urdu Academy : Learn Urdu Online": "Urdu Academy : apprendre l'ourdou en ligne",
 "Master Urdu with immersive lessons. From Nastaliq script to fluent conversation. Start your journey today.": "Maîtrisez l'ourdou grâce à des leçons immersives. De l'écriture nastaliq à la conversation courante. Commencez dès aujourd'hui.",
 "learn Urdu, Urdu course online, Urdu for beginners, Nastaliq script, Urdu lessons, learn Urdu online, Pakistani language course": "apprendre l'ourdou, cours d'ourdou en ligne, ourdou pour débutants, écriture nastaliq, leçons d'ourdou, apprendre l'ourdou en ligne, cours de langue pakistanaise",
 "The most complete Urdu course for beginners. From alphabet to fluency. Nastaliq script, conversation, culture.": "Le cours d'ourdou le plus complet pour débutants. De l'alphabet à l'aisance. Écriture nastaliq, conversation, culture.",
 "The most complete Urdu course for beginners. From alphabet to fluency.": "Le cours d'ourdou le plus complet pour débutants. De l'alphabet à l'aisance.",
 "Complete Urdu language course from A1 to B1. Nastaliq script, conversation, grammar, and cultural context.": "Cours complet d'ourdou du niveau A1 au niveau B1. Écriture nastaliq, conversation, grammaire et contexte culturel.",
 "Urdu language": "Langue ourdoue",
 "Beginner to Intermediate": "Débutant à intermédiaire",
 # ───── accroche
 "Begin your journey": "Commencez votre voyage",
 '<span class="line">Learn</span> <span class="line accent">Urdu</span> <span class="line urdu-text">اردو سیکھیں</span>': '<span class="line">Apprendre</span> <span class="line accent">l\'ourdou</span> <span class="line urdu-text">اردو سیکھیں</span>',
 "From Nastaliq calligraphy to fluent conversation. Master one of the world's most beautiful languages with structured, immersive lessons.": "De la calligraphie nastaliq à la conversation courante. Maîtrisez l'une des plus belles langues du monde grâce à des leçons structurées et immersives.",
 "Start Learning": "Commencer",
 "Scroll to explore": "Faites défiler pour découvrir",
 # ───── méthode
 "Our approach": "Notre approche",
 "A method rooted in <em>beauty</em>": "Une méthode ancrée dans la <em>beauté</em>",
 "Nastaliq Script": "Écriture nastaliq",
 "Learn to read and write authentic Urdu script from day one. No romanisation shortcuts.": "Apprenez à lire et à écrire la véritable écriture ourdoue dès le premier jour. Sans passer par la transcription latine.",
 "Conversational": "Conversation",
 "Real dialogues from daily life in Pakistan and India. Speak naturally, not textbook phrases.": "De vrais dialogues de la vie quotidienne au Pakistan et en Inde. Parlez naturellement, pas comme dans un manuel.",
 "Cultural Immersion": "Immersion culturelle",
 "Poetry, music, cuisine, history. Language lives in culture, and we teach both.": "Poésie, musique, cuisine, histoire. Une langue vit dans sa culture : nous enseignons les deux.",
 "Structured Progress": "Progression structurée",
 "CEFR-aligned levels from A1 to B1. Track your journey with clear milestones.": "Niveaux alignés sur le CECRL, de A1 à B1. Suivez votre progression grâce à des étapes claires.",
 # ───── programme
 "Curriculum": "Programme",
 "Your path to <em>fluency</em>": "Votre chemin vers l'<em>aisance</em>",
 "Foundations": "Les fondations",
 "Urdu alphabet, basic greetings, numbers, simple sentences.": "Alphabet ourdou, salutations, nombres, phrases simples.",
 "Building Blocks": "Les briques essentielles",
 "Daily routines, shopping, directions, past tense, compound verbs.": "Vie quotidienne, achats, directions, passé, verbes composés.",
 "Confident Speaker": "À l'aise à l'oral",
 "Express opinions, narrate stories, formal vs informal registers, poetry.": "Donner son avis, raconter une histoire, registres soutenu et familier, poésie.",
 "B2<br>C1": "B2<br>C1",
 "Specialize": "Se spécialiser",
 'Go deep into what you love: your heritage, poetry, media, business, faith, and more. <a href="#specializations" style="font-weight:600; text-decoration:underline;">Explore specializations →</a>': 'Approfondissez ce qui vous passionne : vos racines, la poésie, les médias, les affaires, la foi et bien plus. <a href="#specializations" style="font-weight:600; text-decoration:underline;">Découvrir les spécialisations →</a>',
 # ───── carte
 "230 million speakers": "230 millions de locuteurs",
 "Where Urdu <em>takes you</em>": "Là où l'ourdou <em>vous emmène</em>",
 "Pakistan": "Pakistan",
 "Global diaspora": "Diaspora dans le monde",
 # ───── tarif
 "Start here": "Commencez ici",
 "Begin with the <em>foundation</em>": "Commencez par les <em>fondations</em>",
 "Lifetime Access": "Accès à vie",
 "Complete Urdu A1 to B1": "Ourdou complet · A1 à B1",
 "Everything you need to go from zero to confident. One payment. No subscriptions. Yours forever. This is the foundation every specialization builds on.": "Tout ce qu'il faut pour partir de zéro et parler avec assurance. Un seul paiement. Pas d'abonnement. À vous pour toujours. C'est le socle sur lequel repose chaque spécialisation.",
 '<span data-price="foundation"></span><span> once</span>': '<span data-price="foundation"></span><span> en une fois</span>',
 "Complete A1 to B1 curriculum": "Programme complet de A1 à B1",
 "Nastaliq script from zero": "L'écriture nastaliq à partir de zéro",
 "Writing exercises and pronunciation guides": "Exercices d'écriture et guides de prononciation",
 "Downloadable study materials": "Supports d'étude téléchargeables",
 "The base for all B2 to C1 specializations": "La base de toutes les spécialisations B2 à C1",
 "All future updates included": "Toutes les futures mises à jour incluses",
 'Start Learning : <span data-price="foundation"></span>': 'Commencer : <span data-price="foundation"></span>',
 'Already fluent in the basics? Go deeper with a <a href="#specializations">B2 to C1 specialization</a>, or add <a href="https://learn-urdu.online/punjabi/">Punjabi</a>. Each can be bought on its own or bundled with the A1 to B1 foundation.': 'Vous maîtrisez déjà les bases ? Allez plus loin avec une <a href="#specializations">spécialisation B2 à C1</a> ou ajoutez le <a href="https://learn-urdu.online/punjabi/">pendjabi</a>. Chaque cours peut être acheté seul ou associé aux fondations A1 à B1.',
 # ───── spécialisations
 "Go deeper : B2 to C1": "Aller plus loin : B2 à C1",
 "Choose your <em>specialization</em>": "Choisissez votre <em>spécialisation</em>",
 'Once you have the foundation, specialize in what you love. Each is an advanced B2 to C1 course at <span data-price-inline="diaspora"></span> during launch, or bundle it with the A1 to B1 foundation for <span data-price="foundation_bundle"></span> and save £99.': 'Une fois les fondations acquises, spécialisez-vous dans ce qui vous passionne. Chaque spécialisation est un cours avancé B2 à C1 à <span data-price-inline="diaspora"></span> pendant le lancement. Vous pouvez aussi l\'associer aux fondations A1 à B1 pour <span data-price="foundation_bundle"></span> et économiser £99.',
 "For the Diaspora": "Pour la diaspora",
 "Read and write the mother tongue you already speak. Reconnect with your heritage in writing.": "Lisez et écrivez la langue maternelle que vous parlez déjà. Renouez avec votre héritage par l'écrit.",
 "For Couples": "Pour les couples",
 "Go beyond basics into the warm, intimate language of your partner's family and home.": "Dépassez les bases pour entrer dans la langue chaleureuse et intime de la famille de votre partenaire.",
 "For Travelers": "Pour les voyageurs",
 "Advanced real-world Urdu for navigating Pakistan and India with true confidence.": "Un ourdou avancé et concret pour voyager au Pakistan et en Inde avec une vraie assurance.",
 "For Muslims": "Pour les musulmans",
 "Access Islamic literature, sermons, and devotional texts in their original Urdu.": "Accédez à la littérature islamique, aux sermons et aux textes de dévotion dans leur ourdou d'origine.",
 "For Professionals": "Pour les professionnels",
 "The formal register, business vocabulary, and etiquette of South Asian professional life.": "Le registre soutenu, le vocabulaire des affaires et les codes de la vie professionnelle en Asie du Sud.",
 "For Students": "Pour les étudiants",
 "Academic Urdu for studying South Asian history, politics, and literature at depth.": "L'ourdou universitaire pour étudier en profondeur l'histoire, la politique et la littérature de l'Asie du Sud.",
 "For Media Lovers": "Pour les fans de séries et de films",
 "Understand Pakistani dramas, films, and songs without subtitles, at native speed.": "Comprenez les séries, les films et les chansons du Pakistan sans sous-titres, à vitesse réelle.",
 "For Poetry Lovers": "Pour les amoureux de poésie",
 "Read Iqbal, Ghalib, and Faiz in their original beauty, and unlock the ghazal tradition.": "Lisez Iqbal, Ghalib et Faiz dans leur beauté originelle et entrez dans la tradition du ghazal.",
 "View course &amp; bundle →": "Voir le cours et l'offre groupée →",
 # ───── pendjabi
 "Go further": "Aller plus loin",
 "Already speak Urdu? Unlock <em>Punjabi</em>": "Vous parlez déjà ourdou ? Découvrez le <em>pendjabi</em>",
 "The language families actually speak at home. Built for Urdu speakers. 70% shared vocabulary. Conversational in 6 to 8 weeks. Available on its own or bundled with the A1 to B1 foundation.": "La langue que les familles parlent vraiment à la maison. Conçu pour ceux qui parlent ourdou. 70 % de vocabulaire commun. De quoi tenir une conversation en 6 à 8 semaines. Disponible seul ou associé aux fondations A1 à B1.",
 'Discover Punjabi : <span data-price="punjabi"></span> →': 'Découvrir le pendjabi : <span data-price="punjabi"></span> →',
 # ───── menu
 "All Courses": "Tous les cours", "Pricing": "Tarifs", "Start Now": "Commencer", "Live Lessons": "Cours en direct", "Regions": "Régions",
 "Urdu for Kids": "L'ourdou pour les enfants", "Urdu for Women": "L'ourdou pour les femmes",
 "1-on-1 with Maria, ages up to 12": "Cours particuliers en anglais avec Maria, jusqu'à 12 ans",
 "For women & girls, with Maria": "Femmes et jeunes filles, en anglais, avec Maria",
 "Let's learn Urdu!": "Apprenons l'ourdou !",
 # ───── pied de page
 "Making Urdu accessible to the world.": "Rendre l'ourdou accessible au monde entier.",
 "Foundation": "Fondations", "A1 to B1 Course": "Cours A1 à B1", "Punjabi": "Pendjabi", "Specializations": "Spécialisations", "Courses": "Cours",
 "Diaspora": "Diaspora", "Couples": "Couples", "Travelers": "Voyageurs", "Muslims": "Musulmans", "Professionals": "Professionnels",
 "Students": "Étudiants", "Media Lovers": "Séries et films", "Poetry": "Poésie",
 "Legal": "Informations légales", "Terms of Service": "Conditions générales", "Privacy Policy": "Politique de confidentialité", "Refund Policy": "Politique de remboursement",
 "Terms": "Conditions", "Privacy": "Confidentialité", "Refund": "Remboursement",
 "Connect": "Nous suivre", "Email Us": "Nous écrire",
 "© 2026 Urdu Academy. All rights reserved.": "© 2026 Urdu Academy. Tous droits réservés.",
 "© 2026 UrduAcademy. All rights reserved.": "© 2026 UrduAcademy. Tous droits réservés.",
 # ───── libellés de prix et de disponibilité
 "Available now": "Disponible", "Coming Soon": "Bientôt disponible", "Coming soon": "Bientôt disponible", "Launch offer": "Offre de lancement", "Save": "Économisez",
 "Preview the curriculum": "Voir le programme", "Preview the curriculum →": "Voir le programme →", "View course & bundle": "Voir le cours et l'offre groupée",
 "Payment system is loading, please try again.": "Le système de paiement se charge, merci de réessayer.",
 # ───── carte : régions du Pakistan et diaspora
 "Gilgit Baltistan": "Gilgit-Baltistan", "Northern Areas": "Territoires du Nord", "Azad Kashmir": "Azad Cachemire", "Azad Jammu and Kashmir": "Azad Jammu-et-Cachemire",
 "Khyber Pakhtunkhwa": "Khyber Pakhtunkhwa", "Federally Administered Tribal Areas": "Régions tribales", "New York": "New York",
 "London & UK": "Londres et Royaume-Uni", "Toronto & Canada": "Toronto et Canada", "New York & US": "New York et États-Unis", "Saudi Arabia": "Arabie saoudite",
 "K2, Hunza Valley, the Karakoram Highway. The most beautiful mountains on earth, and the most hospitable people.": "Le K2, la vallée de la Hunza, la route du Karakoram. Les plus belles montagnes de la terre et les gens les plus accueillants.",
 "\"Khush aamdeed\" hits different at 4,000m.": "« Khush aamdeed » n'a pas le même goût à 4 000 m.",
 "Home to 5 of the world's 14 peaks above 8,000m": "Abrite 5 des 14 sommets de plus de 8 000 m de la planète",
 "Neelum Valley, Muzaffarabad, Rawalakot. Green mountains, roaring rivers, and a warmth that defies altitude.": "La vallée de la Neelum, Muzaffarabad, Rawalakot. Des montagnes vertes, des rivières tumultueuses et une chaleur humaine qui défie l'altitude.",
 "Where every valley has its own accent.": "Là où chaque vallée a son accent.",
 "Some of the most lush landscapes in South Asia": "Parmi les paysages les plus luxuriants d'Asie du Sud",
 "The frontier. Peshawar's old city, Swat Valley, Chitral. Where hospitality is not a custom, it is a law.": "La frontière. La vieille ville de Peshawar, la vallée de Swat, Chitral. Ici, l'hospitalité n'est pas une coutume, c'est une loi.",
 "\"Chai piyo\" becomes a command here.": "Ici, « Chai piyo » devient un ordre.",
 "Peshawar: one of the oldest living cities in Asia": "Peshawar : l'une des plus anciennes villes habitées d'Asie",
 "The heartland. Lahore's food streets, Mughal heritage, and 120 million people who believe their province is the best.": "Le cœur du pays. Les rues gourmandes de Lahore, l'héritage moghol et 120 millions de personnes convaincues que leur province est la meilleure.",
 "Where \"bas ek aur roti\" is never the last roti.": "Là où « bas ek aur roti » n'est jamais le dernier roti.",
 "Lahore: cultural capital, food capital, argument capital": "Lahore : capitale de la culture, de la gastronomie et des débats sans fin",
 "The planned capital. Margalla Hills, Faisal Mosque, diplomatic enclave. Where Pakistan meets the world.": "La capitale planifiée. Les collines de Margalla, la mosquée Faisal, le quartier diplomatique. Là où le Pakistan rencontre le monde.",
 "The quietest city in Pakistan. Lahoris find it suspicious.": "La ville la plus calme du Pakistan. Les Lahoris trouvent ça louche.",
 "Pakistan's most green and organized city": "La ville la plus verte et la mieux organisée du Pakistan",
 "Karachi's 20 million people, Mohenjo-daro's 5,000 years, and the best biryani in the country.": "Les 20 millions d'habitants de Karachi, les 5 000 ans de Mohenjo-daro et le meilleur biryani du pays.",
 "\"Sab se pehle chai, phir baat\" — Karachi runs on chai.": "« Sab se pehle chai, phir baat » : Karachi carbure au chai.",
 "Karachi: the city that never sleeps, never stops eating": "Karachi : la ville qui ne dort jamais et ne s'arrête jamais de manger",
 "Pakistan's wild west. The Makran coast, Quetta's orchards, Hingol National Park. Vast, remote, unforgettable.": "Le Far West du Pakistan. La côte du Makran, les vergers de Quetta, le parc national de Hingol. Immense, isolé, inoubliable.",
 "The last frontier for real travelers.": "La dernière frontière des vrais voyageurs.",
 "Largest province by area, least explored by tourists": "La plus vaste province, la moins explorée par les touristes",
 "Over 1.5 million Urdu speakers. From Southall to Birmingham to Bradford, Urdu is the third most spoken language in Britain.": "Plus de 1,5 million de locuteurs. De Southall à Birmingham et Bradford, l'ourdou est la troisième langue la plus parlée de Grande-Bretagne.",
 "\"Beta, Urdu seekho\" — every British Pakistani parent.": "« Beta, Urdu seekho » : tous les parents pakistanais de Grande-Bretagne.",
 "1.5M+ Urdu speakers in the UK": "Plus de 1,5 million de locuteurs de l'ourdou au Royaume-Uni",
 "Dubai, Abu Dhabi, Sharjah. Over 1.2 million Pakistanis live and work here. Urdu is the unofficial second language.": "Dubaï, Abou Dabi, Charjah. Plus de 1,2 million de Pakistanais y vivent et y travaillent. L'ourdou y est la deuxième langue officieuse.",
 "Business in English, trust in Urdu.": "Les affaires en anglais, la confiance en ourdou.",
 "1.2M+ Pakistani residents in the UAE": "Plus de 1,2 million de résidents pakistanais aux Émirats",
 "One of the fastest-growing Pakistani diaspora communities. Urdu connects three generations across the Atlantic.": "L'une des communautés pakistanaises qui grandit le plus vite. L'ourdou relie trois générations de part et d'autre de l'Atlantique.",
 "\"Ghar jaisa khana\" — the eternal diaspora search.": "« Ghar jaisa khana » : l'éternelle quête de la diaspora.",
 "500K+ Pakistani-Canadians": "Plus de 500 000 Canadiens d'origine pakistanaise",
 "Jackson Heights, Devon Avenue, Little Pakistan in Brooklyn. Urdu thrives in the world's biggest melting pot.": "Jackson Heights, Devon Avenue, Little Pakistan à Brooklyn. L'ourdou s'épanouit dans le plus grand creuset du monde.",
 "From cab driver to CEO, Urdu opens doors.": "Du chauffeur de taxi au PDG, l'ourdou ouvre des portes.",
 "800K+ Pakistani-Americans": "Plus de 800 000 Américains d'origine pakistanaise",
 "Over 2 million Pakistanis. From Hajj pilgrims to professionals, Urdu is heard in every souk and every mosque.": "Plus de 2 millions de Pakistanais. Des pèlerins du hajj aux professionnels, l'ourdou s'entend dans chaque souk et chaque mosquée.",
 "Hajj in Urdu is a different experience.": "Le hajj en ourdou, c'est une autre expérience.",
 "2M+ Pakistanis in Saudi Arabia": "Plus de 2 millions de Pakistanais en Arabie saoudite",
 "Explore the Travelers track": "Découvrir le parcours Voyageurs", "Explore the Diaspora track": "Découvrir le parcours Diaspora",
 "Explore the Professionals track": "Découvrir le parcours Professionnels", "Explore the Media track": "Découvrir le parcours Séries et films",
 "Explore the Muslims track": "Découvrir le parcours Musulmans",
}
MOTS = {"love": "amour", "knowledge": "savoir", "literature": "littérature", "poetry": "poésie", "language": "langue", "script": "écriture",
        "culture": "culture", "journey": "voyage", "light": "lumière", "soul": "âme"}


def espaces(s):
    """Espace insécable devant : ; ? ! et à l'intérieur des guillemets, hors des balises."""
    def f(t):
        t = re.sub(r" ([:;?!»])", "\u00a0\\1", t); t = t.replace("« ", "«\u00a0"); t = re.sub(r"(\d) (\d{3})\b", "\\1\u00a0\\2", t); return re.sub(r"(\d) (%|m\b|£)", "\\1\u00a0\\2", t)
    return "".join(p if p.startswith("<") else f(p) for p in re.split(r"(<[^>]*>)", s))


if __name__ == "__main__":
    cat = json.load(open(os.path.join(I18N, "en.json"), encoding="utf-8"))
    f = os.path.join(I18N, "fr.json"); fr = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}
    connus = {v["s"]: k for k, v in cat.items()}; ajoutes = 0; inconnus = []
    for src, trad in T.items():
        k = uid(src)
        if k not in cat: inconnus.append(src); continue
        if k not in fr: fr[k] = espaces(trad); ajoutes += 1
    for k, v in cat.items():                                    # motifs répétés
        if k in fr: continue
        m = re.match(r"B2 to C1 · (<span .*)$", v["s"])
        if m: fr[k] = "B2 à C1 · " + m.group(1); ajoutes += 1; continue
        m = re.match(r"(.+)<small>(\w+)</small>$", v["s"])
        if m and m.group(2) in MOTS: fr[k] = m.group(1) + "<small>" + MOTS[m.group(2)] + "</small>"; ajoutes += 1
    json.dump(fr, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
    print(f"{ajoutes} traductions ajoutées · {len(fr)} au total dans i18n/fr.json")
    for s in inconnus: print("   clé absente du site (texte anglais modifié ?) :", s[:100])
