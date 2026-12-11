# Modèles de proxy et de porte d'identité (option A)

Testés le 11/12/2026, pas sur un vrai serveur : Nginx 1.24.0 (Ubuntu 24.04), Caddy 2.8.4,
oauth2-proxy 7.7.1 (binaire officiel), faux fournisseur OIDC et fausse appli (`scripts/`), Chromium.
Cloudflare Tunnel : seuls le YAML et l'expression des chemins ont été vérifiés (cloudflared absent).
Remplacer `exemple.ml` par le domaine, `8000` par le port de l'appli ; adapter puis **retester**.

Ces commandes se tapent **sur le serveur, par l'utilisateur** (voir « Qui fait quoi » dans
`SKILL.md`). Chaque fichier est écrit par la commande qui le précède (`sudo tee … <<'FIN'`) : un
bloc montré sans sa commande n'est jamais appliqué.

## Nginx

Avant de commencer : `exemple.ml` et `admin.exemple.ml` pointent déjà vers le serveur (enregistrements
A et AAAA), sinon `certbot` échoue. Vérifier avec `dig +short exemple.ml`.

```bash
sudo apt install nginx certbot
sudo rm /etc/nginx/sites-enabled/default      # conflit avec « default_server »
sudo mkdir -p /var/www/certbot

# 1. réglages communs à tous les sites
sudo tee /etc/nginx/conf.d/securite.conf >/dev/null <<'FIN'
server_tokens off;
limit_req_zone $binary_remote_addr zone=formulaires:10m rate=10r/m;
limit_req_zone $binary_remote_addr zone=connexion:10m rate=5r/m;
limit_req_status 429;
FIN

# 2. journal sans adresse IP ni paramètres d'adresse (codes de connexion)
#    le format doit être déclaré avant « access_log » : il va dans nginx.conf
sudo sed -i 's|^\(\s*\)access_log /var/log/nginx/access.log;|\1log_format discret '"'"'$time_iso8601 $host "$request_method $uri" $status $body_bytes_sent'"'"';\n\1access_log /var/log/nginx/access.log discret;|' /etc/nginx/nginx.conf
grep -n 'discret' /etc/nginx/nginx.conf
#    doit afficher deux lignes (log_format et access_log) ; sinon, modifier le fichier à la main

# 3. en-têtes de sécurité
sudo tee /etc/nginx/snippets/entetes.conf >/dev/null <<'FIN'
add_header Strict-Transport-Security "max-age=31536000" always;
add_header X-Content-Type-Options "nosniff" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
add_header Permissions-Policy "camera=(), microphone=(), geolocation=()" always;
add_header Content-Security-Policy "default-src 'self'; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'" always;
FIN

# 4. passage vers l'appli (remplace les X-Forwarded-For envoyés par le visiteur)
sudo tee /etc/nginx/snippets/vers-appli.conf >/dev/null <<'FIN'
proxy_pass http://127.0.0.1:8000;
proxy_set_header Host $host;
proxy_set_header X-Forwarded-For $remote_addr;
proxy_set_header X-Forwarded-Host $host;
proxy_set_header X-Forwarded-Proto https;
FIN

# 5. le site, en HTTP seulement pour obtenir le certificat
sudo tee /etc/nginx/sites-available/exemple.ml >/dev/null <<'FIN'
# noms inconnus refusés : personne ne peut imposer un faux en-tête Host
server { listen 80 default_server; return 444; }
server { listen 443 ssl http2 default_server; ssl_reject_handshake on; }

server {
    listen 80;
    server_name exemple.ml admin.exemple.ml;
    location /.well-known/acme-challenge/ { root /var/www/certbot; }
    location / { return 301 https://$host$request_uri; }
}
FIN
sudo ln -s /etc/nginx/sites-available/exemple.ml /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx

# 6. certificat
sudo certbot certonly --webroot -w /var/www/certbot -d exemple.ml -d admin.exemple.ml \
  --deploy-hook "systemctl reload nginx"

# 7. blocs HTTPS, ajoutés à la fin du fichier du site
sudo tee -a /etc/nginx/sites-available/exemple.ml >/dev/null <<'FIN'

server {
    listen 443 ssl http2;
    server_name exemple.ml;
    ssl_certificate     /etc/letsencrypt/live/exemple.ml/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/exemple.ml/privkey.pem;
    client_max_body_size 5m;
    include snippets/entetes.conf;

    # aucune page d'admin sur le site public, majuscules et « \ » comprises
    # (à adapter aux routes d'admin de DROITS_ET_ACCES.md : /v1/admin, /api/v1/admin…)
    location ~* ^[/\x5c]+(api[/\x5c]+)?admin { return 404; }

    location = /connexion {
        limit_req zone=connexion burst=3 nodelay;
        include snippets/vers-appli.conf;
    }
    location /api/commande {
        limit_req zone=formulaires burst=5 nodelay;
        include snippets/vers-appli.conf;
    }
    location / {
        include snippets/vers-appli.conf;
    }
}

server {
    listen 443 ssl http2;
    server_name admin.exemple.ml;
    ssl_certificate     /etc/letsencrypt/live/exemple.ml/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/exemple.ml/privkey.pem;
    include snippets/entetes.conf;
    add_header X-Robots-Tag "noindex" always;
    add_header Cache-Control "no-store" always;

    # porte d'identité : oauth2-proxy sur 127.0.0.1:4180
    location /oauth2/ {
        proxy_pass http://127.0.0.1:4180;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $remote_addr;
        proxy_set_header X-Forwarded-Host $host;
        proxy_set_header X-Forwarded-Proto https;
    }
    location = /oauth2/auth {
        internal;
        proxy_pass http://127.0.0.1:4180;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $remote_addr;
        proxy_set_header X-Forwarded-Host $host;
        proxy_set_header X-Forwarded-Proto https;
        proxy_set_header Content-Length "";
        proxy_pass_request_body off;
    }
    location / {
        auth_request /oauth2/auth;
        # sans session : droit vers la connexion du fournisseur
        error_page 401 = @connexion;
        auth_request_set $jeton $upstream_http_authorization;
        proxy_set_header Authorization $jeton;
        include snippets/vers-appli.conf;
    }
    location @connexion {
        # $request_uri reste encodé : jamais $uri, décodé, qui laisse injecter des en-têtes
        return 302 /oauth2/start?rd=$request_uri;
    }
}
FIN
sudo nginx -t && sudo systemctl reload nginx
```

Notes :
- Écrit pour Nginx 1.24 ; depuis 1.25.1, `http2` sur `listen` donne un avertissement (`http2 on;`).
- **`rd=$request_uri`, jamais `rd=$uri`** : `$uri` est décodé, et `/x%0d%0aSet-Cookie:…` ajoutait un
  en-tête à la réponse en HTTP/1.1 (essai du juge du 11/12/2026 ; c'est le protocole qu'un CDN parle
  souvent au serveur). Au retour de connexion, les paramètres après le premier `&` sont perdus.
- Sans session, l'admin envoie directement vers `/oauth2/start` : la page de connexion d'oauth2-proxy
  a un formulaire que `form-action 'self'` bloque dans le navigateur.
- `\x5c` dans l'expression : un `\` non échappé casse la configuration (`pcre2_compile() failed`).
  L'expression bloque aussi `/administration` (côté sûr) ; elle ne couvre ni `/v1/admin` ni
  `/.;/admin` : la vraie protection reste l'appli, qui refuse ses routes d'admin hors de l'hôte admin.
- La CSP interdit scripts et styles écrits dans la page ; une seule CSP (proxy ou appli), car deux
  s'appliquent ensemble.
- Journaux : le format par défaut d'Ubuntu écrit l'IP et l'adresse complète, y compris
  `/oauth2/callback?code=…`. Le format `discret` n'écrit ni l'une ni l'autre. `error.log` contient
  encore l'IP lors d'une erreur ; logrotate garde 14 jours (`/etc/logrotate.d/nginx`) : durée à
  annoncer dans la politique de confidentialité ou à réduire (`rotate 7`).
- Résultats : `/ADMIN`, `/api/admin`, `/\admin`, `/%5Capi%5Cadmin` → 404 ; faux `X-Forwarded-For`
  remplacé ; **5e** connexion rapide → 429 (`200 200 200 200 429`) ; nom inconnu refusé (444, refus
  TLS) ; en-tête injecté par `%0d%0a` → absent ; dans Chromium, retour sur la page demandée avec le
  jeton et ses paramètres ; porte arrêtée → 500.

### Derrière Cloudflare (proxy orange) : vraie IP et origine fermée

Sans ces réglages, `$remote_addr` est une adresse de Cloudflare : la limite de débit vise
Cloudflare entier, et n'importe qui peut contourner Cloudflare en joignant directement le serveur.

```bash
# vraie IP du visiteur, crue seulement quand la requête vient de Cloudflare
# (liste : https://www.cloudflare.com/ips-v4 et ips-v6, à recopier et à revoir chaque mois)
sudo tee /etc/nginx/conf.d/cloudflare.conf >/dev/null <<'FIN'
set_real_ip_from 173.245.48.0/20;
# … une ligne par plage de la liste de Cloudflare …
real_ip_header CF-Connecting-IP;
FIN
# pare-feu : 443 ouvert seulement aux plages de Cloudflare
#   sudo ufw allow from 173.245.48.0/20 to any port 443 proto tcp   (une par plage)
#   sudo ufw delete allow 80,443/tcp
```

Essai : `nginx -t` passe, et un `CF-Connecting-IP` venu d'une adresse déclarée remplace
`$remote_addr`. La liste des plages et la règle ufw n'ont pas été essayées. Plus simple et plus
fermé : Cloudflare Tunnel (plus bas), sans port ouvert.

## Porte d'identité : oauth2-proxy

### Installer (option A sans Docker)

```bash
V=v7.7.1
cd /tmp
curl -fLO https://github.com/oauth2-proxy/oauth2-proxy/releases/download/$V/oauth2-proxy-$V.linux-amd64.tar.gz
curl -fLO https://github.com/oauth2-proxy/oauth2-proxy/releases/download/$V/oauth2-proxy-$V.linux-amd64.tar.gz-sha256sum.txt
sha256sum -c oauth2-proxy-$V.linux-amd64.tar.gz-sha256sum.txt
#    doit afficher « OK » ; sinon, arrêter
tar xzf oauth2-proxy-$V.linux-amd64.tar.gz
sudo install -o root -g root -m 755 oauth2-proxy-$V.linux-amd64/oauth2-proxy /usr/local/bin/
sudo adduser --system --group --no-create-home oauth2-proxy
```

Puis écrire la configuration (ci-dessous) avec `sudo tee /etc/oauth2-proxy.cfg >/dev/null <<'FIN'`,
la liste des admins dans `/etc/oauth2-proxy-admins.txt`, et les protéger :
`sudo chown oauth2-proxy:oauth2-proxy /etc/oauth2-proxy.cfg /etc/oauth2-proxy-admins.txt` puis
`sudo chmod 400 /etc/oauth2-proxy.cfg /etc/oauth2-proxy-admins.txt`. Le service est dans
`modeles-serveur.md`. Le secret du client et `cookie_secret` sont collés **par l'utilisateur**, sur
le serveur ; l'agent ne les voit jamais.

### Configuration

```ini
# /etc/oauth2-proxy.cfg : jamais dans Git, lisible par oauth2-proxy seul
http_address = "127.0.0.1:4180"
reverse_proxy = true
provider = "oidc"
oidc_issuer_url = "https://accounts.google.com"
client_id = "identifiant-donné-par-le-fournisseur"
client_secret = "secret-donné-par-le-fournisseur"
redirect_url = "https://admin.exemple.ml/oauth2/callback"
# 32 octets au hasard, tirés sur le serveur : openssl rand -base64 32 | tr -- '+/' '-_'
cookie_secret = "à-générer"
cookie_secure = true
cookie_name = "__Host-admin"
cookie_samesite = "lax"
# la session ne dure pas plus que le jeton du fournisseur (1 h chez Google) :
# l'appli peut revérifier « exp » sans bloquer l'admin en cours de session
cookie_expire = "50m"
# seules les adresses de ce fichier entrent (une par ligne)
authenticated_emails_file = "/etc/oauth2-proxy-admins.txt"
# transmet le jeton signé à l'appli, qui le revérifie
set_authorization_header = true
# PKCE : un code volé au retour de connexion ne sert à rien
code_challenge_method = "S256"
# pas de journal des requêtes (IP, adresse avec le code de connexion) ; les connexions restent notées
request_logging = false
```

Notes :
- Par défaut, la session dure 7 jours (`cookie_expire = 168h`) alors que le jeton transmis expire
  après 1 h : l'appli qui vérifie `exp` (ce qu'il faut) refusait l'admin en pleine session, et la
  session ne pouvait pas être coupée pendant 7 jours. Avec `cookie_expire` sous la durée du jeton,
  l'admin se reconnecte (souvent sans rien taper, la session chez le fournisseur étant ouverte).
  Pour des sessions plus longues : `cookie_refresh` avec un jeton de rafraîchissement, non essayé.
- **Le MFA n'est pas vérifié par oauth2-proxy** (il ne lit pas `amr`). Il s'impose chez le
  fournisseur : validation en deux étapes obligatoire dans Google Workspace, accès conditionnel
  dans Microsoft Entra, règle « MFA » d'une application Cloudflare Access. Avec un compte Google
  personnel, rien ne l'impose : l'activer sur chaque compte admin et le vérifier (à dater dans
  `docs/DEPLOIEMENT.md`). Noms de réglages à vérifier sur la documentation du fournisseur.
- **Le rôle n'est pas dans le jeton** de Google : l'appli tire le rôle de sa propre liste (table
  ou fichier d'admins, par `sub` ou par courriel avec `email_verified`), en plus de la liste
  d'oauth2-proxy.
- Essais : cookie `__Host-admin` accepté par Chromium (`Secure`, `Path=/`, `SameSite=Lax`) ; avec
  un jeton de 20 s et `cookie_expire = "15s"`, une requête à 25 s repasse par la connexion et
  l'appli reçoit un jeton neuf (20 s restantes), jamais un jeton expiré ; PKCE envoyé
  (`code_challenge_method=S256`) ; `rd=//evil.com/x` ramène sur `/` de l'admin, pas ailleurs.

## Caddy

Certificat automatique. Pas de limite de requêtes dans le paquet officiel (module tiers
`caddy-ratelimit`, recompilation avec `xcaddy`) : limiter dans l'appli. Caddy remplace un
`X-Forwarded-For` reçu d'Internet et n'écrit pas de journal d'accès sans directive `log`.
Écrire le fichier avec `sudo tee /etc/caddy/Caddyfile >/dev/null <<'FIN'` … `FIN`, puis
`sudo caddy validate --config /etc/caddy/Caddyfile` et `sudo systemctl reload caddy`.

```caddy
(entetes) {
	header {
		Strict-Transport-Security "max-age=31536000"
		X-Content-Type-Options "nosniff"
		Referrer-Policy "strict-origin-when-cross-origin"
		Permissions-Policy "camera=(), microphone=(), geolocation=()"
		Content-Security-Policy "default-src 'self'; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'"
		-Server
	}
}

exemple.ml {
	import entetes
	encode zstd gzip
	request_body {
		max_size 5MB
	}
	# aucune page d'admin sur le site public, majuscules et « \ » comprises
	@admin path_regexp (?i)^[/\\]+(api[/\\]+)?admin
	respond @admin 404
	reverse_proxy 127.0.0.1:8000
}

admin.exemple.ml {
	import entetes
	header X-Robots-Tag "noindex"
	header Cache-Control "no-store"

	# pages de connexion de la porte d'identité
	handle /oauth2/* {
		reverse_proxy 127.0.0.1:4180
	}

	# tout le reste : identité vérifiée d'abord
	handle {
		forward_auth 127.0.0.1:4180 {
			uri /oauth2/auth
			copy_headers Authorization
			# sans session : droit vers la connexion du fournisseur
			@refuse status 401
			handle_response @refuse {
				redir * /oauth2/start?rd={http.request.uri}
			}
		}
		reverse_proxy 127.0.0.1:8000
	}
}
```

Résultats : `/ADMIN`, `/api/admin`, `/\admin`, `/api\admin`, `/%5Capi%5Cadmin` → 404 ; en-tête
injecté par `%0d%0a` → absent ; dans Chromium, retour sur la page demandée avec le jeton et ses
paramètres ; porte arrêtée → 502.

## Cloudflare Tunnel (aucun port ouvert)

admin.exemple.ml : application Cloudflare Access (Zero Trust) avec une règle qui exige le MFA.
L'appli vérifie `Cf-Access-Jwt-Assertion` : signature avec
`https://<équipe>.cloudflareaccess.com/cdn-cgi/access/certs`, `aud` (étiquette AUD de
l'application), `iss` (`https://<équipe>.cloudflareaccess.com`), expiration (documentation
Cloudflare lue le 11/12/2026). Les en-têtes de sécurité restent dans l'appli.

```bash
cloudflared tunnel login
cloudflared tunnel create monappli
cloudflared tunnel route dns monappli exemple.ml
cloudflared tunnel route dns monappli admin.exemple.ml

# le fichier d'identifiants est créé dans ~/.cloudflared : le copier
sudo mkdir -p /etc/cloudflared
sudo cp ~/.cloudflared/<ID-du-tunnel>.json /etc/cloudflared/
sudo chmod 600 /etc/cloudflared/<ID-du-tunnel>.json

sudo tee /etc/cloudflared/config.yml >/dev/null <<'FIN'
tunnel: <ID-du-tunnel>
credentials-file: /etc/cloudflared/<ID-du-tunnel>.json
ingress:
  # aucune page d'admin sur le site public, majuscules comprises
  - hostname: exemple.ml
    path: (?i)^[/\\]+(api[/\\]+)?admin
    service: http_status:404
  - hostname: exemple.ml
    service: http://127.0.0.1:8000
  - hostname: admin.exemple.ml
    service: http://127.0.0.1:8000
  - service: http_status:404
FIN
sudo cloudflared tunnel ingress validate --config /etc/cloudflared/config.yml
sudo cloudflared service install

# cert.pem permet de créer ou supprimer des tunnels du compte : inutile une fois le tunnel créé
rm ~/.cloudflared/cert.pem
```

Ce bloc n'a pas tourné (cloudflared absent) : seuls le YAML et l'expression ont été vérifiés.
