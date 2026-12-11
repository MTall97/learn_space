# Vérifier un déploiement avant de dire « fait »

Tout se fait en local ou dans des conteneurs, jamais sur la production. Ports d'essai au-dessus de
30000 ; tout ce qui est lancé est arrêté par son numéro de processus. Fichiers d'essai dans un
dossier temporaire, hors du dépôt.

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
| Bloc de commandes | le coller dans un `bash` de test avec des chemins temporaires | vérifier que chaque fichier annoncé est vraiment créé |

## 2. Lancer, avec une fausse appli et une fausse porte

`scripts/fausse_appli.py` derrière le proxy montre ce qui arrive vraiment à l'appli. À essayer :

- chemins d'admin sur le site public : `/admin`, `/ADMIN`, `/Admin/x`, `/api/admin`, `/\admin`,
  `/api\admin`, `/%5Capi%5Cadmin`, `/%61dmin`, `//admin`, `/x/../admin` → 404 ;
- `X-Forwarded-For` et `Authorization` forgés → remplacés ;
- `Host` inconnu (en HTTP et en TLS) → refusé ;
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
3. Attendu : adresse finale = page demandée, `authorization: Bearer eyJ…` reçu par l'appli, aucune
   erreur de CSP dans la console. Essayer aussi un courriel hors de la liste (`/choisir?email=…`) :
   refus.

## 4. Docker

Sans démon, au minimum : `docker compose config -q`, et chaque programme lancé sous l'uid de son
image (`setpriv --reuid <uid> --regid <uid> --clear-groups …`) pour vérifier qu'il lit ses fichiers
montés. Avec un démon : `docker compose up`, puis les essais 2 et 3, puis `docker compose down -v`.

## 5. Ce qui reste à dire

Dans `docs/DEPLOIEMENT.md` et à l'utilisateur : chaque fichier, l'outil et la version qui l'ont
testé ; ce qui n'a pas tourné (conteneurs, cloudflared, vrai fournisseur, vrai serveur) ; un essai
sur un serveur de test avant la production.
