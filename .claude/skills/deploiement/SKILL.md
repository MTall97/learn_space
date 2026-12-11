---
name: deploiement
description: Étude puis mise en place d'un déploiement sécurisé d'une application de l'utilisateur (site, API, base SQL, panneau d'administration) sur un VPS, chez OVHcloud ou AWS, avec Docker, sur Cloudflare Workers ou un hébergement mutualisé (O2switch, cPanel) ; configurations testées pour de vrai (proxy, porte d'identité avec MFA, pare-feu, SSH, systemd, Docker, comptes SQL, sauvegardes chiffrées), jugées puis consignées dans docs/DEPLOIEMENT.md et deploiement/. À utiliser quand l'utilisateur dit « déployer », « mettre en ligne », « mise en production », « héberger », « hébergeur », « publier l'application », « VPS », « OVH », « AWS », « Cloudflare », « Workers », « wrangler », « O2switch », « cPanel », « nom de domaine », « HTTPS », « certificat », « sauvegarde du serveur », « reverse proxy », « sécuriser le panneau admin ». Pas pour un serveur local de développement. Argument facultatif : le périmètre (ex. « plateforme », « administration », « base de données »).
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
  jeton signé (signature, émetteur, audience, expiration) et tire le rôle de sa propre liste.
  Cacher ou renommer `/admin` n'est pas une protection ; une liste d'adresses IP non plus (CGNAT
  des opérateurs mobiles au Mali).
- **La base de données n'a aucune adresse publique** ni port ouvert ; l'appli s'y connecte avec un
  compte qui ne peut ni supprimer ni modifier les tables (trois comptes : migration, appli, lecture).
- **Un seul point d'entrée** (proxy ou répartiteur, ports 80 et 443) ; l'appli écoute en local ou
  sur le réseau privé.
- **Aucun secret** dans Git, une image Docker, un journal, une capture ou la conversation : l'agent
  ne lit ni n'affiche jamais un secret (pas de `cat`, `test -r` pour vérifier sa présence) ; les
  secrets sont tirés et collés par l'utilisateur, sur le serveur. Exemples avec des valeurs inventées.
- **Sauvegardes chiffrées hors du serveur et restauration testée** avant d'annoncer la mise en ligne.
- **Données personnelles** : journaux réduits (pas d'IP ni d'adresse complète sans raison), durées
  écrites, transferts hors du Mali annoncés (loi n° 2013-015, APDP ; `references/principes.md`).
- **Ne rien présenter comme testé qui ne l'a pas été** : chaque configuration dit avec quel outil
  et quelle version elle a été lancée, et ce qui n'a pas pu l'être.
- **Les choix lui reviennent** : hébergeur, budget, option d'architecture, fournisseur d'identité,
  nom de domaine. Les proposer avec une recommandation, jamais trancher à sa place.

## Qui fait quoi

- **L'agent prépare et teste en local** : étude, fichiers de `deploiement/`, essais en conteneurs
  ou dans un dossier temporaire. Il ne se connecte à aucun serveur, compte d'hébergeur, DNS ou
  tableau de bord, et ne lance aucune commande sur la production, **sans l'accord écrit de
  l'utilisateur** pour cette action précise (adresse, fenêtre, ce qui est permis).
- **L'utilisateur tape les commandes sur le serveur**, à partir de `docs/DEPLOIEMENT.md` ; il
  tire et colle les secrets lui-même.
- **Actions irréversibles** confirmées une par une, même avec un accord général : `ufw enable`,
  `systemctl reload ssh`, `docker compose down -v`, `DROP`, changement de DNS, suppression de
  sauvegardes, effacement d'un historique Git.
- **Avant tout push** : vérifier qu'il ne déploie rien par surprise (`.github/workflows/`,
  `wrangler.*`, intégration Git de Cloudflare ou de l'hébergeur, branches qui publient) ; si oui,
  le dire à l'utilisateur et attendre son accord. Vérifier aussi qu'aucun secret ni réglage de
  défense d'un produit n'entre dans un **dépôt public** (`gh api repos/<propriétaire>/<dépôt>`,
  champ `private`).

## Méthode

1. **Comprendre l'application** : `CLAUDE.md`, `README`, `docs/architecture/` (surtout
   `DROITS_ET_ACCES.md` : routes publiques et d'administration, rôles), `docs/SECURITE.md`,
   `docs/LIMITES.md` ; s'ils manquent, les écrire d'abord (skill `exigences`,
   `references/documentation.md`) ou noter leur absence dans l'étude. Lire aussi le **déploiement
   déjà en place** (`docs/DEPLOIEMENT*.md`, workflows, `wrangler.*`) pour le compléter, pas le
   doubler. Relever : langage et serveur d'appli, base de données, routes admin, fichiers reçus,
   données personnelles, secrets, tâches planifiées, besoins hors ligne, hébergement actuel.
2. **Poser les questions** qui lui reviennent (outil de questions, options et recommandation) :
   hébergeur, budget mensuel, qui administre et depuis où (téléphone, PC), fournisseur d'identité,
   domaine, données à garder au Mali ou non.
3. **Étudier les options** avec `references/principes.md` : serveur seul (A), architecture gérée
   (B), plateforme sans serveur comme Cloudflare Workers (C) et hébergement mutualisé
   (`references/plateformes.md`). Pour chacune : schéma, risques, charge d'entretien, **ordre de
   grandeur des coûts fixes** vérifié sur la page officielle des prix (date notée). Vérifier chaque
   nom de service sur la documentation officielle (date notée) ; sinon écrire « à vérifier ».
4. **Écrire l'étude** dans `docs/DEPLOIEMENT.md` (plan dans `references/principes.md`) et les
   configurations dans `deploiement/` à la racine du projet (proxy, service, compose, SQL,
   sauvegarde, fichiers `*.exemple` pour les secrets, `.gitignore` de `modeles-serveur.md`),
   séparées du code de l'appli. Chaque fichier vient avec **la commande qui l'écrit** sur le
   serveur. Partir des modèles testés : `references/modeles-proxy.md` (Nginx, Caddy, oauth2-proxy,
   Cloudflare Tunnel) et `references/modeles-serveur.md` (Linux, systemd, comptes SQL, sauvegardes,
   Docker).
5. **Tester pour de vrai** avant de dire « fait » : `references/verification.md`. Chaque fichier
   passe par son outil (`nginx -t`, `caddy validate`, `docker compose config`, `systemd-analyze`,
   `sshd -T`, PostgreSQL sur un dossier temporaire) puis est **lancé** avec une fausse appli ; la porte
   d'identité est essayée **dans un vrai navigateur** avec le vrai oauth2-proxy et un faux
   fournisseur (`scripts/`), expiration comprise. curl ne voit pas les blocages de CSP.
6. **Faire juger** (skill `juge`) avec la grille `references/grille-juge.md` et
   `juge/references/securite-owasp-csp.md` ; après correction d'un point bloquant, un **juge neuf**
   sur ce seul point. Avant l'ouverture au public : skill `pentest` sur une copie en conteneurs.
7. **Consigner** : `docs/DEPLOIEMENT.md` (choix, configurations, ce qui est testé ou non),
   `docs/SECURITE.md` (une ligne par élément), `docs/AVIS_DU_JUGE.md`, `docs/CARNET_DE_BORD.md`,
   `docs/LIMITES.md`, et la demande dans le cahier des charges du skill `exigences`.
8. **Mise en ligne** par l'utilisateur, avec son accord explicite, en suivant la liste « Mise en
   ligne, dans l'ordre » de `references/principes.md` (serveur de test d'abord), puis l'entretien
   mensuel.
9. **Rendre compte** en français, court : option recommandée et pourquoi, ce qui est testé et avec
   quoi, ce qui ne l'est pas, les décisions qui lui reviennent.

## Ce que les juges ont déjà trouvé (11/12/2026)

À vérifier à chaque nouveau déploiement ; historique dans `references/avis-du-juge.md`.

- Bloc à copier qui n'ouvre SSH que par un VPN pas encore installé : on s'enferme dehors.
- Lignes d'un fichier montrées sans la commande qui les écrit : le réglage n'est jamais appliqué.
- `PermitRootLogin no` sur un serveur livré avec root seulement, sans compte sudo créé avant ;
  `ssh-copy-id` sur AWS, où le mot de passe est coupé.
- Fichier `sshd_config.d` lu après `50-cloud-init.conf` : la première valeur l'emporte.
- `ufw enable` pose une question sous SSH : `--force` puis `ufw status verbose`.
- CSP `form-action 'self'` qui bloque le bouton de connexion d'oauth2-proxy : envoyer directement
  vers `/oauth2/start` (vu seulement dans un navigateur).
- `return 302 …?rd=$uri` : `$uri` est décodé, `%0d%0a` injecte des en-têtes ; `$request_uri`.
- Session de 7 jours (défaut d'oauth2-proxy) pour un jeton d'1 h : oauth2-proxy transmet un jeton
  expiré ; une durée fixe ne suffit pas (chaque fournisseur a la sienne) : mesurer, et reconnecter
  quand l'appli répond 401 ; MFA « exigé » sans moyen de l'imposer.
- `rd=$request_uri` : paramètres perdus après le premier `&` ; serveur par défaut en 443 qui
  sert des fichiers quand le nom TLS est connu mais le `Host` inconnu (`return 444`).
- `/ADMIN`, `/api/admin`, `/\admin` qui contournent un blocage de `/admin` sensible à la casse,
  sous Nginx comme sous Caddy.
- `include proxy_params` qui laisse passer un faux `X-Forwarded-For` ; serveur par défaut absent
  (faux en-tête `Host`) ; journal par défaut qui garde IP et codes de connexion.
- Certificat demandé après une configuration qui le suppose déjà présent, ou avant le DNS.
- Docker : port publié qui passe à travers ufw ; secret copié dans l'image sans `.dockerignore` ;
  fichier monté illisible par l'utilisateur du conteneur ; appli ou « migration » en
  superutilisateur ; contexte de construction faux ; `cat` d'un secret pour « vérifier ».
- Sauvegarde avec un compte qui n'a pas les droits (`lecture`), ou jamais restaurée.
- Serveurs privés sans passerelle de sortie (NAT) ; coûts fixes horaires oubliés (AWS).
- Réglages de défense d'un produit réel recopiés dans un avis poussé sur un dépôt public.
