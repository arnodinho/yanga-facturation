# Site vitrine Yanga | Facturation

Page d'accueil statique (HTML et CSS, sans dépendance ni build) du logiciel de facturation Yanga Facturation,
destiné aux TPE et PME des 14 pays de l'UEMOA et de la CEMAC.

- `index.html` : toute la page (styles et scripts inclus)
- `icon.svg` : logo de l'application
- `img/` : photos d'illustration (Pexels) et captures de l'application, compressées
- `capture-ecran-*.png|jpeg` : captures d'origine de l'application

Aperçu en local : ouvrir `index.html` dans un navigateur, ou `python3 -m http.server` puis http://localhost:8000.

## Pages pays

Les pages `logiciel-facturation-<pays>/`, les guides (`guides/`, contenu dans `outils/guides.py`), `a-propos/`, `contact/`, `404.html` et `sitemap.xml` sont générés par `outils/pages-pays.py`, qui reprend le style, l'en-tête et le pied de page de `index.html`. Après une modification de ces parties de la page d'accueil, ou des informations d'un pays, relancer :

    python3 outils/pages-pays.py

## Formulaire de contact

`contact/` envoie le message à l'API de l'application (`POST https://app.yanga-facturation.com/api/v1/site-contact`, dépôt `../invoices`), qui le transmet par e-mail à `SALES_EMAIL`. L'API n'accepte que l'origine `https://www.yanga-facturation.com` (`SITE_ORIGINS`). `?objet=devis|demo|question|support|partenariat` présélectionne l'objet.
