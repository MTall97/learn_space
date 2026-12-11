# Avis des juges sur le guide de déploiement (11/12/2026)

Ces avis portent sur la page « Publier une appli sécurisée » (artifact de l'utilisateur), d'où
viennent les modèles de ce skill. Textes des juges tels quels, puis les suites données. Les chemins
`/tmp/...` cités étaient des dossiers d'essai temporaires.

Avis du juge indépendant, reçu le 11/12/2026, sur la page « Publier une appli sécurisée » (version 2 publiée, fichier md5 93e7f719d6f3982f7920efbe50a91fe1). Texte tel quel.

# Avis du juge : page « Publier une appli sécurisée » (11/12/2026)

Fichier jugé : `/tmp/claude-0/s/960914872333/scratchpad/publier_appli_securisee.html` (524 lignes). Mes preuves, captures et scripts sont dans `/tmp/claude-0/s/960914872333/scratchpad/juge_page/`.

**Outils utilisés :**
- **Nginx 1.24.0** (paquet Ubuntu 24.04, extrait en local) : lancé pour de vrai avec un faux backend sur 127.0.0.1:8000, puis testé avec curl.
- **Caddy 2.8.4** (binaire officiel) : `validate`, `adapt`, puis lancé avec un faux oauth2-proxy.
- **`docker compose config`** : le démon Docker est absent, donc aucun conteneur n'a été lancé.
- **`systemd-analyze verify` et `security`**.
- **ufw** : les commandes ont été analysées par le parseur de ufw lui-même.
- **PyYAML** pour le fichier cloudflared.
- **Playwright** (1280 px, 720 px, 320 px, iPhone 13, Pixel 5, mode sombre) et **axe-core 4.10.2**.
- **Documentation officielle** de Caddy, oauth2-proxy, Docker, Cloudflare et AWS (prix).

**Ce que je n'ai pas pu tester :**
- **`sshd -T`** : il faut l'utilisateur système `sshd`, que je n'ai pas créé. J'ai conclu à partir de la page de manuel du paquet et du code de cloud-init.
- **Le démarrage réel des conteneurs**, faute de démon Docker.
- **`cloudflared`** : il n'est pas installé.

Incident : j'ai créé par erreur un dossier vide `/run/sshd`, puis je l'ai supprimé aussitôt. Rien d'autre n'a été touché hors de `juge_page/`.

---

## 1. Exactitude technique des configurations

### Nginx (l. 213-250)

**[Important] `http2 on;` échoue sur Ubuntu 24.04 LTS.**
- Preuve : `nginx -t` donne `unknown directive "http2" in site.conf:11`.
- La variante `listen 443 ssl http2;` passe (`syntax is ok`).
- La note de la l. 256 le dit, mais le bloc à copier est celui qui échoue sur la distribution la plus courante.
- Correction : mettre la variante compatible dans le bloc et `http2 on;` en note, ou demander d'abord `nginx -v`.

**[Important] Impossible d'obtenir le certificat dans l'ordre donné.**
- La configuration pointe vers `/etc/letsencrypt/live/...` avant que certbot ait tourné.
- Preuve : `nginx -t` donne `cannot load certificate ".../fullchain.pem" ... No such file`.
- Or `certbot --nginx` commence par lancer `nginx -t` : il échoue donc aussi.
- Correction : d'abord un bloc port 80 seul, puis `certbot --nginx -d exemple.ml`, puis le bloc 443 complet. Ou utiliser `certbot certonly --nginx` avant.

**[Important] Le commentaire « le visiteur ne peut pas s'inventer une IP » (l. 246) est faux pour `/api/commande`.**
- Cette route fait `include proxy_params`, qui contient `X-Forwarded-For $proxy_add_x_forwarded_for` et `Host $http_host`.
- Preuve : avec `-H "X-Forwarded-For: 6.6.6.6"`, l'appli reçoit `"xff": "6.6.6.6, 127.0.0.1"` et `"host": "exemple.ml:18443"`.
- Sur `/`, l'en-tête est bien remplacé (`127.0.0.1`).
- Correction : répéter les quatre `proxy_set_header` explicites dans chaque `location`, ou les mettre au niveau `server`, sans `proxy_params`.

**[Important] Le blocage de `/admin` se contourne par la casse.**
- Preuve : `/ADMIN` et `/Admin/` donnent 200 et sont transmis à l'appli. `/administration`, `//admin`, `/%61dmin` et `/admin/../admin` donnent bien 404.
- Express (réglage par défaut) et ASP.NET routent sans tenir compte de la casse : le panneau devient joignable sur le domaine public.
- Une API d'admin du type `/api/admin` n'est pas couverte non plus. C'est justement le chemin qu'utilise Doxa.
- Correction : `location ~* ^/(api/)?admin` ; surtout, faire refuser par l'appli toute route admin quand l'hôte n'est pas `admin.exemple.ml` ou que le jeton manque.

**[Important] Le bloc 443 est le serveur par défaut.**
- Il n'y a pas de `default_server` qui refuse les autres noms.
- Preuve : `Host: evil.com` arrive tel quel à l'appli (`"host": "evil.com"`). Cela permet d'empoisonner les liens de réinitialisation de mot de passe.
- Correction : un bloc `server { listen 443 ssl default_server; ssl_reject_handshake on; }` (Nginx 1.19.4 ou plus) et `return 444` sur le port 80, plus une liste d'hôtes autorisés dans l'appli.

**[Important] La promesse « l'admin passe par admin.exemple.ml, derrière la porte MFA » (l. 234) n'est pas tenue dans l'onglet Nginx.**
- Aucun bloc `server` pour `admin.exemple.ml`, aucun `auth_request`.
- Correction : ajouter le bloc avec `auth_request /oauth2/auth` et une `location /oauth2/` vers oauth2-proxy, ou renvoyer vers l'onglet Tunnel.

**[Mineur] `server_tokens off` n'est que dans le bloc 443.**
- Preuve : le port 80 répond `Server: nginx/1.24.0 (Ubuntu)`.
- Correction : le mettre dans `http {}` (`conf.d/securite.conf`).

**[Mineur] La limite renvoie 503 au lieu de 429.**
- Preuve : `200 200 200 200 503 503…`.
- Correction : ajouter `limit_req_status 429;`.

**[Important] Pas de limite sur la connexion.**
- `/login` n'est pas limité (preuve : 9 réponses 200 de suite), alors que le tableau des attaques promet « limite de requêtes » contre la force brute.

**[Important, contexte malien] La limite par IP pénalise les clients sous CGNAT.**
- `rate=10r/m` par IP : sous CGNAT, que la page invoque elle-même (l. 134), des dizaines de clients d'Orange ou de Moov partagent l'IP et se bloquent entre eux.
- Derrière Cloudflare, sans `set_real_ip_from`/`real_ip_header`, toutes les requêtes portent l'IP de Cloudflare.
- Il faut le dire et proposer une limite par compte ou par session dans l'appli.

**Héritage des `add_header` : correct.** Aucune `location` ne redéfinit `add_header`, et les en-têtes sont présents sur les réponses 200, 404 et 503 (testé).

### Caddy (l. 263-284)

**Syntaxe :** `caddy validate` répond `Valid configuration`, avec seulement un avertissement de format.

**Bon point :** `/admin*` est insensible à la casse. Preuve : `/ADMIN` et `/Admin/x` donnent 404, ce que confirme la doc officielle des matchers (« exact but case-insensitive »).

**[Bloquant pour l'admin] La porte oauth2-proxy ne laisse jamais personne se connecter.**
- Telle qu'écrite, `admin.exemple.ml` sans session renvoie un 401 nu, sans redirection vers la connexion.
- `/oauth2/callback` est lui aussi soumis à `forward_auth`, donc renvoie 401 (testé).
- La doc oauth2-proxy pour Caddy exige :
  - `handle /oauth2/* { reverse_proxy 127.0.0.1:4180 }` ;
  - dans `forward_auth`, `@error status 401` avec `handle_response @error { redir * /oauth2/sign_in?rd={scheme}://{host}{uri} }` ;
  - `copy_headers` pour transmettre l'identité ;
  - l'option `--reverse-proxy=true` d'oauth2-proxy.

**[Important] Aucun en-tête de sécurité sur `admin.exemple.ml`.**
- Pas de HSTS, de CSP ni de `nosniff` sur l'hôte le plus sensible.
- Preuve : la réponse ne contient que `server: Caddy` et l'en-tête `server` de l'amont.
- Correction : un bloc nommé `(entetes)` importé dans les deux sites.

**[Important] « L'appli revérifie quand même l'utilisateur » (l. 291) n'est pas expliqué.**
- La page ne dit pas avec quoi : il n'y a pas de `copy_headers` et pas de jeton signé transmis.
- Avec oauth2-proxy, il faut `--set-authorization-header` ou `--pass-access-token`, et vérifier la signature dans l'appli.

**[Mineur] Le module `rate_limit` (l. 290) est un module tiers** (`mholt/caddy-ratelimit`). Il faut reconstruire Caddy avec `xcaddy` ; il n'est pas dans le paquet officiel.

### Cloudflare Tunnel (l. 297-312)

**Syntaxe :** le YAML est valide (PyYAML).

**[Important] Le chemin du fichier d'identifiants ne correspond pas.**
- `tunnel create` écrit les identifiants dans `~/.cloudflared/<ID>.json`.
- La configuration attend `/etc/cloudflared/<ID>.json`, et aucune étape ne copie le fichier.
- La doc Cloudflare signale aussi que sous `sudo`, `$HOME` vaut `/root`.
- Correction : ajouter `sudo mkdir -p /etc/cloudflared && sudo cp ~/.cloudflared/<ID>.json /etc/cloudflared/`, ou utiliser un tunnel géré depuis le tableau de bord (`cloudflared service install <jeton>`).

**[Important] `/admin` n'est pas bloqué sur `exemple.ml`.**
- Les deux noms mènent à la même appli, contrairement aux onglets Nginx et Caddy.
- Correction : ajouter une règle d'entrée `path: ^/(api/)?admin` vers `http_status:404` pour `exemple.ml`.

**[Important] « L'appli vérifie l'en-tête `Cf-Access-Jwt-Assertion` » (l. 317) est trop vague.**
- Il faut vérifier la signature avec les clés `https://<équipe>.cloudflareaccess.com/cdn-cgi/access/certs`, l'audience (AUD), l'émetteur et l'expiration.
- Vérifier seulement que l'en-tête est présent est un contrôle d'accès défaillant (A01).

### Linux, SSH, pare-feu, systemd (l. 335-378)

**[Important, risque de mauvaise sécurité silencieuse] `durcir.conf` peut être ignoré.**
- Preuves :
  - `sshd_config(5)`, ligne 51 de la page de manuel : « the first obtained value will be used » ; `Include` est traité dans l'ordre lexical.
  - cloud-init 26.2 (`ssh_util.py`, l. 565) écrit `sshd_config.d/50-cloud-init.conf`, qui contient `PasswordAuthentication yes` quand l'image active le mot de passe (cas des VPS livrés avec un mot de passe par e-mail).
- `durcir.conf` est lu après `50-cloud-init.conf` (« d » vient après « 5 ») : `PasswordAuthentication no` est alors ignoré, et `sshd -t` ne dit rien.
- Correction : nommer le fichier `00-durcir.conf`, puis vérifier avec `sudo sshd -T | grep -iE 'passwordauth|permitroot'`.

**[Bloquant pour un débutant qui copie le bloc] Le pare-feu peut l'enfermer dehors.**
- Le bloc n'autorise SSH que sur `wg0`, alors que la page n'explique nulle part comment installer WireGuard.
- La parade (`ufw allow 22/tcp`) est en note à côté (l. 380), pas dans le code.
- Copié tel quel puis suivi de `ufw enable`, il bloque toute nouvelle connexion SSH. La syntaxe ufw, elle, est correcte (vérifiée avec le parseur).
- Correction : mettre `sudo ufw allow 22/tcp` dans le bloc et la ligne `wg0` en variante commentée.

**[Important] La page ne dit pas de déposer la clé avant de couper le mot de passe.**
- Il faut d'abord `ssh-copy-id`, puis tester une deuxième connexion avant de fermer la première.
- Il faut aussi donner le recours en cas de blocage : KVM ou mode rescue chez OVH, console série EC2 ou SSM chez AWS.

**[Important] Le service systemd ne démarrera pas.**
- `ReadWritePaths=/srv/appli/donnees` vise un dossier que la page ne fait jamais créer. Selon `systemd.exec`, un chemin absent fait échouer le démarrage (erreur 226/NAMESPACE) sauf s'il est préfixé par `-`.
- Correction : ajouter `sudo install -d -o appli -g appli -m 750 /srv/appli/donnees`.
- `systemd-analyze verify` ne signale que le binaire absent (attendu). Le score d'exposition de `systemd-analyze security` est 8.3 « EXPOSED » : on peut ajouter `ProtectKernelTunables`, `RestrictAddressFamilies`, `UMask=0077` et `CapabilityBoundingSet=` (mineur).

**[Mineur] fail2ban est installé sans réglage.**
- Sur Debian 12 sans `rsyslog`, la prison sshd ne trouve pas de journal et le service échoue (problème connu). Avec SSH par clé seulement, son intérêt est faible.
- Le redémarrage automatique après une mise à jour du noyau n'est pas mentionné.

**[Mineur] `listen_addresses = 'localhost'` est déjà la valeur par défaut** sur Debian et Ubuntu. Le vrai réglage manquant, c'est `pg_hba.conf` et la création des trois comptes.

### Docker Compose et Dockerfile (l. 390-447)

**Syntaxe :** `docker compose config` répond `exit=0`.

**[Important] Le Caddyfile monté appelle un oauth2-proxy qui n'existe pas.**
- Il appelle `forward_auth 127.0.0.1:4180`, mais aucun service oauth2-proxy n'est défini, et dans le conteneur `127.0.0.1` désigne Caddy lui-même.
- Résultat : erreur 502 sur l'admin. La note l. 451 ne parle que de 8000.

**[Important] L'appli se connecte avec le superutilisateur de la base.**
- L'appli réutilise `POSTGRES_PASSWORD_FILE`, c'est-à-dire le mot de passe du superutilisateur `postgres`.
- Cela contredit « Trois comptes SQL, pas un seul » (l. 152).
- Correction : un script dans `/docker-entrypoint-initdb.d/` qui crée les rôles `migration` et `appli`, avec un secret distinct pour chacun.

**[Important] Le secret finit dans l'image.**
- Sans `.dockerignore`, `COPY . .` (l. 445) copie `secrets/db_mdp.txt`, `.env` et `.git` dans une couche de l'image.
- La page ne parle que de `.gitignore` (l. 452).

**[Important, non testé faute de démon] Le secret en `chmod 600` sera probablement illisible.**
- Le fichier appartient à l'utilisateur de l'hôte et Compose le monte tel quel.
- L'utilisateur `appli` du conteneur, et `postgres` après le changement d'utilisateur de son script de démarrage, risquent de ne pas pouvoir le lire : c'est un problème connu des secrets « file » hors Swarm.
- Correction : le dire et tester `docker compose exec appli cat /run/secrets/db_mdp`.

**[Mineur] Manquent :**
- le volume `caddy_config:/config` ;
- `443/udp` pour HTTP/3 ;
- `depends_on` ;
- les images épinglées par empreinte.

**[Mineur] Changer de version majeure de PostgreSQL casse le volume.**
- Le pied de page dit « prenez les versions maintenues ». Mais passer d'une version majeure à l'autre sur un volume existant ne démarre pas sans `pg_upgrade` ou une sauvegarde puis restauration.
- À partir de l'image 18, le chemin du volume change (à vérifier par l'auteur). À dire.

## 2. Services OVHcloud et AWS, et affirmations

**Exacts :** Edge Network Firewall, vRack, Load Balancer Public Cloud, bases gérées Public Cloud, Logs Data Platform, IAM OVHcloud, Route 53, CloudFront, AWS WAF, Shield Standard, authentification OIDC/Cognito de l'ALB, Verified Access, SSM Session Manager, RDS « publiquement accessible : non », CloudTrail, GuardDuty, AWS Backup.

**« Docker passe à travers ufw » : exact.** La doc Docker dit : « traffic … gets diverted before it goes through the ufw firewall settings ». Le conseil sur `docker.sock` est exact.

**Affirmations sur Doxa (l. 191-198) : conformes au code.** Preuves : `wrangler.jsonc` l. 9 (`workers_dev: false`) et l. 20-21 (10/60 par minute) ; `worker.js` l. 49 et 325 (`__Host-session`, `Max-Age=28800`), l. 53 (32 caractères), l. 666 (Access). Je n'ai pas vérifié ce qui est réellement déployé.

**[Important] Les instances sans IP publique n'ont pas accès à Internet.**
- Une instance Public Cloud « dans le vRack, sans IP publique » ne peut ni faire `apt` ni télécharger d'images sans Public Cloud Gateway (traduction d'adresses SNAT, service OVHcloud documenté).
- De même chez AWS : Fargate ou EC2 en sous-réseaux privés ont besoin d'une NAT Gateway ou de points de terminaison VPC.
- Aucun des deux n'est cité.

**[Important] Le VPS n'entre probablement pas dans le vRack.**
- La page propose « Instances Public Cloud ou VPS » (l. 478) et « vRack d'abord » (l. 177).
- Les pages officielles du vRack citent Bare Metal, Public Cloud, Hosted Private Cloud et Load Balancer, pas le VPS. Je n'ai pas trouvé de source officielle qui l'inclut : à vérifier et à dire.

**[Important, honnêteté] « Aucun prix n'est donné » cache des coûts fixes importants pour un développeur seul.**
- AWS Verified Access coûte 0,27 $ par application et par heure, soit environ 197 $ par mois (page officielle des prix).
- S'y ajoutent l'ALB, la NAT Gateway et la facturation des IPv4 publiques.
- Il faut au moins un avertissement sur les ordres de grandeur.

**[Mineur] Le CGNAT des opérateurs mobiles maliens est plausible mais non sourcé.** À formuler : « souvent ».

**[Mineur] OVHcloud a un Secret Manager et un KMS.** Ils pourraient remplacer « coffre externe ».

## 3. Sécurité : grille OWASP Top 10 2025

| Catégorie | Verdict | Preuve |
|---|---|---|
| **A01** Contrôle d'accès | Défaut | Contournements de `/admin` (casse, `/api/admin`, Tunnel) ; JWT Access ou OIDC sans méthode de vérification ; IDOR et SSRF non mentionnés |
| **A02** Configuration | Défaut | Ni `Referrer-Policy`, ni `Permissions-Policy`, ni `no-store`, ni `noindex` sur l'admin ; Host par défaut ; version affichée sur le port 80 ; mode débogage du framework jamais cité |
| **A03** Chaîne logicielle | Faible | Seulement « dépendances suivies » ; ni verrouillage, ni hachages, ni empreintes d'images |
| **A04** Cryptographie | Couvert en partie | Argon2, bcrypt et PBKDF2 sans paramètres ; TLS vers la base gérée non cité ; HSTS correct |
| **A05** Injection | Couvert | Requêtes paramétrées (l. 163-167), CSP et échappement dans le tableau |
| **A06** Conception | Défaut | Limite seulement sur `/api/commande`, pas sur la connexion ; effet du CGNAT ignoré |
| **A07** Authentification | Couvert en partie | MFA et TOTP (bien) ; ni renouvellement de session, ni énumération, ni blocage |
| **A08** Intégrité | Absent | `client_max_body_size 5m` sans un mot sur la validation des fichiers déposés ni des données reçues |
| **A09** Journalisation | Couvert en partie | Intentions justes, aucun outil ni réglage concret (journal Nginx de l'admin, alerte) |
| **A10** Cas d'erreur | Absent | Rien sur les pages d'erreur ni sur `DEBUG=False` ; rien sur l'échec fermé si oauth2-proxy tombe |

**CSP et en-têtes :** `default-src 'self'; frame-ancestors 'none'` est un minimum.
- Il manque `object-src 'none'`, `base-uri 'none'` et `form-action 'self'`.
- La page ne prévient pas que cette CSP casse les scripts et styles en ligne. Le développeur risque de l'enlever ou d'ajouter `'unsafe-inline'`.
- Elle ne prévient pas non plus qu'une CSP envoyée à la fois par le proxy et par l'appli fait que les deux s'appliquent ensemble.
- HSTS sans `includeSubDomains` : acceptable, mais à expliquer.

## 4. Rigueur et honnêteté

- **[Important] Le schéma et les configurations se contredisent sans le dire.**
  - Le schéma et le tableau décrivent une appli « sans adresse publique » derrière un répartiteur géré.
  - Les onglets Nginx et Caddy décrivent un serveur unique dont les ports 80 et 443 sont ouverts.
  - La page doit présenter deux options : un serveur seul ou une architecture gérée.
- **[Important] Les configurations sont présentées comme prêtes, sans avoir été testées.** Trois ne fonctionnent pas telles quelles : `http2 on` sur 1.24, l'ordre avec certbot, oauth2-proxy sous Caddy et dans Compose. Le service systemd ne démarre pas.
- **[Mineur] Le tableau « Trois comptes SQL » n'explique pas l'essentiel.** Sous PostgreSQL, le propriétaire d'une table peut la supprimer (DROP) quels que soient ses droits ; il faut donc que les tables appartiennent à `migration`. Les commandes `GRANT` ne sont pas données.
- **[Mineur] « Le plus sûr pour un petit projet » (l. 319) est une opinion.** Cloudflare déchiffre tout le trafic, mots de passe compris ; la l. 319 le signale à moitié.
- **Bon point :** le pied de page sur les versions et les noms de services est honnête.

## 5. Pédagogie

- **[Important] Le texte renvoie à une conversation que le lecteur n'a pas lue et mélange les sujets.**
  - « La discussion avait raison… » (l. 130) cite une discussion inconnue du lecteur.
  - La section « Ce que fait déjà Doxa » (l. 189-198) sort du sujet pour un développeur malien quelconque.
  - Elle publie aussi les réglages de défense d'un produit commercial : limites, longueur de jeton, durée du cookie. C'est une petite divulgation, contraire à la règle « méthode détaillée sur demande ».
- **[Important] L'ordre des étapes est piégé** : certbot, pare-feu avant la clé SSH, VPN `wg0` jamais installé.
- **[Mineur] Termes non expliqués :** OIDC, SSO, bastion, Authenticated Origin Pulls, `set_real_ip_from`, SNAT, AUD.
- **[Mineur] Libellés incohérents :** l'en-tête de colonne dit « Ce qui la bloque » (l. 147), les étiquettes au téléphone disent « Bloquée par » (l. 500).

## 6. Interface

**Ce qui va bien :**
- **Débordement :** aucun débordement horizontal à 1280, 720 et 320 px, sur iPhone 13 et Pixel 5, en clair et en sombre (`scrollWidth` égal à `clientWidth` partout).
- **Console :** aucune erreur ni violation.
- **Contrastes (calculés) :**
  - texte doux sur fond : 6,10 ; sur panneau : 7,73 ;
  - brique sur panneau : 5,22 ;
  - nuit : 7,30 et 6,57.
- **Focus :** visible (3 px, brique).
- **Onglets :** bascule correcte (attribut `hidden`).
- **Cibles tactiles :** 44 px.

**[Important] Au lecteur d'écran, le schéma n'est qu'un bloc de texte.**
- L'arbre d'accessibilité donne une seule ligne : les cinq titres de zone, puis tous les nœuds, sans lien zone/nœud et sans les chemins (le SVG est `aria-hidden`).
- Correction : `<figure>` avec `<figcaption>`, plus une liste ordonnée cachée visuellement qui décrit les deux chemins, régénérée par `mode()`.

**[Mineur à important] Captures :**
- Au téléphone, les flèches traversent les titres « Zone publique » et « Zone privée » (`schema_iphone_OVHcloud.png`).
- Les descriptions de zone, dont « aucun port ouvert », sont masquées sous 860 px (l. 88).

**axe-core signale :**
- `scrollable-region-focusable` (grave) sur 4 blocs `<pre>` : ajouter `tabindex="0"`.
- `landmark-one-main` et `region` : pas de `<main>`.

**[Important selon la grille] Motifs proscrits par `ui-sans-motifs-ia.md` :**
- palette pierre `#e7e4df` + brique `#c8371e` : c'est le « crème + terracotta » de l'article 4 ;
- encadrés à liseré coloré (`.verdict`, `.alerte`, `.ports li`, l. 60, 78, 86 : article 6).

**[Mineur] Écriture :**
- 8 virgules avant « et » (l. 96, 130, 136, 162, 180, 182, 382, 449), contraires à la règle de l'utilisateur.
- Police Google à 4 graisses, alors que les exigences demandent une police du système pour les connexions faibles.

---

## Les 10 corrections les plus utiles, dans l'ordre

1. **SSH et pare-feu :**
   - fichier `00-durcir.conf` et vérification par `sshd -T` ;
   - `ssh-copy-id` puis test dans une deuxième session avant de couper le mot de passe ;
   - `ufw allow 22/tcp` dans le bloc, `wg0` en variante ;
   - recours KVM ou rescue (OVH), console série ou SSM (AWS).
2. **Porte admin fonctionnelle partout :**
   - Nginx : bloc `admin.exemple.ml` avec `auth_request` ;
   - Caddy : `handle /oauth2/*`, redirection sur 401, `copy_headers`, en-têtes sur l'hôte admin ;
   - Compose : service oauth2-proxy.
3. **Refuser l'admin dans l'appli selon l'hôte et le jeton signé**, pas selon le chemin :
   - expliquer la vérification du JWT (signature, AUD, émetteur, expiration) ;
   - bloquer `/admin` sans tenir compte de la casse, et `/api/admin`, y compris dans l'onglet Tunnel ;
   - serveur par défaut qui refuse les hôtes inconnus.
4. **Nginx :**
   - ordre certbot (port 80 d'abord) et `listen 443 ssl http2` par défaut ;
   - `server_tokens off` dans `http` ;
   - en-têtes de proxy explicites partout, sans `proxy_params` ;
   - `limit_req_status 429` et limite sur la connexion.
5. **Limites de débit et CGNAT :** l'effet du CGNAT sur la limite par IP, `real_ip` derrière Cloudflare ou un répartiteur, et une limite par compte dans l'appli.
6. **Comptes SQL réels :**
   - rôles et `GRANT` donnés, tables appartenant à `migration` ;
   - dans Compose, l'appli n'utilise pas `postgres` (script d'initialisation, secrets distincts).
7. **Docker :** `.dockerignore`, droits de lecture du secret dans les conteneurs, volume `/config` de Caddy, avertissement sur les changements de version majeure de PostgreSQL.
8. **Cohérence de l'architecture et coûts :**
   - deux options explicites (serveur seul, ou architecture gérée) ;
   - Gateway OVHcloud et NAT Gateway AWS pour les instances privées ;
   - le VPS hors vRack (à vérifier) ;
   - ordre de grandeur des coûts AWS (Verified Access : environ 197 $ par mois).
9. **En-têtes et OWASP :**
   - CSP complète (`object-src`, `base-uri`, `form-action`), avec l'avertissement sur les scripts en ligne et les doublons proxy/appli ;
   - `Referrer-Policy`, `Permissions-Policy`, `no-store` et `noindex` sur l'admin ;
   - une ligne chacun sur A08 (fichiers déposés), A10 (débogage désactivé, échec fermé) et A01 (IDOR, SSRF).
10. **Finitions techniques et interface :**
    - systemd : créer `/srv/appli/donnees` ;
    - cloudflared : copier les identifiants dans `/etc/cloudflared` ;
    - Caddy : dire que `rate_limit` demande `xcaddy` ;
    - schéma lisible au lecteur d'écran (figure et liste des chemins), flèches qui ne coupent plus les titres au téléphone ;
    - retirer « La discussion… » et la section Doxa ;
    - palette et liserés conformes à la grille ;
    - virgules avant « et ».

## Verdict

La page n'est **pas prête** à servir de guide à copier-coller pour un développeur seul.
- Une copie fidèle peut l'enfermer dehors (pare-feu sur `wg0`), laisser le mot de passe SSH actif (cloud-init), échouer à obtenir le certificat et produire une porte admin inutilisable (Caddy et Compose).
- La protection admin de l'onglet Nginx se contourne par `/ADMIN`.

Elle est **utilisable aujourd'hui comme vue d'ensemble** pour un développeur déjà à l'aise avec l'administration de serveurs, qui saura corriger les configurations.

Ce qui est bien : le principe (deux portes, MFA et revérification dans l'appli, base sans adresse publique, sauvegardes avec restauration testée), la mise en garde Docker contre ufw et le rendu responsive sans débordement.

---

## Suites données (11/12/2026, version 3 publiée)

| Point du juge | Suite |
|---|---|
| Pare-feu sur wg0 qui enferme dehors (bloquant) | Corrigé : `ufw allow 22/tcp` dans le bloc, wg0 en variante commentée « plus tard » ; `ssh-copy-id` et 2e session d'abord ; recours KVM/rescue (OVH), EC2 Serial Console/SSM (AWS). |
| Porte oauth2-proxy inutilisable sous Caddy (bloquant) | Corrigé : `handle /oauth2/*`, `handle_response` sur 401 vers `/oauth2/sign_in`, `copy_headers Authorization`, en-têtes sur l'hôte admin. Testé avec Caddy 2.8.4 et une fausse porte : redirection 302, jeton transmis, porte arrêtée = 502. |
| sshd `durcir.conf` ignoré après 50-cloud-init | Corrigé : `00-durcir.conf` et contrôle `sshd -T`. Non testé (`sshd -T` non lancé ici). |
| `http2 on;` sur Nginx 1.24 ; ordre certbot | Corrigé : `listen 443 ssl http2`, certificat par `certbot certonly --webroot` avant les blocs 443. `nginx -t` OK avec Nginx 1.24.0. |
| X-Forwarded-For via `proxy_params` | Corrigé : snippet `vers-appli.conf` partout. Testé : en-tête forgé remplacé. |
| `/ADMIN`, `/api/admin` | Corrigé : `location ~* ^/(api/)?admin` (Nginx), `path_regexp (?i)` (Caddy), règle `path` (Tunnel). Testé sur Nginx et Caddy. |
| Serveur par défaut / Host | Corrigé : `return 444` et `ssl_reject_handshake on`. Testé. |
| Bloc admin absent sous Nginx | Corrigé : `admin.exemple.ml` avec `auth_request` et oauth2-proxy, configuration oauth2-proxy donnée. Testé avec une fausse porte. |
| `server_tokens`, 503 au lieu de 429, limite sur la connexion | Corrigé et testé (429 à la 4e requête rapide). |
| CGNAT et limite par IP | Corrigé : piège n° 4 et limite par compte dans l'appli. |
| En-têtes absents sur l'hôte admin (Caddy), CSP incomplète | Corrigé : bloc `(entetes)` importé, CSP avec `object-src`, `base-uri`, `form-action` ; Referrer-Policy, Permissions-Policy, `noindex`, `no-store` sur l'admin ; avertissement scripts en ligne et double CSP. |
| Vérification du jeton non expliquée | Corrigé : signature, émetteur, AUD, expiration, rôle (section « Cacher /admin », onglet Tunnel, glossaire). |
| `rate_limit` Caddy | Corrigé : module tiers, `xcaddy`. |
| cloudflared : identifiants dans ~/.cloudflared | Corrigé : copie vers /etc/cloudflared. Non testé (cloudflared absent) : dit sur la page. |
| systemd : dossier absent, score 8.3 | Corrigé : `install -d`, durcissement ajouté ; `systemd-analyze security --offline` = 4,3 OK. |
| fail2ban, redémarrage noyau, `listen_addresses` | Corrigé : fail2ban retiré (raison donnée), option de redémarrage, `listen_addresses` présenté comme valeur par défaut. |
| Comptes SQL sans commandes ; appli = superutilisateur dans Compose | Corrigé : SQL complet (tables à « migration ») testé sur PostgreSQL 16 (DROP et ALTER refusés à « appli ») ; Compose : `10-roles.sh` crée « appli » avec son propre secret, testé sur PostgreSQL 16. |
| Compose : oauth2-proxy absent, `.dockerignore`, droits des secrets, `/config`, 443/udp, depends_on, version majeure | Corrigé ; `docker compose config` OK. Conteneurs non lancés (pas de démon) : dit sur la page. |
| Contradiction schéma / configurations, NAT, VPS hors vRack, coûts | Corrigé : section « Deux façons de déployer » (A serveur seul, B géré), Public Cloud Gateway et NAT Gateway, VPS « a priori » hors vRack (à vérifier), coûts fixes AWS et prix de Verified Access constaté par le juge. |
| OWASP A01, A02, A03, A08, A10 | Corrigé : lignes IDOR, fichiers déposés, SSRF, mode débogage, porte en panne, Host, dépendances ; paramètres de hachage OWASP. |
| Référence à la discussion, section Doxa | Corrigé : phrase générale ; section Doxa retirée (réglages de défense d'un produit commercial). |
| Termes non expliqués, libellés incohérents | Corrigé : glossaire « Mots techniques » ; « Ce qui la bloque » partout. |
| Lecteur d'écran, `<main>`, `<pre>` focusables, flèches sur les titres | Corrigé : `<figure>` avec description des deux chemins régénérée à chaque bascule, `<main>`, `tabindex="0"`, titres de zone en étiquettes au-dessus des flèches. |
| Palette crème + brique, encadrés à liseré, police Google, virgules avant « et » | Corrigé : blanc, noir, gris clair, un bleu ; panneaux gris sans liseré ; police du système ; aucune virgule avant « et ». |
| CGNAT non sourcé | Corrigé : « souvent ». |


---

Second avis, juge neuf sur les deux points bloquants, reçu le 11/12/2026 (version 3, md5 fa36b5f54be0abd536d7bb20065e2cb3). Texte tel quel.

# Avis du juge sur publier_appli_securisee.html (11/12/2026, md5 fa36b5f54be0abd536d7bb20065e2cb3)

**En bref :**
- **Point 1 :** l'ordre des étapes est bon, mais le point n'est pas corrigé. Deux problèmes importants restent.
- **Point 2 :** la porte d'identité ne fonctionne pas dans un vrai navigateur, avec Nginx comme avec Caddy. La variante Docker ne démarre pas telle qu'écrite.

Mes essais, scripts et journaux sont dans `/tmp/claude-0/s/960914872333/scratchpad/juge_neuf/`. Je n'ai rien modifié en dehors de ce dossier.

**Ce que j'ai lancé :**
- **sshd 9.6p1** (paquet Ubuntu 24.04 extrait) : `sshd -T` sur des copies de configuration.
- **ufw 0.36.2** : les commandes passées par son propre parseur.
- **oauth2-proxy v7.7.1**, le vrai binaire officiel (somme SHA-256 vérifiée), avec un faux fournisseur OIDC (`faux_idp.py`, jetons RS256) et une fausse appli qui renvoie ce qu'elle reçoit (`appli_echo.py`).
- **Nginx 1.24 et Caddy 2.8.4** avec les configurations extraites telles quelles de la page (`extraire.py`). Seuls les ports, les certificats et les chemins ont été adaptés.
- **Chromium (Playwright)** pour le vrai parcours dans un navigateur : `navigateur.js`.

---

## Point 1 : préparer la machine (onglet Linux, l. 452-483)

**Ce qui est juste :**
- **L'ordre :** clé déposée et testée, puis SSH durci avec contrôle, puis pare-feu avec 22 ouvert avant `enable`.
- **Le fichier `00-durcir.conf`**, essayé sur une vraie configuration Ubuntu 24.04 à laquelle j'ai ajouté un `50-cloud-init.conf` qui contient `PasswordAuthentication yes` :
  - avec `00-durcir.conf`, `sshd -T` donne `passwordauthentication no` et `permitrootlogin no` ;
  - sans lui, il donne `passwordauthentication yes` et `permitrootlogin without-password`.

  Le nom de fichier et le contrôle de la l. 468 sont donc corrects.
- **Les commandes ufw** sont toutes valides pour son parseur. Par exemple, `allow 80,443/tcp` devient `-p tcp -m multiport --dports 80,443 -j ACCEPT`, et la règle `wg0` est valide aussi.
- **Le `&&` de la l. 467** empêche de recharger SSH si la configuration est fausse.
- **Les notes de secours** (l. 516-517) sont présentes : 2e session ouverte, console KVM ou rescue, EC2 Serial Console.

**1.1 [Important] Le bloc mélange le contenu d'un fichier et des commandes. La connexion par mot de passe peut rester active sans qu'on le voie.**
- **Preuve :** les l. 462-465 sont le contenu de `/etc/ssh/sshd_config.d/00-durcir.conf`, mais aucune commande ne crée ce fichier (ni `tee` ni éditeur).
  - Collées « dans l'ordre », ces lignes donnent `PasswordAuthentication: command not found` (×3, essai `etape3_collee.sh`).
  - Le fichier n'existe pas, puis `sshd -t && reload` réussit quand même.
  - Seul `sshd -T` affiche alors `yes`, et la page ne dit pas quoi faire dans ce cas.
- **Correction :**
  - écrire `sudo tee /etc/ssh/sshd_config.d/00-durcir.conf >/dev/null <<'EOF'` … `EOF` ;
  - ajouter : « si `sshd -T` n'affiche pas `no` deux fois, ne passez pas à l'étape 4 ».

**1.2 [Important] On peut s'enfermer dehors avec un serveur livré seulement avec root.**
- **Preuve :**
  - l. 455 `ssh-copy-id utilisateur@…`, puis l. 465 `PermitRootLogin no` ;
  - la page ne demande nulle part de créer d'abord un compte personnel avec sudo (grep : aucun `usermod`, aucun `adduser` sauf le compte système `appli`) ;
  - chez un hébergeur qui ne donne que root, toute nouvelle connexion est refusée après le `reload`. Seule la session déjà ouverte sauve la mise, et la page ne dit pas comment réparer.
- **Correction :**
  1. étape 0 : `adduser moi && usermod -aG sudo moi`, puis `ssh-copy-id moi@…` ;
  2. tester une nouvelle session `moi` avec `sudo -v` avant l'étape 3.

**1.3 [Mineur] `ufw enable` pose une question quand on est connecté par SSH.**
- **Preuve :**
  - `frontend.py` l. 909-918 : sous SSH, ufw demande une confirmation et lit une ligne au clavier ;
  - si le terminal colle sans le mode « collage protégé » (bracketed paste), il lit la ligne suivante du bloc (`#    plus tard…`), répond « Aborted » et laisse le pare-feu inactif ;
  - la page ne demande pas de vérifier avec `ufw status`.
- **Correction :**
  1. `sudo ufw show added` ;
  2. puis `sudo ufw --force enable` ;
  3. puis `sudo ufw status verbose`.

**1.4 [Mineur] Pas de vrai essai du refus du mot de passe.**
- `sshd -T` sans `-C` ignore les blocs `Match`.
- **Correction :** ajouter `ssh -o PubkeyAuthentication=no utilisateur@serveur`, qui doit répondre `Permission denied (publickey)`.

**1.5 [Mineur] Trois manques secondaires.**
- **Port SSH :** rien ne fait vérifier qu'il est bien 22 (`sudo ss -tlnp | grep ssh`).
- **WireGuard :** son port (`51820/udp`) n'est pas ouvert dans l'étape « plus tard ».
- **Étape 1 :** pas de `ssh-keygen -t ed25519` si l'on n'a pas encore de clé. La question de la phrase de passe peut aussi être prise pour une demande de mot de passe : tester plutôt avec `ssh -o PasswordAuthentication=no`.

**Verdict point 1 : non corrigé.**
- Dans le cas courant (compte non-root avec sudo, port 22, commandes tapées avec soin), on ne s'enferme pas dehors.
- Mais 1.1 peut laisser la connexion par mot de passe active sans que l'utilisateur le comprenne.
- Et 1.2 enferme dehors l'utilisateur d'un serveur root seulement.

---

## Point 2 : la porte d'identité de l'administration (oauth2-proxy)

**Ce qui fonctionne, prouvé avec le vrai oauth2-proxy et testé avec curl :**

| Essai | Nginx | Caddy |
|---|---|---|
| Configuration oauth2-proxy de la page (l. 311-325) | démarre sans erreur | démarre sans erreur |
| Admin sans session | 403 + page « Sign In » | 302 vers `/oauth2/sign_in` |
| `/oauth2/start`, fournisseur, `/oauth2/callback` | 302 vers `/admin/tableau` | 302 vers `/admin/tableau` |
| Jeton reçu par l'appli | `Authorization: Bearer eyJ…` (le vrai jeton) | idem |
| `Authorization: Bearer FORGE` envoyé par le client, avec session | remplacé par le vrai jeton | idem |
| Sans session | 403 | 302 |
| Courriel absent de la liste | callback 403 | callback 403 |
| Porte arrêtée (GET et POST) | 500, l'appli ne reçoit rien | 502, l'appli ne reçoit rien |
| `/oauth2/auth` appelé de l'extérieur | 404 (interne) | 401 ou 202 (sans risque) |
| `/oauth2/../admin`, `%2e%2e`, `/OAUTH2/..` | 403 | 302 |
| Redirection ouverte (`rd=//evil.com`, `/\evil.com`, `https://evil.com`, `/%09/`) | ramenée à `/` | ramenée à `/` |

**Site public `exemple.ml`, 27 variantes de chemin :**
- Bloquées par Nginx comme par Caddy (404) : casse, `%61dmin`, `//admin`, `/./admin`, `/x/../admin`, `..%2f`, `/api//admin`, `;x`, `%2e`.
- Ni le croisement SNI / Host, ni le point final dans `Host`, ni la casse de `Host` ne mènent à l'admin.

**2.1 [BLOQUANT, Nginx, Caddy et Docker] Dans un vrai navigateur, on ne peut pas se connecter. La CSP bloque le bouton de connexion.**
- **Preuve :**
  - la CSP de la page (l. 235 et 349) contient `form-action 'self'` et s'applique aussi à `admin.exemple.ml` ;
  - la page de connexion d'oauth2-proxy est un formulaire GET vers `/oauth2/start`, qui redirige vers le fournisseur, donc vers une autre origine ;
  - Chromium bloque cette redirection : `Sending form data to 'https://admin.exemple.ml:34443/oauth2/start?rd=%2F' violates … "form-action 'self'". The request has been blocked.` ;
  - après le clic, on reste sur la même page, avec Nginx comme avec Caddy (`navigateur.js`).
- **Témoin :** même configuration avec `form-action 'self' http://127.0.0.1:35556` (l'origine du faux fournisseur). La connexion aboutit et l'appli reçoit le jeton.
- **Pourquoi les essais de la page ne l'ont pas vu :** ils étaient faits avec curl et une fausse porte. Les styles et le script écrits dans la page d'oauth2-proxy sont aussi bloqués, donc la page s'affiche sans mise en forme.
- **Corrections, testées avec la CSP stricte gardée telle quelle.** Elles évitent le formulaire et ramènent sur la page demandée :
  - **Nginx :** `error_page 401 = @connexion;` et `location @connexion { return 302 /oauth2/start?rd=$uri; }`. Chromium arrive sur `/admin/tableau` avec le jeton.
  - **Caddy :** `redir * /oauth2/start?rd={http.request.uri.path}`. Même résultat.
  - **Variante :** ajouter l'origine du fournisseur (`https://accounts.google.com`) à `form-action` sur `admin.exemple.ml` seulement.

**2.2 [BLOQUANT, Docker Compose] oauth2-proxy s'arrête au démarrage : la liste des administrateurs n'est pas montée.**
- **Preuve :**
  - le fichier `oauth2-proxy.cfg` commun pointe vers `/etc/oauth2-proxy-admins.txt` (l. 323) ;
  - le service `oauth2-proxy` ne monte que `./oauth2-proxy.cfg` (l. 546-547) ;
  - le vrai binaire, sans ce fichier, donne `failed opening authenticated-emails-file="/etc/oauth2-proxy-admins.txt" … no such file or directory` et s'arrête avec le code 1 ;
  - Docker le relance en boucle, Caddy répond 502, et l'admin est inutilisable (le système reste fermé, au moins).
- **Correction :** ajouter `- ./oauth2-proxy-admins.txt:/etc/oauth2-proxy-admins.txt:ro`.

**2.3 [Important, Docker] Avec « droits 600 », le conteneur ne peut pas lire sa configuration.**
- **Preuve :**
  - la page dit « droits 600 » (l. 311) ;
  - l'image `quay.io/oauth2-proxy/oauth2-proxy:v7.7.1` tourne sous l'utilisateur `65532` (configuration lue sur le registre : `User= 65532`) ;
  - un fichier monté garde le propriétaire root et le mode 600 de l'hôte. Le binaire lancé sous l'utilisateur 65532 donne `failed to load config: … permission denied` ;
  - la note l. 627 ne règle les droits que pour `secrets/`.
- **Correction :** `chmod 444` sur `oauth2-proxy.cfg` et sur la liste des administrateurs, ou `chown 65532` avec `chmod 400`.

**2.4 [Mineur] Le paramètre `rd` est perdu : après connexion, on arrive sur `/` et non sur la page demandée.**
- **Preuve :**
  - Caddy envoie `rd=https://admin.exemple.ml/…`, une adresse complète. oauth2-proxy la rejette (« Invalid redirect provided in rd querystring parameter ») faute de `whitelist_domains`, et le formulaire porte `rd="/"` ;
  - avec Nginx, le formulaire porte aussi `rd="/"`.
- **Correction :** utiliser un chemin relatif (corrections du 2.1), ou ajouter `whitelist_domains = ["admin.exemple.ml"]`.

**2.5 [Mineur] Nginx transmet tel quel un antislash dans le chemin.**
- **Preuve :**
  - sur `exemple.ml`, `/\admin` et `/api\admin` arrivent à l'appli avec un 200 (`"chemin": "/api\\admin"`) ;
  - sous Node 22, `url.parse('/api\\admin/x')` et `new URL(…, base)` donnent `/api/admin/x`. Une appli Node qui découpe ainsi l'adresse verrait donc sa route d'admin ;
  - Caddy, lui, transmet `/api%5Cadmin`.
- **Ce qui limite le risque :** l'appli revérifie le jeton.
- **Correction :** refuser `\` dans Nginx (`if ($request_uri ~ "\\\\") { return 400; }`, ou un motif `^[/\\]+(api[/\\]+)?admin`). Faire aussi refuser par l'appli ses routes d'admin quand l'hôte n'est pas `admin.exemple.ml`.

**2.6 [Mineur] Deux phrases de la page sont inexactes.**
- « l'admin sans session renvoie vers la connexion » (l. 338) : Nginx affiche une page 403 avec un bouton, il ne redirige pas.
- « testée … avec une fausse porte d'identité » (l. 214) : ces essais ne pouvaient pas révéler le problème 2.1. Il faut un essai dans un navigateur avec le vrai oauth2-proxy.

**Verdict point 2 : non corrigé.**
- La logique de la porte est solide : callback, jeton transmis, jeton forgé remplacé, refus quand la porte est arrêtée, aucun accès à l'admin par le site public.
- Mais la connexion est impossible dans un navigateur (2.1, Nginx et Caddy).
- Et la variante Docker ne démarre pas (2.2), ni ne lit sa configuration avec les droits indiqués (2.3).

---

**Nettoyage :**
- J'ai arrêté par leur numéro tous les processus que j'avais lancés : 437, 438, 440, 704, 1558, nginx 447 puis la 2e instance, Caddy 1058. Un oauth2-proxy (1558) reste « defunct » (zombie, déjà arrêté).
- J'ai remis les copies de configuration de mes essais dans l'état de la page. Les témoins sont dans `*.page` et `navigateur2.js`.
---

## Suites données au second avis (11/12/2026, version 4 publiée)

| Point | Suite |
|---|---|
| 1.1 fichier SSH jamais créé | Corrigé : `sudo tee … <<'FIN'` (bloc essayé : le fichier contient les trois lignes) ; « sinon, ne passez pas à l'étape 4 ». |
| 1.2 serveur root seulement | Corrigé : étape 0 `adduser moi`, `usermod -aG sudo moi` ; test `ssh -o PasswordAuthentication=no` puis `sudo -v` avant de continuer. |
| 1.3 `ufw enable` interactif | Corrigé : `ufw show added`, `ufw --force enable`, `ufw status verbose`. |
| 1.4 test du refus du mot de passe | Corrigé : `ssh -o PubkeyAuthentication=no` doit répondre « publickey ». |
| 1.5 port SSH, WireGuard, clé | Corrigé : `ss -tln \| grep ':22 '`, `ufw allow 51820/udp`, `ssh-keygen -t ed25519`. |
| 2.1 CSP qui bloque le bouton de connexion (bloquant) | Corrigé : Nginx `error_page 401 = @connexion` → `/oauth2/start?rd=$uri` ; Caddy `redir * /oauth2/start?rd={http.request.uri.path}`. Testé dans Chromium avec le vrai oauth2-proxy 7.7.1 et le faux fournisseur du juge : arrivée sur `/admin/tableau` avec le jeton, Nginx et Caddy ; porte arrêtée = 500 / 502. |
| 2.2 liste des admins non montée (bloquant) | Corrigé : volume `./oauth2-proxy-admins.txt`. `docker compose config` OK ; conteneurs non lancés. |
| 2.3 droits 600 illisibles par l'utilisateur 65532 | Corrigé : `chown 65532` et `chmod 400` ; essayé avec le binaire lancé sous l'uid 65532 : il démarre. |
| 2.4 `rd` perdu | Corrigé par 2.1 (chemin relatif) : retour sur la page demandée, vérifié dans Chromium. |
| 2.5 antislash sous Nginx | Corrigé : `location ~* ^[/\x5c]+(api[/\x5c]+)?admin` ; `/\admin`, `/api\admin`, `/%5Capi%5Cadmin` donnent 404 (testé). |
| 2.6 phrases inexactes | Corrigé : textes des essais réécrits (navigateur, vrai oauth2-proxy). |
