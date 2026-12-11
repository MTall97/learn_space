---
name: deploiement
description: Étude puis mise en place d'un déploiement sécurisé d'une application de l'utilisateur (site, API, base SQL, panneau d'administration) chez OVHcloud, AWS, sur un VPS, avec Docker ou Cloudflare ; configurations testées pour de vrai (proxy, porte d'identité avec MFA, pare-feu, SSH, systemd, Docker, comptes SQL), jugées puis consignées dans docs/DEPLOIEMENT.md et deploiement/. À utiliser quand l'utilisateur dit « déployer », « mettre en ligne », « héberger », « publier l'application », « serveur », « OVH », « AWS », « VPS », « Docker », « proxy », « sécuriser le panneau admin », ou avant une mise en production. Argument facultatif : le périmètre (ex. « plateforme », « administration », « base de données »).
---

# Déploiement sécurisé

Le skill `exigences` dit **comment construire** ; celui-ci dit **comment mettre en ligne**. Les
deux se chargent ensemble : les règles de sécurité de `exigences/references/securite.md` valent
aussi ici. Le `CLAUDE.md` du projet **prime** (hébergeur déjà choisi, adresses, données interdites).

Un déploiement est une **étude** avant d'être une configuration : on part de l'application réelle
(ses routes, ses rôles, ses données), on compare des options, l'utilisateur choisit, puis on écrit
des configurations **lancées et testées**, jugées par une instance indépendante.

## Règles qui ne se discutent pas

- **Deux portes séparées** : le public entre par l'appli ; l'administration passe par une porte
  d'identité avec MFA (proxy d'identité, Cloudflare Access ou VPN), puis **l'appli revérifie** le
  jeton signé (signature, émetteur, audience, expiration, rôle). Cacher ou renommer `/admin` n'est
  pas une protection ; une liste d'adresses IP non plus (CGNAT des opérateurs mobiles au Mali).
- **La base de données n'a aucune adresse publique** ni port ouvert ; l'appli s'y connecte avec un
  compte qui ne peut ni supprimer ni modifier les tables (trois comptes : migration, appli, lecture).
- **Un seul point d'entrée** (proxy ou répartiteur, ports 80 et 443) ; l'appli écoute en local ou
  sur le réseau privé.
- **Aucun secret** dans Git, une image Docker, un journal, une capture ou la conversation : fichiers
  protégés, coffre de l'hébergeur ou formulaire sécurisé. Exemples avec des valeurs inventées.
- **Sauvegardes chiffrées hors du serveur et restauration testée** avant d'annoncer la mise en ligne.
- **Ne jamais tester ni modifier la production** sans l'accord écrit de l'utilisateur (adresse,
  fenêtre, actions permises). Pas de connexion à son compte d'hébergeur ni à son serveur sans qu'il
  le demande. Les essais se font en local ou dans des conteneurs.
- **Ne rien présenter comme testé qui ne l'a pas été** : chaque configuration dit avec quel outil
  et quelle version elle a été lancée, et ce qui n'a pas pu l'être.
- **Les choix lui reviennent** : hébergeur, budget, option d'architecture, fournisseur d'identité,
  nom de domaine. Les proposer avec une recommandation, jamais trancher à sa place.

## Méthode

1. **Comprendre l'application** : `CLAUDE.md`, `README`, `docs/architecture/` (surtout
   `DROITS_ET_ACCES.md` : routes publiques et d'administration, rôles), `docs/SECURITE.md`,
   `docs/LIMITES.md`. Relever : langage et serveur d'appli, base de données, routes admin, fichiers
   reçus, données personnelles, secrets, tâches planifiées, besoins hors ligne, hébergement actuel.
2. **Poser les questions** qui lui reviennent (outil de questions, options et recommandation) :
   hébergeur, budget mensuel, qui administre et depuis où (téléphone, PC), fournisseur d'identité,
   domaine, données à garder au Mali ou non.
3. **Étudier les options** avec `references/principes.md` : serveur seul (A), architecture gérée
   (B), plateforme sans serveur comme Cloudflare Workers (C). Pour chacune : schéma, risques,
   charge d'entretien, **ordre de grandeur des coûts fixes** vérifié sur la page officielle des prix
   (date notée). Vérifier chaque nom de service sur la documentation officielle (date notée) ;
   sinon écrire « à vérifier ».
4. **Écrire l'étude** dans `docs/DEPLOIEMENT.md` (plan dans `references/principes.md`) et les
   configurations dans `deploiement/` à la racine du projet (proxy, service, compose, SQL, fichiers
   `*.exemple` pour les secrets), séparées du code de l'appli. Partir des modèles testés :
   `references/modeles-proxy.md` (Nginx, Caddy, oauth2-proxy, Cloudflare Tunnel) et
   `references/modeles-serveur.md` (préparation Linux, systemd, comptes SQL, Docker).
5. **Tester pour de vrai** avant de dire « fait » : `references/verification.md`. Chaque fichier
   passe par son outil (`nginx -t`, `caddy validate`, `docker compose config`, `systemd-analyze`,
   `sshd -T`, PostgreSQL sur un dossier temporaire) puis est **lancé** avec une fausse appli ; la porte
   d'identité est essayée **dans un vrai navigateur** avec le vrai oauth2-proxy et un faux
   fournisseur (`scripts/`). curl ne voit pas les blocages de CSP.
6. **Faire juger** (skill `juge`) avec la grille `references/grille-juge.md` et
   `juge/references/securite-owasp-csp.md` ; après correction d'un point bloquant, un **juge neuf**
   sur ce seul point. Avant la vraie mise en ligne : skill `pentest` sur une copie en conteneurs.
7. **Consigner** : `docs/DEPLOIEMENT.md` (choix, configurations, ce qui est testé ou non),
   `docs/SECURITE.md` (une ligne par élément), `docs/AVIS_DU_JUGE.md`, `docs/CARNET_DE_BORD.md`,
   `docs/LIMITES.md`, et la demande dans le cahier des charges du skill `exigences`.
8. **Mise en ligne** seulement avec son accord explicite, en suivant la liste « Mise en ligne, dans
   l'ordre » de `references/principes.md`, puis l'entretien mensuel.
9. **Rendre compte** en français, court : option recommandée et pourquoi, ce qui est testé et avec
   quoi, ce qui ne l'est pas, les décisions qui lui reviennent.

## Ce que les juges ont déjà trouvé (11/12/2026)

À vérifier à chaque nouveau déploiement ; détail et preuves dans `references/avis-du-juge.md`.

- Bloc à copier qui n'ouvre SSH que par un VPN pas encore installé : on s'enferme dehors.
- Lignes d'un fichier montrées sans la commande qui les écrit : le réglage n'est jamais appliqué.
- `PermitRootLogin no` sur un serveur livré avec root seulement, sans compte sudo créé avant.
- Fichier `sshd_config.d` lu après `50-cloud-init.conf` : la première valeur l'emporte.
- `ufw enable` pose une question sous SSH : `--force` puis `ufw status verbose`.
- CSP `form-action 'self'` qui bloque le bouton de connexion d'oauth2-proxy : envoyer directement
  vers `/oauth2/start` (vu seulement dans un navigateur).
- `/ADMIN`, `/api/admin`, `/\admin` qui contournent un blocage de `/admin` sensible à la casse.
- `include proxy_params` qui laisse passer un faux `X-Forwarded-For` ; serveur par défaut absent
  (faux en-tête `Host`).
- Certificat demandé après une configuration qui le suppose déjà présent.
- Docker : port publié qui passe à travers ufw ; secret copié dans l'image sans `.dockerignore` ;
  fichier monté illisible par l'utilisateur du conteneur ; appli connectée en superutilisateur.
- Serveurs privés sans passerelle de sortie (NAT) ; coûts fixes horaires oubliés (AWS).
