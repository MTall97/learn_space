---
name: juge
description: Fait relire le travail en cours par un juge indépendant (une autre instance, neutre, en lecture seule, qui ne reçoit que le dépôt et la consigne d'être critique), puis consigne son avis daté et les suites données. À utiliser quand l'utilisateur dit « juge », « fais juger », « relecture indépendante », « avis du juge », ou après une étape importante (choix techniques, sécurité, architecture, code, interface, résultats, offre commerciale). Argument facultatif : le périmètre (ex. « plateforme », « sécurité », « UX/UI », « dernier commit »).
---

# Juge indépendant

Le juge est une **autre instance**, sans le contexte de la conversation : il ne connaît ni les
justifications de l'auteur ni ce qui a été discuté. Il juge sur pièces, avec des preuves.

## 1. Préparer (sans biaiser)

1. Périmètre : l'argument donné, sinon ce qui a changé (`git diff --stat <branche de base>...HEAD`,
   derniers commits) et le but du projet (README, CLAUDE.md).
2. Choisir les axes utiles parmi : objectif et promesses (rien de trompeur ni de non vérifié),
   architecture, parcours utilisateur, sécurité, code et tests, UX/UI et responsive, accessibilité,
   données personnelles et conformité, performance, documentation honnête des limites.
   Pour une interface, joindre la grille `references/ui-sans-motifs-ia.md`.
   **La sécurité est toujours un axe**, dès qu'il y a un serveur, un formulaire, une API, des
   secrets, des fichiers reçus ou des données personnelles : joindre la grille
   `references/securite-owasp-csp.md` (OWASP Top 10 2025, CSP, secrets, IA) et demander un
   verdict pour chacune des dix catégories (conforme, défaut, ou sans objet avec la raison).
   Si le skill `exigences` est installé, joindre aussi ses références utiles au périmètre :
   ce sont les exigences de l'utilisateur, pas les arguments de l'auteur.
   Si le projet a `docs/architecture/` et `docs/SECURITE.md`, demander au juge de vérifier
   qu'ils correspondent au code (un point d'entrée absent de `DROITS_ET_ACCES.md`, une portée
   plus large que celle écrite, un élément dit « vérifié » sans preuve sont des défauts).
3. Ne **jamais** mettre dans la consigne : ce que l'auteur pense de son travail, ses raisons, ce
   qui « est voulu », ni les points à éviter de critiquer. Seulement le dépôt, le périmètre, les
   axes et la consigne d'être sévère.
4. Si le juge doit lancer un serveur local, lui donner un port libre différent du sien
   (ex. 8790 + hasard) et lui dire de l'arrêter à la fin **par son numéro de processus**, pas par
   `pkill` sur le nom du script (qui couperait aussi le serveur de l'auteur).

## 2. Lancer

Outil `Agent`, `subagent_type: "general-purpose"`, en arrière-plan. Modèle de consigne :

```
Tu es un juge indépendant et critique. Tu examines le dépôt <chemin> (branche actuelle).
LECTURE SEULE : ne modifie, ne crée et ne supprime aucun fichier du dépôt ; aucun commit, aucun push.
Tu peux lire, lancer les tests, démarrer l'application sur le port <port> et la piloter avec
Playwright (require('playwright'), chromium.launch()), sur ordinateur, téléphone
(devices['iPhone 13'], devices['Pixel 5']) et en mode sombre. Tes fichiers vont dans <dossier temporaire>.
Arrête ce que tu as démarré par son numéro de processus.

Contexte minimal : <une phrase sur le but du projet et ses utilisateurs>.
Périmètre : <périmètre>. Lis <fichiers de référence : README, CLAUDE.md, docs…>.

Juge sévèrement, avec des preuves (fichier:ligne, commande et résultat, capture), sur ces axes :
<axes numérotés, avec pour chacun les questions précises>.
Sécurité : suis la grille <chemin de securite-owasp-csp.md> ; pour chaque catégorie OWASP A01 à
A10, donne conforme / défaut / sans objet, avec la preuve ; vérifie la CSP réellement servie
(en-têtes de la réponse) et relève toute violation de CSP dans la console du navigateur.
N'attaque que l'instance locale que tu as démarrée.

Rends un rapport en français, par axe. Pour chaque problème : gravité (bloquant / important /
mineur), preuve, correction proposée. Cherche activement les failles et les promesses non tenues.
Termine par les 10 corrections les plus utiles, dans l'ordre, et un verdict (prêt ou non, pour qui).
Ce qui est bien : une ligne, sans plus.
```

Pendant que le juge travaille, ne pas modifier les fichiers qu'il examine ; sinon le dire dans
l'avis (« le juge a vu l'état du commit <sha> »).

## 3. Consigner

1. Noter le commit jugé (`git rev-parse --short HEAD` au lancement).
2. Ajouter l'avis, daté, en tête de `docs/AVIS_DU_JUGE.md` (créer le fichier s'il manque) :
   `## <JJ/MM/AAAA> : <périmètre> (commit <sha>)`, puis le rapport du juge **tel quel**, sans en
   retirer les critiques.
3. Pour chaque point, décider : corrigé (commit), à faire plus tard (pourquoi), refusé (pourquoi).
   Écrire ces suites sous l'avis (et dans `docs/CARNET_DE_BORD.md` si le projet en tient un).
   Reporter chaque point de sécurité et chaque suggestion, avec son état, dans le registre
   `docs/SECURITE.md` s'il existe. Ne jamais présenter comme corrigé ce qui ne l'est pas.
4. Résumer à l'utilisateur : verdict, les points bloquants, ce qui est corrigé, ce qui reste, et
   les choix qui lui reviennent (ne pas trancher à sa place un point d'offre, de prix ou de design).

## 4. Après les corrections

Pour un point bloquant (sécurité, données, promesse trompeuse), relancer un juge **neuf** sur ce
seul point pour vérifier la correction, et consigner ce second avis de la même façon.
