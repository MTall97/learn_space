# Option C (Cloudflare Workers) et hébergement mutualisé

Rien de cette page n'a été lancé sur un vrai compte. Les faits Cloudflare viennent de la
documentation officielle lue le 11/12/2026 (adresses ci-dessous) ; les points sur l'hébergement
mutualisé sont « à vérifier » chez l'hébergeur. Revérifier et dater à chaque étude.

## Cloudflare Workers (avec D1, R2, Access)

Points à vérifier dans `wrangler.toml` ou `wrangler.jsonc` et sur le tableau de bord :

| Point | Réglage ou commande | Source (lue le 11/12/2026) |
|---|---|---|
| Pas d'adresse `*.workers.dev` publique à côté du domaine | `workers_dev = false` ; par défaut `true` quand il n'y a ni `route` ni `routes` | developers.cloudflare.com/workers/wrangler/configuration/ |
| Pas d'adresses de prévisualisation ouvertes | `preview_urls = false` ; sans réglage, la valeur existante n'est pas changée | même page |
| Secrets hors du dépôt | `npx wrangler secret put NOM` (tapé par l'utilisateur) ; jamais dans `vars` | même page |
| Admin | application Cloudflare Access avec règle MFA ; le Worker vérifie `Cf-Access-Jwt-Assertion` : signature (clés de `https://<équipe>.cloudflareaccess.com/cdn-cgi/access/certs`, pas une clé recopiée), `iss` = `https://<équipe>.cloudflareaccess.com`, `aud` contient l'étiquette AUD, `exp` | developers.cloudflare.com/cloudflare-one/identity/authorization-cookie/validating-json/ |
| Limite de débit | liaison `ratelimits` (`name`, `namespace_id`, `simple.limit`, `simple.period` de 10 ou 60 s), Wrangler 4.36.0 ou plus ; compte approximatif, par emplacement | developers.cloudflare.com/workers/runtime-apis/bindings/rate-limit/ |
| Sauvegardes D1 | Time Travel : retour à n'importe quelle minute des 7 derniers jours (gratuit) ou 30 jours (payant) ; en plus, export régulier hors de Cloudflare : `npx wrangler d1 export <base> --remote --output=./base.sql`, chiffré (age) comme dans `modeles-serveur.md` | developers.cloudflare.com/d1/reference/time-travel/ et /d1/best-practices/import-export-data/ |
| R2 privé | privé par défaut ; ne pas activer `r2.dev` (réservé au développement, limité en débit) ; servir les fichiers par le Worker, après contrôle des droits | developers.cloudflare.com/r2/buckets/public-buckets/ |
| Mots de passe | PBKDF2 plafonné à 100 000 itérations par la plateforme (`DEFAULT_MAX_PBKDF2_ITERATIONS` de workerd) : le noter dans `docs/LIMITES.md` | code source de workerd |
| Déploiement par la CI | jeton d'API limité au seul compte et aux seuls droits nécessaires (édition des Workers), stocké dans les secrets de la CI ; noms exacts des droits à vérifier sur le tableau de bord | à vérifier |
| Déploiement automatique | intégration Git de Cloudflare ou action de CI : savoir quelles branches publient, et si les autres branches créent des versions de prévisualisation | à vérifier sur le tableau de bord |

Essais possibles en local : `npx wrangler dev` (si Wrangler est installé), tests du Worker sous Node
avec de faux `env` ; la vérification du JWT d'Access avec une clé générée par les tests. Dire que
le vrai Access n'a pas été essayé.

## Hébergement mutualisé (O2switch, cPanel…)

Pas de root : ni pare-feu, ni SSH durci, ni systemd. La sécurité tient à l'appli, au compte
d'hébergement et à la façon d'envoyer les fichiers. Tout est **à vérifier** sur l'offre.

- **Compte** : mot de passe unique et MFA sur l'espace client et cPanel (si l'offre le permet).
- **Envoi des fichiers** : SFTP ou SSH par clé de préférence ; à défaut FTPS avec vérification du
  certificat (empreinte épinglée si l'émetteur n'est pas reconnu), jamais FTP en clair. Un compte
  FTP dédié, limité au dossier du site. Identifiants dans les secrets de la CI.
- **Appli Node ou Python** : par l'outil de cPanel (« Setup Node.js App » ou « Setup Python App »,
  Passenger) ; fichiers de configuration et données **hors du dossier web** (`public_html`), ou
  protégés par un `.htaccess` qui refuse tout accès, vérifié par une requête.
- **Base** : MySQL ou MariaDB créée dans cPanel, un utilisateur par usage, avec les seuls droits
  nécessaires (`SELECT, INSERT, UPDATE, DELETE` pour l'appli) ; pas d'accès distant (« Remote
  MySQL » vide).
- **HTTPS** : certificat fourni par l'hébergeur (AutoSSL), redirection forcée vers HTTPS, en-têtes
  de sécurité dans `.htaccess` (`Header always set …`), vérifiés par `curl -I`.
- **Admin** : pas de porte d'identité possible sur le serveur ; la mettre devant (Cloudflare
  Access avec le domaine chez Cloudflare) ou dans l'appli (MFA de l'appli). Bloquer les routes
  d'admin du site public comme ailleurs.
- **Sauvegardes** : celles de l'hébergeur (JetBackup chez O2switch, à vérifier) ne suffisent pas ;
  ajouter une copie chiffrée hors de l'hébergeur (export par une tâche cron de cPanel, ou par la
  CI).
- **Journaux** : ceux de l'hébergeur (accès Apache, IP comprises) ne se règlent pas toujours :
  vérifier leur durée et l'annoncer.
- **Mises à jour** : le système est à l'hébergeur ; les dépendances de l'appli restent à vous.
