#!/usr/bin/env python3
"""Génère les pages pays (logiciel-facturation-<pays>/index.html), 404.html et sitemap.xml.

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
from datetime import date
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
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
ZONES = {
    "CEMAC": "la CEMAC (franc CFA BEAC)",
    "UEMOA": "l'UEMOA (franc CFA BCEAO)",
}

CSS_PAGE = """
/* Pages pays */
@media(min-width:901px){.ph-hero .wrap{grid-template-columns:minmax(0,1.15fr) minmax(0,.85fr)}}
.fiche{background:#fff;color:#1c2033;border-radius:24px;padding:26px;box-shadow:0 40px 80px -30px #000c;display:grid;gap:4px}
.fiche h2{font-size:15px;letter-spacing:0;text-transform:uppercase;color:#4a5375;margin-bottom:8px}
.fiche dl{margin:0;display:grid;gap:0}
.fiche div{display:grid;grid-template-columns:minmax(0,9em) minmax(0,1fr);gap:12px;padding:12px 0;border-top:1px solid #e6eaf5}
.fiche dt{color:#4a5375;font-size:14px}
.fiche dd{margin:0;font-weight:700}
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


def liste_ops(codes):
    noms = [OPS[c] for c in codes]
    if not noms:
        return ""
    return noms[0] if len(noms) == 1 else ", ".join(noms[:-1]) + " et " + noms[-1]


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
    faq = [
        (f"Yanga Facturation est-il adapté aux entreprises {p['adj']} ?",
         f"Oui. Les montants sont en francs CFA ({p['dev']}), sans centimes. Vos factures portent votre RCCM et votre {sigle}, "
         f"et la comptabilité suit le plan SYSCOHADA de l'OHADA. {p['tva']}"),
        (f"Comment payer mon abonnement {p['dans']} ?",
         abo + " Les formules Essentiel et Pro coûtent 6 000 et 15 000 FCFA par mois, et l'abonnement annuel vaut dix mois."),
        (("Mes clients peuvent-ils me payer par mobile money ?",
          f"Oui. Vous enregistrez chaque paiement reçu avec son mode de règlement ({ops}, espèces, virement, chèque ou carte), "
          "et la facture passe en payée ou partiellement payée.") if ops else
         ("Comment suivre les paiements de mes clients ?",
          "Vous enregistrez chaque paiement reçu avec son mode de règlement (espèces, virement, chèque ou carte), "
          "et la facture passe en payée ou partiellement payée.")),
        ("Faut-il un ordinateur ?",
         "Non. Yanga Facturation fonctionne d'abord sur le téléphone : vous créez la facture, l'envoyez par WhatsApp "
         "et enregistrez le paiement depuis votre smartphone."),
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
    <aside class="fiche" aria-labelledby="fiche-t">
      <h2 id="fiche-t">Yanga Facturation {esc(p['dans'])}</h2>
      <dl>
        <div><dt>Monnaie</dt><dd>Franc CFA ({p['dev']}), sans centimes</dd></div>
        <div><dt>Identifiants</dt><dd>RCCM et {sigle}</dd></div>
        <div><dt>Comptabilité</dt><dd>Plan SYSCOHADA</dd></div>
        <div><dt>Paiements clients</dt><dd>{esc(fiche_pay)}</dd></div>
        <div><dt>Abonnement</dt><dd>{esc(abo_court)}</dd></div>
      </dl>
    </aside>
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
      <li><h3>Sur le téléphone d'abord</h3><span>Pensé pour le smartphone, utilisable aussi sur ordinateur.</span></li>
    </ul>
    <p class="more"><a href="/#fonctions">Découvrir toutes les fonctionnalités</a></p>
  </div>
</section>

<section class="band" id="tarifs">
  <div class="wrap">
    <div class="head"><h2>Des prix en FCFA {esc(p['dans'])}.</h2><p class="lead">{esc(abo)} L'abonnement annuel vaut dix mois.</p></div>
    <div class="prix">
      <div><span>Starter</span><b>Gratuit</b><span>10 factures par mois</span></div>
      <div><span>Essentiel</span><b>6 000 FCFA</b><span>par mois · 50 factures, achats</span></div>
      <div><span>Pro</span><b>15 000 FCFA</b><span>par mois · 100 factures, stock, relances automatiques</span></div>
      <div><span>Business</span><b>Sur devis</b><span>Volumes illimités, devises étrangères</span></div>
    </div>
    <p class="more"><a href="/#tarifs">Comparer les formules en détail</a></p>
  </div>
</section>

<section class="band" id="faq" style="background:var(--soft)">
  <div class="wrap faq">
    <div><h2>Questions fréquentes</h2><p class="lead" style="margin-top:14px">Une autre question ? Écrivez-nous : contact@yanga-facturation.com</p></div>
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
        (d / "index.html").write_text(page(p, style, entete, pied, script))
    (RACINE / "404.html").write_text(page_404(style, entete, pied, script))
    jour = date.today().isoformat()
    urls = [f"""  <url>
    <loc>{SITE}</loc>
    <lastmod>{jour}</lastmod>
    <image:image><image:loc>{SITE}og-image.jpg</image:loc></image:image>
    <image:image><image:loc>{SITE}img/app-desktop.webp</image:loc></image:image>
    <image:image><image:loc>{SITE}img/app-mobile.webp</image:loc></image:image>
  </url>"""] + [f"  <url>\n    <loc>{SITE}logiciel-facturation-{p['slug']}/</loc>\n    <lastmod>{jour}</lastmod>\n  </url>" for p in PAYS]
    (RACINE / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + "\n".join(urls) + "\n</urlset>\n")
    print(f"{len(PAYS)} pages pays, 404.html et sitemap.xml générés")


if __name__ == "__main__":
    main()
