# Modèles de serveur : Linux, systemd, comptes SQL, Docker

Testés le 11/12/2026 : bloc `tee` essayé ; sshd 9.6p1 (`sshd -T`) et ufw 0.36.2 (son parseur) par le
juge ; `systemd-analyze verify` et `security --offline` (4,3 « OK ») ; SQL sur PostgreSQL 16 (DROP et
ALTER refusés à « appli », écriture refusée à « lecture ») ; `10-roles.sh` sur PostgreSQL 16 ;
`docker compose config` (conteneurs non lancés, pas de démon) ; oauth2-proxy sous l'uid 65532.

## Préparer la machine (Debian, Ubuntu)

Taper les commandes une à une et lire le résultat. « moi » = votre compte. Garder une 2e session SSH
ouverte pendant les étapes 3 et 4. Secours : KVM ou mode rescue (OVHcloud), EC2 Serial Console ou
Session Manager (AWS). Avec SSH par clé seulement, fail2ban apporte peu. Redémarrage après mise à
jour du noyau : `Unattended-Upgrade::Automatic-Reboot "true";` dans
`/etc/apt/apt.conf.d/50unattended-upgrades`.

```bash
# 0. sur le serveur, si l'hébergeur ne donne que root : votre compte avec sudo
adduser moi
usermod -aG sudo moi

# 1. sur votre PC : créer une clé (si vous n'en avez pas) puis la déposer
ssh-keygen -t ed25519
ssh-copy-id moi@adresse-du-serveur
#    test dans une 2e fenêtre, mot de passe interdit :
ssh -o PasswordAuthentication=no moi@adresse-du-serveur
sudo -v
#    ne continuez que si ces deux commandes réussissent

# 2. sur le serveur : utilisateur sans droits pour l'appli et son dossier
sudo adduser --system --group --home /srv/appli appli
sudo install -d -o appli -g appli -m 750 /srv/appli/donnees

# 3. SSH par clé seulement (« 00 » : lu avant 50-cloud-init.conf)
sudo tee /etc/ssh/sshd_config.d/00-durcir.conf >/dev/null <<'FIN'
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
FIN
sudo sshd -t && sudo systemctl reload ssh
sudo sshd -T | grep -iE 'passwordauthentication|permitrootlogin'
#    doit afficher « no » deux fois ; sinon, ne passez pas à l'étape 4
sudo ss -tln | grep ':22 '
#    doit afficher une ligne : SSH écoute bien sur le port 22
#    sur votre PC, le mot de passe doit être refusé (« publickey ») :
ssh -o PubkeyAuthentication=no moi@adresse-du-serveur

# 4. pare-feu (gardez la 2e fenêtre ouverte)
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow 22/tcp
sudo ufw allow 80,443/tcp
sudo ufw show added
sudo ufw --force enable
sudo ufw status verbose
#    plus tard, avec un VPN WireGuard installé et testé :
#    sudo ufw allow 51820/udp
#    sudo ufw allow in on wg0 to any port 22 proto tcp
#    sudo ufw delete allow 22/tcp

# 5. mises à jour de sécurité automatiques
sudo apt install unattended-upgrades
sudo dpkg-reconfigure -plow unattended-upgrades
```

## Service systemd

`/etc/appli/env` : root, chmod 600, mot de passe SQL du compte « appli ». Activer :
`systemctl daemon-reload` puis `systemctl enable --now appli`.

```ini
[Unit]
Description=Appli web
After=network-online.target
Wants=network-online.target

[Service]
User=appli
Group=appli
WorkingDirectory=/srv/appli
# secrets : fichier de root, chmod 600, lu par systemd avant le démarrage
EnvironmentFile=/etc/appli/env
ExecStart=/srv/appli/.venv/bin/gunicorn --bind 127.0.0.1:8000 app:app
Restart=on-failure
UMask=0077
NoNewPrivileges=yes
CapabilityBoundingSet=
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
PrivateDevices=yes
ProtectKernelTunables=yes
ProtectKernelModules=yes
ProtectControlGroups=yes
RestrictAddressFamilies=AF_INET AF_INET6 AF_UNIX
RestrictSUIDSGID=yes
LockPersonality=yes
ReadWritePaths=/srv/appli/donnees

[Install]
WantedBy=multi-user.target
```

## Comptes PostgreSQL

Les tables appartiennent à « migration » : « appli » lit et écrit des lignes, sans pouvoir supprimer
ni modifier une table. `listen_addresses = 'localhost'` est la valeur par défaut : la vérifier.

```sql
-- sudo -u postgres psql
CREATE ROLE migration LOGIN;
CREATE ROLE appli LOGIN;
CREATE ROLE lecture LOGIN;
\password migration
\password appli
\password lecture
CREATE DATABASE monappli OWNER migration;
\c monappli
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO appli, lecture;
-- les tables seront créées par « migration », qui en sera propriétaire :
-- « appli » ne pourra ni les supprimer ni changer leur structure
ALTER DEFAULT PRIVILEGES FOR ROLE migration IN SCHEMA public
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO appli;
ALTER DEFAULT PRIVILEGES FOR ROLE migration IN SCHEMA public
  GRANT USAGE, SELECT ON SEQUENCES TO appli;
ALTER DEFAULT PRIVILEGES FOR ROLE migration IN SCHEMA public
  GRANT SELECT ON TABLES TO lecture;
```

## Docker Compose

Réseau `interne` sans Internet pour la base ; seul le proxy publie des ports (**Docker passe à travers
ufw**) ; jamais `/var/run/docker.sock` dans un conteneur exposé. Caddyfile : `appli:8000` et
`oauth2-proxy:4180` ; oauth2-proxy : `http_address = "0.0.0.0:4180"`, fichiers en `chown 65532` +
`chmod 400`. Secrets : `chmod 700 secrets`, `chmod 444 secrets/*.txt`, vérifier avec
`docker compose exec appli cat /run/secrets/db_appli`. Changer de version majeure de PostgreSQL :
sauvegarde et restauration, ou `pg_upgrade`.

```yaml
services:
  proxy:
    image: caddy:2.8
    ports:
      - "80:80"
      - "443:443"
      - "443:443/udp"
    volumes:
      - ./Caddyfile:/etc/caddy/Caddyfile:ro
      - caddy_data:/data
      - caddy_config:/config
    networks: [web]
    depends_on: [appli, oauth2-proxy]
    restart: unless-stopped

  oauth2-proxy:
    image: quay.io/oauth2-proxy/oauth2-proxy:v7.7.1
    command: --config=/etc/oauth2-proxy.cfg
    volumes:
      - ./oauth2-proxy.cfg:/etc/oauth2-proxy.cfg:ro
      - ./oauth2-proxy-admins.txt:/etc/oauth2-proxy-admins.txt:ro
    networks: [web]
    restart: unless-stopped

  appli:
    build: .
    # aucun « ports » : seul le proxy la joint
    environment:
      DB_HOST: db
      DB_USER: appli
      DB_PASSWORD_FILE: /run/secrets/db_appli
    secrets: [db_appli]
    read_only: true
    tmpfs: [/tmp]
    cap_drop: [ALL]
    security_opt: ["no-new-privileges:true"]
    networks: [web, interne]
    depends_on: [db]
    restart: unless-stopped

  db:
    image: postgres:16
    # jamais de « ports » ici
    environment:
      POSTGRES_USER: migration
      POSTGRES_DB: monappli
      POSTGRES_PASSWORD_FILE: /run/secrets/db_migration
    secrets: [db_migration, db_appli]
    volumes:
      - pgdata:/var/lib/postgresql/data
      - ./initdb:/docker-entrypoint-initdb.d:ro
    networks: [interne]
    restart: unless-stopped

networks:
  web:
  interne:
    internal: true

secrets:
  db_migration:
    file: ./secrets/db_migration.txt
  db_appli:
    file: ./secrets/db_appli.txt

volumes:
  caddy_data:
  caddy_config:
  pgdata:
```

```bash
#!/bin/sh
# initdb/10-roles.sh : lancé une seule fois, à la création de la base
set -e
psql -v ON_ERROR_STOP=1 -v mdp="$(cat /run/secrets/db_appli)" \
  --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<'SQL'
CREATE ROLE appli LOGIN PASSWORD :'mdp';
GRANT USAGE ON SCHEMA public TO appli;
ALTER DEFAULT PRIVILEGES FOR ROLE migration IN SCHEMA public
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO appli;
ALTER DEFAULT PRIVILEGES FOR ROLE migration IN SCHEMA public
  GRANT USAGE, SELECT ON SEQUENCES TO appli;
SQL
```

```dockerfile
FROM python:3.12-slim
RUN useradd --system --uid 10001 --create-home appli
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --require-hashes -r requirements.txt
COPY . .
USER appli
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
```

```
# .dockerignore : rien de secret dans l'image
.git
.env
secrets/
oauth2-proxy.cfg
initdb/
```
