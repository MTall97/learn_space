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
  un ; données d'exemple signalées comme telles ; source et date des chiffres.
- **Vérifier en vrai** : captures Playwright (ordinateur, `devices['iPhone 13']`,
  `devices['Pixel 5']`, mode sombre) des pages modifiées ; fenêtres Tk sous Xvfb ; regarder les
  captures, pas seulement les tests.

## Sites commerciaux et interfaces professionnelles (B2B)
**Site de vente** (décision du 07/12/2026, en remplacement du style « institut d'études », jugé trop
proche d'une page de conditions) : **style produit moderne et attirant**, sur le modèle des sites de
logiciels récents (référence donnée : superior-template.framer.website, s'en inspirer sans copier
ses textes ni ses images) :
- grand titre centré, une phrase grise dessous, beaucoup de blanc ; boutons noirs arrondis (et un
  bouton à contour) ;
- panneaux gris clair arrondis qui **montrent le produit** : aperçus de rapports, graphiques,
  indicateurs, avec des données d'exemple **signalées comme inventées** ;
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
