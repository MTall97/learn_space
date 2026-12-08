# UX/UI

## Pour tous les projets
- **Français simple** : phrases courtes et factuelles, mots du métier expliqués, aucune formule de
  vente. Exemples maliens d'abord (Bamako, FCFA, Orange Money, EDM, motos, kits solaires).
- **Guidé** : une consigne et une action principale par écran ; ce qui manque est dit avec la
  solution (« À faire : relancez installer.bat ») ; erreurs en langage clair, jamais une trace
  technique seule ; jamais de cul-de-sac (retour possible, état gardé).
- **Simple à installer** : un double-clic (Windows), un lien (web) ; pas de configuration cachée.
- **Responsive** de 320 px à l'écran large, sans défilement horizontal ; tableaux lisibles sur
  téléphone (lignes empilées avec le nom des colonnes, ou colonnes secondaires masquées).
- **Accessibilité** : cibles tactiles de 44 px au moins, focus visible, étiquettes de champs,
  contrastes AA, mode sombre (`prefers-color-scheme` et choix manuel), texte agrandissable.
- **Appareils modestes, connexion faible** : pages légères, police du système ou peu de
  polices, pas de bibliothèque lourde, images optimisées, fonctionnement hors ligne quand c'est
  utile (PWA avec précache).
- **Honnêteté** : rien de promis que l'outil ne tient pas ; « échantillon » dit quand c'en est
  un ; source et date des chiffres. Données d'exemple : sur un site de vente, pas de mention
  « données inventées » (décision du 08/12/2026, « tout le monde sait que c'est cela ») ; l'aperçu
  est titré « Modèle de … » et ne nomme aucune vraie marque ; ailleurs (rapport, documentation),
  l'exemple reste dit inventé.
- **Style d'écriture** (demandes du 08/12/2026) : éviter les tournures « IA » :
  - pas de point final aux accroches (titres, phrases sous un titre, textes courts de cartes, appels
    à l'action) ; les paragraphes de plusieurs phrases gardent leurs points ;
  - pas de virgule avant « et » (« ce qu'ils approuvent et où vous vous situez ») ;
  - ne pas trop expliquer ce qui se passe derrière (« un service d'IA d'un fournisseur tiers établi
    hors du Mali… ») : une phrase courte sur la page (« Thématiques et idées sous-jacentes établies
    avec l'IA »), le détail juridique dans les conditions ;
  - phrases directes qui parlent au client (« Ce que les internautes disent de vous ») ;
  - accords et accents justes (« disponibles », « suivies », « réseaux »).
- **Mise en page** (demandes du 08/12/2026) :
  - cartes côte à côte de même hauteur, alignées ligne à ligne (titre, texte, contenu ; `subgrid`) :
    un titre sur deux lignes ne doit pas décaler la carte voisine ;
  - comparaisons entre marques en barres verticales ; plusieurs exemples qui défilent (un par
    secteur) plutôt qu'un seul, avec onglets visibles, arrêt possible, arrêt au survol et
    `prefers-reduced-motion` respecté ;
  - de l'air entre un tableau et le bouton qui le suit ; interlignes et alignements soignés ;
  - action secondaire d'en-tête (« Se déconnecter ») à droite du titre ;
  - zones de texte agrandissables en hauteur seulement, jamais plus larges que leur formulaire.
- **Vérifier en vrai** : captures Playwright (ordinateur, `devices['iPhone 13']`,
  `devices['Pixel 5']`, mode sombre) des pages modifiées ; fenêtres Tk sous Xvfb ; regarder les
  captures, pas seulement les tests.

## Sans consigne de design : aller voir les références ou demander
Règle de l'utilisateur (08/12/2026) : quand il ne donne **ni consigne, ni idée, ni maquette** pour
l'interface d'un site ou d'une page, ne pas inventer un style. Avant de dessiner :
1. **aller voir les sites de référence qu'il a donnés pour ce projet** (`CLAUDE.md`, README, carnet ;
   pour les sites de vente : les modèles Framer, ex. superior-template.framer.website) et s'en
   inspirer sans copier textes ni images ;
2. **ou, s'il n'y a pas de référence** pour ce projet ou si le site ne s'ouvre pas (réseau bloqué),
   **lui poser la question d'abord** (référence ou maquette souhaitée), avec une proposition.
Le dire dans le compte rendu : quelle référence a servi, ou quelle question a été posée.

## Sites commerciaux et interfaces professionnelles (B2B)
**Site de vente** (décision du 07/12/2026, en remplacement du style « institut d'études », jugé trop
proche d'une page de conditions) : **style produit moderne et attirant**, sur le modèle des sites de
logiciels récents (référence donnée : superior-template.framer.website, s'en inspirer sans copier
ses textes ni ses images) :
- grand titre centré, une phrase grise dessous, beaucoup de blanc ; boutons noirs arrondis (et un
  bouton à contour) ;
- panneaux gris clair arrondis qui **montrent le produit** : aperçus de rapports, graphiques,
  indicateurs, titrés « Modèle de rapport », sans vraie marque (voir « Honnêteté ») ;
- peu de surtitres ; police du système ; mode sombre ; une ou deux couleurs pour les données.
**Peu bavard sur la méthode** (pour ne pas être copié) : le public voit les garanties (échantillon,
données personnelles, relecture humaine, sous-traitants annoncés), le « comment » détaillé est
communiqué sur demande (devis). Les mentions honnêtes obligatoires restent publiques ; les
conditions de vente ont leur propre page, liée au formulaire de commande.
**Toujours proscrit** :
- faux logos de clients, faux témoignages, chiffres de clients ou résultats inventés présentés comme
  réels ;
- formules de vente creuses (« Découvrez », « Boostez », « Libérez », « révolution ») et politesses
  d'interface (« Bonjour, … ») ;
- petites capitales espacées ; dégradés, effet verre, ombres portées ; palettes « IA » (crème +
  terracotta, violet-bleu en dégradé, sombre + néon) ; émojis et symboles décoratifs (✓ → ★) ;
- encadrés colorés à liseré ; pastilles de couleur seules pour dire un état (toujours un mot).
**Outils internes** (administration, outil d'analyste) : sobres et denses ; le contenu réel d'abord,
tableaux nets.
Grille complète pour le juge : `juge/references/ui-sans-motifs-ia.md`.

## Interfaces pour enfants et jeunes (apprentissage)
**Ludique et fun mais sérieux, utilisable par des enfants** :
- lecture facile, gros boutons, consignes courtes, encouragements ; niveaux adaptés (primaire
  sans formule, collège, lycée, avancé) et changeables ;
- identité propre (ex. « cahier d'écolier malien » : couverture brune, frise bogolan en bordure,
  encre bleue), jamais le design IA générique (cartes ombrées en grille, dégradés, verre, émojis
  et symboles décoratifs) ; pictogrammes SVG au trait ; symboles techniques gardés (V, Ω) ;
- manipuler et faire varier (TP, simulations en direct) plutôt que lire ; du plus simple au plus
  complexe ; modèles réalistes **et** dont les limites sont dites ;
- sécurité des enfants : aucun compte, aucune donnée personnelle, rien de dangereux à
  reproduire en vrai (230 V, batteries) : on simule.
