# Historique des avis des juges sur ce skill

Résumé daté ; les avis complets sont gardés dans le dépôt privé où le skill a été écrit
(`docs/AVIS_DU_JUGE.md`), car ils citent des réglages d'un produit réel. Ne jamais recopier ici
de réglage de défense d'un produit, de chemin de session ni de donnée réelle : ce fichier est
copié dans des dépôts publics.

## 11/12/2026 : guide « Publier une appli sécurisée » (juge 1, puis juge neuf)

- Juge 1 : « pas prête ». Contournements de `/admin` (casse, `/api/admin`), `proxy_params` qui
  laisse passer un faux `X-Forwarded-For`, pas de serveur par défaut, certificat demandé trop tard,
  SSH fermé derrière un VPN pas encore installé, fichiers sans commande d'écriture, Docker qui
  passe à travers ufw, appli connectée en superutilisateur, coûts fixes AWS oubliés.
  Suites : tout corrigé et testé (Nginx 1.24, Caddy 2.8.4, oauth2-proxy 7.7.1, PostgreSQL 16).
- Juge neuf sur les deux points bloquants : la CSP bloquait le bouton de connexion d'oauth2-proxy
  (vu seulement dans Chromium) ; liste des admins non montée dans Docker ; fichiers en 600
  illisibles par l'uid 65532 ; fichier SSH jamais créé ; compte root seul ; question de `ufw
  enable` ; `/\admin`. Suites : tout corrigé, parcours de connexion réussi dans Chromium.

## 11/12/2026 : skill `deploiement` (commit f205e32)

Verdict : utilisable comme base supervisée pour un VPS une fois corrigés l'injection d'en-têtes et
la durée de session ; pas seul pour Workers, le mutualisé, les sauvegardes et les données
personnelles ; avis précédent avec des réglages d'un produit réel dans un dépôt public (bloquant).

Suites (même jour) :
- Avis complets retirés de ce fichier (remplacés par ce résumé) ; l'historique Git du dépôt public
  les contient encore : décision **en attente** de l'utilisateur (purger ou non).
- Nginx `rd=$request_uri` ; Caddy `{http.request.uri}` et blocage de `\` ; essais d'injection.
- oauth2-proxy : `cookie_expire` sous la durée du jeton, `__Host-`, SameSite, PKCE, journal des
  requêtes coupé ; MFA et rôle expliqués ; essai d'expiration dans Chromium.
- Section « Qui fait quoi » ; `test -r` au lieu de `cat` ; `.gitignore` ; vérification des
  déploiements automatiques avant un push.
- Sauvegarde chiffrée (age) avec restauration et cas d'échec essayés ; minuteur systemd.
- `plateformes.md` (Workers, mutualisé) ; données personnelles, journaux, exploitation, autres piles.
- Compose : contexte de construction, superutilisateur à part, « lecture », healthcheck,
  service de migration ; `10-roles.sh` réécrit et essayé.
- PBKDF2 harmonisé avec `exigences` et `juge` (plafond de Workers) ; ports ; ordre de mise en
  ligne (DNS, serveur de test, secrets tôt, pentest avant l'ouverture) ; variante AWS ; commandes
  d'écriture pour chaque fichier ; 5e connexion → 429 ; déclencheurs.

## 11/12/2026 : juge neuf sur les corrections (commit 58f7c1d)

- Confidentialité de la copie actuelle : conforme. Historique public : contient encore l'ancien
  avis (décision en attente de l'utilisateur).
- Injection d'en-têtes : corrigée, aucune redirection vers un autre site ; mais paramètres perdus
  après le premier `&` (contredit par le texte) et serveur 443 par défaut trop permissif.
- Durée de session : `cookie_expire = 50m` ne garantit rien si le jeton du fournisseur dure moins ;
  l'essai prescrit ne le voyait pas.

Suites (même jour) : retour par `X-Auth-Request-Redirect` posé par le proxy (paramètres gardés),
`return 444` sur le serveur 443 par défaut, reconnexion quand l'appli répond 401 (Nginx et Caddy),
durée du jeton à mesurer ; essais refaits (Nginx 1.24, Caddy 2.8.4, oauth2-proxy 7.7.1, Chromium).
