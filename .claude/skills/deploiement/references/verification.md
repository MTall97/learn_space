# Vérifier un déploiement avant de dire « fait »

Tout se fait en local ou dans des conteneurs, jamais sur la production. Ports d'essai libres,
tirés au hasard (par exemple 30000 + hasard), différents de ceux de l'auteur et du juge ; tout ce
qui est lancé est arrêté par son numéro de processus. Fichiers d'essai dans un dossier temporaire,
hors du dépôt (PostgreSQL : un dossier que l'utilisateur `postgres` peut traverser, comme
`/var/tmp/essai_…`, effacé à la fin).

## 1. Syntaxe, avec le vrai outil et sa version

| Fichier | Commande | Sans les droits root |
|---|---|---|
| Nginx | `nginx -p <dossier> -c <dossier>/nginx.conf -t` | extraire le paquet `.deb` (`dpkg-deb -x`) ; certificats auto-signés (`openssl req -x509 … -addext subjectAltName=…`) |
| Caddy | `caddy validate --config Caddyfile --adapter caddyfile` | binaire officiel ; en essai, bloc global `local_certs`, `http_port`, `https_port`, `admin off` |
| Docker Compose | `docker compose config -q` | sans démon : la syntaxe seulement, le dire |
| systemd | `systemd-analyze verify f.service` et `systemd-analyze security --offline=yes f.service` | viser « OK » (moins de 5) |
| sshd | `sshd -T -f <copie>` avec un `50-cloud-init.conf` qui met `PasswordAuthentication yes` | paquet extrait ; demande l'utilisateur `sshd` |
| ufw | commandes passées au parseur de ufw | — |
| SQL | `initdb` + `pg_ctl` sous l'utilisateur `postgres` dans un dossier temporaire, port à part | essayer ce qui doit être **refusé** (DROP, ALTER, écriture en lecture seule) |
| YAML (cloudflared…) | `python3 -c "import yaml; yaml.safe_load(…)"` | dire que cloudflared n'a pas tourné s'il manque |
| Bloc de commandes | l'extraire du fichier de référence (pas le recopier), remplacer chemins et ports, le lancer avec `bash -e` | vérifier que chaque fichier annoncé est vraiment créé et que chaque contrôle (`grep`, `nginx -t`) passe |
| apt (`apt.conf.d`) | `APT_CONFIG` vers un fichier qui pose `Dir::Etc::parts` sur un dossier d'essai, puis `apt-config dump` | la valeur attendue l'emporte sur `50unattended-upgrades` |
| Sauvegarde | script lancé sur PostgreSQL d'essai, `age -d` avec la clé privée, `pg_restore` dans une base vide | compter les lignes ; essayer l'échec (base inconnue) : code d'erreur et aucun fichier laissé |
| `.gitignore` | dépôt d'essai, `git add -A` puis `git status --short` | aucun secret ni `.cfg` réel proposé |

## 2. Lancer, avec une fausse appli et une fausse porte

`scripts/fausse_appli.py` derrière le proxy montre ce qui arrive vraiment à l'appli. À essayer :

- chemins d'admin sur le site public : `/admin`, `/ADMIN`, `/Admin/x`, `/api/admin`, `/\admin`,
  `/api\admin`, `/%5Capi%5Cadmin`, `/%61dmin`, `//admin`, `/x/../admin` → 404 (curl `--path-as-is`),
  sous Nginx **et** sous Caddy, plus les routes d'admin propres à l'appli (`/v1/admin`…) ;
- injection d'en-têtes : `curl --http1.1 -D - "https://admin…/x%0d%0aSet-Cookie:%20pirate=1"` → la
  ligne `Set-Cookie: pirate=1` ne doit pas apparaître (seulement encodée dans `Location`) ;
- journal d'accès : ni IP, ni paramètres d'adresse (`code=`) ;
- `X-Forwarded-For` et `Authorization` forgés → remplacés ;
- `Host` inconnu (en HTTP, en TLS, et avec un nom TLS connu mais un `Host` inconnu) → refusé ;
- limite de débit → 429 au bon moment, sans plus de requêtes que nécessaire ;
- en-têtes de sécurité présents sur 200, 404, 429 et sur l'hôte admin ;
- **porte d'identité arrêtée → l'admin est refusé**, l'appli ne reçoit rien.

## 3. La porte d'identité dans un vrai navigateur

curl et une fausse porte ne voient ni la CSP ni les redirections réelles (erreur du 11/12/2026).

1. `python3 scripts/faux_fournisseur_oidc.py 36556` (fournisseur), puis le **vrai** oauth2-proxy
   (binaire officiel, somme vérifiée) avec `oidc_issuer_url = "http://127.0.0.1:36556"`,
   `client_id`, `client_secret` quelconques, `redirect_url` avec le port d'essai.
2. Proxy et fausse appli lancés, puis
   `node scripts/connexion_navigateur.js https://admin.exemple.ml:<port>/admin/tableau` (derrière un
   proxy sortant : `env -u HTTPS_PROXY -u https_proxy node …`, sinon la connexion est coupée).
3. Attendu : adresse finale = page demandée **avec ses paramètres**, `authorization: Bearer eyJ…`
   reçu par l'appli, aucune erreur de CSP dans la console, cookie `__Host-…` `Secure` `SameSite=Lax`.
   Essayer aussi :
   - un courriel hors de la liste (`/choisir?email=…`) : refus ;
   - `https://admin…//evil.com/x` dans un navigateur neuf : retour sur l'admin, jamais ailleurs ;
   - **l'expiration**, deux fois : jetons de 20 s (`faux_fournisseur_oidc.py PORT 20`) avec
     `cookie_expire = "15s"`, puis avec la valeur du modèle (`50m`) et `fausse_appli.py PORT
     --refuser-expire` ; après 25 s, l'appli doit recevoir un jeton neuf, jamais un jeton dont `exp`
     est passé ; puis, à la 1re vraie connexion, mesurer `exp − iat` du vrai fournisseur et vérifier
     que `cookie_expire` est plus court d'au moins 10 min ;
   - `X-Auth-Request-Redirect: https://evil.com/` envoyé par le visiteur : ignoré ;
   - PKCE : `code_challenge_method=S256` dans le journal du faux fournisseur.
4. Playwright : `require('playwright')` doit être trouvé ; sinon `NODE_PATH` vers le dossier
   des modules globaux (dans le cloud de l'auteur : `/usr/local/lib/node_modules_global`).

## 4. Docker

Sans démon, au minimum : `docker compose config -q` (vérifier `build.context` dans la sortie de
`docker compose config`), `10-roles.sh` lancé sur un PostgreSQL d'essai avec de faux fichiers dans
`/run/secrets` (effacés ensuite), et chaque programme lancé sous l'uid de son
image (`setpriv --reuid <uid> --regid <uid> --clear-groups …`) pour vérifier qu'il lit ses fichiers
montés. Avec un démon : `docker compose up`, puis les essais 2 et 3, puis `docker compose down -v`.

## 5. Ce qui reste à dire

Dans `docs/DEPLOIEMENT.md` et à l'utilisateur : chaque fichier, l'outil et la version qui l'ont
testé ; ce qui n'a pas tourné (conteneurs, cloudflared, vrai fournisseur, vrai serveur) ; un essai
sur un serveur de test avant la production.
