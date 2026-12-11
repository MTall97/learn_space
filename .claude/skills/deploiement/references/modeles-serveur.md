# Modèles de serveur : Linux, systemd, comptes SQL, sauvegardes, Docker

Testés le 11/12/2026 (détail sous chaque bloc) : sshd 9.6p1 (`sshd -T`) et ufw 0.36.2 par le juge ;
`systemd-analyze` 255 ; PostgreSQL 16 ; age 1.1 ; `docker compose config` (conteneurs non lancés,
pas de démon). Pas sur un vrai serveur.

Ces commandes se tapent **sur le serveur, par l'utilisateur** (voir « Qui fait quoi » dans
`SKILL.md`), une à une, en lisant le résultat. Les secrets sont tirés et collés par lui ; l'agent ne
les lit ni ne les affiche jamais.

## Préparer la machine (Debian, Ubuntu)

« moi » = votre compte. Garder une 2e session SSH ouverte pendant les étapes 3 et 4. Secours : KVM ou
mode rescue (OVHcloud), EC2 Serial Console ou Session Manager (AWS). Avec SSH par clé seulement,
fail2ban apporte peu.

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

# 5. mises à jour de sécurité automatiques, redémarrage à 4 h si le noyau change
sudo apt install unattended-upgrades
sudo dpkg-reconfigure -plow unattended-upgrades
sudo tee /etc/apt/apt.conf.d/52redemarrage >/dev/null <<'FIN'
Unattended-Upgrade::Automatic-Reboot "true";
Unattended-Upgrade::Automatic-Reboot-Time "04:00";
FIN
apt-config dump | grep -i 'automatic-reboot'
#    doit afficher "true" et "04:00"
```

**AWS (EC2)** : pas de mot de passe ; l'étape 1 change, car `ssh-copy-id` échoue. On entre avec la
clé choisie à la création de l'instance, sous le compte fourni (`ubuntu` sur Ubuntu), puis :

```bash
# sur votre PC : afficher votre clé publique, à copier
cat ~/.ssh/id_ed25519.pub
# sur le serveur, connecté en « ubuntu » :
sudo adduser moi
sudo usermod -aG sudo moi
sudo install -d -m 700 -o moi -g moi /home/moi/.ssh
echo 'ssh-ed25519 AAAA…votre-clé-publique… moi@pc' | sudo tee /home/moi/.ssh/authorized_keys >/dev/null
sudo chown moi:moi /home/moi/.ssh/authorized_keys
sudo chmod 600 /home/moi/.ssh/authorized_keys
# test dans une 2e fenêtre, puis la suite à partir de l'étape 2
ssh moi@adresse-du-serveur
sudo -v
```

Essais : bloc 3 lancé dans un dossier d'essai (le fichier contient les trois lignes) ; `sshd -T` avec
un `50-cloud-init.conf` qui met `PasswordAuthentication yes` → `no` (juge) ; fichier `52redemarrage`
lu par `apt-config` après `50unattended-upgrades` ; bloc AWS lancé sur un Ubuntu 24.04 de test (droits
700 et 600, propriétaire « moi »).

## Service systemd de l'appli

```bash
# secrets de l'appli : fichier de root, format CLE=valeur, une par ligne
sudo install -d -m 700 /etc/appli
sudo install -m 600 /dev/null /etc/appli/env
sudo nano /etc/appli/env
#    vous y tapez, par exemple :
#    DB_HOST=127.0.0.1
#    DB_USER=appli
#    DB_PASSWORD=le-mot-de-passe-du-compte-appli
#    (aucune guillemet ni espace autour de « = »)

sudo tee /etc/systemd/system/appli.service >/dev/null <<'FIN'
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
FIN
sudo systemctl daemon-reload
sudo systemctl enable --now appli
systemctl status appli --no-pager
```

## Service systemd d'oauth2-proxy

Après l'installation et la configuration de `modeles-proxy.md`.

```bash
sudo tee /etc/systemd/system/oauth2-proxy.service >/dev/null <<'FIN'
[Unit]
Description=Porte d'identité de l'administration (oauth2-proxy)
After=network-online.target
Wants=network-online.target

[Service]
User=oauth2-proxy
Group=oauth2-proxy
ExecStart=/usr/local/bin/oauth2-proxy --config=/etc/oauth2-proxy.cfg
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

[Install]
WantedBy=multi-user.target
FIN
sudo systemctl daemon-reload
sudo systemctl enable --now oauth2-proxy
systemctl status oauth2-proxy --no-pager
```

Essais : `systemd-analyze verify` sans erreur sur les deux fichiers et
`systemd-analyze security --offline=yes` : 4,3 « OK » pour chacun. Services non démarrés (pas de
systemd dans l'essai).

## Comptes PostgreSQL

Les tables appartiennent à « migration » : « appli » lit et écrit des lignes, sans pouvoir supprimer
ni modifier une table ; « lecture » lit seulement (statistiques, export). `listen_addresses =
'localhost'` est la valeur par défaut : la vérifier. Les migrations se lancent avec le compte
« migration », jamais avec « appli ».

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

Essais : DROP et ALTER refusés à « appli » (« must be owner »), CREATE TABLE refusé ; SELECT permis
et DELETE refusé à « lecture ». « lecture » ne peut pas faire `pg_dump` (pas de droit sur les
séquences) : les sauvegardes passent par le compte système `postgres`.

## Sauvegardes chiffrées hors du serveur

Principe : chaque nuit, `pg_dump`, chiffré avec une **clé publique** (age) ; la clé privée reste
sur le PC de l'utilisateur et une copie hors ligne, jamais sur le serveur. Un pirate du serveur ne
peut donc pas lire les anciennes sauvegardes. Copie envoyée hors du serveur (stockage objet d'un
autre hébergeur ou d'une autre région), avec une clé d'accès **qui ne peut pas supprimer** et une
règle de durée de vie du stockage (noms des réglages à vérifier chez l'hébergeur).

```bash
# 1. sur votre PC : la paire de clés (garder cle-sauvegarde.txt en lieu sûr, et une copie hors ligne)
age-keygen -o cle-sauvegarde.txt
#    affiche « Public key: age1… » : c'est la seule partie qui va sur le serveur

# 2. sur le serveur
sudo apt install age rclone
echo 'age1…votre-clé-publique…' | sudo tee /etc/appli/sauvegarde.pub >/dev/null
sudo install -d -m 700 /var/backups/appli
sudo rclone config      # distant nommé « hors-serveur » : à faire par vous, la clé reste sur le serveur

sudo tee /usr/local/sbin/sauvegarde-appli >/dev/null <<'FIN'
#!/bin/bash
# copie chiffrée de la base, gardée 14 jours ici et envoyée hors du serveur
set -euo pipefail
umask 077
DOSSIER=/var/backups/appli
FICHIER="$DOSSIER/monappli-$(date -u +%Y%m%dT%H%M%SZ).dump.age"
# en cas d'échec, aucun fichier à moitié écrit ne reste
trap 'rm -f "$FICHIER.part"' EXIT
# « postgres » se connecte en local sans mot de passe ; « lecture » n'a pas les droits nécessaires
runuser -u postgres -- pg_dump --format=custom monappli | age -R /etc/appli/sauvegarde.pub > "$FICHIER.part"
mv "$FICHIER.part" "$FICHIER"
rclone copy "$FICHIER" hors-serveur:sauvegardes-appli/
find "$DOSSIER" -name '*.dump.age' -mtime +14 -delete
FIN
sudo chmod 700 /usr/local/sbin/sauvegarde-appli

sudo tee /etc/systemd/system/sauvegarde-appli.service >/dev/null <<'FIN'
[Unit]
Description=Sauvegarde chiffrée de la base
[Service]
Type=oneshot
ExecStart=/usr/local/sbin/sauvegarde-appli
FIN
sudo tee /etc/systemd/system/sauvegarde-appli.timer >/dev/null <<'FIN'
[Unit]
Description=Sauvegarde chaque nuit
[Timer]
OnCalendar=*-*-* 03:15:00
RandomizedDelaySec=10m
Persistent=true
[Install]
WantedBy=timers.target
FIN
sudo systemctl daemon-reload
sudo systemctl enable --now sauvegarde-appli.timer
sudo systemctl start sauvegarde-appli.service      # une première fois, tout de suite
systemctl status sauvegarde-appli.service --no-pager
ls -l /var/backups/appli

# 3. restauration d'essai, chaque mois, sur votre PC ou une machine d'essai (jamais sur la base réelle)
age -d -i cle-sauvegarde.txt monappli-AAAAMMJJTHHMMSSZ.dump.age > essai.dump
createdb monappli_essai
pg_restore --no-owner --dbname=monappli_essai essai.dump
psql monappli_essai -c 'SELECT count(*) FROM une_table_importante;'
```

Essais (PostgreSQL 16, age 1.1) : sauvegarde chiffrée puis restaurée dans une base vide, mêmes
nombres de lignes ; fichier illisible sans la clé privée ; si `pg_dump` échoue (base inconnue), le
script s'arrête en erreur (code 1) et ne laisse aucun fichier, même partiel. Non essayés : `rclone` vers un vrai
stockage, le minuteur sous un vrai systemd (`systemd-analyze verify` seulement).

## Docker Compose

Réseau `interne` sans Internet pour la base ; seul le proxy publie des ports (**Docker passe à travers
ufw**) ; jamais `/var/run/docker.sock` dans un conteneur exposé. Fichiers dans `deploiement/` du
dépôt, l'appli à la racine. Caddyfile : `appli:8000` et `oauth2-proxy:4180` ; oauth2-proxy :
`http_address = "0.0.0.0:4180"`, fichiers en `chown 65532` + `chmod 400`. Changer de version majeure
de PostgreSQL : sauvegarde et restauration, ou `pg_upgrade`.

Secrets, tirés **sur le serveur, par l'utilisateur**, jamais dans Git :

```bash
cd deploiement
install -d -m 700 secrets
for s in db_admin db_migration db_appli db_lecture; do
  openssl rand -base64 32 | tr -d '\n' > secrets/$s.txt
done
chmod 444 secrets/*.txt          # lisibles dans les conteneurs ; le dossier reste à 700
docker compose config -q
docker compose up -d
docker compose exec appli test -r /run/secrets/db_appli && echo lisible
#    vérifie la présence du secret sans l'afficher : jamais « cat » sur un secret
docker compose run --rm migration
```

```yaml
# deploiement/compose.yaml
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
    build:
      context: ..
      dockerfile: deploiement/Dockerfile
    # aucun « ports » : seul le proxy la joint
    environment:
      DB_HOST: db
      DB_NAME: monappli
      DB_USER: appli
      DB_PASSWORD_FILE: /run/secrets/db_appli
    secrets: [db_appli]
    read_only: true
    tmpfs: [/tmp]
    cap_drop: [ALL]
    security_opt: ["no-new-privileges:true"]
    networks: [web, interne]
    depends_on:
      db:
        condition: service_healthy
    restart: unless-stopped

  # lancé à la main pour les migrations : docker compose run --rm migration
  migration:
    build:
      context: ..
      dockerfile: deploiement/Dockerfile
    profiles: [outils]
    command: ["python", "-m", "migrations"]    # la commande de migration de l'appli
    environment:
      DB_HOST: db
      DB_NAME: monappli
      DB_USER: migration
      DB_PASSWORD_FILE: /run/secrets/db_migration
    secrets: [db_migration]
    networks: [interne]
    depends_on:
      db:
        condition: service_healthy

  db:
    image: postgres:16
    # jamais de « ports » ici ; superutilisateur « postgres » réservé à l'entretien
    environment:
      POSTGRES_PASSWORD_FILE: /run/secrets/db_admin
    secrets: [db_admin, db_migration, db_appli, db_lecture]
    volumes:
      - pgdata:/var/lib/postgresql/data
      - ./initdb:/docker-entrypoint-initdb.d:ro
    networks: [interne]
    healthcheck:
      test: ["CMD", "pg_isready", "-U", "postgres", "-d", "monappli"]
      interval: 10s
      timeout: 5s
      retries: 5
    restart: unless-stopped

networks:
  web:
  interne:
    internal: true

secrets:
  db_admin:
    file: ./secrets/db_admin.txt
  db_migration:
    file: ./secrets/db_migration.txt
  db_appli:
    file: ./secrets/db_appli.txt
  db_lecture:
    file: ./secrets/db_lecture.txt

volumes:
  caddy_data:
  caddy_config:
  pgdata:
```

```bash
#!/bin/sh
# deploiement/initdb/10-roles.sh : lancé une seule fois, par le superutilisateur, à la création
# du volume. Les mots de passe sont lus par psql (\set `cat …`) : ils n'apparaissent pas dans ps.
set -e
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname postgres <<'SQL'
\set mdp_migration `cat /run/secrets/db_migration`
\set mdp_appli `cat /run/secrets/db_appli`
\set mdp_lecture `cat /run/secrets/db_lecture`
CREATE ROLE migration LOGIN PASSWORD :'mdp_migration';
CREATE ROLE appli LOGIN PASSWORD :'mdp_appli';
CREATE ROLE lecture LOGIN PASSWORD :'mdp_lecture';
CREATE DATABASE monappli OWNER migration;
\c monappli
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO appli, lecture;
ALTER DEFAULT PRIVILEGES FOR ROLE migration IN SCHEMA public
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO appli;
ALTER DEFAULT PRIVILEGES FOR ROLE migration IN SCHEMA public
  GRANT USAGE, SELECT ON SEQUENCES TO appli;
ALTER DEFAULT PRIVILEGES FOR ROLE migration IN SCHEMA public
  GRANT SELECT ON TABLES TO lecture;
SQL
```

```dockerfile
# deploiement/Dockerfile (construit depuis la racine du dépôt)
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
# .dockerignore, à la racine du dépôt (racine de la construction) : rien de secret dans l'image
.git
.env
deploiement/
```

Essais : `docker compose config -q` sans erreur depuis `deploiement/` (contexte de construction =
racine du dépôt) ; `10-roles.sh` lancé sur PostgreSQL 16 avec de faux secrets dans `/run/secrets` :
« migration » n'est pas superutilisateur et possède `monappli`, « appli » écrit mais ne peut pas
supprimer une table créée par « migration », « lecture » lit seulement. Conteneurs non lancés (pas
de démon) : le dire dans `docs/DEPLOIEMENT.md`.

## Garder les secrets hors de Git

```
# .gitignore, à la racine du dépôt
deploiement/secrets/
deploiement/*.cfg
deploiement/oauth2-proxy-admins.txt
.env
```

Dans Git, seulement des modèles aux valeurs inventées (`oauth2-proxy.cfg.exemple`) et la liste des
fichiers secrets à créer, dans `docs/DEPLOIEMENT.md`. Avant chaque commit de `deploiement/` :
`git diff --cached | grep -inE 'secret|password|mot.de.passe|BEGIN .*PRIVATE|age-secret-key'` ne
doit rien montrer d'autre que des noms de champs et des valeurs inventées.
