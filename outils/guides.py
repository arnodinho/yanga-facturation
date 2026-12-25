"""Guides pratiques (/guides/ et /guides/<slug>/), générés par outils/pages-pays.py.

Sources des faits, à reprendre si un texte change :
- Cameroun, mentions obligatoires : CGI art. 150 (5), repris par l'art. 8 bis (2) (loi de finances 2025) ;
  exposé des motifs du projet de loi de finances 2025, p. 23-24 (https://rfp.cm/wp-content/uploads/2024/12/expMotif_fr.pdf).
- Cameroun, TVA 19,25 % (17,5 % + 10 % de centimes additionnels communaux) : fiche TVA de la DGI
  (https://impots.cm/sites/default/files/documents/FICHE%20TVA.pdf).
- Comptes SYSCOHADA : plan révisé (exercices ouverts à compter du 1er janvier 2018) et comptes par défaut de
  l'application (../invoices, src/domain/accounting.ts).
- Bénin, facture normalisée : guide de facturation normalisée de la DGI (avril 2022, arrêté n° 711 du 05/03/2018),
  gouv.bj (27/02/2020, sanctions), communiqué de la DGI (2025, CGI art. 481-3 et 502-6).
- Côte d'Ivoire, FNE (revu le 25/12/2026) : portail fne.dgi.gouv.ci (FAQ, inscription, stickers, dispenses) ; arrêté
  n° 0337 du 09/05/2025 (texte repris par loidici.biz) ; notes de la DGI rapportées par Koaci (janvier et août 2026) ;
  amendes (LPF art. 168) et TVA réservée au réel d'après LookupTax, non vérifiées sur les textes.
- Burkina Faso, FEC : communiqué de la DGI du 28/10/2026 (PDF scanné, lu par reconnaissance de texte).
- Togo : facture normalisée d'après AUDITCOM-TOGO (LPF art. 64, 124, 125) ; FEC d'après CNP-Togo (11/09/2026).
- Mali : décret n° 2022-0733/PT-RM du 25/11/2022 (PDF scanné de la DGI, lu par reconnaissance de texte).
- Niger : communiqué du DG des impôts du 19/11/2021 (ActuNiger) et présentation DGI du 21/06/2023 ; textes
  réglementaires d'après des sources tierces (impots.gouv.ne inaccessible, certificat expiré).
- Guinée-Bissau : document de la DGCI « O que é uma fatura regular? » (Kontaktu ; loi n° 4/2022, Despacho MF n° 01/2023).
- Tchad : presse (Tchadinfos 29/01/2026, Alwihda 21/01/2026) ; sanctions et base 2023 d'après DDD Invoices ; portail
  fen.finances.gouv.td vérifié (page de connexion).
- Gabon : Deloitte Société d'Avocats (09/04/2026), Gabon Daily News, Direct Infos Gabon, Gabonmediatime (LFR 2026).
- Congo : portail officiel sfec.gouv.cg (accueil, réglementation, FAQ, actualités).
- Sénégal (lu le 25/12/2026) : CGI annoté de la DGID, janvier 2025 (art. 134-138, 369, 376, 447, 448, 667) ; arrêté
  d'application de la facture électronique (art. 447 II-5) introuvable au 25/12/2026, à surveiller.
- Opérateurs de mobile money : ../invoices, src/billing/rules.ts (MOBILE_MONEY_COUNTRIES, liste indicative).
"""
import html
import json

PUBLIE = "2026-12-14"
PUBLIE_TXT = "14 décembre 2026"


def esc(t):
    return html.escape(t, quote=True)


CSS_GUIDES = """
/* Guides */
.g-hero .wrap{grid-template-columns:minmax(0,1.2fr) minmax(0,.8fr)}
.g-meta{margin-top:18px;font-size:14px;color:#9fb0e8}
.g-body{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:56px;align-items:start}
.prose{max-width:72ch;font-size:17px;line-height:1.7}
.prose>*+*{margin-top:18px}
.prose h2{font-size:clamp(24px,2.6vw,32px);margin-top:44px;scroll-margin-top:90px}
.prose h3{margin-top:28px}
.prose p,.prose li{color:var(--ink)}
.prose ul,.prose ol{padding-left:1.3em;display:grid;gap:8px}
.prose a{color:var(--blue)}
:root[data-theme=dark] .prose a{color:#7fd3f7}
@media(prefers-color-scheme:dark){.prose a{color:#7fd3f7}}
.prose table{width:100%;border-collapse:collapse;font-size:15px;display:block;overflow-x:auto}
.prose th,.prose td{text-align:left;padding:10px 12px;border-bottom:1px solid var(--line);vertical-align:top}
.prose th{font-size:13px;text-transform:uppercase;letter-spacing:.03em;color:var(--muted)}
.prose td.n,.prose th.n{text-align:right;white-space:nowrap}
.prose code{font-size:.92em;background:var(--soft);padding:1px 6px;border-radius:6px}
.encart{background:var(--soft);border-left:4px solid var(--cyan);border-radius:12px;padding:16px 20px}
.encart p{margin:0}
.encart p+p{margin-top:8px}
.sommaire{background:var(--soft);border-radius:var(--r);padding:22px 24px}
.sommaire h2{font-size:15px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted);margin:0 0 10px}
.sommaire ol{margin:0;padding-left:1.2em;display:grid;gap:6px;font-size:15px}
.sommaire a{text-decoration:none}
.side{position:sticky;top:90px;display:grid;gap:18px}
.side .cta-card{background:var(--night);color:#fff;border-radius:var(--r);padding:24px;display:grid;gap:12px}
.side .cta-card p{color:#c9d3f5;font-size:15px}
.prose .essai{background:var(--night);border:1px solid #2b3a7d;border-radius:var(--r);padding:26px;margin-top:32px;display:grid;gap:12px;justify-items:start}
.prose .essai h3{margin:0;color:#fff;font-size:21px}
.prose .essai p{margin:0;color:#c9d3f5;font-size:16px}
.prose .essai a.btn{color:#0b1238!important;margin-top:4px}
.facture{background:#fff;color:#1c2033;border-radius:18px;padding:22px;font-size:14px;line-height:1.5;box-shadow:0 24px 50px -24px #0f1b4c66;border:1px solid #e6eaf5}
.facture .fh{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}
.facture b{font-weight:700}
.prose .facture p,.prose .facture td,.prose .facture th{color:#1c2033}.prose .facture th{color:#4a5375}
.facture .num{display:inline-block;background:#e6f7fd;color:#0b6f95;font-weight:700;border-radius:6px;padding:0 6px;font-size:12px;margin-right:4px}
.facture table{display:table;font-size:13px;margin-top:12px}
.facture td,.facture th{border-bottom:1px solid #eef0f6;padding:6px 8px}
.facture th{color:#4a5375}
.facture .tot td{font-weight:700;border:0}
.g-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:18px}
.g-card{display:grid;grid-template-rows:auto 1fr;border-radius:var(--r);overflow:hidden;background:var(--card);border:1px solid var(--line);text-decoration:none;transition:transform .15s}
.g-card:hover{transform:translateY(-2px)}
.g-card img{width:100%;aspect-ratio:16/9;object-fit:cover}
.g-card div{padding:22px;display:grid;gap:8px;align-content:start}
.g-card p{color:var(--muted);font-size:15px}
.g-card .k{font-size:13px;font-weight:700;text-transform:uppercase;letter-spacing:.04em;color:var(--blue)}
:root[data-theme=dark] .g-card .k{color:#7fd3f7}
@media(prefers-color-scheme:dark){.g-card .k{color:#7fd3f7}}
@media(max-width:960px){.g-body{grid-template-columns:minmax(0,1fr)}.side{position:static}}
"""

AVERTISSEMENT = ('<div class="encart"><p><b>À savoir.</b> Ce guide donne des repères généraux, à jour au {date}. '
                 "Il ne remplace pas l'avis d'un expert-comptable ou d'un conseil fiscal, qui connaît votre situation.</p></div>")

# ---------------------------------------------------------------------------------------------------------------
GUIDE_MENTIONS = dict(
    slug="mentions-obligatoires-facture-cameroun",
    titre_court="Mentions obligatoires d'une facture au Cameroun",
    titre="Mentions obligatoires d'une facture au Cameroun : la liste complète",
    court="Mentions obligatoires d'une facture au Cameroun",
    cat="Cameroun · Facturation",
    desc=("Les 9 mentions obligatoires d'une facture au Cameroun (CGI, art. 150) : NIU du fournisseur et du client, "
          "TVA à 19,25 %, exemple de facture conforme."),
    lead=("NIU du fournisseur et du client, TVA à 19,25 %, mentions « Exonérée » : voici ce que le Code général des "
          "impôts exige sur une facture camerounaise, et pourquoi vos clients y tiennent."),
    photo=("boutique", "Commerçant dans sa boutique, devant ses rayons"),
    minutes=6,
    sommaire=[("pourquoi", "Pourquoi c'est important"), ("liste", "Les 9 mentions obligatoires"),
              ("niu", "Le NIU du fournisseur et du client"), ("tva", "La TVA à 19,25 %"),
              ("exemple", "Exemple de facture conforme"), ("electronique", "Et la facture électronique ?"),
              ("yanga", "Avec Yanga Facturation")],
    corps="""
<h2 id="pourquoi">Pourquoi c'est important</h2>
<p>Au Cameroun, les mentions d'une facture sont fixées par l'<b>article 150, alinéa 5, du Code général des impôts</b> (CGI). Cet article encadre le droit à déduction de la TVA : une facture incomplète peut empêcher votre client professionnel de récupérer la TVA qu'il vous a payée.</p>
<p>Depuis la <b>loi de finances 2025</b>, l'article 8 bis du CGI renvoie à la même liste pour l'impôt sur les sociétés : une charge justifiée par une facture qui ne porte pas ces mentions peut être refusée en déduction. Vos clients ont donc tout intérêt à exiger des factures complètes, et une facture bien faite devient un argument commercial.</p>

<h2 id="liste">Les 9 mentions obligatoires</h2>
<p>L'exposé des motifs de la loi de finances 2025 reprend la liste de l'article 150 (5) du CGI :</p>
<table>
<thead><tr><th>#</th><th>Mention</th><th>En pratique</th></tr></thead>
<tbody>
<tr><td>1</td><td>Le numéro d'identifiant unique (NIU) du fournisseur et du client</td><td>Votre NIU et celui de votre client, tels qu'ils figurent sur l'attestation d'immatriculation.</td></tr>
<tr><td>2</td><td>La date de facturation</td><td>Le jour où la facture est émise.</td></tr>
<tr><td>3</td><td>Le nom, la raison sociale, l'adresse complète et le numéro du registre de commerce du fournisseur</td><td>Votre dénomination, votre adresse et votre numéro RCCM.</td></tr>
<tr><td>4</td><td>L'identité complète du client</td><td>Nom ou raison sociale et adresse du client.</td></tr>
<tr><td>5</td><td>La nature, l'objet et le détail de la transaction</td><td>Une ligne par produit ou service : désignation, quantité, prix unitaire.</td></tr>
<tr><td>6</td><td>Le prix hors taxe</td><td>Le montant HT de chaque ligne et le total HT.</td></tr>
<tr><td>7</td><td>Le taux et le montant de la taxe correspondante</td><td>Par exemple TVA 19,25 % et son montant en FCFA.</td></tr>
<tr><td>8</td><td>Le montant total toutes taxes comprises dû par le client</td><td>Le total TTC, en FCFA.</td></tr>
<tr><td>9</td><td>Les mentions « Exonérée » ou « prise en charge État », le cas échéant, par produit</td><td>Seulement pour les produits concernés, ligne par ligne.</td></tr>
</tbody>
</table>
<p>La liste ne parle pas de numérotation. Numéroter vos factures dans l'ordre, sans trou ni doublon, reste la règle comptable de base : c'est ce qui permet de prouver qu'aucune vente n'a été oubliée.</p>

<h2 id="niu">Le NIU du fournisseur et du client</h2>
<p>Le texte demande le NIU <b>des deux parties</b>. C'est la mention la plus souvent oubliée : beaucoup de factures portent le NIU du vendeur, mais pas celui du client.</p>
<ul>
<li>Demandez le NIU de chaque client professionnel dès la première commande, et enregistrez-le sur sa fiche.</li>
<li>Vérifiez-le : une erreur d'un caractère suffit à rendre la mention inutilisable.</li>
<li>Pour un client particulier sans NIU, indiquez au moins son identité complète, et voyez avec votre comptable la conduite à tenir.</li>
</ul>

<h2 id="tva">La TVA à 19,25 %</h2>
<p>Le taux général de TVA au Cameroun est de <b>19,25 %</b> : 17,5 % de TVA, plus 10 % de centimes additionnels communaux calculés sur cette TVA (17,5 % × 10 % = 1,75 %). Sur la facture, il apparaît comme un taux unique.</p>
<table>
<thead><tr><th>Exemple</th><th class="n">Montant</th></tr></thead>
<tbody>
<tr><td>Prix hors taxe</td><td class="n">100 000 FCFA</td></tr>
<tr><td>TVA (17,5 %)</td><td class="n">17 500 FCFA</td></tr>
<tr><td>Centimes additionnels communaux (10 % de la TVA)</td><td class="n">1 750 FCFA</td></tr>
<tr><td><b>Total TVA à 19,25 %</b></td><td class="n"><b>19 250 FCFA</b></td></tr>
<tr><td><b>Total TTC</b></td><td class="n"><b>119 250 FCFA</b></td></tr>
</tbody>
</table>
<p>Les montants s'écrivent en francs CFA, sans centimes. Pour un produit exonéré, la ligne porte la mention « Exonérée » au lieu du taux.</p>

<h2 id="exemple">Exemple de facture conforme</h2>
<p>Les numéros renvoient aux mentions du tableau ci-dessus. Entreprises et montants fictifs.</p>
<div class="facture" role="img" aria-label="Exemple de facture camerounaise avec ses mentions obligatoires numérotées">
  <div class="fh">
    <div><span class="num">3</span><b>Boutique Mballa SARL</b><br>Rue Joss, Douala<br>RCCM RC/DLA/2021/B/1234<br><span class="num">1</span>NIU M012345678901A</div>
    <div><b>Facture FA-2026-0142</b><br><span class="num">2</span>Date : 14/12/2026</div>
  </div>
  <p style="margin-top:12px"><span class="num">4</span><b>Client :</b> Hôtel Le Wouri SA, boulevard de la Liberté, Douala · <span class="num">1</span>NIU P098765432109B</p>
  <table>
    <thead><tr><th><span class="num">5</span>Désignation</th><th class="n">Qté</th><th class="n">PU HT</th><th class="n"><span class="num">6</span>Total HT</th><th><span class="num">7</span>TVA</th></tr></thead>
    <tbody>
      <tr><td>Riz parfumé, sac de 25 kg</td><td class="n">10</td><td class="n">14 000</td><td class="n">140 000</td><td>19,25 %</td></tr>
      <tr><td>Huile de palme, bidon de 5 L</td><td class="n">20</td><td class="n">8 000</td><td class="n">160 000</td><td>19,25 %</td></tr>
      <tr class="tot"><td colspan="3">Total HT</td><td class="n">300 000</td><td></td></tr>
      <tr class="tot"><td colspan="3"><span class="num">7</span>TVA 19,25 %</td><td class="n">57 750</td><td></td></tr>
      <tr class="tot"><td colspan="3"><span class="num">8</span>Total TTC dû (FCFA)</td><td class="n">357 750</td><td></td></tr>
    </tbody>
  </table>
</div>

<h2 id="electronique">Et la facture électronique ?</h2>
<p>La loi de finances 2026 prévoit une facturation électronique, avec des logiciels agréés et une transmission des factures à la Direction générale des impôts. À la mi-décembre 2026, ses modalités d'application (texte d'application, spécifications techniques, procédure d'agrément) ne sont pas encore publiées. D'ici là, une facture qui porte les mentions de l'article 150 reste la référence.</p>

<h2 id="yanga">Avec Yanga Facturation</h2>
<ul>
<li>Votre RCCM et votre NIU sont repris sur chaque facture ; le NIU de l'entreprise est exigé pour valider une facture.</li>
<li>Le NIU de vos clients professionnels s'enregistre sur leur fiche et apparaît sur leurs factures.</li>
<li>Le taux de 19,25 % est proposé à la création de l'entreprise, à activer après validation par votre comptable.</li>
<li>Les factures sont numérotées dans l'ordre, sans trou, et ne se modifient plus une fois validées : une correction passe par un avoir.</li>
<li>La facture part en PDF par WhatsApp ou par e-mail.</li>
</ul>
""",
    sources=[("Exposé des motifs du projet de loi de finances 2025 du Cameroun (article 8 bis, p. 23-24)",
              "https://rfp.cm/wp-content/uploads/2024/12/expMotif_fr.pdf"),
             ("Fiche TVA de la Direction générale des impôts du Cameroun",
              "https://impots.cm/sites/default/files/documents/FICHE%20TVA.pdf")],
)

# ---------------------------------------------------------------------------------------------------------------
GUIDE_SYSCOHADA = dict(
    slug="plan-comptable-syscohada",
    titre="Le plan comptable SYSCOHADA expliqué simplement",
    court="Le plan comptable SYSCOHADA expliqué",
    cat="Comptabilité · OHADA",
    desc=("Le SYSCOHADA révisé en clair : les 8 classes de comptes, les comptes d'une petite entreprise "
          "et des exemples d'écritures en FCFA."),
    lead=("Classes de comptes, comptes clients, TVA, caisse et mobile money : l'essentiel du plan comptable "
          "SYSCOHADA pour un commerçant, un artisan ou une PME, avec des exemples d'écritures."),
    photo=("bureau", "Deux professionnelles souriantes avec leurs ordinateurs portables"),
    minutes=7,
    sommaire=[("quoi", "Le SYSCOHADA, c'est quoi ?"), ("classes", "Les 8 classes de comptes"),
              ("comptes", "Les comptes d'une petite entreprise"), ("ecritures", "Exemples d'écritures"),
              ("journaux", "Les journaux"), ("yanga", "Avec Yanga Facturation")],
    corps="""
<h2 id="quoi">Le SYSCOHADA, c'est quoi ?</h2>
<p>Le <b>SYSCOHADA</b> est le système comptable de l'OHADA, l'Organisation pour l'harmonisation en Afrique du droit des affaires. Il s'applique dans les 17 États membres, dont les 14 pays de l'UEMOA et de la CEMAC. Sa version actuelle, le <b>SYSCOHADA révisé</b>, adoptée en 2017, s'applique aux exercices ouverts à compter du 1er janvier 2018.</p>
<p>Il fixe un <b>plan de comptes</b> commun : chaque opération (une vente, un achat, un paiement) est enregistrée dans des comptes numérotés, toujours les mêmes d'un pays à l'autre. Votre comptable, votre banque et l'administration lisent ainsi vos chiffres de la même façon.</p>

<h2 id="classes">Les 8 classes de comptes</h2>
<p>Le premier chiffre d'un compte indique sa classe :</p>
<table>
<thead><tr><th>Classe</th><th>Contenu</th><th>Exemples</th></tr></thead>
<tbody>
<tr><td>1</td><td>Ressources durables</td><td>Capital, emprunts</td></tr>
<tr><td>2</td><td>Actif immobilisé</td><td>Matériel, véhicules, logiciels</td></tr>
<tr><td>3</td><td>Stocks</td><td>Marchandises, matières premières</td></tr>
<tr><td>4</td><td>Tiers</td><td>Clients, fournisseurs, État (TVA)</td></tr>
<tr><td>5</td><td>Trésorerie</td><td>Banque, caisse, mobile money</td></tr>
<tr><td>6</td><td>Charges des activités ordinaires</td><td>Achats, loyers, salaires</td></tr>
<tr><td>7</td><td>Produits des activités ordinaires</td><td>Ventes de marchandises, services</td></tr>
<tr><td>8</td><td>Autres charges et autres produits (HAO)</td><td>Opérations hors activités ordinaires</td></tr>
</tbody>
</table>
<p>Les classes 1 à 5 forment le bilan (ce que l'entreprise possède et doit) ; les classes 6 à 8, le compte de résultat (ce qu'elle gagne et dépense).</p>

<h2 id="comptes">Les comptes d'une petite entreprise</h2>
<p>Au quotidien, une poignée de comptes suffit à suivre l'essentiel :</p>
<table>
<thead><tr><th>Compte</th><th>Intitulé</th><th>Quand l'utiliser</th></tr></thead>
<tbody>
<tr><td><code>4111</code></td><td>Clients</td><td>Ce que vos clients vous doivent</td></tr>
<tr><td><code>4011</code></td><td>Fournisseurs</td><td>Ce que vous devez à vos fournisseurs</td></tr>
<tr><td><code>701</code></td><td>Ventes de marchandises</td><td>Vente de produits achetés pour être revendus</td></tr>
<tr><td><code>706</code></td><td>Services vendus</td><td>Prestations de services</td></tr>
<tr><td><code>601</code></td><td>Achats de marchandises</td><td>Achats destinés à la revente</td></tr>
<tr><td><code>4431</code></td><td>TVA facturée sur ventes</td><td>TVA collectée sur vos factures</td></tr>
<tr><td><code>4452</code></td><td>TVA récupérable sur achats</td><td>TVA payée à vos fournisseurs</td></tr>
<tr><td><code>521</code></td><td>Banques locales</td><td>Votre compte bancaire</td></tr>
<tr><td><code>571</code></td><td>Caisse</td><td>Les espèces</td></tr>
<tr><td><code>552</code></td><td>Monnaie électronique – téléphone portable</td><td>Votre portefeuille de mobile money</td></tr>
<tr><td><code>585</code></td><td>Virements de fonds</td><td>Passage d'argent d'un compte de trésorerie à un autre</td></tr>
</tbody>
</table>
<p>Votre comptable peut créer des sous-comptes (par exemple un compte 552 par opérateur) pour suivre chaque portefeuille séparément.</p>

<h2 id="ecritures">Exemples d'écritures</h2>
<p>Chaque écriture équilibre un <b>débit</b> et un <b>crédit</b> du même montant. Exemple au Cameroun, avec une TVA à 19,25 %.</p>
<h3>1. Vous facturez 300 000 FCFA HT de marchandises</h3>
<table>
<thead><tr><th>Compte</th><th class="n">Débit</th><th class="n">Crédit</th></tr></thead>
<tbody>
<tr><td>4111 Clients</td><td class="n">357 750</td><td class="n"></td></tr>
<tr><td>701 Ventes de marchandises</td><td class="n"></td><td class="n">300 000</td></tr>
<tr><td>4431 TVA facturée sur ventes</td><td class="n"></td><td class="n">57 750</td></tr>
</tbody>
</table>
<h3>2. Le client vous paie par mobile money</h3>
<table>
<thead><tr><th>Compte</th><th class="n">Débit</th><th class="n">Crédit</th></tr></thead>
<tbody>
<tr><td>552 Monnaie électronique – téléphone portable</td><td class="n">357 750</td><td class="n"></td></tr>
<tr><td>4111 Clients</td><td class="n"></td><td class="n">357 750</td></tr>
</tbody>
</table>
<p>Le compte client revient à zéro : la facture est soldée. Payée en espèces, elle aurait été débitée au 571 Caisse ; par virement, au 521 Banques.</p>

<h2 id="journaux">Les journaux</h2>
<p>Les écritures sont classées dans des <b>journaux</b> : le journal des ventes pour les factures, le journal des achats pour les factures fournisseurs, et un journal par compte de trésorerie (banque, caisse, mobile money) pour les paiements. En fin de mois, le solde du compte 552 doit correspondre au solde affiché par votre opérateur.</p>

<h2 id="yanga">Avec Yanga Facturation</h2>
<ul>
<li>Chaque facture, avoir et paiement génère son écriture SYSCOHADA, dans le bon journal.</li>
<li>Les paiements par mobile money vont au compte 552, les espèces au 571, les virements au 521.</li>
<li>Les comptes proposés sont des valeurs de départ : votre comptable les adapte à votre entreprise.</li>
<li>Votre comptable est invité gratuitement et exporte le journal en un clic.</li>
</ul>
""",
    sources=[("OHADA, plan de comptes normalisés du SYSCOHADA révisé",
              "https://www.ohada.com/actualite/3999/plan-de-comptes-normalises-du-syscohada-revise.html")],
)

# ---------------------------------------------------------------------------------------------------------------
GUIDE_MOMO = dict(
    slug="encaisser-paiements-mobile-money",
    titre_court="Encaisser par mobile money : le guide des entreprises",
    titre="Encaisser les paiements par mobile money : le guide pour les entreprises",
    court="Encaisser les paiements par mobile money",
    cat="Paiements · Mobile money",
    desc=("Orange Money, MTN MoMo, Wave : encaisser vos clients par mobile money sans erreur, éviter les faux SMS "
          "de paiement et passer les bonnes écritures."),
    lead=("Le mobile money est devenu le premier moyen de paiement de vos clients. Voici comment l'encaisser "
          "proprement : séparer les portefeuilles, vérifier chaque paiement, suivre vos factures et votre comptabilité."),
    photo=("marche", "Commerçante souriante à son étal, sur un marché animé"),
    minutes=6,
    sommaire=[("pourquoi", "Pourquoi organiser vos encaissements"), ("regles", "6 règles pour encaisser sans erreur"),
              ("frais", "Les frais de l'opérateur"), ("compta", "En comptabilité"),
              ("operateurs", "Les opérateurs par pays"), ("yanga", "Avec Yanga Facturation")],
    corps="""
<h2 id="pourquoi">Pourquoi organiser vos encaissements</h2>
<p>Orange Money, MTN MoMo, Wave, Moov Money, Airtel Money : vos clients paient de plus en plus depuis leur téléphone. C'est rapide, mais vite confus quand les paiements arrivent sur un numéro personnel, sans lien avec les factures. Résultat : des factures considérées comme impayées alors qu'elles sont réglées, des relances gênantes, et une comptabilité impossible à rapprocher.</p>

<h2 id="regles">6 règles pour encaisser sans erreur</h2>
<ol>
<li><b>Séparez le professionnel du personnel.</b> Utilisez un numéro, et si possible un compte marchand ou professionnel proposé par votre opérateur, réservé à l'entreprise.</li>
<li><b>Vérifiez le paiement vous-même.</b> Ne remettez pas la marchandise sur la foi d'une capture d'écran ou d'un SMS montré par le client : les faux messages de paiement existent. Contrôlez la réception sur votre propre téléphone (SMS de l'opérateur, historique ou solde de votre compte).</li>
<li><b>Notez la référence de la transaction.</b> Chaque paiement a un identifiant unique. Enregistrez-le avec le paiement : c'est votre preuve en cas de litige.</li>
<li><b>Rattachez chaque paiement à une facture.</b> Indiquez le numéro de facture dans le motif du transfert quand l'opérateur le permet, et enregistrez le paiement sur la facture correspondante. En Côte d'Ivoire, le mode de règlement figure aussi parmi les <a href="/guides/facture-normalisee-electronique-fne-cote-divoire/#mentions">mentions obligatoires de la FNE</a>.</li>
<li><b>Acceptez les paiements partiels, mais suivez-les.</b> Un client qui paie en deux fois laisse une facture partiellement payée : le reste dû doit rester visible.</li>
<li><b>Rapprochez chaque mois.</b> Comparez le solde de votre portefeuille avec les paiements enregistrés. Un écart signale un paiement oublié, des frais non comptés ou une erreur.</li>
</ol>

<h2 id="frais">Les frais de l'opérateur</h2>
<p>Selon l'opérateur et le type de compte, des frais peuvent s'appliquer au transfert, au paiement marchand ou au retrait. Mettez-vous d'accord avec vos clients sur qui les supporte, et enregistrez ceux qui restent à votre charge : sans cela, le solde de votre portefeuille ne correspondra jamais à vos factures.</p>

<h2 id="compta">En comptabilité</h2>
<p>Dans le plan SYSCOHADA révisé, le mobile money a son propre compte de trésorerie : <code>552</code> Monnaie électronique – téléphone portable. Quand un client règle une facture de 357 750 FCFA :</p>
<table>
<thead><tr><th>Compte</th><th class="n">Débit</th><th class="n">Crédit</th></tr></thead>
<tbody>
<tr><td>552 Monnaie électronique – téléphone portable</td><td class="n">357 750</td><td class="n"></td></tr>
<tr><td>4111 Clients</td><td class="n"></td><td class="n">357 750</td></tr>
</tbody>
</table>
<p>Quand vous transférez de l'argent du portefeuille vers la banque, l'opération passe par le compte <code>585</code> Virements de fonds. Les frais de l'opérateur sont des charges : votre comptable choisit le compte adapté. Pour aller plus loin, lisez notre guide <a href="/guides/plan-comptable-syscohada/">le plan comptable SYSCOHADA expliqué</a>.</p>

<h2 id="operateurs">Les opérateurs par pays</h2>
<table>
<thead><tr><th>Pays</th><th>Principaux opérateurs</th></tr></thead>
<tbody>
{operateurs}
</tbody>
</table>
<p>Liste indicative : l'offre évolue, vérifiez auprès des opérateurs de votre pays.</p>

<h2 id="yanga">Avec Yanga Facturation</h2>
<ul>
<li>Vous enregistrez chaque paiement avec son opérateur (Orange Money, MTN MoMo, Wave…) et sa référence de transaction.</li>
<li>La facture passe en payée ou partiellement payée, et le reste dû reste visible.</li>
<li>Chaque paiement passe son écriture SYSCOHADA au compte 552, sans ressaisie.</li>
<li>Les relances partent vers les clients qui n'ont pas encore payé, automatiquement en formule Pro.</li>
<li>Au Cameroun, au Congo, au Gabon, en Côte d'Ivoire, au Sénégal et au Bénin, votre abonnement à Yanga Facturation se règle aussi par mobile money.</li>
</ul>
""",
    sources=[("OHADA, plan de comptes normalisés du SYSCOHADA révisé",
              "https://www.ohada.com/actualite/3999/plan-de-comptes-normalises-du-syscohada-revise.html")],
)

# ---------------------------------------------------------------------------------------------------------------
GUIDE_BENIN = dict(
    slug="facture-normalisee-benin-mecef",
    titre="Facture normalisée au Bénin : MECeF et e-MECeF expliqués",
    court="La facture normalisée au Bénin",
    cat="Bénin · Facturation",
    desc=("Facture normalisée au Bénin : qui est concerné, MECeF ou e-MECeF, mentions obligatoires, types de "
          "factures, groupes de taxation et sanctions."),
    lead=("NIM, code MECeF/DGI, QR code : au Bénin, une facture n'est pas une simple feuille. Voici ce qu'est la "
          "facture normalisée, comment l'émettre et ce que risquent le vendeur et l'acheteur."),
    photo=("couture", "Couturier dans son atelier, entouré de tissus wax"),
    minutes=7,
    cta=("Devis, stock et paiements depuis votre téléphone",
         "Yanga Facturation n'émet pas encore de factures normalisées, mais gère vos devis, commandes, clients, "
         "stock, paiements mobile money et votre comptabilité SYSCOHADA."),
    sommaire=[("quoi", "Qu'est-ce qu'une facture normalisée ?"), ("qui", "Qui est concerné ?"),
              ("outils", "MECeF ou e-MECeF"), ("mentions", "Les mentions obligatoires"),
              ("types", "Types de factures et groupes de taxation"), ("obligations", "Les obligations au quotidien"),
              ("sanctions", "Les sanctions"), ("logiciel", "Et votre logiciel de facturation ?"),
              ("yanga", "Avec Yanga Facturation")],
    corps="""
<h2 id="quoi">Qu'est-ce qu'une facture normalisée ?</h2>
<p>Selon le guide de facturation normalisée de la Direction générale des impôts (DGI), c'est une facture qui porte, en plus des mentions classiques, des <b>éléments de sécurité de la DGI</b> :</p>
<ul>
<li>le <b>NIM</b>, numéro d'identification de la machine qui a émis la facture ;</li>
<li>la <b>date et l'heure</b> d'émission ;</li>
<li>la <b>signature</b>, appelée aussi code MECeF/DGI ;</li>
<li>le <b>code QR</b>, qui permet de vérifier la facture.</li>
</ul>
<p>Ces éléments garantissent que la facture est authentique et qu'elle n'a pas été modifiée. Chaque facture est transmise à l'administration fiscale au moment où elle est émise.</p>

<h2 id="qui">Qui est concerné ?</h2>
<p>La réforme a été introduite par les lois de finances 2018 à 2020, et généralisée début 2020. En 2020, la DGI précisait que la loi vise toutes les entreprises, mais que l'obligation s'appliquait d'abord aux <b>entreprises assujetties à la TVA</b> (moyennes et grandes entreprises, et petites entreprises qui ont opté pour la TVA), les autres contribuables devant suivre progressivement.</p>
<p>Les <b>acheteurs</b> sont concernés aussi : selon l'article 481 du Code général des impôts, rappelé par un communiqué de la DGI en 2025, toute personne, entreprise, institution ou particulier, doit exiger une facture normalisée lors de ses achats.</p>

<h2 id="outils">MECeF ou e-MECeF</h2>
<p>La facture normalisée s'émet avec l'un de ces deux outils :</p>
<table>
<thead><tr><th>Outil</th><th>Ce que c'est</th></tr></thead>
<tbody>
<tr><td><b>MECeF</b><br>machine électronique certifiée de facturation</td><td>Soit une <b>unité de facturation (UF)</b>, une machine qui enregistre et imprime les factures ; soit un <b>logiciel de facturation autorisé par la DGI</b>, relié à un <b>module de contrôle de facturation (MCF)</b>. Les UF et les MCF s'achètent auprès d'un distributeur agréé par la DGI.</td></tr>
<tr><td><b>e-MECeF</b></td><td>La version en ligne de la MECeF, mise en place par la DGI : la facture est enregistrée par internet, sur la plateforme ou depuis un logiciel relié à son API.</td></tr>
</tbody>
</table>

<h2 id="mentions">Les mentions obligatoires</h2>
<p>D'après l'arrêté n° 711 du 5 mars 2018, cité par le guide de la DGI, une facture normalisée comporte :</p>
<ol>
<li>le numéro d'ordre et la date de la facture ;</li>
<li>le nom ou la dénomination sociale, l'IFU (identifiant fiscal unique) et l'adresse du vendeur ;</li>
<li>le nom ou la dénomination sociale, l'adresse et l'IFU de l'acheteur ;</li>
<li>la quantité et la désignation précise des biens et services vendus ;</li>
<li>le prix unitaire et le prix global ;</li>
<li>le montant de la facture, TVA comprise ;</li>
<li>le numéro d'identification de la MECeF (NIM) ;</li>
<li>la signature et le code électronique.</li>
</ol>
<p>Les deux dernières mentions sont délivrées par la MECeF ou l'e-MECeF : un logiciel ordinaire ne peut pas les produire seul.</p>

<h2 id="types">Types de factures et groupes de taxation</h2>
<table>
<thead><tr><th>Sigle</th><th>Type de facture</th></tr></thead>
<tbody>
<tr><td><code>FV</code></td><td>Facture de vente</td></tr>
<tr><td><code>EV</code></td><td>Facture de vente à l'exportation</td></tr>
<tr><td><code>FA</code></td><td>Facture d'avoir : corrige ou annule une facture de vente, en y faisant référence</td></tr>
<tr><td><code>EA</code></td><td>Facture d'avoir à l'exportation</td></tr>
<tr><td><code>CV</code> <code>CA</code> <code>EC</code> <code>ER</code></td><td>Copies, avec la mention « copie »</td></tr>
</tbody>
</table>
<p>Chaque article est aussi rangé dans un <b>groupe de taxation</b> :</p>
<table>
<thead><tr><th>Groupe</th><th>Opération</th><th>TVA</th></tr></thead>
<tbody>
<tr><td>A</td><td>Exonérée, par une entreprise assujettie</td><td>Non facturée</td></tr>
<tr><td>B</td><td>Taxable</td><td>18 %</td></tr>
<tr><td>C</td><td>Exportation</td><td>0 %</td></tr>
<tr><td>D</td><td>Régime d'exception : TVA prise en charge par l'État</td><td>18 %, payée par crédit d'impôt</td></tr>
<tr><td>E</td><td>Entreprise au régime de la TPS (taxe professionnelle synthétique)</td><td>Non facturée</td></tr>
<tr><td>F</td><td>Réservé : TVA et autres taxes (taxe de séjour…)</td><td>Selon les taxes</td></tr>
</tbody>
</table>

<h2 id="obligations">Les obligations au quotidien</h2>
<p>Le même arrêté impose notamment à l'utilisateur d'une MECeF de :</p>
<ul>
<li>émettre une facture normalisée pour <b>chaque transaction</b>, même si le client refuse de la prendre ;</li>
<li>installer la MECeF à chaque point de vente, à un endroit visible des clients ;</li>
<li>disposer d'une connexion internet permanente, pour la transmission des données à la DGI ;</li>
<li>signaler sans attendre toute panne, pour continuer à facturer par une solution de remplacement ;</li>
<li>en cas de cessation, demander la désactivation sous 7 jours ouvrables et conserver la MECeF dix ans.</li>
</ul>

<h2 id="sanctions">Les sanctions</h2>
<ul>
<li><b>Pour le vendeur</b> qui ne délivre pas de facture normalisée : la DGI annonçait en 2020 une amende de dix fois la somme en jeu, avec un minimum de 1 000 000 FCFA par opération ; en récidive, vingt fois, avec un minimum de 2 000 000 FCFA et une fermeture administrative de trois mois. Les sources ne s'accordent pas sur la base de calcul (montant de la facture ou TVA éludée) : vérifiez le texte en vigueur avec votre conseil.</li>
<li><b>Pour l'acheteur</b> qui n'exige pas de facture normalisée : une amende de 1 000 000 FCFA par manquement (article 502 du Code général des impôts, rappelé par la DGI en 2025).</li>
</ul>

<h2 id="logiciel">Et votre logiciel de facturation ?</h2>
<p>Un logiciel de facturation ne peut émettre de factures normalisées que s'il est <b>autorisé par la DGI</b> et relié à un MCF ou à l'e-MECeF. Avant de choisir un logiciel, demandez à l'éditeur s'il a cette autorisation. Sinon, ses factures ne remplacent pas la facture normalisée.</p>

<h2 id="yanga">Avec Yanga Facturation</h2>
<p>Soyons clairs : <b>Yanga Facturation n'est pas encore relié à l'e-MECeF</b> et ne délivre pas de factures normalisées. Si vous y êtes tenu, vos factures doivent passer par une MECeF ou par la plateforme e-MECeF.</p>
<p>Yanga Facturation reste utile au Bénin pour tout le reste : devis et commandes, fichier clients avec leur IFU, stock et achats, suivi des paiements par MTN MoMo et Moov Money, relances et comptabilité SYSCOHADA.</p>
""",
    sources=[("Guide de facturation normalisée, Direction générale des impôts du Bénin, avril 2022 (copie en ligne)",
              "https://www.salesdatacontroller.com/wp-content/uploads/2025/12/GUIDE-DE-FACTURATION-NORMALISEE.pdf"),
             ("Tout savoir sur les factures normalisées au Bénin, gouv.bj, 27 février 2020",
              "https://www.gouv.bj/article/522/tout-savoir-sur-les-factures-normalisees-au-benin/"),
             ("Communiqué de la DGI relatif aux factures normalisées (2025)",
              "https://lebeninoislibere.bj/wp-content/uploads/2025/07/Communique-relatif-aux-factures-normalisees.pdf"),
             ("e-MECeF, ministère de l'Économie et des Finances du Bénin", "https://finances.bj/services/e-mecef/")],
)

# ---------------------------------------------------------------------------------------------------------------
GUIDE_FNE = dict(
    slug="facture-normalisee-electronique-fne-cote-divoire",
    maj="2026-12-25", maj_txt="25 décembre 2026",
    titre_court="FNE en Côte d'Ivoire : inscription, stickers et sanctions",
    titre="FNE en Côte d'Ivoire : le guide de la facture normalisée électronique",
    court="La FNE en Côte d'Ivoire",
    cat="Côte d'Ivoire · Facturation",
    desc=("Facture normalisée électronique (FNE) en Côte d'Ivoire : inscription sur la plateforme de la DGI, prix des "
          "stickers, mentions, dispenses et amendes."),
    lead=("La facture normalisée papier n'est plus admise en Côte d'Ivoire et les contrôles ont commencé en septembre "
          "2026. Voici comment vous inscrire sur la plateforme FNE, combien coûtent les stickers et ce que vous risquez "
          "sans FNE."),
    photo=("marche", "Commerçante souriante à son étal, sur un marché animé"),
    minutes=9,
    cta=("Devis, stock et paiements depuis votre téléphone",
         "Yanga Facturation n'émet pas encore de FNE, mais gère vos devis, commandes, clients, stock, paiements "
         "mobile money et votre comptabilité SYSCOHADA."),
    sommaire=[("essentiel", "L'essentiel"), ("quoi", "Qu'est-ce que la FNE ?"),
              ("qui", "Qui est concerné, et depuis quand ?"), ("dispenses", "Qui est dispensé de FNE ?"),
              ("inscription", "S'inscrire sur la plateforme FNE"), ("emettre", "Émettre une FNE : les trois voies"),
              ("stickers", "Le prix des stickers électroniques"), ("mentions", "Les mentions obligatoires"),
              ("corriger", "Corriger ou annuler une FNE"), ("deduction", "Pourquoi vos clients l'exigent"),
              ("sanctions", "Contrôles et amendes"), ("questions", "Questions fréquentes"),
              ("yanga", "Avec Yanga Facturation"), ("verifier", "Ce qu'il reste à vérifier")],
    corps="""
<h2 id="essentiel">L'essentiel</h2>
<ul>
<li>La FNE concerne <b>toutes les entreprises</b>, quel que soit leur régime d'imposition, sauf dispense prévue par la loi.</li>
<li>L'inscription se fait en ligne avec votre <b>NCC</b> et votre <b>NTD</b>.</li>
<li>Chaque facture certifiée coûte <b>20 FCFA</b> de sticker électronique.</li>
<li>Sans FNE, votre client professionnel ne peut ni justifier sa dépense ni déduire la TVA, et vous risquez une amende <b>par facture</b>.</li>
</ul>

<h2 id="quoi">Qu'est-ce que la FNE ?</h2>
<p>La <b>facture normalisée électronique</b> (FNE) est une facture certifiée par la plateforme de la Direction générale des impôts (DGI). Elle remplace la facture normalisée papier. Sa certification prend la forme d'un <b>sticker électronique</b>, composé de trois éléments : le visuel FNE, un QR code et un numéro attribué dans une série annuelle sans interruption.</p>
<p>Le <b>reçu normalisé électronique</b> (RNE) est son équivalent pour les ventes en caisse. Il est émis par un terminal appelé TERNE.</p>

<h2 id="qui">Qui est concerné, et depuis quand ?</h2>
<p>L'arrêté n° 0337 du 9 mai 2025 applique la FNE à toutes les entreprises, personnes physiques ou morales. L'obligation est entrée en vigueur régime par régime, puis la DGI a toléré le papier quelques mois de plus :</p>
<table>
<thead><tr><th>Régime d'imposition</th><th>FNE obligatoire au plus tard le</th><th>Fin de la facture papier</th></tr></thead>
<tbody>
<tr><td>Réel normal (RNI)</td><td>1er juin 2025</td><td>1er décembre 2025</td></tr>
<tr><td>Réel simplifié (RSI)</td><td>1er juillet 2025</td><td>1er décembre 2025</td></tr>
<tr><td>Microentreprises (RME)</td><td>1er août 2025</td><td>11 décembre 2025</td></tr>
<tr><td>Entreprenant (TCE, TEE)</td><td>1er septembre 2025</td><td>22 décembre 2025, repoussée au 13 février 2026 pour les ventes de la TEE aux entreprises et à l'État</td></tr>
</tbody>
</table>
<p><b>Cas de la taxe communale (TCE).</b> L'arrêté cite ces entreprises, mais la DGI précise qu'elles ne peuvent pas encore s'inscrire : la plateforme n'accepte que les entreprises rattachées à un centre des impôts.</p>

<h2 id="dispenses">Qui est dispensé de FNE ?</h2>
<p>La DGI publie la liste des opérations dispensées. Elle comprend notamment :</p>
<ul>
<li>les pharmacies, les banques et les compagnies d'assurance ;</li>
<li>les compagnies aériennes, ainsi que les agences de voyage pour les billets d'avion ;</li>
<li>les stations-service, pour les ventes de carburant uniquement ;</li>
<li>les concessionnaires d'eau, d'électricité et de téléphone, et La Poste de Côte d'Ivoire ;</li>
<li>certaines entreprises de transport ;</li>
<li>les entreprises sans installation professionnelle en Côte d'Ivoire.</li>
</ul>
<p>Le loyer d'un immeuble nu donne lieu à une simple quittance, sauf si le propriétaire a opté pour la TVA. En revanche, la location meublée et les commissions d'agence immobilière demandent une FNE ou un RNE.</p>

<h2 id="inscription">S'inscrire sur la plateforme FNE</h2>
<p>Préparez votre numéro de compte contribuable (<b>NCC</b>) et votre numéro de télédéclarant (<b>NTD</b>), puis :</p>
<ol>
<li>Ouvrez le portail <a href="https://www.fne.dgi.gouv.ci/" rel="noopener">fne.dgi.gouv.ci</a> et choisissez l'inscription.</li>
<li>Remplissez le formulaire d'identification avec le NCC et le NTD.</li>
<li>Renseignez le gestionnaire principal du compte et le siège de l'entreprise.</li>
<li>Indiquez vos outils de facturation, puis envoyez le formulaire.</li>
<li>Achetez vos premiers stickers dans l'onglet « Achat de stickers ».</li>
</ol>
<p>D'après la DGI, l'inscription est validée automatiquement, sans contrôle préalable. La date limite était fixée au 31 janvier 2026 : si vous n'êtes pas encore inscrit, la DGI demande de régulariser sans délai. L'inscription est aussi une condition pour obtenir l'attestation de régularité fiscale.</p>
<div class="encart"><p><b>Besoin d'aide ?</b> Le Centre des téléservices fiscaux répond au 25 21 01 86 60 (option 4) et à l'adresse support.fne@dgi.gouv.ci.</p></div>

<h2 id="emettre">Émettre une FNE : les trois voies</h2>
<table>
<thead><tr><th>Voie</th><th>Pour qui</th><th>À savoir</th></tr></thead>
<tbody>
<tr><td><b>Plateforme de la DGI</b>, sur le web ou l'application mobile FNE</td><td>Toutes les entreprises</td><td>Vous pouvez y charger votre catalogue de produits et services</td></tr>
<tr><td><b>Votre logiciel, relié par API</b></td><td>Entreprises ayant leur propre logiciel de facturation</td><td>Accord du Directeur général des impôts nécessaire ; en interne ou avec un intégrateur agréé</td></tr>
<tr><td><b>Terminal TERNE</b>, pour les reçus (RNE)</td><td>RME et TEE, entreprises au réel avec caisse enregistreuse, magasins à rayons multiples</td><td>Terminal fourni gratuitement par la DGI, par ses partenaires agréés</td></tr>
</tbody>
</table>
<p>La facture certifiée est un PDF. Elle apparaît dans l'espace FNE de votre client, et vous pouvez aussi la lui envoyer par e-mail ou par un autre canal.</p>
<p><b>Avant de choisir un logiciel</b>, demandez à l'éditeur s'il est agréé pour la FNE et vérifiez son nom sur la liste publiée par la DGI. Sinon, vous devrez ressaisir vos factures sur la plateforme.</p>

<h2 id="stickers">Le prix des stickers électroniques</h2>
<table>
<thead><tr><th>Document</th><th class="n">Prix du sticker</th></tr></thead>
<tbody>
<tr><td>Facture (FNE)</td><td class="n">20 FCFA</td></tr>
<tr><td>Reçu (RNE) jusqu'à 5 000 FCFA</td><td class="n">Gratuit</td></tr>
<tr><td>Reçu (RNE) de plus de 5 000 FCFA</td><td class="n">15 FCFA</td></tr>
<tr><td>Reçu (RNE) de plus de 100 000 FCFA payé en espèces</td><td class="n">25 FCFA</td></tr>
</tbody>
</table>
<p>Vous créditez un montant sur la plateforme, et chaque document certifié en est déduit. Une entreprise qui émet 100 factures par mois paie donc 2 000 FCFA de stickers.</p>
<p>Si votre solde est épuisé, vous avez <b>48 heures</b> pour recharger avant le blocage. Le sticker ne remplace pas le timbre de quittance, qui reste dû par ailleurs.</p>

<h2 id="mentions">Les mentions obligatoires</h2>
<p>L'article 6 de l'arrêté impose de faire apparaître :</p>
<ul>
<li><b>le vendeur</b> : nom ou raison sociale, adresse, registre du commerce, références bancaires, NCC, régime d'imposition et service des impôts de rattachement ;</li>
<li><b>le client</b> : nom ou raison sociale et adresse, avec son <b>NCC</b> s'il achète à titre professionnel ;</li>
<li><b>la facture</b> : numéro d'ordre, date et heure d'émission ;</li>
<li><b>la vente</b> : désignation détaillée, prix, taux de taxe le cas échéant, total payé et mode de règlement.</li>
</ul>
<p>Demandez le NCC de vos clients professionnels dès le devis : vous gagnerez du temps au moment de certifier la facture.</p>

<h2 id="corriger">Corriger ou annuler une FNE</h2>
<p>Une facture certifiée se corrige par une <b>facture d'avoir</b>, émise sur la plateforme pour tout ou partie du montant. Les rabais, remises et ristournes accordés après coup passent par le type « Facture 3R ».</p>
<p>La plateforme gère aussi les factures proforma. Une proforma ne remplace pas la facture de vente.</p>

<h2 id="deduction">Pourquoi vos clients l'exigent</h2>
<p>D'après la DGI, <b>seules les FNE sont admises</b> pour justifier les charges et pour déduire la TVA payée sur les achats. Une facture ordinaire, même complète et bien présentée, ne suffit plus à votre client professionnel.</p>
<p>Vérifiez aussi vos factures d'achat : sans FNE de votre fournisseur, c'est vous qui perdez la déduction.</p>

<h2 id="sanctions">Contrôles et amendes</h2>
<p>La DGI a annoncé une opération de contrôle sur tout le territoire <b>à partir du 1er septembre 2026</b>. Elle vise tous les régimes, de l'entreprenant au réel normal.</p>
<p>L'amende s'applique à chaque facture non délivrée, avec un plafond par contrôle (article 168 du Livre de procédures fiscales, d'après LookupTax) :</p>
<table>
<thead><tr><th>Régime</th><th class="n">Par facture</th><th class="n">Plafond par contrôle</th></tr></thead>
<tbody>
<tr><td>TEE et RME</td><td class="n">10 000 FCFA</td><td class="n">500 000 FCFA</td></tr>
<tr><td>RSI</td><td class="n">30 000 FCFA</td><td class="n">3 000 000 FCFA</td></tr>
<tr><td>RNI</td><td class="n">50 000 FCFA</td><td class="n">10 000 000 FCFA</td></tr>
</tbody>
</table>
<p>Selon la même source, le commerce est fermé si l'amende n'est pas payée sous 72 heures, et la déconnexion frauduleuse du dispositif relève de sanctions pénales.</p>

<h2 id="questions">Questions fréquentes</h2>
<h3>Faut-il une FNE pour une petite vente ?</h3>
<p>Les textes ne disent pas tout à fait la même chose. L'arrêté prévoit un seuil de 5 000 FCFA pour les entreprises au forfait, hors ventes entre professionnels. La DGI indique pourtant, dans ses questions fréquentes, que le reçu est obligatoire quel que soit le montant pour le RME et la TEE. Son sticker étant gratuit jusqu'à 5 000 FCFA, le plus prudent est de toujours l'émettre.</p>
<h3>Comment facturer un client à l'étranger ?</h3>
<p>Choisissez le type de facturation « B2F » sur la plateforme. L'identifiant fiscal du client étranger n'est pas demandé.</p>
<h3>Une microentreprise peut-elle facturer la TVA ?</h3>
<p>Non. D'après un communiqué de la DGI de septembre 2026 cité par LookupTax, seules les entreprises au réel (RNI et RSI) peuvent facturer la TVA.</p>

<h2 id="yanga">Avec Yanga Facturation</h2>
<p>Soyons clairs : <b>Yanga Facturation n'est pas encore relié à la plateforme FNE</b> et n'émet pas de FNE. Vos factures doivent donc être émises sur la plateforme de la DGI ou par un logiciel agréé.</p>
<p>Yanga Facturation reste utile en Côte d'Ivoire pour tout le reste : devis et commandes, fichier clients avec leur NCC, stock et achats, suivi des paiements par Orange Money, MTN MoMo, Moov Money et Wave, relances et comptabilité SYSCOHADA. Voyez la page <a href="/logiciel-facturation-cote-divoire/">Yanga Facturation en Côte d'Ivoire</a> et notre guide pour <a href="/guides/encaisser-paiements-mobile-money/">encaisser par mobile money</a>.</p>

<h2 id="verifier">Ce qu'il reste à vérifier</h2>
<div class="encart"><p>L'inscription, les voies d'émission, les prix des stickers et les dispenses viennent du portail FNE de la DGI. Le texte de l'arrêté a été lu sur un site juridique ivoirien. Les amendes viennent d'un site spécialisé qui cite le Livre de procédures fiscales. La dispense des transporteurs aurait été élargie en janvier 2026, ce que la liste de la DGI ne reflète pas encore : si vous êtes dans ce cas, interrogez la DGI.</p></div>
""",
    sources=[("DGI, portail FNE : questions fréquentes", "https://www.fne.dgi.gouv.ci/faq.php"),
             ("DGI, portail FNE : processus d'inscription", "https://www.fne.dgi.gouv.ci/inscriptions.php"),
             ("DGI, portail FNE : signature électronique et prix des stickers", "https://www.fne.dgi.gouv.ci/infos.php"),
             ("DGI, portail FNE : liste des opérations dispensées", "https://www.fne.dgi.gouv.ci/entreprises.php"),
             ("Arrêté n° 0337 du 9 mai 2025 sur la facturation normalisée électronique (texte repris par Loidici)",
              "https://loidici.biz/?p=74608"),
             ("Koaci, 26 août 2026 : opération de contrôle de la FNE à partir du 1er septembre",
              "https://www.koaci.com/index.php/article/2026/08/26/cote-divoire/economie/cote-divoire-operation-de-controle-de-la-facturation-normalisee-electronique-a-partir-du-1er-septembre-voici-les-entreprises-visees_199883.html"),
             ("Koaci, 29 janvier 2026 : note de la DGI sur la fin des factures normalisées physiques",
              "https://www.koaci.com/article/2026/01/29/cote-divoire/economie/cote-divoire-contribuables-assujettis-a-la-taxe-detat-de-lentreprenant-la-date-limite-dutilisation-des-factures-normalisees-physiques-fixee-au-13-fevrier_193942.html"),
             ("LookupTax : la FNE en Côte d'Ivoire, échéances, amendes et règles de l'API (en anglais)",
              "https://www.lookuptax.com/docs/einvoicing/fne-einvoicing-cote-divoire")],
)

# ---------------------------------------------------------------------------------------------------------------
GUIDE_FEC_BF = dict(
    slug="facture-electronique-certifiee-burkina-faso",
    titre_court="Facture électronique certifiée au Burkina Faso dès 2027",
    titre="FEC au Burkina Faso : la facture électronique certifiée dès 2027",
    court="La FEC au Burkina Faso",
    cat="Burkina Faso · Facturation",
    desc=("Facture électronique certifiée au Burkina Faso : grandes entreprises au 1er janvier 2027, SECeF, "
          "homologation et sanctions."),
    lead=("À partir du 1er janvier 2027, les grandes entreprises burkinabè devront émettre leurs factures avec un "
          "système électronique certifié (SECeF). Ce que dit la DGI, qui est concerné et ce que risquent "
          "fournisseurs et clients."),
    photo=("mecanique", "Deux mécaniciens réparant un moteur dans un garage"),
    minutes=5,
    cta=("Devis, stock et paiements depuis votre téléphone",
         "Yanga Facturation n'est pas encore homologué comme SECeF, mais gère vos devis, commandes, clients, stock, "
         "paiements mobile money et votre comptabilité SYSCOHADA."),
    sommaire=[("quoi", "Qu'est-ce que la FEC ?"), ("qui", "Qui est concerné, et quand ?"),
              ("equiper", "Comment s'équiper"), ("sanctions", "Les sanctions"),
              ("clients", "Pourquoi vos clients l'exigeront"), ("yanga", "Avec Yanga Facturation")],
    corps="""
<h2 id="quoi">Qu'est-ce que la FEC ?</h2>
<p>La <b>facture électronique certifiée</b> (FEC) est une facture émise par un <b>système électronique certifié de facturation</b> (SECeF), qui la sécurise et la rattache à la Direction générale des impôts (DGI). L'obligation est prévue par l'<b>article 564-2 du Code général des impôts</b>, et ses conditions sont fixées par l'arrêté n° 2025-0049/MEF/SG/DGI du 5 février 2025.</p>

<h2 id="qui">Qui est concerné, et quand ?</h2>
<p>Selon le communiqué de la Directrice générale des impôts du 28 octobre 2026, le texte vise les entreprises relevant de la <b>Direction des grandes entreprises (DGE)</b> et des <b>Directions des moyennes entreprises (DME)</b>. La DGI a choisi une mise en œuvre par étapes :</p>
<table>
<thead><tr><th>Étape</th><th>Date</th></tr></thead>
<tbody>
<tr><td>Mise en vente des SECeF (communiqué DGI et CCI-BF du 28 août 2026)</td><td>7 septembre 2026, pour les entreprises de la DGE</td></tr>
<tr><td><b>SECeF exigé pour chaque facture des entreprises de la DGE</b></td><td><b>1er janvier 2027</b></td></tr>
<tr><td>Moyennes entreprises (DME)</td><td>Date non encore annoncée</td></tr>
</tbody>
</table>
<p>Les petites entreprises, qui ne relèvent ni de la DGE ni d'une DME, ne sont pas visées par ce communiqué.</p>

<h2 id="equiper">Comment s'équiper</h2>
<p>La DGI invite les entreprises concernées à :</p>
<ul>
<li>acquérir une <b>unité de facturation (UF)</b> ou un <b>module de contrôle de facturation (MCF)</b> auprès des points de vente de la Chambre de commerce et d'industrie du Burkina Faso (CCI-BF) ou de la DGI ;</li>
<li>ou, si elles ont leur propre solution de facturation, accomplir les <b>formalités d'homologation</b> de cette solution.</li>
</ul>
<p>Un logiciel de facturation ordinaire ne suffit donc pas : il doit être homologué, ou relié à un module de contrôle.</p>

<h2 id="sanctions">Les sanctions</h2>
<p>À partir du 1er janvier 2027, le communiqué rappelle les sanctions des articles 565 et 798-2 du Code général des impôts.</p>
<table>
<thead><tr><th>Pour qui</th><th>Sanction</th></tr></thead>
<tbody>
<tr><td>Le fournisseur qui ne délivre pas de FEC (art. 798-2)</td><td>Amende de 100 000 FCFA par facture ; amende de cinq fois la TVA compromise, avec un minimum de 500 000 FCFA ; en récidive, dix fois, avec un minimum de 1 000 000 FCFA ; fermeture administrative possible de dix jours renouvelables.</td></tr>
<tr><td>Le client qui ne détient pas de FEC (art. 565)</td><td>Rejet de la déduction de la TVA ; rejet de la déduction de la facture pour l'impôt sur les bénéfices et l'impôt sur les sociétés.</td></tr>
</tbody>
</table>

<h2 id="clients">Pourquoi vos clients l'exigeront</h2>
<p>Pour un client, une facture sans certification coûte la TVA et la déduction de la charge. La DGI appelle d'ailleurs les clients à exiger systématiquement une facture électronique certifiée. Même si votre entreprise n'est pas encore concernée, attendez-vous à ce que vos grands clients vous posent la question, et à ce que l'obligation s'étende ensuite aux moyennes entreprises.</p>

<h2 id="yanga">Avec Yanga Facturation</h2>
<p>Soyons clairs : <b>Yanga Facturation n'est pas encore homologué comme SECeF</b>. Si votre entreprise relève de la DGE ou, plus tard, d'une DME, vos factures doivent être émises par un SECeF.</p>
<p>Pour les autres entreprises, Yanga Facturation gère vos devis, factures, commandes, clients avec leur IFU, stock, paiements par Orange Money et Moov Money, relances et comptabilité SYSCOHADA.</p>
""",
    sources=[("Communiqué de la Directrice générale des impôts du Burkina Faso, 28 octobre 2026 (PDF)",
              "https://burkina24.com/wp-content/uploads/2026/11/COMMUNIQUE-DIRECTRICE-GENERALE-DES-IMPOTS-UTILISATION-OBLIGATOIRE-DES-SECEF-PAR-LES-GRANDES-ENTREPRISES.pdf"),
             ("Burkina24, 4 novembre 2026 : facturation électronique certifiée obligatoire pour les grandes entreprises",
              "https://burkina24.com/2026/11/04/communique-dgi-facturation-electronique-certifiee-obligatoire-pour-les-grandes-entreprises-des-le-1er-janvier-2027-2/"),
             ("Direction générale des impôts du Burkina Faso", "https://www.impots.gov.bf")],
)

# ---------------------------------------------------------------------------------------------------------------
GUIDE_TOGO = dict(
    slug="facture-normalisee-togo",
    titre="Facturer au Togo : facture normalisée et facture certifiée",
    court="Facturer au Togo",
    cat="Togo · Facturation",
    desc=("Togo : mentions de la facture normalisée, vignette, « NE FACTURE PAS LA TVA », sanctions, et la "
          "facture électronique certifiée de la loi de finances 2026."),
    lead=("Au Togo, la facture normalisée reste la règle, et la facture électronique certifiée se prépare. "
          "Ce qu'il faut mettre sur vos factures aujourd'hui, et ce qui va changer."),
    photo=("vendeuse", "Vendeuse souriante sur un marché"),
    minutes=6,
    cta=("Des factures complètes, depuis votre téléphone",
         "RCCM et NIF, numérotation sans trou, TVA à 18 % ou « NE FACTURE PAS LA TVA », mobile money et "
         "comptabilité SYSCOHADA."),
    sommaire=[("aujourdhui", "Aujourd'hui : la facture normalisée"), ("mentions", "Les mentions obligatoires"),
              ("logiciel", "Éditer ses factures avec un logiciel"), ("sanctions", "Les sanctions"),
              ("fec", "Demain : la facture électronique certifiée"), ("verifier", "Ce qu'il reste à vérifier"),
              ("yanga", "Avec Yanga Facturation")],
    corps="""
<h2 id="aujourdhui">Aujourd'hui : la facture normalisée</h2>
<p>Au Togo, les entreprises doivent utiliser des <b>factures normalisées</b>, dont les mentions et les conditions d'édition sont encadrées par l'administration fiscale (article 64 du Livre des procédures fiscales, dans sa rédaction issue de la loi de finances 2026). Le contrôle relève de l'Office togolais des recettes (OTR).</p>
<p>Cette règle s'applique aux entreprises redevables de la TVA, mais aussi aux autres, qui doivent l'indiquer sur leurs factures.</p>

<h2 id="mentions">Les mentions obligatoires</h2>
<p>D'après l'analyse de l'article 64 publiée par un cabinet d'audit togolais, une facture normalisée porte :</p>
<ol>
<li>un numéro pris dans une série continue, sans saut ni doublon ;</li>
<li>la <b>vignette</b>, selon le modèle de l'administration fiscale ;</li>
<li>le NIF (numéro d'identification fiscale) ;</li>
<li>la date ;</li>
<li>le nom ou la raison sociale, l'adresse et le numéro RCCM du fournisseur ;</li>
<li>la nature et l'objet de l'opération ;</li>
<li>le prix hors taxe ;</li>
<li>le taux et le montant de la TVA (18 %), ou la mention « exonéré » ;</li>
<li>le montant total dû ;</li>
<li>pour une entreprise non redevable de la TVA, la mention <b>« NE FACTURE PAS LA TVA »</b>.</li>
</ol>
<p>Indiquez aussi l'identité de votre client professionnel : il en a besoin pour déduire la charge et la TVA.</p>

<h2 id="logiciel">Éditer ses factures avec un logiciel</h2>
<p>Un communiqué de l'OTR de 2020 autorise les redevables de la TVA à éditer eux-mêmes leurs factures, dans le strict respect des mentions obligatoires ; les entreprises au régime du réel peuvent être autorisées sur demande. Avant d'utiliser un logiciel, faites valider votre modèle de facture par votre service des impôts, et demandez comment la vignette s'applique à vos factures.</p>

<h2 id="sanctions">Les sanctions</h2>
<p>Selon la même analyse (articles 124 et 125 du Livre des procédures fiscales), lors d'un contrôle :</p>
<table>
<thead><tr><th>Manquement</th><th class="n">Amende</th></tr></thead>
<tbody>
<tr><td>Facture non normalisée</td><td class="n">100 000 FCFA par facture</td></tr>
<tr><td>Facture irrégulière ou incomplète</td><td class="n">200 000 FCFA</td></tr>
<tr><td>Absence de facture</td><td class="n">500 000 FCFA</td></tr>
<tr><td>Facture de complaisance</td><td class="n">1 000 000 FCFA</td></tr>
</tbody>
</table>
<p>Pour le client, une facture non conforme peut entraîner le rejet de la charge et le rappel de la TVA déduite, avec des majorations.</p>

<h2 id="fec">Demain : la facture électronique certifiée</h2>
<p>La loi de finances 2026 a réécrit l'article 62 du Livre des procédures fiscales : tout redevable de la TVA qui vend des biens ou des services à un autre redevable devra lui remettre une <b>facture électronique certifiée</b> (FEC). Un arrêté du 19 février 2026 en précise les modalités.</p>
<ul>
<li>La facture est créée dans le système de l'entreprise, puis soumise à la plateforme de l'OTR pour être certifiée, avec un QR code, un numéro unique et une empreinte numérique.</li>
<li>Elle n'est remise au client qu'après certification : un simple PDF ne suffit plus.</li>
<li>L'entreprise utilise la plateforme nationale, ou relie son propre logiciel à la plateforme, sous conditions et avec l'accord exprès de l'administration.</li>
<li>Les factures se conservent sous forme électronique pendant dix ans.</li>
</ul>
<p>L'OTR a présenté le dispositif au patronat le 10 septembre 2026. <b>Aucune date d'application n'est encore fixée</b> : en attendant, la facture normalisée sur papier reste applicable.</p>

<h2 id="verifier">Ce qu'il reste à vérifier</h2>
<div class="encart"><p>Les textes officiels (Livre des procédures fiscales, arrêté du 19 février 2026, communiqué de l'OTR de 2020) n'ont pas pu être consultés en ligne. Les mentions et les sanctions viennent d'un cabinet d'audit togolais, les informations sur la FEC du Conseil national du patronat et de la presse. Vérifiez-les auprès de l'OTR ou de votre conseil.</p></div>

<h2 id="yanga">Avec Yanga Facturation</h2>
<ul>
<li>Vos factures portent votre RCCM et votre NIF, avec une numérotation continue, sans trou.</li>
<li>Vous appliquez la TVA à 18 % ligne par ligne, ou la mention « exonéré ».</li>
<li>Si votre entreprise n'est pas redevable de la TVA, la mention « NE FACTURE PAS LA TVA » peut figurer sur vos factures.</li>
<li>La vignette de l'administration fiscale reste à apposer selon les règles de l'OTR.</li>
<li>Yanga Facturation n'est pas encore relié à la plateforme de la FEC, qui n'est pas encore obligatoire.</li>
</ul>
""",
    sources=[("CNP-Togo, 11 septembre 2026 : la facturation électronique certifiée, le secteur privé se prépare",
              "https://www.cnp.tg/facturation-electronique-certifiee-le-secteur-prive-se-prepare-a-la-transition/"),
             ("Togo Today, 14 septembre 2026 : ce qui va changer pour les entreprises togolaises",
              "https://togo-today.com/facturation-electronique-ce-qui-va-changer-pour-les-entreprises-togolaises/"),
             ("AUDITCOM-TOGO : facture normalisée, mentions, vignette, sanctions",
              "https://auditcomtogo.com/facture-normalisee-togo-mentions-sanctions/"),
             ("Office togolais des recettes", "https://www.otr.tg")],
)

# ---------------------------------------------------------------------------------------------------------------
GUIDE_MALI = dict(
    slug="facture-normalisee-mali",
    titre_court="Facture normalisée au Mali : hologramme et mentions",
    titre="Facture normalisée au Mali : hologramme, mentions et obligations",
    court="La facture normalisée au Mali",
    cat="Mali · Facturation",
    desc=("Facture normalisée au Mali (décret de 2022) : qui est concerné, hologramme, imprimeur agréé, "
          "mentions obligatoires et risques pour l'acheteur."),
    lead=("Au Mali, la facture qui fait foi est une facture normalisée, imprimée et sécurisée par un hologramme. "
          "Voici ce que prévoit le décret de 2022, article par article."),
    photo=("menuiserie", "Artisan ponçant une pièce de bois dans son atelier"),
    minutes=7,
    cta=("Devis, stock et paiements depuis votre téléphone",
         "Yanga Facturation ne remplace pas la facture normalisée à hologramme, mais gère vos devis, commandes, "
         "clients, stock, paiements Orange Money et Moov Money et votre comptabilité SYSCOHADA."),
    sommaire=[("quoi", "Qu'est-ce que la facture normalisée ?"), ("qui", "Qui doit la délivrer ?"),
              ("formes", "Les trois formes de facture normalisée"), ("obtenir", "Comment se procurer ses factures"),
              ("mentions", "Les mentions obligatoires"), ("securite", "Hologramme, avoirs et annulations"),
              ("acheteur", "Le risque pour l'acheteur"), ("yanga", "Avec Yanga Facturation")],
    corps="""
<h2 id="quoi">Qu'est-ce que la facture normalisée ?</h2>
<p>Le <b>décret n° 2022-0733/PT-RM du 25 novembre 2022</b> institue un système sécurisé de facture normalisée. Il remplace un décret de décembre 2020. Selon son article 2, la facture normalisée est un document comptable et commercial <b>obligatoire dans toute transaction</b>. Elle porte des mentions obligatoires et est sécurisée par un <b>hologramme</b>. C'est le seul document qui fait foi lors des contrôles de l'administration fiscale.</p>
<p>Elle est établie en <b>double feuillet autocopiant</b>, au format A4 ou A5 (article 9). Ce n'est donc pas, aujourd'hui, une facture électronique.</p>

<h2 id="qui">Qui doit la délivrer ?</h2>
<p>Toutes les personnes physiques et morales au <b>régime du bénéfice réel</b> ou de l'<b>impôt synthétique</b>, qu'elles soient assujetties à la TVA ou non (article 3). Les contribuables à l'impôt synthétique en sont toutefois dispensés, sauf si le client la demande (article 8).</p>
<p>L'article 4 dispense aussi, sauf demande expresse du client, certaines activités : les ventes au détail des grandes surfaces et des pharmacies équipées d'une caisse homologuée, les stations-service pour le carburant à la pompe, les banques, les assurances, les compagnies aériennes et agences de voyage pour les billets, les opérateurs de téléphonie, la Poste, les transports urbains et interurbains de personnes, les entreprises sans installation permanente au Mali, entre autres.</p>

<h2 id="formes">Les trois formes de facture normalisée</h2>
<table>
<thead><tr><th>Forme</th><th>Pour qui</th></tr></thead>
<tbody>
<tr><td>Facture normalisée personnalisée</td><td>Entreprises au régime du bénéfice réel</td></tr>
<tr><td>Facture pré-imprimée</td><td>Contribuables à l'impôt synthétique</td></tr>
<tr><td>Bordereau de réception personnalisé</td><td>Achats « bord champ » auprès d'agriculteurs et de fournisseurs qui ne peuvent pas délivrer de facture</td></tr>
</tbody>
</table>

<h2 id="obtenir">Comment se procurer ses factures</h2>
<table>
<thead><tr><th>Votre situation</th><th>Procédure</th></tr></thead>
<tbody>
<tr><td>Impôt synthétique</td><td>Carnets de 50 factures pré-imprimées, vendus avec l'hologramme par le concessionnaire ou la DGI, à personnaliser avec un tampon (nom, adresse, NIF, NINA, centre des impôts).</td></tr>
<tr><td>Bénéfice réel, chiffre d'affaires inférieur à 1,5 milliard FCFA</td><td>Factures personnalisées imprimées par un <b>imprimeur agréé</b>, puis sécurisées par un hologramme apposé par le concessionnaire.</td></tr>
<tr><td>Bénéfice réel, chiffre d'affaires d'au moins 1,5 milliard FCFA</td><td>Édition des factures par l'entreprise elle-même, <b>sur autorisation de la DGI</b>, chaque facture recevant un sticker acheté au concessionnaire.</td></tr>
</tbody>
</table>
<p>Chaque trimestre, au plus tard le 15 du mois suivant, l'entreprise déclare à la DGI les factures reçues de son imprimeur (article 21). Le prix de la facture normalisée est fixé par décision du ministre des Finances.</p>

<h2 id="mentions">Les mentions obligatoires</h2>
<p><b>Sur toute facture normalisée</b> (article 10) :</p>
<ul>
<li>le numéro de facture, dans une série ininterrompue ;</li>
<li>la date de la facture ; la nature, l'objet et la date de la transaction ;</li>
<li>le prix unitaire hors TVA, la quantité et le prix net ;</li>
<li>le taux et le montant de la TVA, et le total toutes taxes comprises ;</li>
<li>le <b>mode de paiement</b> et les <b>modalités de paiement</b> ;</li>
<li>le nom et le NIF de l'imprimeur, l'année et le mois d'édition ;</li>
<li>le <b>code QR</b>.</li>
</ul>
<p><b>Pour le vendeur</b> (article 11) : nom ou raison sociale et forme juridique, RCCM, références bancaires, <b>NIF</b>, <b>NINA</b> (numéro d'identification national), téléphone, régime d'imposition, adresse géographique et postale, service des impôts de rattachement et capital social.</p>
<p><b>Pour un client professionnel</b> : nom ou raison sociale et forme juridique, adresse, RCCM, NIF, NINA et téléphone. <b>Pour les autres clients</b> : nom et adresse.</p>

<h2 id="securite">Hologramme, avoirs et annulations</h2>
<ul>
<li>Les factures originales, les <b>factures d'avoir</b> et les facturations internes qui touchent les charges ou les produits portent un hologramme ou un sticker ; les copies n'en reprennent que la référence (article 13).</li>
<li>Une vente annulée avant la remise de la facture : tous les volets sont conservés avec la mention « annulée ». Après remise : une facture d'avoir sécurisée, qui reprend les références de la facture initiale (article 14).</li>
<li>L'authenticité de l'hologramme se vérifie à l'œil, à la lampe ultraviolette, par le code QR ou sur le site de la DGI (article 15).</li>
</ul>

<h2 id="acheteur">Le risque pour l'acheteur</h2>
<p>Selon l'article 23, tout achat commercial pour lequel l'acheteur ne peut pas présenter de facture normalisée est <b>réputé fait en fraude</b> des taxes sur le chiffre d'affaires. L'acheteur doit alors payer ces taxes et les pénalités, seul ou avec le vendeur, et elles ne sont déductibles d'aucun impôt. Vos clients professionnels ont donc toutes les raisons d'exiger une facture normalisée.</p>

<h2 id="yanga">Avec Yanga Facturation</h2>
<p>Soyons clairs : <b>une facture éditée par Yanga Facturation ne remplace pas la facture normalisée à hologramme</b>. Si vous y êtes tenu, votre facture officielle reste celle de votre carnet ou de votre imprimeur agréé.</p>
<p>Yanga Facturation reste utile au Mali pour tout le reste : devis et commandes, fichier clients avec leur NIF, stock et achats, suivi des paiements par Orange Money et Moov Money, relances et comptabilité SYSCOHADA.</p>
""",
    sources=[("Décret n° 2022-0733/PT-RM du 25 novembre 2022 instituant un système sécurisé de facture normalisée (DGI Mali)",
              "https://www.dgi.gouv.ml/wp-content/uploads/2022/12/Decret-N2022_0733-du-25-nov-2022-facture-normal.pdf"),
             ("DGI Mali : le Président de la Transition signe le décret (8 décembre 2022)",
              "https://www.dgi.gouv.ml/institution-du-systeme-securise-de-factures-normalisee-le-president-de-la-transition-signe-le-decret/")],
)

# ---------------------------------------------------------------------------------------------------------------
GUIDE_NIGER = dict(
    slug="facture-certifiee-niger-secef",
    titre="Facture certifiée au Niger : le SECeF expliqué",
    court="La facture certifiée au Niger",
    cat="Niger · Facturation",
    desc=("Facture certifiée au Niger : obligatoire depuis 2021 au régime réel, SECeF, logiciel homologué, "
          "e-SECeF et déduction de la TVA."),
    lead=("Depuis le 1er septembre 2021, les entreprises nigériennes du régime réel doivent émettre des factures "
          "certifiées. Ce que c'est, comment s'équiper et pourquoi vos clients y tiennent."),
    photo=("materiaux", "Livraison de sacs de ciment depuis un camion"),
    minutes=5,
    cta=("Devis, stock et paiements depuis votre téléphone",
         "Yanga Facturation n'est pas encore homologué comme SECeF, mais gère vos devis, commandes, clients, stock, "
         "paiements Airtel Money et Moov Money et votre comptabilité SYSCOHADA."),
    sommaire=[("quoi", "Qu'est-ce que la facture certifiée ?"), ("qui", "Qui est concerné, et depuis quand ?"),
              ("clients", "Pourquoi vos clients l'exigent"), ("secef", "Le SECeF : machine, logiciel ou e-SECeF"),
              ("textes", "Les textes à connaître"), ("yanga", "Avec Yanga Facturation")],
    corps="""
<h2 id="quoi">Qu'est-ce que la facture certifiée ?</h2>
<p>Selon la Direction générale des impôts (DGI), la facture certifiée est <b>une facture émise et transmise via un système électronique certifié par la DGI</b>. La réforme est née d'un constat : la part de la TVA dans les recettes fiscales baissait d'année en année (43 % en 2018, 25 % en 2020, selon la DGI). La facture certifiée doit rendre les transactions traçables et garantir que la TVA payée par les clients est bien reversée.</p>
<p>Elle doit être conforme à l'<b>article 368 quinquies du Code général des impôts</b>.</p>

<h2 id="qui">Qui est concerné, et depuis quand ?</h2>
<p>D'après un communiqué du Directeur général des impôts de novembre 2021, l'utilisation des systèmes électroniques certifiés de facturation (SECeF) est <b>obligatoire depuis le 1er septembre 2021</b>, sauf dérogation.</p>
<p>La DGI a procédé par étapes :</p>
<ol>
<li>dotation gratuite de machines à des contribuables sélectionnés ;</li>
<li>obligation pour tous les contribuables du <b>régime réel</b>, normal et simplifié ;</li>
<li>puis extension aux contribuables de l'impôt synthétique, grâce à la plateforme en ligne e-SECeF.</li>
</ol>

<h2 id="clients">Pourquoi vos clients l'exigent</h2>
<p>Le communiqué de la DGI est clair : toute autre facture qu'une facture certifiée <b>n'ouvre pas droit à la déduction de la TVA</b> et <b>ne permet pas de justifier une charge</b> pour l'impôt sur les bénéfices. Un client professionnel perd donc de l'argent avec une facture ordinaire : attendez-vous à ce qu'il exige une facture certifiée.</p>

<h2 id="secef">Le SECeF : machine, logiciel ou e-SECeF</h2>
<p>La facture certifiée s'émet avec un SECeF, sous l'une de ces formes :</p>
<table>
<thead><tr><th>Outil</th><th>Ce que c'est</th></tr></thead>
<tbody>
<tr><td><b>Unité de facturation (UF)</b></td><td>Une machine qui émet et imprime les factures certifiées.</td></tr>
<tr><td><b>Logiciel homologué + module de contrôle (MCF)</b></td><td>Le logiciel de facturation de l'entreprise, homologué par la DGI, relié à un module de contrôle qui sécurise et transmet les factures.</td></tr>
<tr><td><b>e-SECeF</b></td><td>La plateforme en ligne de la DGI, pensée notamment pour étendre la réforme aux petites entreprises.</td></tr>
</tbody>
</table>
<p>Un comité de certification de la DGI certifie les machines, <b>homologue les logiciels</b> et surveille les distributeurs et les éditeurs. Un logiciel de facturation ordinaire, non homologué, ne produit donc pas de factures certifiées.</p>

<h2 id="textes">Les textes à connaître</h2>
<p>Selon les références citées par des sources spécialisées, la réforme s'appuie notamment sur deux arrêtés du ministre des Finances du 20 novembre 2020 (commercialisation et distribution des SECeF, puis leurs modalités d'utilisation), des circulaires de décembre 2020 sur la certification des machines et l'homologation des logiciels, une circulaire de novembre 2021 sur les sanctions (article 953 du Code général des impôts) et une circulaire de septembre 2025 sur la facture d'avoir certifiée.</p>
<div class="encart"><p>Le site de la DGI du Niger n'était pas consultable au moment de la rédaction (certificat de sécurité expiré) : ces références et le montant des sanctions sont à vérifier auprès de la DGI ou de votre conseil.</p></div>

<h2 id="yanga">Avec Yanga Facturation</h2>
<p>Soyons clairs : <b>Yanga Facturation n'est pas encore homologué comme SECeF</b>. Si votre entreprise relève du régime réel, vos factures doivent être émises par un SECeF.</p>
<p>Yanga Facturation reste utile au Niger pour tout le reste : devis et commandes, fichier clients avec leur NIF, stock et achats, suivi des paiements par Airtel Money et Moov Money, relances et comptabilité SYSCOHADA.</p>
""",
    sources=[("Communiqué de presse du Directeur général des impôts du Niger, 19 novembre 2021 (ActuNiger)",
              "https://www.actuniger.com/societe/17681-communique-de-presse-de-la-direction-generale-des-impots.html"),
             ("La réforme de la facture certifiée, présentation de la DGI du Niger, Lusaka, 21 juin 2023 (PDF)",
              "https://www.addistaxinitiative.net/sites/default/files/resources/Day%202_Spotlight%20session_Abdou%20Namaioua_Niger.pdf"),
             ("Direction générale des impôts du Niger, rubrique Facture certifiée",
              "https://www.impots.gouv.ne/index.php?option=com_content&view=category&layout=blog&id=39&Itemid=184")],
)

# ---------------------------------------------------------------------------------------------------------------
GUIDE_GW = dict(
    slug="facturation-guinee-bissau-kontaktu",
    titre_court="Facturer en Guinée-Bissau : système DGCI et Kontaktu",
    titre="Facturer en Guinée-Bissau : le système de la DGCI et Kontaktu",
    court="Facturer en Guinée-Bissau",
    cat="Guinée-Bissau · Facturation",
    desc=("Guinée-Bissau : autorisation de la DGCI, numéros attribués, QR code, Kontaktu, séries, avoirs et "
          "sanctions du système de facturation de 2023."),
    lead=("Depuis 2023, une facture bissau-guinéenne ne se numérote pas librement : c'est la DGCI qui autorise "
          "l'émission et attribue les numéros. Voici comment fonctionne le système."),
    photo=("meubles", "Menuisier façonnant une planche dans son atelier"),
    minutes=6,
    cta=("Devis, stock et paiements depuis votre téléphone",
         "Yanga Facturation ne gère pas encore le format de la DGCI, mais gère vos devis, commandes, clients, "
         "stock, paiements Orange Money et MTN MoMo et votre comptabilité SYSCOHADA."),
    sommaire=[("cadre", "Le cadre légal"), ("modes", "Trois façons d'émettre ses factures"),
              ("autorisation", "L'autorisation et la numérotation"), ("mentions", "Ce que doit porter la facture"),
              ("documents", "Séries, avoirs et autres documents"), ("sanctions", "Les sanctions"),
              ("yanga", "Avec Yanga Facturation")],
    corps="""
<h2 id="cadre">Le cadre légal</h2>
<p>Le système de facturation de la Guinée-Bissau est institué par le <b>Code de la TVA</b> (loi n° 4/2022, article 29) et réglementé par le <b>Despacho MF n° 01/2023</b>, publié au Bulletin officiel du 4 janvier 2023. La Direction générale des contributions et impôts (DGCI) en présente les règles sur sa plateforme en ligne, <b>Kontaktu</b>.</p>
<p>Il s'applique aux contribuables qui résident fiscalement en Guinée-Bissau, pour les ventes de biens, les prestations de services et les acomptes, et pour la circulation des marchandises, qui doivent voyager avec une facture ou un bon de transport.</p>

<h2 id="modes">Trois façons d'émettre ses factures</h2>
<table>
<thead><tr><th>Mode</th><th>Préfixe du numéro</th></tr></thead>
<tbody>
<tr><td>En ligne, sur la plateforme <b>Kontaktu</b> de la DGCI</td><td><code>K</code></td></tr>
<tr><td>Par le <b>logiciel</b> de l'entreprise</td><td><code>I</code></td></tr>
<tr><td>Imprimée par un <b>imprimeur agréé</b> par la DGCI</td><td><code>T</code></td></tr>
<tr><td>Facture de secours, imprimée, quand le mode habituel est indisponible</td><td><code>C</code></td></tr>
</tbody>
</table>
<p>L'entreprise choisit son mode, mais ne peut pas en changer au cours d'une même période de déclaration de TVA. La DGCI met en avant Kontaktu comme un moyen d'économiser l'achat d'un logiciel de facturation.</p>

<h2 id="autorisation">L'autorisation et la numérotation</h2>
<ul>
<li>Il faut une <b>autorisation de la DGCI</b> pour imprimer ou émettre ses factures. Les grandes entreprises et les PME la demandent en ligne sur Kontaktu ; les autres contribuables, au guichet de la DGCI.</li>
<li>Condition : être à jour de ses obligations fiscales.</li>
<li>La <b>numérotation est attribuée par la DGCI</b>, dans l'ordre croissant, précédée de la lettre du mode d'émission.</li>
<li>Les imprimeurs ne peuvent imprimer que la quantité, la série et les numéros autorisés, une seule fois par autorisation.</li>
</ul>

<h2 id="mentions">Ce que doit porter la facture</h2>
<p>En plus des mentions habituelles (vendeur et acheteur avec leur NIF, numéro, série, date, lieu d'émission, désignation, quantité, prix, remise, taux et montant de la TVA), la DGCI met en avant trois éléments nouveaux :</p>
<ol>
<li>l'identification du représentant légal, pour un vendeur non résident sans établissement stable ;</li>
<li>la <b>forme et le moyen de paiement</b> : à terme avec date d'échéance, ou comptant avec le moyen utilisé ;</li>
<li>le <b>QR code</b> et l'<b>URL du code d'autorisation</b>.</li>
</ol>
<p>La facture comporte aussi un tableau récapitulatif de la TVA, par taux (0, 10 et 19 %), avec le fondement légal de toute exonération et, le cas échéant, la TVA retenue par l'acheteur.</p>

<h2 id="documents">Séries, avoirs et autres documents</h2>
<table>
<thead><tr><th>Série</th><th>Usage</th></tr></thead>
<tbody>
<tr><td>A</td><td>Ventes sur le marché intérieur</td></tr>
<tr><td>B</td><td>Exportations</td></tr>
<tr><td>C</td><td>Importations</td></tr>
<tr><td>D</td><td>Rectifications (avoirs)</td></tr>
<tr><td>E</td><td>Secours</td></tr>
<tr><td>F</td><td>Transport</td></tr>
</tbody>
</table>
<ul>
<li><b>Facture simplifiée</b> : pour les entreprises du régime simplifié, avec la mention « IVA Simplificado não confere direito a dedução » ; les micro-contribuables utilisent un carnet de factures simplifiées.</li>
<li><b>Avoir</b> (nota de crédito, série D) : <b>tout contribuable doit demander l'autorisation de la DGCI</b> pour l'émettre ; il indique la TVA rectifiée et la facture d'origine.</li>
<li>Une facture pro forma, un bon de commande ou un ticket de caisse ne sont pas des factures ; un ticket de caisse ne permet pas de déduire la TVA.</li>
<li>Les factures émises et reçues se conservent cinq ans.</li>
</ul>

<h2 id="sanctions">Les sanctions</h2>
<table>
<thead><tr><th>Manquement</th><th>Amende (article 87 du régime des infractions fiscales)</th></tr></thead>
<tbody>
<tr><td>Le vendeur n'émet pas de facture</td><td>25 % du montant de la facture</td></tr>
<tr><td>L'acheteur n'exige pas de facture</td><td>De 15 000 à 750 000 FCFA</td></tr>
</tbody>
</table>

<h2 id="yanga">Avec Yanga Facturation</h2>
<p>Soyons clairs : <b>Yanga Facturation ne gère pas encore le format de la DGCI</b> (numéros attribués, QR code et code d'autorisation, avoirs autorisés). Vos factures réglementaires doivent donc être émises sur Kontaktu, par un logiciel autorisé ou par un imprimeur agréé.</p>
<p>Yanga Facturation reste utile en Guinée-Bissau pour tout le reste : devis et commandes, fichier clients avec leur NIF, stock et achats, suivi des paiements par Orange Money et MTN MoMo, relances et comptabilité SYSCOHADA.</p>
""",
    sources=[("DGCI, « O que é uma fatura regular? » : présentation du nouveau système de facturation (Kontaktu, PDF, en portugais)",
              "https://kontaktu.mef.gw/api/public_files/h15AI4oBptJKhQVguvAD.pdf"),
             ("Kontaktu, plateforme de la DGCI de Guinée-Bissau", "https://kontaktu.mef.gw/")],
)

# ---------------------------------------------------------------------------------------------------------------
GUIDE_TCHAD = dict(
    slug="facture-electronique-normalisee-fen-tchad",
    titre_court="FEN au Tchad : la facture électronique normalisée",
    titre="FEN au Tchad : la facture électronique normalisée expliquée",
    court="La FEN au Tchad",
    cat="Tchad · Facturation",
    desc=("Facture électronique normalisée (FEN) au Tchad : loi de finances 2026, qui est concerné, déduction "
          "de la TVA, dépenses publiques et portail FEN."),
    lead=("Depuis la loi de finances 2026, les factures tchadiennes doivent être des factures électroniques "
          "normalisées, validées par le système fiscal national. Ce qui change pour vous et vos clients."),
    photo=("metallerie", "Soudeur au travail dans un atelier de métallerie"),
    minutes=5,
    cta=("Devis, stock et paiements depuis votre téléphone",
         "Yanga Facturation n'est pas encore relié au système FEN, mais gère vos devis, commandes, clients, stock, "
         "paiements Airtel Money et Moov Money et votre comptabilité SYSCOHADA."),
    sommaire=[("quoi", "Qu'est-ce que la FEN ?"), ("qui", "Qui est concerné ?"),
              ("consequences", "Ce que la FEN change"), ("portail", "Le portail FEN"),
              ("verifier", "Ce qu'il reste à vérifier"), ("yanga", "Avec Yanga Facturation")],
    corps="""
<h2 id="quoi">Qu'est-ce que la FEN ?</h2>
<p>La <b>facture électronique normalisée</b> (FEN) est une facture émise par voie électronique et <b>validée par le système fiscal national</b>, géré par la Direction générale des impôts (DGI). Elle s'inscrit dans la numérisation de l'administration fiscale tchadienne, avec la plateforme e-Tax pour les déclarations, les paiements et le contrôle.</p>
<p>La <b>loi de finances 2026</b>, promulguée le 29 décembre 2025 et entrée en vigueur le 1er janvier 2026, en a fait une obligation générale. Selon une source spécialisée, la FEN existait déjà depuis le 1er janvier 2023, en vertu de la loi de finances pour 2023.</p>

<h2 id="qui">Qui est concerné ?</h2>
<p>Selon la Direction générale des impôts, citée par la presse tchadienne en janvier 2026, la facturation électronique normalisée devient obligatoire pour :</p>
<ul>
<li>les entreprises ;</li>
<li>les ONG et les projets ;</li>
<li>les professions libérales ;</li>
<li>les organismes publics.</li>
</ul>

<h2 id="consequences">Ce que la FEN change</h2>
<table>
<thead><tr><th>Pour</th><th>Conséquence</th></tr></thead>
<tbody>
<tr><td>Vos clients assujettis à la TVA</td><td>Les factures papier ou non conformes sont <b>exclues de tout droit à déduction</b> de TVA.</td></tr>
<tr><td>Les demandes de remboursement de crédit de TVA</td><td>Elles doivent reposer sur des factures électroniques validées ; les autres sont exclues.</td></tr>
<tr><td>L'État et les organismes publics</td><td><b>Aucune dépense publique</b> ne peut être engagée sans facture électronique normalisée.</td></tr>
</tbody>
</table>
<p>En pratique, si vous vendez à des entreprises ou à l'État, une facture qui n'est pas une FEN risque d'être refusée ou de ne pas être payée.</p>

<h2 id="portail">Le portail FEN</h2>
<p>La DGI met à disposition un portail en ligne, <a href="https://fen.finances.gouv.td/" rel="noopener">fen.finances.gouv.td</a>, accessible avec un compte. Selon une source spécialisée, l'inscription demande un NIF actif, et le portail permet de créer ses factures, ses clients, ses articles et ses achats.</p>
<aside class="essai" aria-label="Essayer Yanga Facturation">
<h3>La FEN sur le portail, le reste de votre activité sur votre téléphone</h3>
<p>Le portail de la DGI certifie vos factures. Yanga Facturation s'occupe de ce qu'il y a autour : devis, commandes, achats, paiements Airtel Money et Moov Money, relances des impayés. Il n'émet pas de FEN et ne remplace pas le portail.</p>
<p>Deux mois de formule Essentiel offerts, puis une formule gratuite pour toujours.</p>
<a class="btn pri" href="https://app.yanga-facturation.com/inscription">Essayer gratuitement</a>
</aside>

<h2 id="verifier">Ce qu'il reste à vérifier</h2>
<div class="encart"><p>Les articles de la loi de finances 2026 sur la FEN n'ont pas pu être consultés : les informations ci-dessus viennent de la presse tchadienne, qui rapporte les propos de la DGI et une circulaire du ministère des Finances du 20 janvier 2026. Selon une source spécialisée non officielle, les sanctions comprendraient une amende de 100 000 FCFA pour une désignation ou un taux de TVA erroné, et 100 000 FCFA par mois en cas de non-adoption après mise en demeure. Les conditions de raccordement d'un logiciel de facturation au système FEN ne sont pas publiées. Vérifiez auprès de la DGI ou de votre conseil.</p></div>

<h2 id="yanga">Avec Yanga Facturation</h2>
<p>Soyons clairs : <b>Yanga Facturation n'est pas encore relié au système FEN</b>. Vos factures doivent donc être émises sur le portail FEN de la DGI.</p>
<p>Yanga Facturation reste utile au Tchad pour tout le reste : devis et commandes, fichier clients avec leur NIF, stock et achats, suivi des paiements par Airtel Money et Moov Money, relances et comptabilité SYSCOHADA.</p>
""",
    sources=[("Tchadinfos, 29 janvier 2026 : la DGI détaille les nouvelles mesures fiscales de la loi de finances 2026",
              "https://tchadinfos.com/2026/01/29/loi-de-finances-2026-la-direction-generale-des-impots-detaille-les-nouvelles-mesures-fiscales/"),
             ("Alwihda Info, 21 janvier 2026 : loi de finances 2026, une réforme axée sur la digitalisation",
              "https://www.alwihdainfo.com/tchad-loi-de-finances-2026-une-reforme-axee-sur-la-digitalisation-et-la-mobilisation-des-ressources-a147610/"),
             ("DDD Invoices : la facture électronique au Tchad (en anglais, source non officielle)",
              "https://dddinvoices.com/learn/e-invoicing-in-chad"),
             ("Portail FEN de la DGI du Tchad", "https://fen.finances.gouv.td/")],
)

# ---------------------------------------------------------------------------------------------------------------
GUIDE_GABON = dict(
    slug="facture-electronique-normalisee-gabon",
    titre_court="Facture électronique normalisée au Gabon : la loi 2026",
    titre="Facture électronique normalisée au Gabon : ce que dit la loi de 2026",
    court="La facture électronique au Gabon",
    cat="Gabon · Facturation",
    desc=("Gabon : facture électronique normalisée de la loi de finances 2026, entreprises concernées, déduction "
          "de la TVA, logiciels homologués et sanctions."),
    lead=("Depuis la loi de finances 2026, les entreprises gabonaises doivent émettre des factures électroniques "
          "normalisées avec un dispositif homologué par la DGI. Ce qui change pour vous et vos clients."),
    photo=("bureau", "Deux professionnelles souriantes avec leurs ordinateurs portables"),
    minutes=6,
    cta=("Devis, stock et paiements depuis votre téléphone",
         "Yanga Facturation n'est pas encore homologué au Gabon, mais gère vos devis, commandes, clients, stock, "
         "paiements Airtel Money et Moov Money et votre comptabilité SYSCOHADA."),
    sommaire=[("quoi", "Qu'est-ce que la facture électronique normalisée ?"), ("qui", "Qui est concerné, et depuis quand ?"),
              ("clients", "Pourquoi vos clients l'exigent"), ("dispositifs", "Les dispositifs homologués"),
              ("sanctions", "Les sanctions"), ("verifier", "Ce qu'il reste à vérifier"),
              ("yanga", "Avec Yanga Facturation")],
    corps="""
<h2 id="quoi">Qu'est-ce que la facture électronique normalisée ?</h2>
<p>La <b>loi de finances 2026</b> (loi n° 041/2025 du 29 décembre 2025) a introduit à l'article P-832 ter du Code général des impôts la <b>facturation électronique obligatoire</b>. Chaque opération doit être accompagnée d'une facture électronique normalisée, émise à l'aide d'un <b>dispositif de facturation homologué par la Direction générale des impôts</b> (DGI).</p>
<p>La DGI présente sa solution sous le nom <b>e-Fact</b>. Selon des sources spécialisées, chaque facture reçoit un QR code après validation par la DGI. Les mentions obligatoires de l'ancien article 234 sont remplacées par un dispositif adapté : identité fiscale du vendeur et du client, désignation, quantités, prix unitaires et totaux, taxes et montant de TVA.</p>

<h2 id="qui">Qui est concerné, et depuis quand ?</h2>
<p>L'obligation vise les contribuables soumis à :</p>
<ul>
<li>l'impôt sur les sociétés ;</li>
<li>l'impôt sur les bénéfices professionnels ;</li>
<li>la taxe sur la valeur ajoutée ;</li>
<li>l'impôt synthétique libératoire.</li>
</ul>
<p>La loi est en vigueur depuis le 1er janvier 2026, mais le déploiement est progressif : la presse annonçait en janvier 2026 une phase de test avec des contribuables pilotes, et la loi de finances rectificative 2026 parle d'une utilisation « progressive » des dispositifs homologués par les PME.</p>

<h2 id="clients">Pourquoi vos clients l'exigent</h2>
<p>C'est le changement le plus concret : <b>la déduction de la TVA et des charges est conditionnée à la facture électronique normalisée</b>. Seule la TVA figurant distinctement sur une facture normalisée, ou sur un document admis par la réglementation (une tolérance temporaire vise le document de douane), est récupérable. Un client professionnel qui reçoit une facture ordinaire risque donc de perdre sa déduction.</p>

<h2 id="dispositifs">Les dispositifs homologués</h2>
<p>La facture doit être émise par un dispositif ou un logiciel <b>homologué par la DGI</b>. La loi de finances rectificative 2026 prévoit pour les PME un <b>crédit d'impôt égal au coût d'acquisition</b> d'un système homologué, imputable sur trois ans. Un logiciel de facturation qui n'est pas homologué ne produit pas de facture normalisée.</p>

<h2 id="sanctions">Les sanctions</h2>
<table>
<thead><tr><th>Manquement</th><th>Sanction</th></tr></thead>
<tbody>
<tr><td>Absence de facture normalisée, minoration ou document de substitution</td><td>100 % de la valeur de la transaction, minimum 200 000 FCFA</td></tr>
<tr><td>Facture erronée ou incomplète</td><td>50 000 FCFA</td></tr>
<tr><td>Autre infraction à la réglementation</td><td>1 000 000 FCFA</td></tr>
<tr><td>Atteinte ou fraude au dispositif, en récidive</td><td>Jusqu'à 10 000 000 FCFA par facture</td></tr>
</tbody>
</table>
<p>S'y ajoutent la fermeture provisoire ou définitive de l'établissement et, pour les dirigeants étrangers, une possible interdiction de séjour.</p>

<h2 id="verifier">Ce qu'il reste à vérifier</h2>
<div class="encart"><p>Les textes officiels (loi de finances, décret n° 0536/PR du 29 décembre 2025, arrêtés d'homologation) n'étaient pas consultables en ligne : ce guide s'appuie sur l'analyse d'un cabinet d'avocats et sur la presse gabonaise. Le calendrier exact par catégorie d'entreprises et la procédure d'homologation des logiciels sont à confirmer auprès de la DGI ou de votre conseil.</p></div>

<h2 id="yanga">Avec Yanga Facturation</h2>
<p>Soyons clairs : <b>Yanga Facturation n'est pas encore homologué par la DGI du Gabon</b>. Ses factures ne remplacent pas la facture électronique normalisée : émettez-la avec un dispositif homologué.</p>
<p>Yanga Facturation reste utile au Gabon pour tout le reste : devis et commandes, fichier clients avec leur NIF, stock et achats, suivi des paiements par Airtel Money et Moov Money, relances et comptabilité SYSCOHADA.</p>
""",
    sources=[("Deloitte Société d'Avocats, 9 avril 2026 : les principales mesures de la loi de finances 2026 du Gabon",
              "https://blog.avocats.deloitte.fr/gabon-les-principales-mesures-de-la-loi-de-finances-pour-2026/"),
             ("Gabon Daily News, 13 janvier 2026 : la loi de finances 2026 instaure la facture électronique normalisée",
              "https://fr.gabondailynews.com/public/index.php/fr/read/268"),
             ("Direct Infos Gabon, 29 janvier 2026 : l'Oprag adopte e-Fact",
              "https://directinfosgabon.com/loprag-adopte-le-nouveau-systeme-de-facturation-electronique-normalisee-e-fact/"),
             ("Gabonmediatime, 15 juillet 2026 : ce que la LFR 2026 change pour les PME",
              "https://gabonmediatime.com/gabon-facturation-tva-sanctions-tout-ce-qui-change-pour-les-pme-avec-la-lfr-2026/")],
)

# ---------------------------------------------------------------------------------------------------------------
GUIDE_CONGO = dict(
    slug="facture-electronique-certifiee-congo-sfec",
    titre_court="Facture électronique certifiée au Congo : le SFEC",
    titre="Facture électronique certifiée au Congo : le SFEC expliqué",
    court="Le SFEC au Congo",
    cat="Congo · Facturation",
    desc=("Congo : facture électronique certifiée par le SFEC (décret n° 2026-101), entreprises concernées, "
          "calendrier, modes d'émission, déduction et vérification."),
    lead=("Depuis le 1er août 2026, les entreprises congolaises doivent émettre leurs factures sous forme "
          "électronique certifiée par le SFEC de la DGID. Ce qu'il faut savoir."),
    photo=("boutique", "Commerçant dans sa boutique, devant ses rayons"),
    minutes=6,
    cta=("Devis, stock et paiements depuis votre téléphone",
         "Yanga Facturation n'est pas encore relié au SFEC, mais gère vos devis, commandes, clients, stock, "
         "paiements MTN MoMo et Airtel Money et votre comptabilité SYSCOHADA."),
    sommaire=[("quoi", "Qu'est-ce que le SFEC ?"), ("qui", "Qui est concerné, et quand ?"),
              ("modes", "Comment émettre une facture certifiée"), ("clients", "Pourquoi vos clients l'exigent"),
              ("verifier", "Vérifier une facture"), ("textes", "Les textes"), ("yanga", "Avec Yanga Facturation")],
    corps="""
<h2 id="quoi">Qu'est-ce que le SFEC ?</h2>
<p>Le <b>système de facturation électronique certifiée</b> (SFEC) est le dispositif de la Direction générale des impôts et des domaines (DGID). En application du <b>décret n° 2026-101 du 31 mars 2026</b>, les agents économiques doivent, à compter du <b>1er août 2026</b>, émettre leurs factures sous forme électronique certifiée via le SFEC.</p>
<p>Une facture certifiée est transmise automatiquement à la DGID. Elle porte un <b>QR code</b> et un <b>numéro de signature</b> qui permettent à chacun de vérifier qu'elle est authentique. Une facture simplement signée électroniquement en dehors du SFEC n'est pas une facture certifiée.</p>

<h2 id="qui">Qui est concerné, et quand ?</h2>
<p>Selon la DGID, sont concernées les entreprises qui exercent au Congo et sont soumises à la TVA. Une entreprise non redevable émet sa facture sans TVA, en mentionnant son régime fiscal. Le portail du SFEC donne ce calendrier :</p>
<table>
<thead><tr><th>Entreprises</th><th>Échéance</th></tr></thead>
<tbody>
<tr><td>Grandes entreprises (UGE), moyennes entreprises (UME) et secteur pétrolier</td><td>1er août 2026</td></tr>
<tr><td>Très petites et petites entreprises (commerçants, artisans, prestataires locaux)</td><td>1er décembre 2026</td></tr>
</tbody>
</table>
<p>La DGID a annoncé l'entrée en vigueur des sanctions fiscales au 31 octobre 2026.</p>

<h2 id="modes">Comment émettre une facture certifiée</h2>
<table>
<thead><tr><th>Outil</th><th>Pour qui</th></tr></thead>
<tbody>
<tr><td><b>e-Facture</b>, la plateforme web de la DGID, et son application mobile</td><td>Petites et moyennes entreprises</td></tr>
<tr><td><b>TFC</b>, terminal de facturation et de certification</td><td>Entreprises sans logiciel de gestion</td></tr>
<tr><td><b>TCC</b>, terminal de contrôle et de certification, et TCC serveur</td><td>Grandes entreprises</td></tr>
<tr><td><b>API SFEC</b>, pour relier un logiciel de facturation homologué</td><td>Grandes entreprises et éditeurs de logiciels</td></tr>
</tbody>
</table>
<p>L'inscription, l'usage de la plateforme e-Facture et la procédure d'homologation sont gratuits. Un logiciel ou un terminal doit être <b>homologué</b> : vérification fiscale par la DGID et labellisation de sécurité par l'ANSSI.</p>

<h2 id="clients">Pourquoi vos clients l'exigent</h2>
<p>Selon la FAQ de la DGID, la facture non certifiée d'un fournisseur déjà soumis au SFEC <b>n'est pas déductible</b>, et les entreprises doivent rejeter les factures de fournisseurs qui ne sont pas en règle, sous peine de perdre leur déduction et de payer une amende. Les factures de petites entreprises pas encore soumises restent déductibles pendant la transition.</p>

<h2 id="verifier">Vérifier une facture</h2>
<p>N'importe qui peut vérifier une facture en scannant son QR code ou en saisissant son numéro de signature sur <a href="https://sfec.gouv.cg/verify-invoice" rel="noopener">sfec.gouv.cg/verify-invoice</a>.</p>

<h2 id="textes">Les textes</h2>
<ul>
<li>Directive CEMAC sur le Livre des procédures fiscales communautaires (articles 52, 53 et 83) ;</li>
<li>loi de finances 2025 (articles 30 bis à 30 quater du CGI) et loi de finances 2026 (incitations et sanctions) ;</li>
<li>décret n° 2026-101 du 31 mars 2026 et arrêtés n° 1518 à 1521 (homologation, exigences techniques, avantages fiscaux, tarifs).</li>
</ul>
<div class="encart"><p>Les montants des sanctions figurent dans le Code général des impôts et n'ont pas été repris ici : vérifiez-les auprès de la DGID ou de votre conseil.</p></div>

<h2 id="yanga">Avec Yanga Facturation</h2>
<p>Soyons clairs : <b>Yanga Facturation n'est pas encore relié au SFEC</b>. Ses factures ne remplacent pas la facture électronique certifiée : émettez-la sur e-Facture ou avec un outil homologué.</p>
<p>Yanga Facturation reste utile au Congo pour tout le reste : devis et commandes, fichier clients avec leur NIU, stock et achats, suivi des paiements par MTN MoMo et Airtel Money, relances et comptabilité SYSCOHADA.</p>
""",
    sources=[("SFEC, portail officiel de la DGID du Congo", "https://sfec.gouv.cg/"),
             ("SFEC, réglementation", "https://sfec.gouv.cg/conformite"),
             ("SFEC, questions fréquentes", "https://sfec.gouv.cg/faq"),
             ("SFEC, actualités", "https://sfec.gouv.cg/actualites")],
)

GUIDE_SENEGAL = dict(
    slug="mentions-obligatoires-facture-senegal",
    publie="2026-12-25", publie_txt="25 décembre 2026",
    titre_court="Facture au Sénégal : mentions, TVA, facture électronique",
    titre="Facture au Sénégal : mentions obligatoires, TVA et facture électronique",
    court="Facturer au Sénégal",
    cat="Sénégal · Facturation",
    desc=("Facture au Sénégal : NINEA, numérotation, TVA à 18 %, règles de la CGU (article 447 du CGI) et où en est la "
          "facture électronique obligatoire."),
    lead=("NINEA, numérotation continue, TVA à 18 % ou pas de TVA du tout : voici ce que le Code général des impôts "
          "exige sur une facture sénégalaise, et où en est la facture électronique."),
    photo=("restaurant", "Restaurateur en boubou devant son buffet"),
    minutes=7,
    cta=("Vos factures sénégalaises, depuis votre téléphone",
         "NINEA et RCCM sur vos factures, numérotation continue, TVA ligne par ligne et suivi des paiements Orange "
         "Money, Wave et Free Money."),
    sommaire=[("essentiel", "L'essentiel"), ("liste", "Les mentions obligatoires"),
              ("tva", "TVA : 18 %, 10 % ou exonération"), ("cgu", "À la CGU, pas de TVA sur la facture"),
              ("exemple", "Exemple de facture"), ("corriger", "Corriger une facture"),
              ("client", "Pourquoi vos clients y tiennent"), ("electronique", "La facture électronique : où en est-on ?"),
              ("sanctions", "Les amendes"), ("yanga", "Avec Yanga Facturation"), ("verifier", "Ce qu'il reste à vérifier")],
    corps="""
<h2 id="essentiel">L'essentiel</h2>
<ul>
<li>Les mentions sont fixées par l'<b>article 447 du Code général des impôts</b> (CGI).</li>
<li>Votre <b>NINEA</b> et un <b>numéro unique</b>, dans une suite continue, sont obligatoires.</li>
<li>Une entreprise à la <b>contribution globale unique</b> (CGU) ne doit pas faire apparaître de TVA.</li>
<li>La <b>facture électronique</b> est inscrite dans la loi depuis janvier 2025, mais nous n'avons pas trouvé son arrêté d'application au 25 décembre 2026.</li>
</ul>

<h2 id="liste">Les mentions obligatoires</h2>
<p>Selon l'article 447, votre facture doit faire apparaître distinctement :</p>
<table>
<thead><tr><th>#</th><th>Mention</th><th>En pratique</th></tr></thead>
<tbody>
<tr><td>1</td><td>Votre nom et votre adresse exacts, avec votre NINEA</td><td>Le nom de l'entreprise tel qu'il est enregistré, et non le seul nom commercial.</td></tr>
<tr><td>2</td><td>Un numéro unique, dans une suite chronologique et continue</td><td>Par exemple FA-2026-0142, puis FA-2026-0143, sans trou ni doublon.</td></tr>
<tr><td>3</td><td>Les taxes sur le chiffre d'affaires, avec leur taux</td><td>Par exemple TVA 18 % et son montant en FCFA.</td></tr>
<tr><td>4</td><td>La taxe spécifique, avec son taux</td><td>Seulement si votre produit y est soumis.</td></tr>
<tr><td>5</td><td>Le prix toutes taxes comprises</td><td>Le total TTC dû par le client.</td></tr>
<tr><td>6</td><td>La référence de l'article du CGI, en cas d'exonération ou de régime particulier</td><td>Exonération, TVA pour compte ou régime de la marge.</td></tr>
</tbody>
</table>
<p>Cette liste est courte, mais ne vous y limitez pas. Ajoutez toujours <b>la date, le nom et l'adresse du client, le détail des produits ou services, les quantités et les prix hors taxe</b>. Sans eux, la facture prouve mal la vente, et votre client aura du mal à justifier son achat.</p>
<p>La facture doit être émise au plus tard au moment de la livraison ou de la prestation.</p>

<h2 id="tva">TVA : 18 %, 10 % ou exonération</h2>
<ul>
<li><b>18 %</b> : le taux normal (article 369 du CGI).</li>
<li><b>10 %</b> : le taux réduit, réservé aux prestations des établissements d'hébergement touristique agréés.</li>
<li><b>Exonération</b> : indiquez sur la facture l'article du CGI qui la prévoit.</li>
</ul>
<table>
<thead><tr><th>Exemple au taux normal</th><th class="n">Montant</th></tr></thead>
<tbody>
<tr><td>Prix hors taxe</td><td class="n">100 000 FCFA</td></tr>
<tr><td>TVA 18 %</td><td class="n">18 000 FCFA</td></tr>
<tr><td><b>Total TTC</b></td><td class="n"><b>118 000 FCFA</b></td></tr>
</tbody>
</table>

<h2 id="cgu">À la CGU, pas de TVA sur la facture</h2>
<p>La contribution globale unique concerne les <b>personnes physiques</b> qui vendent des biens ou des services et dont le chiffre d'affaires annuel ne dépasse pas <b>50 millions de FCFA</b>, taxes comprises. Certaines activités en sont exclues, comme les professions relevant des bénéfices non commerciaux.</p>
<p>Si vous êtes à la CGU, l'article 448 est clair :</p>
<ul>
<li>votre facture porte les mêmes mentions obligatoires ;</li>
<li>vous <b>n'avez pas le droit d'y indiquer un montant de TVA</b>, sous peine de sanctions ;</li>
<li>vos prix sont établis toutes taxes comprises.</li>
</ul>
<p>Votre client professionnel ne pourra pas déduire de TVA sur vos factures : seules celles des entreprises au régime réel ouvrent ce droit. S'il vous le demande, parlez avec votre comptable d'une option pour le réel. Elle se notifie au plus tard le 31 janvier et elle est irrévocable.</p>

<h2 id="exemple">Exemple de facture</h2>
<p>Voici la facture d'une entreprise au régime réel. Les numéros renvoient au tableau des mentions. Entreprises, identifiants et montants sont fictifs.</p>
<div class="facture" role="img" aria-label="Exemple de facture sénégalaise avec ses mentions obligatoires numérotées">
  <div class="fh">
    <div><span class="num">1</span><b>Teranga Traiteur SARL</b><br>Avenue Lamine Guèye, Dakar<br>RCCM SN-DKR-2021-B-1234<br>NINEA 001234567 2G3</div>
    <div><span class="num">2</span><b>Facture FA-2026-0142</b><br>Date : 25/12/2026</div>
  </div>
  <p style="margin-top:12px"><b>Client :</b> Imprimerie du Fleuve SARL, rue Khalifa Ababacar Sy, Saint-Louis</p>
  <table>
    <thead><tr><th>Désignation</th><th class="n">Qté</th><th class="n">PU HT</th><th class="n">Total HT</th><th><span class="num">3</span>TVA</th></tr></thead>
    <tbody>
      <tr><td>Plateau repas, déjeuner</td><td class="n">40</td><td class="n">5 000</td><td class="n">200 000</td><td>18 %</td></tr>
      <tr><td>Service en salle, demi-journée</td><td class="n">2</td><td class="n">50 000</td><td class="n">100 000</td><td>18 %</td></tr>
      <tr class="tot"><td colspan="3">Total HT</td><td class="n">300 000</td><td></td></tr>
      <tr class="tot"><td colspan="3"><span class="num">3</span>TVA 18 %</td><td class="n">54 000</td><td></td></tr>
      <tr class="tot"><td colspan="3"><span class="num">5</span>Total TTC dû (FCFA)</td><td class="n">354 000</td><td></td></tr>
    </tbody>
  </table>
</div>

<h2 id="corriger">Corriger une facture</h2>
<p>Un document qui modifie une facture, comme un avoir, est traité comme une facture. Il doit <b>citer clairement la facture d'origine</b> et porter toutes les mentions obligatoires. Ne supprimez donc pas une facture déjà envoyée et ne réutilisez pas son numéro : la suite ne serait plus continue.</p>

<h2 id="client">Pourquoi vos clients y tiennent</h2>
<p>Votre client ne peut déduire la TVA que si votre facture porte <b>toutes les mentions de l'article 447</b> et vient d'une entreprise au réel (article 376). La loi lui demande d'ailleurs de vérifier les factures qu'il reçoit : une facture incomplète risque de vous revenir, et votre paiement d'attendre.</p>
<p>Faites de même pour vos achats : contrôlez le NINEA et la TVA de vos fournisseurs avant de payer.</p>

<h2 id="electronique">La facture électronique : où en est-on ?</h2>
<p>La <b>loi n° 2025-02 du 6 janvier 2025</b> (loi de finances pour 2025) a ajouté la facturation électronique à l'article 447. Le principe est posé :</p>
<ul>
<li>les assujettis doivent émettre, transmettre et recevoir leurs factures sous forme électronique ;</li>
<li>les factures passent par un <b>portail public</b> ou une autre plateforme mise en place par l'administration ; des machines électroniques de facturation peuvent aussi être autorisées ;</li>
<li>les données sont transmises à l'administration.</li>
</ul>
<p>Mais la loi renvoie les conditions d'application à un <b>arrêté du ministre des Finances</b>. Au 25 décembre 2026, nous n'avons trouvé ni cet arrêté, ni date de démarrage officielle, ni procédure d'agrément des logiciels. Méfiez-vous donc des calendriers précis et des logiciels présentés comme « agréés DGID » : demandez le texte officiel.</p>
<p><b>Ne confondez pas avec SENTAX.</b> Cette plateforme de la Direction générale des impôts et des domaines (DGID), ouverte aux grandes entreprises en septembre 2026 puis à d'autres contribuables en octobre, sert à déclarer et à payer l'impôt, pas à certifier les factures.</p>
<p>Certains grands clients ont aussi leurs propres règles : la Senelec a annoncé à ses fournisseurs que leurs factures devraient être saisies sur sa plateforme à partir du 31 juillet 2026.</p>
<p>En attendant l'arrêté, préparez-vous simplement : numérotation continue, NINEA à jour, fichier clients propre et factures archivées.</p>

<h2 id="sanctions">Les amendes</h2>
<table>
<thead><tr><th>Manquement</th><th>Sanction (article 667)</th></tr></thead>
<tbody>
<tr><td>Obligation du CGI non respectée, sans amende spécifique</td><td>200 000 FCFA, ou 500 000 FCFA en cas de procès-verbal</td></tr>
<tr><td>Facture électronique non émise, non transmise ou non reçue</td><td>25 % de la TVA, dans la limite de 5 000 000 FCFA par facture</td></tr>
</tbody>
</table>
<p>De plus, une TVA facturée sans vente réelle reste due par celui qui l'a mentionnée, et son client ne peut pas la déduire.</p>

<h2 id="yanga">Avec Yanga Facturation</h2>
<ul>
<li>Votre NINEA et votre RCCM sont repris sur vos factures.</li>
<li>Les factures sont numérotées dans l'ordre, sans trou, et ne se modifient plus une fois validées : une correction passe par un avoir.</li>
<li>Vous créez vos taux de TVA, dont le taux de 18 %, et les appliquez ligne par ligne. À la CGU, n'en activez aucun.</li>
<li>Vous suivez les paiements reçus par Orange Money, Wave et Free Money, et votre abonnement se règle aussi par mobile money.</li>
<li>La facture part en PDF par WhatsApp ou par e-mail.</li>
</ul>
<p>Yanga Facturation n'est relié à aucun portail de la DGID : à notre connaissance, celui de la facture électronique n'est pas encore ouvert. Voyez aussi la page <a href="/logiciel-facturation-senegal/">Yanga Facturation au Sénégal</a> et notre guide pour <a href="/guides/encaisser-paiements-mobile-money/">encaisser par mobile money</a>.</p>

<h2 id="verifier">Ce qu'il reste à vérifier</h2>
<div class="encart"><p>Les règles de ce guide viennent du Code général des impôts publié par la DGID, dans son édition de janvier 2025. Une loi de finances plus récente a pu modifier un taux, un seuil ou une amende. L'absence d'arrêté sur la facture électronique est un constat de nos recherches, pas une confirmation de la DGID : vérifiez auprès d'elle ou de votre conseil.</p></div>
""",
    sources=[("DGID, Code général des impôts du Sénégal, édition de janvier 2025 (articles 134 à 138, 369, 376, 447, 448 et 667)",
              "https://www.dgid.sn/storage/docs/CGI-2025.pdf"),
             ("Loi n° 2025-02 du 6 janvier 2025 portant loi de finances pour l'année 2025 (Juridoc)",
              "https://juridoc.sn/en/document/loi-de-finances-pour-l-annee-2025-loi-n--2025-02-du-06-janvier-2025-portant-loi-de-finances-pour-l-annee-2025/86748"),
             ("DGID, site officiel : ouverture de la plateforme SENTAX", "https://www.dgid.sn/"),
             ("LookupTax, novembre 2026 : la facture électronique au Sénégal, sans arrêté d'application publié (en anglais)",
              "https://lookuptax.com/tax-changes/senegal/einvoicing-mandate-2025"),
             ("Financial Afrik, 25 juin 2026 : la Senelec impose l'e-facturation à ses fournisseurs",
              "https://www.financialafrik.com/2026/06/25/senegal-la-senelec-impose-le-facturation-a-ses-fournisseurs/")],
)

# ---------------------------------------------------------------------------------------------------------------
GUIDES = [GUIDE_MENTIONS, GUIDE_FNE, GUIDE_SENEGAL, GUIDE_BENIN, GUIDE_MALI, GUIDE_NIGER, GUIDE_GW, GUIDE_TCHAD, GUIDE_GABON, GUIDE_CONGO, GUIDE_FEC_BF, GUIDE_TOGO, GUIDE_SYSCOHADA, GUIDE_MOMO]


def _head(c, url, titre, desc, ld, og_type="article"):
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
<meta property="og:type" content="{og_type}">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="Yanga | Facturation">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(titre)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{c['SITE']}og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{c['SITE']}og-image.jpg">
<link rel="icon" href="/icon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
{c['style'].replace('</style>', c['CSS_PAGE'] + CSS_GUIDES + '</style>')}
</head>
<body>

{c['entete']}
"""


def _fin(c):
    return f"""
<section class="band final">
  <img decoding="async" src="/img/pagnes.webp" srcset="/img/pagnes-640.webp 640w, /img/pagnes.webp 1000w" sizes="100vw" alt="Pagnes en tissu wax colorés" loading="lazy">
  <div class="wrap">
    <h2>Envoyez votre première facture aujourd'hui.</h2>
    <p class="lead">Deux mois de formule Essentiel offerts, puis une formule gratuite pour toujours.</p>
    <div class="cta">
      <a class="btn pri" href="{c['APP']}/inscription">Créer mon compte</a>
      <a class="btn sec" href="/guides/">Tous les guides</a>
    </div>
  </div>
</section>
</main>

{c['pied']}

<script>
{c['script']}
</script>
</body>
</html>
"""


def _carte(g):
    p, alt = g["photo"]
    return (f'<a class="g-card" href="/guides/{g["slug"]}/"><img decoding="async" loading="lazy" src="/img/{p}-640.webp" '
            f'alt="{esc(alt)}"><div><p class="k">{esc(g["cat"])}</p><h3>{esc(g["court"])}</h3>'
            f'<p>{esc(g["desc"])}</p></div></a>')


def page_guide(g, c, operateurs_html):
    SITE = c["SITE"]
    url = f"{SITE}guides/{g['slug']}/"
    # <title> : version courte si besoin (Google coupe vers 60-65 caractères), marque ajoutée si elle tient
    titre = g.get("titre_court", g["titre"])
    if len(titre) + len(" | Yanga Facturation") <= 65:
        titre += " | Yanga Facturation"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "@id": url + "#article", "headline": g["titre"], "description": g["desc"],
         "inLanguage": "fr", "datePublished": g.get("publie", PUBLIE),
         "dateModified": g.get("maj", g.get("publie", PUBLIE)), "mainEntityOfPage": url,
         "image": f"{SITE}img/{g['photo'][0]}.webp",
         "author": {"@id": SITE + "#org"}, "publisher": {"@id": SITE + "#org"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Accueil", "item": SITE},
            {"@type": "ListItem", "position": 2, "name": "Guides", "item": SITE + "guides/"},
            {"@type": "ListItem", "position": 3, "name": g["court"], "item": url}]},
    ]}
    p, alt = g["photo"]
    maj = f" · Mis à jour le {g['maj_txt']}" if g.get("maj") else ""
    sommaire = "".join(f'<li><a href="#{a}">{esc(t)}</a></li>' for a, t in g["sommaire"])
    corps = g["corps"].replace("{operateurs}", operateurs_html)
    sources = "".join(f'<li><a href="{u}" rel="noopener">{esc(t)}</a></li>' for t, u in g["sources"])
    autres = "".join(_carte(o) for o in GUIDES if o is not g)
    cta_t, cta_p = g.get("cta", ("Facturez en règle, depuis votre téléphone",
                                 "Yanga Facturation applique ces règles pour vous : identifiants, TVA, numérotation, "
                                 "mobile money et écritures SYSCOHADA."))
    return _head(c, url, titre, g["desc"], ld) + f"""
<main>
<section class="band hero ph-hero g-hero">
  <div class="wrap">
    <div>
      <nav class="crumb" aria-label="Fil d'Ariane"><a href="/">Accueil</a> › <a href="/guides/">Guides</a> › {esc(g['court'])}</nav>
      <p class="chip"><i></i>{esc(g['cat'])}</p>
      <h1>{esc(g['titre'])}</h1>
      <p class="lead">{esc(g['lead'])}</p>
      <p class="g-meta">Publié le {g.get('publie_txt', PUBLIE_TXT)}{maj} · {g['minutes']} min de lecture · par l'équipe Yanga Facturation</p>
    </div>
    <div class="ph-visu">
      <figure><img decoding="async" fetchpriority="high" src="/img/{p}.webp" srcset="/img/{p}-640.webp 640w, /img/{p}.webp 1000w" sizes="(max-width: 900px) 100vw, 40vw" alt="{esc(alt)}"></figure>
    </div>
  </div>
</section>

<section class="band">
  <div class="wrap g-body">
    <article class="prose">
      <nav class="sommaire" aria-labelledby="som-t"><h2 id="som-t">Sommaire</h2><ol>{sommaire}</ol></nav>
      {corps}
      {AVERTISSEMENT.format(date=g.get('maj_txt', g.get('publie_txt', PUBLIE_TXT)))}
      <h2 id="sources">Sources</h2>
      <ul>{sources}</ul>
    </article>
    <aside class="side">
      <div class="cta-card">
        <h3>{esc(cta_t)}</h3>
        <p>{esc(cta_p)}</p>
        <a class="btn pri" href="{c['APP']}/inscription">Essayer gratuitement</a>
      </div>
    </aside>
  </div>
</section>

<section class="band" style="background:var(--soft)">
  <div class="wrap">
    <div class="head"><h2>À lire aussi.</h2></div>
    <div class="g-cards">{autres}</div>
  </div>
</section>
""" + _fin(c)


def page_index(c):
    SITE = c["SITE"]
    url = SITE + "guides/"
    titre = "Guides de la facturation en Afrique | Yanga Facturation"
    desc = ("Guides gratuits pour les entreprises de l'UEMOA et de la CEMAC : mentions des factures, facture "
            "électronique par pays, plan SYSCOHADA, mobile money.")
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": url, "url": url, "name": titre, "description": desc, "inLanguage": "fr",
         "isPartOf": {"@id": SITE + "#site"},
         "hasPart": [{"@id": f"{SITE}guides/{g['slug']}/#article"} for g in GUIDES]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Accueil", "item": SITE},
            {"@type": "ListItem", "position": 2, "name": "Guides", "item": url}]},
    ]}
    cartes = "".join(_carte(g) for g in GUIDES)
    return _head(c, url, titre, desc, ld, og_type="website") + f"""
<main>
<section class="band hero">
  <div class="wrap" style="display:block">
    <nav class="crumb" aria-label="Fil d'Ariane"><a href="/">Accueil</a> › Guides</nav>
    <p class="chip"><i></i>Guides pratiques</p>
    <h1>Facturer, encaisser, compter : les guides.</h1>
    <p class="lead">Des réponses claires aux questions des commerçants, artisans et PME de l'UEMOA et de la CEMAC.</p>
  </div>
</section>

<section class="band">
  <div class="wrap">
    <div class="g-cards">{cartes}</div>
  </div>
</section>
""" + _fin(c)
