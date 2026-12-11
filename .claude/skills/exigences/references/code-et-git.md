# Code, tests, documentation, Git

## Code
- **En français** : noms de fonctions, variables, commentaires, messages, documentation (sauf
  noms imposés par une bibliothèque ou un format).
- Commentaires courts qui disent **pourquoi**, pas ce que fait la ligne.
- Petites fonctions, pas d'abstraction prématurée, pas de code mort ; erreurs traduites en
  phrases claires pour l'utilisateur.
- Jamais de nom de modèle d'IA ni d'identifiant interne dans les commits, PR ou textes publiés.

## Tests
- Chaque fonction ajoutée a ses tests ; le réseau et les services payants sont remplacés par des
  faux (client factice, faux serveur HTTP), et ce qui n'a été testé qu'avec un faux est écrit
  dans `docs/LIMITES.md`.
- Lancer **tous** les tests du projet avant chaque commit (la commande est dans `CLAUDE.md`) ; la
  CI les relance. Ne jamais sauter, désactiver ou affaiblir un test pour passer.
- Tests de confidentialité quand le projet l'exige (aucune donnée réelle dans les fichiers suivis).
- Interface : tests sous écran virtuel, plus captures regardées.

## Documentation
- `README.md` : pour l'utilisateur, pas à pas, mots simples.
- `CLAUDE.md` : contexte et règles pour les agents ; le tenir à jour quand une règle change.
- `docs/LIMITES.md` : ce qui n'est pas vérifié, daté ; jamais enjolivé.
- `docs/CARNET_DE_BORD.md` : chaque décision (quoi, pourquoi, comment, écarté, qui décide, vérifié),
  et une section « Difficultés, réflexions et solutions » : ce qui a bloqué, ce qu'on a compris, ce
  qui a été fait, la leçon à retenir.
- Cahier des charges (`references/cahier-des-charges*.md` du skill `exigences`) : les demandes de
  l'utilisateur, datées, avec leur état.
- `docs/architecture/` (carte du code générée, fonctionnement, classes, cas d'utilisation, droits et
  accès) et `docs/SECURITE.md` : voir `documentation.md`. Relancer `scripts/cartographier.py` avant
  un commit qui ajoute, renomme ou supprime des fonctions.
- `docs/AVIS_DU_JUGE.md` : avis du juge tels quels, datés, et suites données.

## Git
- Travailler sur la branche indiquée pour la session ; commits en français, qui disent pourquoi.
- Pas de PR sans demande ; ne jamais fusionner, réécrire l'historique d'autrui, forcer un push
  ou purger un historique sans accord explicite.
- Rien de secret, de lourd ou de soumis à des droits dans un commit (vérifier `git status` et le
  diff avant).
