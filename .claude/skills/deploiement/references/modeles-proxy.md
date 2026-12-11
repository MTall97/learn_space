# Modèles de proxy et de porte d'identité (option A)

Testés le 11/12/2026, pas sur un vrai serveur : Nginx 1.24.0 (Ubuntu 24.04), Caddy 2.8.4,
oauth2-proxy 7.7.1 (binaire officiel), faux fournisseur OIDC et fausse appli (`scripts/`), Chromium.
Cloudflare Tunnel : seuls le YAML et l'expression des chemins ont été vérifiés (cloudflared absent).
Remplacer `exemple.ml` par le domaine, `8000` par le port de l'appli ; adapter puis **retester**.

## Nginx

Ordre : `sudo apt install nginx certbot` ; supprimer `/etc/nginx/sites-enabled/default` (conflit
avec `default_server`) ; écrire les fichiers 1 à 3 et la partie port 80 du fichier 4 ;
`sudo mkdir -p /var/www/certbot` ; lien dans `sites-enabled` ; `sudo nginx -t` puis `reload` ;
`sudo certbot certonly --webroot -w /var/www/certbot -d exemple.ml -d admin.exemple.ml --deploy-hook "systemctl reload nginx"` ;
ajouter les blocs 443 ; `nginx -t` et `reload`.

```nginx
# 1. /etc/nginx/conf.d/securite.conf (niveau http : tous les sites)
server_tokens off;
limit_req_zone $binary_remote_addr zone=formulaires:10m rate=10r/m;
limit_req_zone $binary_remote_addr zone=connexion:10m rate=5r/m;
limit_req_status 429;

# 2. /etc/nginx/snippets/entetes.conf
add_header Strict-Transport-Security "max-age=31536000" always;
add_header X-Content-Type-Options "nosniff" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
add_header Permissions-Policy "camera=(), microphone=(), geolocation=()" always;
add_header Content-Security-Policy "default-src 'self'; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'" always;

# 3. /etc/nginx/snippets/vers-appli.conf
proxy_pass http://127.0.0.1:8000;
proxy_set_header Host $host;
proxy_set_header X-Forwarded-For $remote_addr;
proxy_set_header X-Forwarded-Proto https;

# 4. /etc/nginx/sites-available/exemple.ml
# noms inconnus refusés : personne ne peut imposer un faux en-tête Host
server { listen 80 default_server; return 444; }
server { listen 443 ssl http2 default_server; ssl_reject_handshake on; }

server {
    listen 80;
    server_name exemple.ml admin.exemple.ml;
    location /.well-known/acme-challenge/ { root /var/www/certbot; }
    location / { return 301 https://$host$request_uri; }
}

# --- blocs 443 : à ajouter une fois le certificat obtenu (étape 4) ---
server {
    listen 443 ssl http2;
    server_name exemple.ml;
    ssl_certificate     /etc/letsencrypt/live/exemple.ml/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/exemple.ml/privkey.pem;
    client_max_body_size 5m;
    include snippets/entetes.conf;

    # aucune page d'admin sur le site public, majuscules comprises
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
        proxy_set_header X-Forwarded-Proto https;
    }
    location = /oauth2/auth {
        internal;
        proxy_pass http://127.0.0.1:4180;
        proxy_set_header Host $host;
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
        return 302 /oauth2/start?rd=$uri;
    }
}
```

Notes :
- Écrit pour Nginx 1.24 ; depuis 1.25.1, `http2` sur `listen` donne un avertissement (`http2 on;`).
- Sans session, l'admin envoie directement vers `/oauth2/start` : la page de connexion d'oauth2-proxy
  a un formulaire que `form-action 'self'` bloque dans le navigateur.
- `\x5c` dans l'expression : un `\` non échappé casse la configuration (`pcre2_compile() failed`).
- La CSP interdit scripts et styles écrits dans la page ; une seule CSP (proxy ou appli), car deux
  s'appliquent ensemble.
- Résultats : `/ADMIN`, `/api/admin`, `/\admin`, `/%5Capi%5Cadmin` → 404 ; faux `X-Forwarded-For`
  remplacé ; 4e connexion rapide → 429 ; nom inconnu refusé (444, refus TLS) ; dans Chromium, retour
  sur la page demandée avec le jeton ; porte arrêtée → 500.

## Porte d'identité : oauth2-proxy

Le MFA est celui du compte chez le fournisseur (Google, Microsoft…) : l'activer et l'exiger.
Lancer oauth2-proxy comme service sous un utilisateur dédié, propriétaire de ce fichier (chmod 400).

```ini
# /etc/oauth2-proxy.cfg : jamais dans Git, lisible par oauth2-proxy seul
# (chmod 400, propriétaire : l'utilisateur qui lance oauth2-proxy)
http_address = "127.0.0.1:4180"
reverse_proxy = true
provider = "oidc"
oidc_issuer_url = "https://accounts.google.com"
client_id = "identifiant-donné-par-le-fournisseur"
client_secret = "secret-donné-par-le-fournisseur"
redirect_url = "https://admin.exemple.ml/oauth2/callback"
# 32 octets au hasard : openssl rand -base64 32 | tr -- '+/' '-_'
cookie_secret = "à-générer"
cookie_secure = true
# seules les adresses de ce fichier entrent (une par ligne)
authenticated_emails_file = "/etc/oauth2-proxy-admins.txt"
# transmet le jeton signé à l'appli, qui le revérifie
set_authorization_header = true
```

## Caddy

Certificat automatique. Pas de limite de requêtes dans le paquet officiel (module tiers
`caddy-ratelimit`, recompilation avec `xcaddy`) : limiter dans l'appli. Caddy remplace un
`X-Forwarded-For` reçu d'Internet. Résultats : `/ADMIN`, `/api/admin` → 404 ; dans Chromium, retour
sur la page demandée avec le jeton ; porte arrêtée → 502.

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
	# aucune page d'admin sur le site public, majuscules comprises
	@admin path_regexp (?i)^/(api/)?admin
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
				redir * /oauth2/start?rd={http.request.uri.path}
			}
		}
		reverse_proxy 127.0.0.1:8000
	}
}
```

## Cloudflare Tunnel (aucun port ouvert)

admin.exemple.ml : application Cloudflare Access (Zero Trust) avec MFA. L'appli vérifie
`Cf-Access-Jwt-Assertion` : signature avec `https://<équipe>.cloudflareaccess.com/cdn-cgi/access/certs`,
audience (AUD), émetteur, expiration. Les en-têtes de sécurité restent dans l'appli.

```
cloudflared tunnel login
cloudflared tunnel create monappli
cloudflared tunnel route dns monappli exemple.ml
cloudflared tunnel route dns monappli admin.exemple.ml

# le fichier d'identifiants est créé dans ~/.cloudflared : le copier
sudo mkdir -p /etc/cloudflared
sudo cp ~/.cloudflared/<ID-du-tunnel>.json /etc/cloudflared/
sudo chmod 600 /etc/cloudflared/<ID-du-tunnel>.json

# /etc/cloudflared/config.yml
tunnel: <ID-du-tunnel>
credentials-file: /etc/cloudflared/<ID-du-tunnel>.json
ingress:
  # aucune page d'admin sur le site public, majuscules comprises
  - hostname: exemple.ml
    path: (?i)^/(api/)?admin
    service: http_status:404
  - hostname: exemple.ml
    service: http://127.0.0.1:8000
  - hostname: admin.exemple.ml
    service: http://127.0.0.1:8000
  - service: http_status:404

sudo cloudflared service install
```
