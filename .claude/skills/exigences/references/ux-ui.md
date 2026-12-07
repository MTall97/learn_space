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

## Interfaces professionnelles (B2B, outils d'analyste, plateforme commerciale)
Style d'institut d'études : sobre, sérieux, rien d'enfantin. **Aucun motif d'interface « IA »** :
- accroche en antithèse ou formule de vente (« Découvrez », « Boostez », « pas une simple… ») ;
- accueil en deux colonnes texte + visuel encadré ; intro grise agrandie + deux boutons ;
- grille de 3-4 colonnes « points forts » avec icônes ; cartes arrondies ombrées en grille ;
- surtitre + titre + sous-titre ; petites capitales espacées ; questions rhétoriques ;
- encadrés colorés à liseré ; pastilles et badges de couleur devant les états ;
- palettes « IA » (crème + terracotta, dégradé violet-bleu, sombre + néon) ; ombres, dégradés,
  coins très arrondis, effet verre ; émojis et symboles décoratifs (✓ → ★) ;
- même bouton répété partout ; sections de même hauteur séparées par des filets ;
- politesses d'interface (« Bienvenue ! »).
Ce qui fait professionnel : le contenu réel d'abord (publications datées, tarifs, contact), une
couleur, une police, hiérarchie par taille et graisse, tableaux nets, figures numérotées avec
légende et source, mentions légales et conditions faciles à trouver.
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
