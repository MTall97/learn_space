# Architecture

- **Le plus simple qui marche** : zéro ou très peu de dépendances ; pas d'étape de construction
  quand c'est possible (un site statique doit pouvoir s'ouvrir depuis le disque ; un Worker sans
  bundler) ; bibliothèque standard d'abord (`urllib` plutôt qu'un SDK de plus).
- **Composants remplaçables derrière une interface** : fournisseur d'IA (`Protocol` + plusieurs
  implémentations), stockage (dépôt en mémoire pour les tests + vraie base, testée aussi avec un
  substitut fidèle comme `node:sqlite` pour D1), transcription, lecture d'écran. Le choix se fait
  dans les réglages, pas dans le code.
- **Cœur testable, interface mince** : logique en fonctions pures testées ; l'interface (Tk, page
  web) appelle ces fonctions ; dans Tk, l'interface n'est touchée que depuis son fil, le long
  travail part en tâche de fond.
- **Local ou cloud, chacun son rôle** : ce qui exige la machine de l'utilisateur (Windows, son,
  écran, YouTube, GPU, comptes) tourne en local, avec des scripts portables (`pathlib`, pas de
  commande propre à Linux) ; le cloud prépare, évalue sur CPU et documente. Le dire quand le
  réseau du cloud bloque une source plutôt que deviner.
- **Données** : une source de vérité par donnée (fichier nommé dans `CLAUDE.md`), régénérable par
  un script reproductible ; caches suivis par Git quand la source disparaît (ex. historique de
  cours limité) ; données lourdes, médias et données sous droits **hors de Git** (S3, jeu de
  données privé Hugging Face) ; configuration réelle hors de Git.
- **Hébergement léger et peu coûteux** : statique ou serverless (Cloudflare Workers, D1, R2),
  copie de secours ; pages légères et hors ligne pour les connexions faibles.
- **Évolutif sans tout réécrire** : niveaux, langues (le bambara viendra), plateformes et
  fournisseurs ajoutés par des tables de configuration, pas par des `if` dispersés.
- **Propriété** : la licence et la publication sont des décisions de l'utilisateur ; un projet
  propriétaire ne reçoit jamais de licence libre ni de copie publique.
