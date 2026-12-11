# Sécurité

Socle : **OWASP Top 10 2025** et une **CSP stricte**. Grille de vérification détaillée (pour
l'auteur avant commit, et pour le juge) : `juge/references/securite-owasp-csp.md`.

Chaque projet tient un **registre de sécurité** (`docs/SECURITE.md` : éléments testés, risques,
tests d'intrusion, suggestions des juges ; modèle dans `documentation.md`) et une matrice des
**droits et accès** (`docs/architecture/DROITS_ET_ACCES.md`). Les attaques réelles se font sur une
copie locale, dans des conteneurs, par l'agent du skill `pentest`.

## Web (sites, API, Workers)
- **A01 Accès** : chaque route vérifie qui appelle et ce qu'il peut voir (pas d'IDOR) ;
  administration refusée sans session admin, aussi en appel direct ; toute requête qui modifie
  vérifie l'origine (en-tête Origin + cookie `SameSite=Strict`, ou jeton anti-CSRF) ; GET ne
  modifie rien ; adresses fournies par l'utilisateur : `https` seulement, pas d'adresse interne.
- **A02 Configuration** : en-têtes CSP, `nosniff`, `frame-ancestors 'none'`/`X-Frame-Options: DENY`,
  `Referrer-Policy`, `Permissions-Policy`, HSTS ; `no-store` sur le privé ; `noindex` sur
  l'administration ; pas de page d'erreur bavarde ni de CORS `*` avec cookies.
- **A03 Chaîne d'approvisionnement** : zéro ou très peu de dépendances, versions bornées,
  verrouillage suivi ; aucun script tiers de CDN sans `integrity` ; actions CI épinglées.
- **A04 Cryptographie** : mots de passe en Argon2id (19 Mio, 2 passes), scrypt, bcrypt (coût 10)
  ou PBKDF2-SHA256 à 600 000 itérations (minimums OWASP), avec sel ; seule exception, Cloudflare
  Workers, qui refuse PBKDF2 au-delà de 100 000 itérations (`DEFAULT_MAX_PBKDF2_ITERATIONS` de
  workerd, vu le 11/12/2026) : y garder 100 000 et l'écrire dans `docs/LIMITES.md` ;
  comparaison à temps constant ; aléa cryptographique ; cookies
  `HttpOnly; Secure; SameSite=Strict`, sessions courtes, invalidées à la déconnexion.
- **A05 Injection** : SQL préparé uniquement ; `textContent`, jamais `innerHTML` avec une donnée ;
  pas d'`eval` ; échappement selon le contexte (HTML, CSV `= + - @`, en-têtes, chemins).
- **A06 Conception** : limites de débit (connexion, formulaires, envois), tailles bornées, états
  métier contrôlés, minimisation des données dès la conception.
- **A07 Authentification** : pas d'énumération, blocage après échecs, codes longs, session
  renouvelée à la connexion.
- **A08 Intégrité** : tout ce qui entre (JSON, fichiers, réponses d'API ou d'IA) validé par un
  schéma strict ; fichiers déposés vérifiés, bornés, jamais exécutés ni affichés inline.
- **A09 Journalisation** : échecs et refus comptés, sans donnée personnelle ni secret.
- **A10 Cas d'erreur** : messages clairs, état cohérent, échec fermé, aucun secret ni trace
  dans les messages.

## CSP
`default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'
<API utilisées>; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'`.
Donc aucun script, attribut `on…=` ni style en ligne : tout dans des fichiers. Jamais
`'unsafe-inline'`/`'unsafe-eval'` pour les scripts ; si l'en ligne est inévitable, nonce ou
empreinte. Vérifier l'en-tête servi et l'absence de violation dans la console (Playwright).
Pour un site ouvert depuis le disque (sans serveur), la mettre en `<meta>` quand c'est possible.

## Secrets
Jamais dans le dépôt, l'historique, les journaux, les captures ou les messages d'erreur. Variables
d'environnement (cloud) ou fichier de réglages dans le dossier personnel (PC). Fichiers de
configuration réelle ignorés par Git. Avertir si un fichier à secrets est sur le point d'être commité.

## Données personnelles (loi malienne n° 2013-015, APDP ; RGPD si l'Europe est concernée)
- **Minimisation** : ne collecter, envoyer et garder que le nécessaire ; rien d'identifiant sur
  le disque quand le projet l'interdit (traiter en mémoire, n'écrire que l'agrégat).
- Mesure d'audience : totaux par jour, sans IP ni identifiant d'appareil, cases sous un seuil
  (k = 5) masquées, refus possible (et Global Privacy Control respecté). La dire « minimisée »,
  pas « anonyme ».
- Enfants : aucun compte, aucune donnée.
- Sous-traitants (hébergeur, service d'IA) : annoncés, conditions vérifiées (conservation,
  entraînement, pays), mentionnés au registre des traitements et dans les contrats.

## Service d'IA (OWASP Top 10 pour les applications LLM)
- Fournisseur au choix de l'utilisateur, derrière une interface commune ; données envoyées
  anonymisées et minimales ; conditions de chaque fournisseur vérifiées avant usage commercial.
- Injection de consigne : données séparées des consignes (balises), sortie validée par schéma et
  repassée par les garde-fous (pas de citation, pas d'identifiant) avant affichage ou écriture.
- Coût borné (taille des demandes, nombre d'appels), erreurs du service expliquées sans la clé.

## Plateformes tierces
Respecter leurs conditions : pas de robot qui pilote un compte, pas de collecte automatisée
interdite, pas de code de contournement de la détection. API officielles ou navigation humaine.
