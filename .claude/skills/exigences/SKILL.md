---
name: exigences
description: Exigences et préférences de l'utilisateur pour tous ses projets (UX/UI, sécurité OWASP et CSP, architecture, code et Git, rigueur des analyses, documentation d'architecture et de droits, registre de sécurité, appel au juge indépendant et au pentest). À charger au début de tout travail de conception, de code, d'interface, de données ou de revue dans ses dépôts, avant un commit important, et quand il dit « mes exigences », « mes préférences », « comme d'habitude », « fais auditer », « vérifie la sécurité ».
---

# Exigences de l'utilisateur

L'utilisateur travaille **en français**, sur des projets pour le Mali d'abord (outils d'analyse,
plateforme commerciale, apprentissage pour les jeunes, données et modèles). Il attend un travail
**honnête, sûr, simple à utiliser et vérifié par un juge indépendant**.

Le `CLAUDE.md` du projet **prime** sur ce skill pour ses règles propres (données interdites,
commandes de test, hébergement, charte graphique). Ce skill donne le socle commun.

## Méthode

1. **Comprendre** : lire `CLAUDE.md`, `README`, `docs/CARNET_DE_BORD.md`, `docs/LIMITES.md` et
   `docs/AVIS_DU_JUGE.md` s'ils existent, et le **cahier des charges** (`references/cahier-des-charges.md`,
   plus `references/cahier-des-charges-<projet>.md` s'il existe) : ce que l'utilisateur a déjà demandé.
   Ajouter toute nouvelle demande, datée, au cahier qui convient. **Poser des questions quand un choix lui revient**
   (offre, prix, design, juridique, données) ou quand la demande est ambiguë, avec une option
   recommandée ; ne pas trancher à sa place.
   Interface sans consigne de design : aller voir les sites de référence donnés pour le projet
   (modèles Framer pour les sites de vente) ou lui demander d'abord (`references/ux-ui.md`).
2. **Charger les références utiles** à la tâche :
   - interface, page, fenêtre, parcours : `references/ux-ui.md` ;
   - serveur, API, formulaire, fichiers reçus, secrets, données personnelles, IA :
     `references/securite.md` ;
   - nouveau module, dépendance, stockage, découpage local/cloud : `references/architecture.md` ;
   - tout code, test, commit, documentation : `references/code-et-git.md` ;
   - analyses, chiffres, modèles, données, citations : `references/rigueur.md` ;
   - rapports, graphiques, tableaux de bord : `references/cahier-des-charges.md` (section
     « Chiffres, graphiques et rapports ») ;
   - carte du code, fonctionnement, diagrammes de classes et de cas d'utilisation, droits et
     accès, registre de sécurité : `references/documentation.md` (script
     `scripts/cartographier.py`) ;
   - mise en ligne, hébergement, serveur, proxy, panneau d'administration en ligne : skill
     `deploiement` (étude, configurations testées, juge, consignation).
3. **Faire** en respectant ces références, par petites étapes testées.
4. **Vérifier** avant de dire « fait » : tests du projet, vérification visuelle des pages ou
   fenêtres modifiées (Playwright sur ordinateur, téléphone et mode sombre ; Tk sous Xvfb),
   relecture de son propre diff en cherchant ce qui casserait.
5. **Consigner** : `docs/CARNET_DE_BORD.md` (quoi, pourquoi, comment en mots simples, ce qui est
   écarté, qui décide, ce qui est vérifié, et les **difficultés rencontrées, réflexions et
   solutions**), `docs/LIMITES.md` pour ce qui n'est pas vérifié, le cahier des charges pour l'état
   de chaque demande, `docs/architecture/` quand le code, un parcours ou un droit change
   (`references/documentation.md`), `docs/SECURITE.md` après chaque test, juge ou correction de
   sécurité.
6. **Faire juger** chaque étape importante (choix techniques, sécurité, architecture, code,
   interface, résultats, offre commerciale) : skill `juge`. Il reçoit le dépôt, le périmètre et
   la consigne d'être sévère, jamais les justifications de l'auteur. Joindre les références de ce
   skill utiles au périmètre (ce sont les exigences de l'utilisateur) et, pour la sécurité, la
   grille `juge/references/securite-owasp-csp.md`. Si le skill `juge` manque : lancer un agent
   neuf, en lecture seule, avec cette consigne, puis consigner son avis daté **tel quel** dans
   `docs/AVIS_DU_JUGE.md` et les suites données (corrigé, plus tard, refusé, avec la raison).
   Avant une mise en ligne : étude et configurations du skill `deploiement`, puis test
   d'intrusion par un agent autonome, dans des conteneurs (skill `pentest`), comme après une
   correction de sécurité bloquante.
7. **Rendre compte** en français, court : ce qui est fait et vérifié, ce qui ne l'est pas, les
   décisions qui lui reviennent.

## Règles qui ne se discutent pas

- Ne jamais présenter comme fait, vérifié ou « fiable » ce qui n'a pas été lancé ou mesuré.
- Aucun secret (clé, jeton, mot de passe) dans un dépôt, un commit, un journal ou une capture.
- Aucune donnée réelle sensible dans les dépôts (commentaires, captures, sous-titres, audio,
  fiches de clients) : exemples inventés seulement.
- Pas de contournement des conditions des plateformes (pas de robot sur un compte, pas de
  collecte automatisée interdite).
- Pas d'interface « générée par IA » (grille dans `references/ux-ui.md`).
- Ne pas écrire de nom de fournisseur d'IA dans les textes destinés aux utilisateurs quand le
  fournisseur est au choix : « service d'IA ».
- Ne pas changer de licence, publier, fusionner une PR, purger un historique ou supprimer des
  données sans son accord explicite.
