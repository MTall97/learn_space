# Principes, options et plan de l'étude

Vérifiés le 11/12/2026 (documentation officielle consultée). Les noms de services et les prix
changent : revérifier et dater à chaque étude.

## Le schéma de base : zones et deux portes

```
Internet ── bordure (DNS, CDN, WAF, anti-DDoS) ── proxy ou répartiteur HTTPS ── appli (privée) ── base SQL (privée)
Administrateur ── porte d'identité (SSO + MFA) ─────────────────────────────── route admin de l'appli ──┘
```

- **Public** : seul le proxy est joignable (80, 443). L'appli n'écoute qu'en local (`127.0.0.1`)
  ou sur le réseau privé.
- **Admin** : sous-domaine à part (`admin.exemple.ml`) derrière une porte d'identité avec MFA ; le
  site public renvoie 404 sur les routes d'admin, **sans tenir compte de la casse** ni des `\`.
  L'appli revérifie le jeton (signature avec les clés du fournisseur, `iss`, `aud`, `exp`) et tire
  le **rôle de sa propre liste** d'admins (un jeton Google n'en contient pas) ; elle refuse ses
  routes d'admin quand l'hôte n'est pas celui de l'admin.
- **MFA** : la porte ne le vérifie pas toujours elle-même (oauth2-proxy ne le fait pas) ; il
  s'impose chez le fournisseur d'identité (voir `modeles-proxy.md`).
- **Porte en panne = admin fermé** (500 ou 502), jamais ouvert : à essayer.
- **Liste d'IP autorisées** : complément faible au Mali (CGNAT, adresses mobiles qui changent).
  Une limite de débit par IP bloque ensemble les clients d'un même opérateur : la garder large sur le
  proxy et limiter aussi par compte dans l'appli.

## Trois options, plus l'hébergement mutualisé

| | A. Serveur seul (VPS) | B. Architecture gérée | C. Sans serveur (Cloudflare Workers…) |
|---|---|---|---|
| Proxy | Nginx ou Caddy sur la machine | répartiteur de l'hébergeur | la plateforme |
| Base | PostgreSQL ou MySQL en local | base gérée en réseau privé | D1, base gérée externe |
| Admin | oauth2-proxy ou Cloudflare Tunnel + Access | ALB + Cognito (AWS), VPN (OVH) | Cloudflare Access + vérification du JWT |
| Entretien | mises à jour, sauvegardes, pare-feu à votre charge | moins de système, plus de réglages | presque rien côté système |
| Coûts fixes | un VPS | répartiteur, NAT, IPv4, base gérée : à l'heure | souvent gratuit au début |
| Pour qui | développeur seul, petit budget | trafic, disponibilité, équipe | site ou API légère |

Option C et hébergement mutualisé (O2switch, cPanel) : `plateformes.md`.

Points d'attention :
- **B** : les serveurs privés ont besoin d'une sortie pour leurs mises à jour : Public Cloud Gateway
  (OVHcloud), NAT Gateway ou points de terminaison VPC (AWS). Un VPS OVHcloud n'entre a priori pas
  dans le vRack : à vérifier sur l'offre.
- **Coûts AWS** : ALB, NAT Gateway, IPv4 publiques et Verified Access se paient à l'heure même sans
  visiteur. Verified Access affiché à 0,27 $ par application et par heure le 11/12/2026 (près de
  200 $ par mois).
- **Cloudflare (Tunnel, proxy, Access)** déchiffre tout le trafic : à annoncer dans la politique de
  confidentialité ; s'il est devant un serveur, le serveur ne doit accepter que lui
  (`modeles-proxy.md`, « Derrière Cloudflare »).

## Correspondance des couches

| Couche | OVHcloud | AWS |
|---|---|---|
| Bordure | anti-DDoS inclus, Edge Network Firewall ; CDN ou WAF externe | CloudFront, AWS WAF, Shield Standard, Route 53 |
| Répartiteur | Load Balancer OVHcloud | Application Load Balancer |
| Réseau privé | vRack, réseau privé Public Cloud | VPC, sous-réseaux privés, groupes de sécurité en chaîne |
| Sortie Internet | Public Cloud Gateway | NAT Gateway ou points de terminaison VPC |
| Appli | instances Public Cloud (VPS : option A) | ECS Fargate ou EC2 |
| Base SQL | bases gérées Public Cloud (MySQL, PostgreSQL) | RDS ou Aurora, accès public désactivé |
| Porte admin | VPN WireGuard, ou Cloudflare Access ou Tunnel | authentification OIDC de l'ALB (Cognito), Verified Access |
| Accès serveur | SSH par clé via VPN ou bastion ; secours : KVM, mode rescue | Session Manager ; secours : EC2 Serial Console |
| Secrets | KMS et Secret Manager OVHcloud (selon la région), ou fichier protégé | Secrets Manager, KMS |
| Sauvegardes | sauvegardes de la base gérée, Object Storage | sauvegardes RDS, AWS Backup, autre région |
| Journaux | Logs Data Platform | CloudTrail, CloudWatch, GuardDuty |

## Ce qui bloque chaque attaque (à reprendre dans l'étude)

| Attaque | Ce qui la bloque |
|---|---|
| Robot qui teste /admin | aucune route admin sur le site public (casse, `\`, `/api/admin`), porte d'identité |
| Mot de passe admin volé | MFA imposé chez le fournisseur, jeton signé revérifié par l'appli |
| Session admin volée | session courte (pas plus que le jeton), cookie `__Host-` SameSite |
| Force brute | limite sur /connexion, limite par compte, MFA |
| Données d'un autre client (IDOR) | contrôle de propriété à chaque requête |
| Injection SQL | requêtes paramétrées, compte SQL sans droit sur la structure |
| Injection d'en-têtes (CRLF) | jamais de valeur décodée (`$uri`) dans une redirection ou un en-tête |
| Base attaquée directement | aucune adresse publique, pare-feu |
| XSS, vol de session | cookie Secure HttpOnly SameSite, CSP stricte, échappement |
| CSRF | vérification de l'origine, jeton, SameSite |
| Faux en-tête Host | serveur par défaut qui refuse, liste d'hôtes dans l'appli |
| Fichier piégé | type et taille vérifiés, renommé, hors du dossier web |
| SSRF | liste d'adresses autorisées |
| Page d'erreur bavarde | débogage coupé, détail dans le journal seulement |
| Porte d'identité en panne | admin refusé, jamais ouvert |
| Secret dans Git ou une image | coffre, `.gitignore`, `.dockerignore`, rotation |
| Dépendance piégée | versions verrouillées avec empreintes, images à version fixe, Dependabot |
| Faille connue | mises à jour automatiques |
| Rançongiciel | sauvegardes chiffrées hors du serveur, clé d'envoi sans droit de suppression, restauration testée |
| Attaque sans trace | journal des actions admin, alertes |
| DDoS | anti-DDoS et CDN |

Mots de passe des utilisateurs (minimum OWASP) : Argon2id 19 Mio et 2 passes, ou bcrypt coût 10,
ou PBKDF2-SHA256 600 000 itérations. Cloudflare Workers refuse PBKDF2 au-delà de 100 000
itérations : y garder 100 000 et l'écrire dans `docs/LIMITES.md` (règle commune avec
`exigences/references/securite.md`).

## Données personnelles, journaux et transferts

- **Loi malienne** n° 2013-015 du 21 mai 2013 sur les données à caractère personnel et son
  autorité, l'APDP : déclaration ou autorisation selon le traitement, registre des traitements,
  durées de conservation, information des personnes. Les **transferts hors du Mali** (OVHcloud en
  France, aucune région AWS au Mali, Cloudflare partout) sont à annoncer et à vérifier avec
  l'APDP. Démarches et conditions exactes : à vérifier, dater et faire valider par l'utilisateur.
- Renvoyer aux règles de `exigences/references/securite.md` (minimisation, durée de conservation).
- **Journaux** : le moins possible. Le journal d'accès par défaut de Nginx écrit l'IP et l'adresse
  complète (codes de connexion compris) : format `discret` de `modeles-proxy.md`, et
  `request_logging = false` pour oauth2-proxy. Durée de conservation des journaux écrite (logrotate,
  journald) et annoncée. Si le projet promet « pas d'IP », vérifier **tous** les journaux : proxy,
  porte d'identité, appli, `error.log`, CDN.

## Exploiter dans la durée

- **Mise à jour de l'appli** : le code arrive par Git (dépôt cloné en lecture seule, clé de
  déploiement sans droit d'écriture) ou par une image construite en CI ; chaque version est
  étiquetée. **Retour arrière** : revenir à l'étiquette précédente, et restaurer la base si une
  migration l'a changée (sauvegarde juste avant chaque migration).
- **Migrations** : lancées avec le compte « migration », jamais par l'appli au démarrage.
- **Rotation des secrets** : mot de passe SQL, `cookie_secret`, secret OAuth, clés d'API ; tout
  de suite quand une personne part (retirer aussi sa clé SSH et son adresse de la liste des admins).
- **Plan de reprise** : perte de données acceptable (une nuit avec une sauvegarde quotidienne) et
  durée d'arrêt acceptable, écrites ; snapshot du VPS chez l'hébergeur ; reconstruction essayée une
  fois à partir des fichiers de `deploiement/` et d'une sauvegarde.
- **Mises à jour hors apt** : images Docker à version fixe (relire chaque mois), binaire
  oauth2-proxy (somme vérifiée), dépendances de l'appli (Dependabot ou équivalent).
- **Alertes** : disque presque plein, certificat qui expire, site injoignable (sonde externe),
  sauvegarde qui échoue (`systemctl --failed`), connexions admin inhabituelles.
- **Autres piles** : MySQL ou MariaDB (mêmes trois comptes, `bind-address = 127.0.0.1`,
  `mysqldump --single-transaction`) ; SQLite (fichier hors du dossier web, sauvegarde par
  `sqlite3 base.db ".backup …"`, jamais une copie du fichier en cours d'écriture) ; Node
  (`node server.js` sous systemd, même durcissement) ; PHP-FPM (pool sous son propre utilisateur).
  Non testés ici : les essayer comme le reste avant de les écrire dans `deploiement/`.

## Plan de `docs/DEPLOIEMENT.md`

1. **Ce qui est déployé** : composants, routes publiques et d'admin (renvoi à `DROITS_ET_ACCES.md`),
   données personnelles, secrets ; déploiement déjà en place (fichiers existants, CI qui publie).
2. **Options étudiées** : tableau A / B / C (et mutualisé) pour ce projet, coûts vérifiés (date),
   risques.
3. **Choix de l'utilisateur** (date) et raisons ; ce qui est écarté.
4. **Schéma** de l'option retenue (Mermaid), avec les ports ouverts et fermés.
5. **Configurations** : liste des fichiers de `deploiement/`, avec pour chacun l'outil et la version
   qui l'ont testé, et ce qui n'a pas pu l'être.
6. **Qui fait quoi** : ce que l'agent a préparé, ce que l'utilisateur tape, sur quelle machine.
7. **Mise en ligne, dans l'ordre** (ci-dessous) avec l'état de chaque étape.
8. **Données personnelles et journaux** : ce qui est gardé, combien de temps, où (pays).
9. **Secours** : s'enfermer dehors, restaurer une sauvegarde, couper l'admin, revenir à la
   version précédente.
10. **Entretien mensuel**.

## Mise en ligne, dans l'ordre

1. **Option choisie** par l'utilisateur (après l'étude).
2. **Comptes** : chez l'hébergeur et chez le registraire du domaine, MFA, un utilisateur nominatif
   par personne, pas de clé d'API sur le compte principal.
3. **Domaine et DNS** : enregistrements A et AAAA vers le serveur (ou tunnel), enregistrement CAA
   (`letsencrypt.org`), verrou de transfert. Rien d'autre ne marche avant (certificat).
4. **Serveur de test** d'abord (petit VPS jetable ou conteneurs), toutes les étapes suivantes
   déroulées dessus, puis le serveur réel.
5. **Serveur** : compte personnel avec sudo, clé SSH testée, puis SSH durci, puis pare-feu, chaque
   fois avec une 2e session ouverte.
6. **Secrets** tirés sur le serveur par l'utilisateur (`openssl rand`), dans des fichiers protégés,
   hors de Git, des images et des journaux.
7. **Base** et ses trois comptes, sans adresse publique.
8. **Appli** sous son propre utilisateur, à l'écoute en local, débogage coupé ; migrations avec
   « migration ».
9. **Proxy** en HTTP, certificat, puis HTTPS avec les en-têtes de sécurité et le journal discret.
10. **Porte admin** avec MFA imposé, vérification du jeton et du rôle dans l'appli, essai avec la
    porte arrêtée.
11. **Sauvegardes** chiffrées hors du serveur et restauration testée.
12. **Journaux et alertes**.
13. **Test d'intrusion** sur une copie (skill `pentest`), corrections, puis **ouverture au public**.

## Entretien mensuel

Mises à jour appliquées (système, images, dépendances, oauth2-proxy) ; restauration d'essai ; revue
des comptes admin et des clés SSH ; lecture du journal des actions admin et des refus ;
`certbot renew --dry-run` ; plages d'adresses de Cloudflare revues si le serveur ne les accepte
qu'elles.
