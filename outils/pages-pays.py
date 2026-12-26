#!/usr/bin/env python3
"""Génère les pages pays (logiciel-facturation-<pays>/index.html), les guides (guides/, contenu dans
outils/guides.py), les pages À propos et Contact, 404.html et sitemap.xml.

Le style, l'en-tête et le pied de page sont repris de index.html : relancer ce script
après toute modification de ces parties de la page d'accueil.

    python3 outils/pages-pays.py

Les faits par pays viennent de l'application (../invoices) :
- identifiants fiscaux et taux de TVA proposés : src/domain/countries.ts
- opérateurs de mobile money : src/billing/rules.ts (MOBILE_MONEY_COUNTRIES)
- abonnement par mobile money (pawaPay) : src/billing/pawapay-provider.ts ; ailleurs par carte (Stripe)
- formules et prix : src/domain/plans.ts
"""
import html
import json
import re
import sys
from datetime import date
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import guides  # noqa: E402
SITE = "https://www.yanga-facturation.com/"
APP = "https://app.yanga-facturation.com"

OPS = {
    "MTN": "MTN MoMo", "ORANGE": "Orange Money", "AIRTEL": "Airtel Money",
    "MOOV": "Moov Money", "WAVE": "Wave", "FREE": "Free Money",
}

# slug, nom, « au/en … », adjectif (entreprises …), zone, devise, villes,
# identifiant fiscal (sigle, libellé), TVA (texte), règle d'identifiants (texte ou None),
# opérateurs mobile money, abonnement par mobile money (pawaPay) ?
PAYS = [
    dict(slug="cameroun", nom="Cameroun", dans="au Cameroun", adj="camerounaises", zone="CEMAC", dev="XAF",
         villes=("Douala", "Yaoundé"), id=("NIU", "Numéro d'identifiant unique"),
         tva="Le taux général de 19,25 % (17,5 % de TVA et 10 % de centimes additionnels communaux) est proposé à la création de votre entreprise. Vous l'activez après validation par votre comptable.",
         ids="Le NIU de votre entreprise est exigé pour valider une facture : aucune facture ne part sans lui.",
         ops=["MTN", "ORANGE"], pawapay=True),
    dict(slug="cote-divoire", nom="Côte d'Ivoire", dans="en Côte d'Ivoire", adj="ivoiriennes", zone="UEMOA", dev="XOF", art="la ",
         villes=("Abidjan", "Bouaké"), id=("NCC", "Numéro de compte contribuable"),
         tva="Vous créez vos taux de TVA, dont le taux normal de 18 %, et les appliquez ligne par ligne.",
         ids=None, ops=["ORANGE", "MTN", "MOOV", "WAVE"], pawapay=True),
    dict(slug="senegal", nom="Sénégal", dans="au Sénégal", adj="sénégalaises", zone="UEMOA", dev="XOF",
         villes=("Dakar", "Thiès"), id=("NINEA", "Numéro d'identification national des entreprises et des associations"),
         tva="Vous créez vos taux de TVA, dont le taux normal de 18 %, et les appliquez ligne par ligne.",
         ids=None, ops=["ORANGE", "FREE", "WAVE"], pawapay=True),
    dict(slug="benin", nom="Bénin", dans="au Bénin", adj="béninoises", zone="UEMOA", dev="XOF",
         villes=("Cotonou", "Porto-Novo"), id=("IFU", "Identifiant fiscal unique"),
         tva="Vous créez vos taux de TVA, dont le taux normal de 18 %, et les appliquez ligne par ligne.",
         ids=None, ops=["MTN", "MOOV"], pawapay=True),
    dict(slug="togo", nom="Togo", dans="au Togo", adj="togolaises", zone="UEMOA", dev="XOF",
         villes=("Lomé", "Kara"), id=("NIF", "Numéro d'identification fiscale"),
         tva="Vous créez vos taux de TVA, dont le taux normal de 18 %, et les appliquez ligne par ligne.",
         ids=None, ops=["MOOV"], pawapay=False),
    dict(slug="gabon", nom="Gabon", dans="au Gabon", adj="gabonaises", zone="CEMAC", dev="XAF",
         villes=("Libreville", "Port-Gentil"), id=("NIF", "Numéro d'identification fiscale"),
         tva="Les taux de 18 %, 10 % et 5 % sont proposés à la création de votre entreprise, ainsi que la contribution spéciale de solidarité de 1 % du montant HT. Vous les activez après validation par votre comptable.",
         ids="Le NIF de votre entreprise et celui de votre client professionnel sont exigés pour valider une facture.",
         ops=["AIRTEL", "MOOV"], pawapay=True),
    dict(slug="mali", nom="Mali", dans="au Mali", adj="maliennes", zone="UEMOA", dev="XOF",
         villes=("Bamako", "Sikasso"), id=("NIF", "Numéro d'identification fiscale"),
         tva="Vous créez vos taux de TVA, dont le taux normal de 18 %, et les appliquez ligne par ligne.",
         ids=None, ops=["ORANGE", "MOOV"], pawapay=False),
    dict(slug="niger", nom="Niger", dans="au Niger", adj="nigériennes", zone="UEMOA", dev="XOF",
         villes=("Niamey", "Zinder"), id=("NIF", "Numéro d'identification fiscale"),
         tva="Vous créez vos taux de TVA, dont le taux normal de 19 %, et les appliquez ligne par ligne.",
         ids=None, ops=["AIRTEL", "MOOV"], pawapay=False),
    dict(slug="burkina-faso", nom="Burkina Faso", dans="au Burkina Faso", adj="burkinabè", zone="UEMOA", dev="XOF",
         villes=("Ouagadougou", "Bobo-Dioulasso"), id=("IFU", "Identifiant financier unique"),
         tva="Vous créez vos taux de TVA, dont le taux normal de 18 %, et les appliquez ligne par ligne.",
         ids=None, ops=["ORANGE", "MOOV"], pawapay=False),
    dict(slug="congo", nom="Congo", dans="au Congo", adj="congolaises", zone="CEMAC", dev="XAF",
         villes=("Brazzaville", "Pointe-Noire"), id=("NIU", "Numéro d'identifiant unique"),
         tva="Les taux de 18 % et 5 % sont proposés à la création de votre entreprise, ainsi que les centimes additionnels de 5 % du montant de TVA et le timbre fiscal de 1 300 FCFA par page de facture. Vous les activez après validation par votre comptable.",
         ids=None, ops=["MTN", "AIRTEL"], pawapay=True),
    dict(slug="tchad", nom="Tchad", dans="au Tchad", adj="tchadiennes", zone="CEMAC", dev="XAF",
         villes=("N'Djamena", "Moundou"), id=("NIF", "Numéro d'identification fiscale"),
         tva="Le taux normal de 18 % est proposé à la création de votre entreprise. Vous l'activez après validation par votre comptable.",
         ids=None, ops=["AIRTEL", "MOOV"], pawapay=False),
    dict(slug="centrafrique", nom="Centrafrique", dans="en Centrafrique", adj="centrafricaines", zone="CEMAC", dev="XAF",
         villes=("Bangui", "Bimbo"), id=("NIF", "Numéro d'identification fiscale"),
         tva="Le taux général de 19 % est proposé à la création de votre entreprise. Vous l'activez après validation par votre comptable.",
         ids=None, ops=["ORANGE"], pawapay=False, art="la "),
    dict(slug="guinee-equatoriale", nom="Guinée équatoriale", dans="en Guinée équatoriale", adj="équato-guinéennes",
         zone="CEMAC", dev="XAF", villes=("Malabo", "Bata"), id=("NIF", "Numéro d'identification fiscale"),
         tva="Le taux de 15 % est proposé à la création de votre entreprise. Vous l'activez après validation par votre comptable.",
         ids=None, ops=[], pawapay=False, art="la "),
    dict(slug="guinee-bissau", nom="Guinée-Bissau", dans="en Guinée-Bissau", adj="bissau-guinéennes", zone="UEMOA", dev="XOF",
         villes=("Bissau", "Bafatá"), id=("NIF", "Numéro d'identification fiscale"),
         tva="Vous créez vos taux de TVA et les appliquez ligne par ligne.",
         ids=None, ops=["ORANGE", "MTN"], pawapay=False, art="la "),
]
# Photo d'illustration de chaque page (img/<nom>.webp et img/<nom>-640.webp, Pexels) : une par pays,
# sans prétendre au lieu de la prise de vue.
PHOTOS = {
    "cameroun": ("equipe-bureau", "Deux collègues travaillant sur leurs ordinateurs portables dans un bureau"),
    "cote-divoire": ("marche", "Commerçante souriante à son étal, sur un marché animé"),
    "senegal": ("restaurant", "Restaurateur en boubou devant son buffet"),
    "benin": ("couture", "Couturier dans son atelier, entouré de tissus wax"),
    "togo": ("vendeuse", "Vendeuse de fruits souriante sur un marché"),
    "gabon": ("bureau", "Deux professionnelles souriantes avec leurs ordinateurs portables"),
    "mali": ("menuiserie", "Artisan ponçant une pièce de bois dans son atelier"),
    "niger": ("materiaux", "Livraison de sacs de ciment depuis un camion"),
    "burkina-faso": ("mecanique", "Deux mécaniciens réparant un moteur dans un garage"),
    "congo": ("boutique", "Commerçant dans sa boutique, devant ses rayons"),
    "tchad": ("metallerie", "Soudeur au travail dans un atelier de métallerie"),
    "centrafrique": ("telephone", "Femme consultant son téléphone"),
    "guinee-equatoriale": ("coiffure", "Coiffeuse tressant les cheveux d'une cliente"),
    "guinee-bissau": ("meubles", "Menuisier façonnant une planche dans son atelier"),
}
# Captures de l'application (données de démonstration d'une entreprise camerounaise) : clients avec NIU et
# produits à 19,25 % au Cameroun seulement ; ailleurs commandes et stock, sans le nom de l'entreprise.
CAPTURES = {
    "cameroun": [("app-clients", 922, "Liste des clients avec ville et NIU", "Vos clients, avec leur NIU"),
                 ("app-produits", 922, "Catalogue de produits et services avec prix en FCFA et TVA à 19,25 %", "Produits et services, TVA à 19,25 %")],
    None: [("app-commandes", 782, "Liste des commandes avec statut Livrée, Brouillon ou En cours et montant en FCFA", "Commandes, du brouillon à la livraison"),
           ("app-stock", 782, "État du stock avec quantités et valeur au prix moyen pondéré", "Stock et valeur au PMP")],
}

ZONES = {
    "CEMAC": "la CEMAC (franc CFA BEAC)",
    "UEMOA": "l'UEMOA (franc CFA BCEAO)",
}

CSS_APROPOS = """
.ap-2{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.2fr);gap:48px}
.ap-txt{display:grid;gap:16px;font-size:18px;color:var(--muted)}
.ap-txt a{color:inherit}
.ap-dl{margin:0;display:grid}
.ap-dl div{display:grid;grid-template-columns:minmax(0,13em) minmax(0,1fr);gap:16px;padding:14px 0;border-bottom:1px solid var(--line)}
.ap-dl dt{color:var(--muted)}
.ap-dl dd{margin:0;font-weight:600}
@media(max-width:800px){.ap-2{grid-template-columns:minmax(0,1fr);gap:24px}.ap-dl div{grid-template-columns:minmax(0,1fr);gap:2px}}
"""

CSS_CONTACT = """
.ct{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:56px;align-items:start}
.ct-f{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
.ct-f .full{grid-column:1/-1}
.ct-f label{display:block;font-weight:700;margin-bottom:6px}
.ct-f label small{font-weight:500;color:var(--muted);font-size:14px}
.ct-f input,.ct-f select,.ct-f textarea{width:100%;min-height:50px;padding:12px 16px;border:1px solid var(--muted);border-radius:14px;background:var(--card);color:var(--ink);font:inherit}
.ct-f textarea{min-height:180px;resize:vertical;display:block}
.ct-f :is(input,select,textarea):focus-visible{outline:3px solid var(--cyan);outline-offset:1px}
.ct-f [aria-invalid=true]{border:2px solid #d3372f}
.ct-f .err{color:#c22b23;font-size:14px;font-weight:600;margin-top:6px}
:root[data-theme=dark] .ct-f .err{color:#ff9d96}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]) .ct-f .err{color:#ff9d96}}
.ct-f :is(input,select,textarea){scroll-margin-top:120px}
.ct-f .btn{font-family:inherit}
.ct-f .btn[disabled]{opacity:.6;cursor:progress}
.ct-f .rgpd{color:var(--muted);font-size:14px}
.ct-piege{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.ct-msg{border-radius:14px;padding:16px 20px;font-weight:600}
.ct-msg:focus{outline:none}
.ct-msg.ok{background:#e3f4ea;color:#14593a}
.ct-msg.ko{background:#fdeae8;color:#8c1d17}
.ct-a{display:grid;gap:14px}
.ct-a a{overflow-wrap:anywhere}
@media(max-width:900px){.ct{grid-template-columns:minmax(0,1fr);gap:40px}}
@media(max-width:560px){.ct-f{grid-template-columns:minmax(0,1fr)}}
"""

CSS_PAGE = """
/* Pages pays */
@media(min-width:901px){.ph-hero .wrap{grid-template-columns:minmax(0,1.15fr) minmax(0,.85fr)}}
.fiche{background:#fff;color:#1c2033;border-radius:24px;padding:26px;box-shadow:0 40px 80px -30px #000c;display:grid;gap:4px}
.fiche h2{font-size:15px;letter-spacing:0;text-transform:uppercase;color:#4a5375;margin-bottom:8px}
.fiche dl{margin:0;display:grid;gap:0}
.fiche div{display:grid;grid-template-columns:minmax(0,9em) minmax(0,1fr);gap:12px;padding:12px 0;border-top:1px solid #e6eaf5}
.fiche dt{color:#4a5375;font-size:14px}
.fiche dd{margin:0;font-weight:700}
.avis{margin-top:28px;background:#fff7e6;color:#4a3500;border-left:4px solid #f0a500;border-radius:12px;padding:16px 20px;font-size:16px;line-height:1.6}
.avis p{margin:0;color:#4a3500}.avis a{color:#7a4a00;font-weight:700}
.crumb{font-size:14px;color:#9fb0e8;margin-bottom:18px}
.crumb a{color:#c9d3f5}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:18px}
.fact{background:var(--soft);border-radius:var(--r);padding:26px;display:grid;gap:10px;align-content:start}
.fact p{color:var(--muted)}
.fact .k{font-size:13px;font-weight:700;text-transform:uppercase;letter-spacing:.04em;color:var(--blue)}
:root[data-theme=dark] .fact .k{color:#7fd3f7}
@media(prefers-color-scheme:dark){.fact .k{color:#7fd3f7}}
.feats{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px;list-style:none;margin:0;padding:0}
.feats li{border:1px solid var(--line);border-radius:18px;padding:20px;display:grid;gap:6px}
.feats li span{color:var(--muted)}
.prix{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px}
.prix div{border:1px solid var(--line);border-radius:18px;padding:22px;display:grid;gap:4px}
.prix b{font-size:24px;letter-spacing:-.02em}
.prix span{color:var(--muted);font-size:15px}
.more{margin-top:22px;color:var(--muted)}
.autres{display:flex;flex-wrap:wrap;gap:10px;list-style:none;margin:0;padding:0}
.autres a{display:inline-flex;min-height:44px;align-items:center;padding:0 18px;border-radius:999px;border:1px solid var(--line);text-decoration:none;font-weight:600}
.autres a:hover{border-color:var(--cyan)}
.ph-visu{position:relative}
.ph-visu figure{margin:0;width:100%;aspect-ratio:4/3;border-radius:28px;overflow:hidden;background:#1b2766;box-shadow:0 40px 80px -30px #000c}
.ph-visu figure img{width:100%;height:100%;object-fit:cover}
.ph-visu .fiche{position:relative;width:86%;margin:-90px 0 0 -32px;padding:20px 24px}
.ph-visu .fiche div{grid-template-columns:minmax(0,8em) minmax(0,1fr);padding:9px 0}
@media(max-width:900px){.ph-visu .fiche{width:auto;margin:-70px 14px 0}}
.ph-app-g{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:56px;align-items:center}
.ph-app ul{margin:22px 0 0;padding:0;list-style:none;display:grid;gap:10px}
.ph-app li{display:flex;gap:10px;align-items:baseline;font-weight:600}
.ph-app li::before{content:"";width:10px;height:10px;border-radius:50%;background:var(--og);flex:none;transform:translateY(-1px)}
.phones{display:grid;grid-template-columns:1fr 1fr;gap:20px;max-width:560px;width:100%;justify-self:end;align-items:start}
.phone{margin:0}
.phone>div{padding:8px;background:#0b0f24;border-radius:32px;box-shadow:0 30px 60px -24px #0b1236aa}
.phone img{width:100%;height:auto;border-radius:25px}
.phone:nth-child(2){margin-top:56px}
.phone figcaption{font-size:14px;font-weight:600;color:var(--muted);margin-top:10px;text-align:center}
.cap-note{font-size:13px;color:var(--muted);margin-top:18px}
@media(max-width:900px){.ph-app-g{grid-template-columns:minmax(0,1fr)}.phones{justify-self:center}}
"""


def esc(t):
    return html.escape(t, quote=True)


def partie(s, debut, fin):
    i = s.index(debut)
    return s[i:s.index(fin, i) + len(fin)]


def absolu(fragment):
    """Rend les liens de la page d'accueil valables depuis un sous-dossier."""
    fragment = fragment.replace('href="#"', 'href="/"')
    fragment = re.sub(r'href="#', 'href="/#', fragment)
    fragment = re.sub(r'src="(?!https?:|/|data:)', 'src="/', fragment)
    return fragment


def typo(page):
    """Espace insécable fine avant : ; ? ! » et %, et après «, dans le texte visible seulement."""
    nb = "\u202f"
    i = page.index("<body")
    parts = re.split(r"(<script.*?</script>|<style.*?</style>|<svg.*?</svg>|<[^>]+>)", page[i:], flags=re.S)
    for k in range(0, len(parts), 2):
        t = re.sub(r"(?<=\S) ([:;?!»])", nb + r"\1", parts[k])
        t = re.sub(r"(?<=\d) %", nb + "%", t.replace("« ", "«" + nb))
        parts[k] = t
    return page[:i] + "".join(parts)


def liste_ops(codes):
    noms = [OPS[c] for c in codes]
    if not noms:
        return ""
    return noms[0] if len(noms) == 1 else ", ".join(noms[:-1]) + " et " + noms[-1]


# Pays où la facture doit être certifiée par un dispositif de la DGI, pas encore pris en charge par l'application :
# la page le dit (fiche, encart, FAQ) et renvoie au guide du pays (outils/guides.py).
NORMALISEE = {
    "benin": dict(
        guide="GUIDE_BENIN", fiche="Pas encore prise en charge (MECeF, e-MECeF)",
        faq=("Au Bénin, les factures doivent être des factures normalisées, émises par une MECeF ou par la plateforme "
             "e-MECeF de la DGI, d'abord pour les entreprises assujetties à la TVA. Yanga Facturation ne délivre pas "
             "encore de factures normalisées : si vous y êtes tenu, vos factures doivent passer par la MECeF ou l'e-MECeF."),
        encart=("Au Bénin, les entreprises assujetties à la TVA doivent émettre des factures normalisées, par une MECeF "
                "ou par la plateforme e-MECeF de la DGI. Yanga Facturation n'est pas encore relié à l'e-MECeF : ses "
                "factures ne remplacent pas la facture normalisée."),
        lien="Tout comprendre sur la facture normalisée"),
    # Burkina Faso : obligation limitée aux grandes entreprises (DGE) au 1/1/2027 ; la FAQ reste « Oui » (« leger »).
    "burkina-faso": dict(
        guide="GUIDE_FEC_BF", fiche="SECeF pas encore homologué", leger=True, libelle="Facture certifiée",
        faq=("Les grandes entreprises (DGE) devront émettre des factures électroniques certifiées (FEC), avec un "
             "système certifié (SECeF), à partir du 1er janvier 2027, et les moyennes entreprises ensuite. Yanga "
             "Facturation n'est pas encore homologué comme SECeF : si votre entreprise est concernée, vos factures "
             "doivent passer par un SECeF."),
        encart=("Au Burkina Faso, les grandes entreprises (DGE) doivent utiliser un système électronique certifié de "
                "facturation (SECeF) à partir du 1er janvier 2027, puis les moyennes entreprises. Yanga Facturation "
                "n'est pas encore homologué : si votre entreprise est concernée, ses factures ne remplacent pas la "
                "facture électronique certifiée."),
        lien="Tout comprendre sur la FEC"),
    # Togo : rien de bloquant aujourd'hui ; FAQ complétée et lien vers le guide seulement (« veille »).
    "togo": dict(
        guide="GUIDE_TOGO", veille=True,
        faq=("La facture électronique certifiée prévue par la loi de finances 2026 n'a pas encore de date "
             "d'application : en attendant, la facture normalisée reste la règle. Une entreprise non redevable de la "
             "TVA y porte la mention « NE FACTURE PAS LA TVA »."),
        lien="Facturer au Togo"),
    "niger": dict(
        guide="GUIDE_NIGER", fiche="Pas encore prise en charge (SECeF)", libelle="Facture certifiée",
        faq=("Au Niger, les entreprises du régime réel doivent émettre des factures certifiées par un système "
             "électronique certifié de facturation (SECeF) depuis le 1er septembre 2021 : toute autre facture ne "
             "permet à votre client ni de déduire la TVA ni de justifier sa charge. Yanga Facturation n'est pas "
             "encore homologué comme SECeF."),
        encart=("Au Niger, les entreprises du régime réel doivent émettre des factures certifiées par un SECeF "
                "(machine, logiciel homologué relié à un module de contrôle, ou plateforme e-SECeF de la DGI). Yanga "
                "Facturation n'est pas encore homologué : ses factures ne remplacent pas la facture certifiée."),
        lien="Tout comprendre sur la facture certifiée"),
    "guinee-bissau": dict(
        guide="GUIDE_GW", fiche="Format DGCI pas encore pris en charge", libelle="Facture autorisée",
        faq=("En Guinée-Bissau, les factures suivent le système de la DGCI (Despacho MF n° 01/2023) : émission "
             "autorisée par la DGCI, numéros attribués par elle, QR code et code d'autorisation sur chaque facture, "
             "avoirs autorisés au préalable. Yanga Facturation ne gère pas encore ce format : vos factures doivent "
             "être émises sur Kontaktu, par un logiciel autorisé ou par un imprimeur agréé."),
        encart=("En Guinée-Bissau, chaque facture doit être émise avec l'autorisation de la DGCI, sous un numéro "
                "qu'elle attribue, avec un QR code et un code d'autorisation : sur la plateforme Kontaktu, par un "
                "logiciel autorisé ou par un imprimeur agréé. Yanga Facturation ne gère pas encore ce format : ses "
                "factures ne remplacent pas la facture réglementaire."),
        lien="Tout comprendre sur la facturation en Guinée-Bissau"),
    "tchad": dict(
        guide="GUIDE_TCHAD", fiche="FEN pas encore prise en charge",
        faq=("Au Tchad, la loi de finances 2026 rend obligatoire la facture électronique normalisée (FEN), validée "
             "par le système fiscal national : les factures papier ou non conformes n'ouvrent droit ni à déduction ni "
             "à remboursement de TVA. Yanga Facturation n'est pas encore relié au système FEN."),
        encart=("Au Tchad, la facture électronique normalisée (FEN) est obligatoire depuis la loi de finances 2026 "
                "pour les entreprises, ONG, projets, professions libérales et organismes publics. Yanga Facturation "
                "n'est pas encore relié au système FEN : ses factures ne remplacent pas la FEN."),
        lien="Tout comprendre sur la FEN"),
    "gabon": dict(
        guide="GUIDE_GABON", lien="Tout comprendre sur la facture électronique normalisée",
        fiche="Pas encore homologuée", libelle="Facture électronique normalisée",
        faq=("Au Gabon, la loi de finances 2026 impose la facture électronique normalisée, validée par la DGI et "
             "portant un QR code fiscal : sans elle, votre client ne peut déduire ni la TVA ni la charge. Elle doit être "
             "émise par un logiciel homologué par la DGI ; Yanga Facturation n'est pas encore homologué."),
        encart=("Au Gabon, la facture électronique normalisée, validée par la DGI avec un QR code fiscal, est "
                "obligatoire depuis la loi de finances 2026, et le logiciel qui l'émet doit être homologué. Yanga "
                "Facturation n'est pas encore homologué : ses factures ne remplacent pas la facture électronique "
                "normalisée.")),
    "congo": dict(
        guide="GUIDE_CONGO", lien="Tout comprendre sur le SFEC",
        fiche="SFEC pas encore pris en charge", libelle="Facture électronique certifiée",
        faq=("Au Congo, les factures doivent être émises sous forme électronique certifiée par le système de "
             "facturation électronique certifiée (SFEC) de la DGID depuis le 1er août 2026 (décret n° 2026-101 du "
             "31 mars 2026). Yanga Facturation n'est pas encore relié au SFEC."),
        encart=("Au Congo, les factures doivent être émises sous forme électronique certifiée par le SFEC de la DGID "
                "depuis le 1er août 2026 (sur le portail sfec.gouv.cg). Yanga Facturation n'est pas encore relié au "
                "SFEC : ses factures ne remplacent pas la facture électronique certifiée.")),
    # Sénégal : facture électronique votée (CGI art. 447 II), arrêté d'application introuvable au 25/12/2026.
    "senegal": dict(
        guide="GUIDE_SENEGAL", veille=True,
        faq=("La facture électronique est inscrite dans la loi depuis janvier 2025, mais nous n'avons pas trouvé son arrêté "
             "d'application au 25 décembre 2026 : en attendant, une facture conforme à l'article 447 du Code général "
             "des impôts reste la règle. Une entreprise à la contribution globale unique (CGU) n'y mentionne pas de TVA."),
        lien="Facturer au Sénégal"),
    "cameroun": dict(
        veille=True,
        faq=("La facture électronique votée par la loi de finances 2026 n'entrera en application qu'avec l'arrêté du "
             "ministre des Finances, pas encore publié : en attendant, une facture conforme au Code général des impôts, "
             "avec le NIU du vendeur et du client, reste la règle.")),
    "mali": dict(
        guide="GUIDE_MALI", fiche="Imprimée avec hologramme, hors logiciel",
        faq=("Au Mali, la facture normalisée est un document imprimé en double feuillet et sécurisé par un "
             "hologramme (décret n° 2022-0733 du 25 novembre 2022) : jusqu'à 1,5 milliard FCFA de chiffre "
             "d'affaires, elle est imprimée par un imprimeur agréé. Une facture éditée par Yanga Facturation ne la "
             "remplace pas."),
        encart=("Au Mali, la facture normalisée est imprimée sur un support sécurisé par un hologramme, par un "
                "imprimeur agréé ; seules les entreprises d'au moins 1,5 milliard FCFA de chiffre d'affaires peuvent "
                "éditer leurs propres factures, avec l'autorisation de la DGI. Une facture éditée par Yanga "
                "Facturation ne remplace pas la facture normalisée."),
        lien="Tout comprendre sur la facture normalisée au Mali"),
    "cote-divoire": dict(
        guide="GUIDE_FNE", fiche="FNE pas encore prise en charge",
        faq=("En Côte d'Ivoire, les entreprises doivent émettre des factures normalisées électroniques (FNE), "
             "certifiées par la plateforme de la DGI : seules les FNE permettent à vos clients de justifier leurs "
             "charges et de déduire la TVA. Yanga Facturation n'est pas encore relié à la plateforme FNE : vos "
             "factures doivent être émises sur la plateforme de la DGI ou par un logiciel agréé."),
        encart=("En Côte d'Ivoire, les factures doivent être des factures normalisées électroniques (FNE), certifiées "
                "par la DGI, quel que soit le régime d'imposition. Yanga Facturation n'est pas encore relié à la "
                "plateforme FNE : ses factures ne remplacent pas la FNE."),
        lien="Tout comprendre sur la FNE"),
}


def page(p, style, entete, pied, script):
    url = f"{SITE}logiciel-facturation-{p['slug']}/"
    sigle, libelle = p["id"]
    ops = liste_ops(p["ops"])
    v1, v2 = p["villes"]
    titre = f"Logiciel de facturation {p['dans']} | Yanga Facturation"
    desc = (f"Facturez {p['dans']} en FCFA : devis et factures avec votre {sigle}, envoi WhatsApp, "
            f"{'mobile money' if p['ops'] else 'suivi des paiements'}, stock et comptabilité SYSCOHADA. Essai gratuit.")
    if p["pawapay"]:
        abo = f"Votre abonnement se règle par mobile money : {ops}."
        abo_court = f"Mobile money ({ops})"
    else:
        abo = "Votre abonnement se règle par carte bancaire (Visa, Mastercard)."
        abo_court = "Carte bancaire"
    adapte = (f"Les montants sont en francs CFA ({p['dev']}), sans centimes. Vos factures portent votre RCCM et votre {sigle}, "
              f"et la comptabilité suit le plan SYSCOHADA de l'OHADA. {p['tva']}")
    norm = NORMALISEE.get(p["slug"])
    if norm and (norm.get("leger") or norm.get("veille")):
        adapte = "Oui. " + adapte + " " + norm["faq"]
    elif norm:
        adapte = ("En partie. " + norm["faq"] + " Yanga Facturation reste utile pour vos devis, commandes, clients et stock, pour le suivi des paiements "
                  "et pour la comptabilité SYSCOHADA. " + adapte)
    else:
        adapte = "Oui. " + adapte
    faq = [
        (f"Yanga Facturation est-il adapté aux entreprises {p['adj']} ?",
         adapte),
        (f"Comment payer mon abonnement {p['dans']} ?",
         abo + " Les formules Essentiel et Pro coûtent 6 000 et 15 000 FCFA par mois ; en annuel, vous payez dix mois sur douze."),
        (("Mes clients peuvent-ils me payer par mobile money ?",
          f"Oui. Vous enregistrez chaque paiement reçu avec son mode de règlement ({ops}, espèces, virement, chèque ou carte), "
          "et la facture passe en payée ou partiellement payée.") if ops else
         ("Comment suivre les paiements de mes clients ?",
          "Vous enregistrez chaque paiement reçu avec son mode de règlement (espèces, virement, chèque ou carte), "
          "et la facture passe en payée ou partiellement payée.")),
        ("Faut-il un ordinateur ?",
         "Non. Yanga Facturation fonctionne d'abord sur le téléphone : vous créez la facture, l'envoyez par WhatsApp "
         "et enregistrez le paiement depuis votre smartphone, dans le navigateur ou avec l'application Android, "
         "gratuite sur Google Play (bientôt sur iPhone)."),
    ]
    autres = [q for q in PAYS if q is not p]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": url, "url": url, "name": titre, "description": desc, "inLanguage": "fr",
         "isPartOf": {"@id": SITE + "#site"}, "about": {"@type": "Country", "name": p["nom"]}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Accueil", "item": SITE},
            {"@type": "ListItem", "position": 2, "name": p["nom"], "item": url}]},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in faq]},
    ]}
    if ops:
        suivi = f"à suivre les paiements {ops}"
        fiche_pay = f"{ops}, espèces, virement"
        fact_pay = f'<p class="k">Mobile money</p><h3>{esc(ops)}</h3><p>Chaque paiement reçu est enregistré avec son opérateur, et la facture passe en payée ou partiellement payée.</p>'
    else:
        suivi = "à suivre les paiements de vos clients"
        fiche_pay = "Espèces, virement, chèque, carte"
        fact_pay = '<p class="k">Paiements</p><h3>Chaque encaissement suivi</h3><p>Espèces, virement, chèque ou carte : chaque paiement reçu est enregistré, et la facture passe en payée ou partiellement payée.</p>'
    gl = ([guides.GUIDE_MENTIONS] if p["slug"] == "cameroun" else []) + ([getattr(guides, norm["guide"])] if norm and norm.get("guide") else []) \
        + [guides.GUIDE_SYSCOHADA, guides.GUIDE_MOMO]
    fiche_norm, encart_norm = "", ""
    if norm and not norm.get("veille"):
        fiche_norm = f'\n        <div><dt>{esc(norm.get("libelle", "Facture normalisée"))}</dt><dd>{esc(norm["fiche"])}</dd></div>'
        encart_norm = (f'<div class="avis"><p><b>{esc(norm.get("libelle", "Facture normalisée"))}.</b> {esc(norm["encart"])} '
                       + (f'<a href="/guides/{getattr(guides, norm["guide"])["slug"]}/">{esc(norm["lien"])}</a>.' if norm.get("guide") else "")
                       + '</p></div>')
    liens_guides = " · ".join(f'<a href="/guides/{g["slug"]}/">{esc(g["court"])}</a>' for g in gl)
    photo, photo_alt = PHOTOS[p["slug"]]
    captures = "\n".join(
        f'      <figure class="phone"><div><img decoding="async" loading="lazy" src="/img/{n}.webp" width="600" height="{h}" alt="{esc(alt)}"></div><figcaption>{esc(cap)}</figcaption></figure>'
        for n, h, alt, cap in CAPTURES.get(p["slug"], CAPTURES[None]))
    ids_txt = p["ids"] or f"Votre {sigle} et votre RCCM figurent sur chaque document, avec ceux de vos clients professionnels."
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titre)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="#0f1b4c">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="Yanga | Facturation">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(f'Logiciel de facturation {p["dans"]} | Yanga Facturation')}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{SITE}og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{SITE}og-image.jpg">
<link rel="icon" href="/icon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
{style.replace('</style>', CSS_PAGE + '</style>')}
</head>
<body>

{entete}

<main>
<section class="band hero ph-hero">
  <div class="wrap">
    <div>
      <nav class="crumb" aria-label="Fil d'Ariane"><a href="/">Accueil</a> › {esc(p['nom'])}</nav>
      <p class="chip"><i></i>{esc(p['nom'])} · {p['zone']} · FCFA ({p['dev']})</p>
      <h1>Le logiciel de facturation des entreprises {esc(p['adj'])}.</h1>
      <p class="lead">De {esc(v1)} à {esc(v2)}, Yanga Facturation vous aide à créer vos devis et factures en FCFA, à les envoyer par WhatsApp et {esc(suivi)}, depuis votre téléphone.</p>
      <div class="cta">
        <a class="btn pri" href="{APP}/inscription">Essayer gratuitement</a>
        <a class="btn sec" href="#tarifs">Voir les tarifs</a>
      </div>
      <p class="note">Deux mois de formule Essentiel offerts, sans carte bancaire.</p>
    </div>
    <div class="ph-visu">
    <figure><img decoding="async" fetchpriority="high" src="/img/{photo}.webp" srcset="/img/{photo}-640.webp 640w, /img/{photo}.webp 1000w" sizes="(max-width: 900px) 100vw, 40vw" alt="{esc(photo_alt)}"></figure>
    <aside class="fiche" aria-labelledby="fiche-t">
      <h2 id="fiche-t">Yanga Facturation {esc(p['dans'])}</h2>
      <dl>
        <div><dt>Monnaie</dt><dd>Franc CFA ({p['dev']}), sans centimes</dd></div>
        <div><dt>Identifiants</dt><dd>RCCM et {sigle}</dd></div>
        <div><dt>Comptabilité</dt><dd>Plan SYSCOHADA</dd></div>
        <div><dt>Paiements clients</dt><dd>{esc(fiche_pay)}</dd></div>
        <div><dt>Abonnement</dt><dd>{esc(abo_court)}</dd></div>{fiche_norm}
      </dl>
    </aside>
    </div>
  </div>
</section>

<section class="band">
  <div class="wrap">
    <div class="head"><h2>Des factures prêtes pour {esc(p.get('art', 'le ') + p['nom'])}.</h2>
      <p class="lead">Les réglages de votre pays sont appliqués dès la création de votre entreprise.</p></div>
    <div class="facts">
      <div class="fact"><p class="k">Monnaie</p><h3>Montants en FCFA</h3><p>Tous vos documents sont en francs CFA de {ZONES[p['zone']]}, arrondis au franc, sans centimes.</p></div>
      <div class="fact"><p class="k">{sigle}</p><h3>{esc(libelle)}</h3><p>{esc(ids_txt)} La numérotation des factures est continue, sans trou.</p></div>
      <div class="fact"><p class="k">TVA</p><h3>Vos taux, ligne par ligne</h3><p>{esc(p['tva'])}</p></div>
      <div class="fact">{fact_pay}</div>
    </div>
    {encart_norm}
    <p class="more">À lire : {liens_guides}</p>
  </div>
</section>

<section class="band ph-app">
  <div class="wrap ph-app-g">
    <div>
      <h2>Votre entreprise dans votre poche.</h2>
      <p class="lead" style="margin-top:18px">Créez une facture, suivez une commande ou vérifiez votre stock depuis votre téléphone, au comptoir comme en déplacement, avec l'<a href="https://play.google.com/store/apps/details?id=com.yangafacturation.app" rel="noopener">application Android</a>, bientôt aussi sur iPhone.</p>
      <ul><li>Factures, devis et commandes</li><li>Clients, produits et services</li><li>Stock, achats et fournisseurs</li></ul>
      <p class="cap-note">Captures de l'application, avec des données de démonstration.</p>
    </div>
    <div class="phones">
{captures}
    </div>
  </div>
</section>

<section class="band" style="background:var(--soft)">
  <div class="wrap">
    <div class="head"><h2>Tout pour être payé plus vite.</h2></div>
    <ul class="feats">
      <li><h3>Envoi par WhatsApp</h3><span>La facture part en PDF dans la conversation avec votre client.</span></li>
      <li><h3>Devis, commandes, factures</h3><span>Un devis accepté devient une commande puis une facture, en un clic.</span></li>
      <li><h3>Relances</h3><span>Vous voyez qui doit quoi et relancez au bon moment, automatiquement en formule Pro.</span></li>
      <li><h3>Achats et stock</h3><span>Fournisseurs, commandes d'achat, réceptions et stock par entrepôt.</span></li>
      <li><h3>Comptabilité SYSCOHADA</h3><span>Les écritures sont passées pour vous, et votre comptable est invité gratuitement.</span></li>
      <li><h3>Sur le téléphone d'abord</h3><span>Application Android sur Google Play (bientôt sur iPhone), et le même compte sur ordinateur.</span></li>
    </ul>
    <p class="more"><a href="/#fonctions">Découvrir toutes les fonctionnalités</a></p>
  </div>
</section>

<section class="band" id="tarifs">
  <div class="wrap">
    <div class="head"><h2>Des prix en FCFA {esc(p['dans'])}.</h2><p class="lead">{esc(abo)} En annuel, vous payez dix mois sur douze.</p></div>
    <div class="prix">
      <div><span>Starter</span><b>Gratuit</b><span>5 factures, devis et commandes par mois</span></div>
      <div><span>Essentiel</span><b>6 000 FCFA</b><span>par mois · 15 factures, devis et commandes, achats et fournisseurs</span></div>
      <div><span>Pro</span><b>15 000 FCFA</b><span>par mois · 50 factures, devis et commandes, stock, relances automatiques</span></div>
      <div><span>Business</span><b>Sur devis</b><span>Volumes illimités, devises étrangères</span></div>
    </div>
    <p class="more"><a href="/#tarifs">Comparer les formules en détail</a></p>
  </div>
</section>

<section class="band" id="faq" style="background:var(--soft)">
  <div class="wrap faq">
    <div><h2>Questions fréquentes</h2><p class="lead" style="margin-top:14px">Une autre question ? <a href="/contact/">Écrivez-nous</a>.</p></div>
    <div>
{chr(10).join(f'      <details{" open" if i == 0 else ""}><summary>{esc(q)}</summary><p>{esc(r)}</p></details>' for i, (q, r) in enumerate(faq))}
    </div>
  </div>
</section>

<section class="band">
  <div class="wrap">
    <div class="head"><h2>Yanga Facturation dans les autres pays.</h2></div>
    <ul class="autres">
{chr(10).join(f'      <li><a href="/logiciel-facturation-{q["slug"]}/">{esc(q["nom"])}</a></li>' for q in autres)}
      <li><a href="/#pays">Les 14 pays de l'UEMOA et de la CEMAC</a></li>
    </ul>
  </div>
</section>

<section class="band final">
  <img decoding="async" src="/img/pagnes.webp" srcset="/img/pagnes-640.webp 640w, /img/pagnes.webp 1000w" sizes="100vw" alt="Pagnes en tissu wax colorés" loading="lazy">
  <div class="wrap">
    <h2>Envoyez votre première facture aujourd'hui.</h2>
    <p class="lead">Deux mois de formule Essentiel offerts, puis une formule gratuite pour toujours.</p>
    <div class="cta">
      <a class="btn pri" href="{APP}/inscription">Créer mon compte</a>
      <a class="btn sec" href="{APP}/connexion">J'ai déjà un compte</a>
    </div>
  </div>
</section>
</main>

{pied}

<script>
{script}
</script>
</body>
</html>
"""


def page_404(style, entete, pied, script):
    liens = "\n".join(f'      <li><a href="/logiciel-facturation-{q["slug"]}/">{esc(q["nom"])}</a></li>' for q in PAYS)
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page introuvable | Yanga Facturation</title>
<meta name="robots" content="noindex">
<meta name="theme-color" content="#0f1b4c">
<link rel="icon" href="/icon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
{style.replace('</style>', CSS_PAGE + '.e404 .big-n{margin-bottom:12px}</style>')}
</head>
<body>

{entete}

<main>
<section class="band hero e404">
  <div class="wrap" style="display:block">
    <p class="big-n">404</p>
    <h1>Cette page n'existe pas.</h1>
    <p class="lead">Le lien est peut-être ancien ou mal recopié. Revenez à l'accueil, ou choisissez votre pays.</p>
    <div class="cta">
      <a class="btn pri" href="/">Retour à l'accueil</a>
      <a class="btn sec" href="{APP}/connexion">Se connecter à l'application</a>
    </div>
  </div>
</section>

<section class="band">
  <div class="wrap">
    <div class="head"><h2>Yanga Facturation dans votre pays.</h2></div>
    <ul class="autres">
{liens}
    </ul>
  </div>
</section>
</main>

{pied}

<script>
{script}
</script>
</body>
</html>
"""


# Informations de l'éditeur : reprises des mentions légales de l'application (../invoices, web/src/legal/*.md)
EDITEUR = {
    "societe": "YANGA CONSULTING",
    "forme": "EURL au capital de 1 000 euros",
    "rue": "14 rue Bausset", "cp": "75015", "ville": "Paris", "pays": "France",
    "rcs": "RCS Paris 883 971 236", "siret": "883 971 236 00020", "tva": "FR68883971236",
    "directeur": "Arnaud YANGA-ESSO",
    "linkedin": "https://www.linkedin.com/in/arnaud-y-2b851715/",
    "contact_editeur": "contact@yanga-consulting.com",
    "contact": "contact@yanga-facturation.com",
}


def page_apropos(style, entete, pied, script):
    e = EDITEUR
    url = f"{SITE}a-propos/"
    titre = "À propos | Yanga Facturation, logiciel de facturation"
    desc = ("Yanga Facturation, logiciel de facturation des TPE et PME de l'UEMOA et de la CEMAC, "
            "est édité par YANGA CONSULTING. Mission, engagements et mentions légales.")
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "AboutPage", "@id": url, "url": url, "name": titre, "description": desc, "inLanguage": "fr",
         "isPartOf": {"@id": SITE + "#site"}, "about": {"@id": SITE + "#org"}},
        {"@type": "Organization", "@id": SITE + "#org", "name": "Yanga | Facturation", "alternateName": "Yanga Facturation",
         "legalName": e["societe"], "url": SITE, "logo": SITE + "icon-512.png", "email": e["contact"], "vatID": e["tva"],
         "identifier": {"@type": "PropertyValue", "propertyID": "SIRET", "value": e["siret"].replace(" ", "")},
         "address": {"@type": "PostalAddress", "streetAddress": e["rue"], "postalCode": e["cp"],
                     "addressLocality": e["ville"], "addressCountry": "FR"}},
        {"@type": "Person", "@id": url + "#dirigeant", "name": "Arnaud Yanga-Esso", "jobTitle": "Gérant",
         "worksFor": {"@id": SITE + "#org"}, "sameAs": [e["linkedin"]]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Accueil", "item": SITE},
            {"@type": "ListItem", "position": 2, "name": "À propos", "item": url}]},
    ]}
    pays = ", ".join(f'<a href="/logiciel-facturation-{q["slug"]}/">{esc(q["nom"])}</a>' for q in PAYS)
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titre)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="#0f1b4c">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="Yanga | Facturation">
<meta property="og:url" content="{url}">
<meta property="og:title" content="À propos de Yanga Facturation">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{SITE}og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{SITE}og-image.jpg">
<link rel="icon" href="/icon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
{style.replace('</style>', CSS_PAGE + CSS_APROPOS + '</style>')}
</head>
<body>

{entete}

<main>
<section class="band hero ph-hero">
  <div class="wrap">
    <div>
      <nav class="crumb" aria-label="Fil d'Ariane"><a href="/">Accueil</a> › À propos</nav>
      <p class="chip"><i></i>À propos</p>
      <h1>Un logiciel de facturation pensé pour les entreprises africaines.</h1>
      <p class="lead">Yanga Facturation aide les commerçants, artisans, prestataires et PME de la zone franc CFA à créer leurs devis et factures, à se faire payer et à tenir leur comptabilité, depuis leur téléphone.</p>
      <div class="cta">
        <a class="btn pri" href="{APP}/inscription">Essayer gratuitement</a>
        <a class="btn sec" href="#editeur">Qui sommes-nous</a>
      </div>
    </div>
    <div class="ph-visu">
      <figure><img decoding="async" fetchpriority="high" src="/img/equipe-bureau.webp" srcset="/img/equipe-bureau-640.webp 640w, /img/equipe-bureau.webp 1600w" sizes="(max-width: 900px) 100vw, 40vw" alt="Deux collègues travaillant sur leurs ordinateurs portables dans un bureau"></figure>
    </div>
  </div>
</section>

<section class="band">
  <div class="wrap ap-2">
    <div><h2>Notre mission.</h2></div>
    <div class="ap-txt">
      <p>La plupart des logiciels de facturation sont conçus pour l'Europe : montants en euros avec centimes, identifiants français, paiement par carte ou virement. Les entreprises d'Afrique centrale et de l'Ouest travaillent autrement.</p>
      <p>Yanga Facturation part de leur réalité : des montants en francs CFA sans centimes, les identifiants fiscaux de chaque pays (NIU, NIF, NCC, NINEA, IFU), le plan comptable SYSCOHADA de l'OHADA, les paiements par mobile money, l'envoi des factures par WhatsApp et une application pensée d'abord pour le téléphone, même avec peu de réseau.</p>
      <p>Le service couvre les 14 pays de l'UEMOA et de la CEMAC : {pays}.</p>
    </div>
  </div>
</section>

<section class="band" style="background:var(--soft)">
  <div class="wrap">
    <div class="head"><h2>Nos engagements.</h2></div>
    <div class="facts">
      <div class="fact"><p class="k">Vos données</p><h3>Elles vous appartiennent</h3><p>Vos factures, clients et produits restent votre propriété. Vous les exportez à tout moment : PDF, export comptable, FEC.</p></div>
      <div class="fact"><p class="k">Hébergement</p><h3>Dans l'Union européenne</h3><p>L'application, la base de données et les documents sont hébergés en France, chez OVH à Roubaix. Une sauvegarde est faite chaque nuit et conservée 14 jours.</p></div>
      <div class="fact"><p class="k">Factures</p><h3>Une numérotation sans trou</h3><p>Une facture émise ne se modifie ni ne se supprime : toute correction passe par un avoir, comme l'exige la réglementation.</p></div>
      <div class="fact"><p class="k">Transparence</p><h3>Un outil, pas un conseil fiscal</h3><p>Les taux de taxe proposés pour chaque pays sont créés inactifs : vous les activez après validation par votre comptable.</p></div>
    </div>
  </div>
</section>

<section class="band" id="editeur">
  <div class="wrap ap-2">
    <div><h2>Qui sommes-nous.</h2><p class="lead" style="margin-top:14px">Yanga Facturation est un service de YANGA CONSULTING, dirigée par <a href="{e['linkedin']}" rel="me noopener">Arnaud Yanga-Esso</a>.</p></div>
    <div>
      <dl class="ap-dl">
        <div><dt>Éditeur</dt><dd>{e['societe']}, {e['forme']}</dd></div>
        <div><dt>Siège</dt><dd>{e['rue']}, {e['cp']} {e['ville']}, {e['pays']}</dd></div>
        <div><dt>Immatriculation</dt><dd>{e['rcs']}, SIRET {e['siret']}</dd></div>
        <div><dt>TVA intracommunautaire</dt><dd>{e['tva']}</dd></div>
        <div><dt>Directeur de la publication</dt><dd>{e['directeur']}, gérant</dd></div>
        <div><dt>LinkedIn</dt><dd><a href="{e['linkedin']}" rel="me noopener">Profil d'Arnaud Yanga-Esso</a></dd></div>
        <div><dt>Hébergement</dt><dd>OVH SAS, 2 rue Kellermann, 59100 Roubaix, France</dd></div>
        <div><dt>Contact</dt><dd><a href="mailto:{e['contact']}">{e['contact']}</a></dd></div>
      </dl>
      <p class="more"><a href="{APP}/mentions-legales">Mentions légales</a> · <a href="{APP}/confidentialite">Politique de confidentialité</a> · <a href="{APP}/cgv">Conditions générales de vente</a></p>
    </div>
  </div>
</section>

<section class="band final">
  <img decoding="async" src="/img/pagnes.webp" srcset="/img/pagnes-640.webp 640w, /img/pagnes.webp 1000w" sizes="100vw" alt="Pagnes en tissu wax colorés" loading="lazy">
  <div class="wrap">
    <h2>Une question ? Écrivez-nous.</h2>
    <p class="lead">{e['contact']} · Démonstration, formule Business ou simple question : nous vous répondons.</p>
    <div class="cta">
      <a class="btn pri" href="/contact/">Nous écrire</a>
      <a class="btn sec" href="{APP}/inscription">Créer mon compte</a>
    </div>
  </div>
</section>
</main>

{pied}

<script>
{script}
</script>
</body>
</html>
"""


# Formulaire de contact : envoyé par l'API de l'application (../invoices, src/api/routes/site-contact.ts)
SCRIPT_CONTACT = r"""
{
const f=document.getElementById('ct-form'),bilan=document.getElementById('ct-bilan'),btn=f.querySelector('button[type=submit]');
const messages={
 name:()=>'Indiquez votre nom.',
 email:c=>c.value.trim()?'Cette adresse e-mail est incomplète ou mal écrite.':'Indiquez votre adresse e-mail.',
 message:()=>'Écrivez votre message.'
};
const objets={devis:'quote',demo:'demo',question:'question',support:'support',partenariat:'partnership'};
const voulu=objets[new URLSearchParams(location.search).get('objet')];
if(voulu)f.elements.subject.value=voulu;
function controle(c){
 const e=document.getElementById('err-'+c.name),ok=c.value.trim()!==''&&c.validity.valid;
 c.setAttribute('aria-invalid',!ok);e.textContent=ok?'':messages[c.name](c);e.hidden=ok;
 return ok;
}
const requis=Object.keys(messages).map(n=>f.elements[n]);
requis.forEach(c=>c.addEventListener('input',()=>{if(c.getAttribute('aria-invalid')==='true')controle(c)}));
function dire(ok,texte){bilan.className='ct-msg full '+(ok?'ok':'ko');bilan.textContent=texte;bilan.hidden=false;bilan.focus()}
f.addEventListener('submit',async ev=>{
 ev.preventDefault();
 bilan.hidden=true;
 const faux=requis.filter(c=>!controle(c));
 if(faux.length){faux[0].focus();return}
 const d=Object.fromEntries([...new FormData(f)].map(([k,v])=>[k,v.trim()]));
 if(!d.phone)delete d.phone;
 const secours=' Écrivez-nous à '+f.dataset.email+'.';
 btn.disabled=true;btn.textContent='Envoi en cours…';
 try{
  const r=await fetch(f.action,{method:'POST',headers:{'content-type':'application/json'},credentials:'omit',body:JSON.stringify(d),signal:AbortSignal.timeout?.(30000)});
  if(r.ok){f.reset();dire(true,'Merci, votre message est envoyé. Nous vous répondons à '+d.email+'.')}
  else if(r.status===429)dire(false,'Trop de messages envoyés depuis votre connexion : réessayez dans une heure.'+secours);
  else if(r.status===400)dire(false,"Le message n'a pas été accepté : vérifiez votre adresse e-mail et votre numéro de téléphone."+secours);
  else dire(false,"Votre message n'a pas pu être envoyé."+secours);
 }catch{dire(false,"Votre message n'a pas pu être envoyé : vérifiez votre connexion et réessayez."+secours)}
 btn.disabled=false;btn.textContent='Envoyer le message';
});
}
"""


def page_contact(style, entete, pied, script):
    e = EDITEUR
    url = f"{SITE}contact/"
    titre = "Contact | Yanga Facturation, logiciel de facturation"
    desc = ("Une question, une démonstration ou un devis pour la formule Business ? Écrivez à l'équipe de "
            "Yanga Facturation avec le formulaire de contact ou par e-mail.")
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "ContactPage", "@id": url, "url": url, "name": titre, "description": desc, "inLanguage": "fr",
         "isPartOf": {"@id": SITE + "#site"}, "about": {"@id": SITE + "#org"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Accueil", "item": SITE},
            {"@type": "ListItem", "position": 2, "name": "Contact", "item": url}]},
    ]}
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titre)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="#0f1b4c">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="Yanga | Facturation">
<meta property="og:url" content="{url}">
<meta property="og:title" content="Contacter Yanga Facturation">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{SITE}og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{SITE}og-image.jpg">
<link rel="icon" href="/icon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
{style.replace('</style>', CSS_PAGE + CSS_CONTACT + '</style>')}
</head>
<body>

{entete}

<main>
<section class="band hero" style="padding-block:clamp(40px,5vw,72px)">
  <div class="wrap" style="display:block">
    <nav class="crumb" aria-label="Fil d'Ariane"><a href="/">Accueil</a> › Contact</nav>
    <h1>Contactez-nous.</h1>
    <p class="lead">Une question, une démonstration, un devis pour la formule Business : écrivez-nous, nous vous répondons par e-mail.</p>
  </div>
</section>

<section class="band">
  <div class="wrap ct">
    <form class="ct-f" id="ct-form" method="post" action="{APP}/api/v1/site-contact" data-email="{e['contact']}" novalidate>
      <noscript><p class="ct-msg ko full">Ce formulaire a besoin de JavaScript. Écrivez-nous à {e['contact']}.</p></noscript>
      <div>
        <label for="ct-name">Votre nom</label>
        <input id="ct-name" name="name" type="text" autocomplete="name" maxlength="150" required aria-describedby="err-name">
        <p class="err" id="err-name" hidden></p>
      </div>
      <div>
        <label for="ct-email">Votre e-mail</label>
        <input id="ct-email" name="email" type="email" autocomplete="email" maxlength="200" required pattern="[^@\s]+@[^@\s]+\.[^@\s]+" aria-describedby="err-email">
        <p class="err" id="err-email" hidden></p>
      </div>
      <div>
        <label for="ct-phone">Votre téléphone <small>(facultatif)</small></label>
        <input id="ct-phone" name="phone" type="tel" autocomplete="tel" maxlength="30">
      </div>
      <div>
        <label for="ct-subject">Objet</label>
        <select id="ct-subject" name="subject">
          <option value="question">Question sur le produit</option>
          <option value="demo">Démonstration</option>
          <option value="quote">Devis, formule Business</option>
          <option value="support">Aide sur mon compte</option>
          <option value="partnership">Partenariat</option>
        </select>
      </div>
      <div class="full">
        <label for="ct-message">Votre message</label>
        <textarea id="ct-message" name="message" maxlength="5000" required aria-describedby="err-message"></textarea>
        <p class="err" id="err-message" hidden></p>
      </div>
      <div class="ct-piege" aria-hidden="true"><label for="ct-trap">Ne pas remplir</label><input id="ct-trap" name="trap" type="text" tabindex="-1" autocomplete="off"></div>
      <p class="ct-msg full" id="ct-bilan" role="status" tabindex="-1" hidden></p>
      <div class="full"><button class="btn pri" type="submit">Envoyer le message</button></div>
      <p class="rgpd full">Vos coordonnées servent uniquement à vous répondre. <a href="{APP}/confidentialite">Politique de confidentialité</a></p>
    </form>
    <div class="ct-a">
      <div class="fact"><h2 style="font-size:20px">Par e-mail</h2><p><a href="mailto:{e['contact']}">{e['contact']}</a></p></div>
      <div class="fact"><h2 style="font-size:20px">Déjà client</h2><p>La page Contact de l'application joint votre compte à la demande. <a href="{APP}/contact">Ouvrir l'application</a></p></div>
      <div class="fact"><h2 style="font-size:20px">Une réponse tout de suite</h2><p>Consultez les <a href="/#faq">questions fréquentes</a> ou les <a href="/guides/">guides par pays</a>.</p></div>
    </div>
  </div>
</section>
</main>

{pied}

<script>
{script}
{SCRIPT_CONTACT}
</script>
</body>
</html>
"""


def main():
    s = (RACINE / "index.html").read_text()
    style = partie(s, "<style>", "</style>")
    entete = absolu(partie(s, '<header class="top">', "</header>"))
    pied = absolu(partie(s, "<footer", "</footer>"))
    m = re.search(r"/\* Menu déroulant « Produit » \*/.*?\n\n", s, re.S)
    script = "{\n" + m.group(0) + "}"
    for p in PAYS:
        d = RACINE / f"logiciel-facturation-{p['slug']}"
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(typo(page(p, style, entete, pied, script)))
    (RACINE / "404.html").write_text(typo(page_404(style, entete, pied, script)))
    ctx = dict(SITE=SITE, APP=APP, CSS_PAGE=CSS_PAGE, style=style, entete=entete, pied=pied, script=script)
    ops_html = "\n".join(f"<tr><td><a href=\"/logiciel-facturation-{q['slug']}/\">{esc(q['nom'])}</a></td><td>{esc(', '.join(OPS[o] for o in q['ops']))}</td></tr>"
                          for q in PAYS if q["ops"])
    (RACINE / "guides").mkdir(exist_ok=True)
    (RACINE / "guides" / "index.html").write_text(typo(guides.page_index(ctx)))
    for g in guides.GUIDES:
        (RACINE / "guides" / g["slug"]).mkdir(exist_ok=True)
        (RACINE / "guides" / g["slug"] / "index.html").write_text(typo(guides.page_guide(g, ctx, ops_html)))
    (RACINE / "a-propos").mkdir(exist_ok=True)
    (RACINE / "a-propos" / "index.html").write_text(typo(page_apropos(style, entete, pied, script)))
    (RACINE / "contact").mkdir(exist_ok=True)
    (RACINE / "contact" / "index.html").write_text(typo(page_contact(style, entete, pied, script)))
    jour = date.today().isoformat()
    urls = [f"""  <url>
    <loc>{SITE}</loc>
    <lastmod>{jour}</lastmod>
    <image:image><image:loc>{SITE}og-image.jpg</image:loc></image:image>
    <image:image><image:loc>{SITE}img/app-desktop.webp</image:loc></image:image>
    <image:image><image:loc>{SITE}img/mobile-01-accueil.webp</image:loc></image:image>
  </url>"""] + [f"  <url>\n    <loc>{SITE}logiciel-facturation-{p['slug']}/</loc>\n    <lastmod>{jour}</lastmod>\n  </url>" for p in PAYS] + [f"  <url>\n    <loc>{SITE}{u}</loc>\n    <lastmod>{jour}</lastmod>\n  </url>"
       for u in ["a-propos/", "contact/", "guides/"] + [f"guides/{g['slug']}/" for g in guides.GUIDES]]
    (RACINE / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + "\n".join(urls) + "\n</urlset>\n")
    print(f"{len(PAYS)} pages pays, {len(guides.GUIDES)} guides, a-propos, contact, 404.html et sitemap.xml générés")


if __name__ == "__main__":
    main()
