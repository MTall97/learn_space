# Grille : sécurité (OWASP Top 10 2025, CSP, et IA)

À juger sur le code et sur l'application en marche, avec des preuves : fichier:ligne, requête
envoyée (curl, Playwright) et réponse obtenue. Une protection écrite mais jamais essayée n'est pas
une protection : le juge l'essaie. Il ne teste que l'instance locale, jamais un site en production.

## OWASP Top 10 2025 (owasp.org/Top10/2025)

**A01 Contrôle d'accès défaillant** (SSRF compris)
- Chaque route vérifie qui appelle et ce qu'il a le droit de voir : changer un identifiant dans
  l'URL ou le corps (IDOR) donne-t-il accès aux données d'un autre client ?
- Routes d'administration : refusées sans session admin, aussi en appel direct à l'API.
- Toute requête qui modifie quelque chose vérifie l'origine (en-tête Origin, cookie
  `SameSite=Strict`, ou jeton anti-CSRF) ; une requête GET ne modifie rien.
- Une adresse fournie par l'utilisateur et appelée par le serveur (webhook, aperçu, « autre
  service ») : schéma `https` imposé, pas d'adresse interne, pas de redirection suivie à l'aveugle.
- Fichiers servis : pas de traversée de chemin (`../`), nom de téléchargement assaini
  (`Content-Disposition`), type de contenu imposé par le serveur.

**A02 Mauvaise configuration**
- En-têtes : CSP (plus bas), `X-Content-Type-Options: nosniff`, `frame-ancestors 'none'` ou
  `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`, HSTS ; `Cache-Control: no-store`
  sur les pages et réponses privées ; `noindex` sur l'administration.
- Pas de mode débogage, de page d'erreur bavarde (trace, chemin, version), de compte ou mot de
  passe par défaut, de route de test oubliée, de CORS `*` sur une API à cookie.

**A03 Chaîne d'approvisionnement logicielle**
- Dépendances : peu nombreuses, versions bornées, fichier de verrouillage suivi ; aucune
  dépendance ajoutée sans raison écrite. Scripts tiers chargés depuis un CDN : aucun, ou avec
  `integrity` (SRI). Actions GitHub épinglées. Rien n'est téléchargé puis exécuté sans vérification.

**A04 Défaillances cryptographiques**
- Mots de passe et codes : dérivation lente avec sel (Argon2id, scrypt, bcrypt, ou PBKDF2-SHA256
  à 600 000 itérations ; 100 000 sur Cloudflare Workers, son plafond, écrit dans les limites) ;
  jamais de hachage simple. Comparaison à temps constant. Jetons aléatoires par
  `crypto.getRandomValues` / `secrets`, jamais `Math.random`.
- Cookies de session : `HttpOnly; Secure; SameSite=Strict`, durée limitée, invalidés au
  changement de code et à la déconnexion. HTTPS partout (sauf `localhost`).

**A05 Injection** (XSS compris)
- SQL : requêtes préparées uniquement (`?` liés), jamais de concaténation.
- HTML : aucun `innerHTML` / `insertAdjacentHTML` / `document.write` avec une donnée ; `textContent`
  ou création d'éléments. Pas de `eval`, `new Function`, `setTimeout("…")`.
- Commandes système, chemins, en-têtes, CSV (cellule commençant par `= + - @`), Markdown rendu :
  chaque sortie est échappée pour son contexte.
- **IA** : injection de consigne (texte d'un commentaire, d'une page ou d'un fichier qui donne des
  ordres au modèle). Les données sont-elles séparées des consignes (balises), la sortie du modèle
  validée (schéma) et repassée par les garde-fous avant d'être affichée ou enregistrée ?

**A06 Conception non sûre**
- Limites de débit sur la connexion, les formulaires et les envois ; taille des requêtes et des
  fichiers bornée ; états métier contrôlés (transitions permises seulement).
- Minimisation : ce qui n'est pas nécessaire n'est ni demandé, ni stocké, ni journalisé.

**A07 Défaillances d'authentification**
- Pas d'énumération (même réponse pour code inconnu et code faux), blocage après plusieurs
  échecs, codes assez longs, sessions renouvelées après connexion, déconnexion effective côté serveur.

**A08 Intégrité des logiciels et des données**
- Données reçues (JSON, fichiers, réponses d'API, réponses collées d'une IA) : validées par un
  schéma strict, types et tailles ; désérialisation sûre (pas de `pickle` sur des données reçues).
- Fichiers déposés : type vérifié par le contenu, taille bornée, jamais exécutés ni servis inline.

**A09 Journalisation et alertes**
- Les échecs d'authentification et les refus d'accès sont comptés ou journalisés **sans** donnée
  personnelle, clé, code ni texte de commentaire. Quelqu'un est prévenu d'une anomalie ?

**A10 Mauvaise gestion des conditions exceptionnelles**
- Chaque erreur (réseau, quota, réponse mal formée, base indisponible) donne un message clair et
  un état cohérent ; on échoue fermé (refus), jamais ouvert. Les messages d'erreur ne contiennent
  ni clé, ni jeton, ni trace interne.

## CSP (Content-Security-Policy)

Vérifier l'en-tête réellement servi (`curl -I`), pas seulement le fichier de configuration.
- Minimum attendu : `default-src 'self'; script-src 'self'; object-src 'none'; base-uri 'none';
  form-action 'self'; frame-ancestors 'none'`, `connect-src` limité aux API utilisées,
  `img-src 'self' data:` au plus.
- Défauts : `'unsafe-inline'` ou `'unsafe-eval'` dans `script-src` ; `*`, `https:` ou `data:`
  dans `script-src` ; domaines tiers non justifiés ; `default-src` absent ; CSP seulement en
  `<meta>` (sans `frame-ancestors`).
- Le code doit s'y plier : aucun `<script>` ni attribut `onclick=` en ligne, aucun `style=` si
  `style-src` refuse `'unsafe-inline'`. Ouvrir chaque page avec Playwright et relever les
  violations de CSP dans la console : il ne doit y en avoir aucune.
- Mieux, si le site a des scripts en ligne indispensables : nonce ou empreinte (`'sha256-…'`) et
  `'strict-dynamic'`, jamais `'unsafe-inline'`. Envisager `require-trusted-types-for 'script'`.
- Une CSP de rapport seul (`Report-Only`) n'est pas une protection.

## Applications locales, scripts et IA

- **Secrets** : aucune clé, aucun jeton ni mot de passe dans le dépôt, l'historique, les journaux,
  les captures ou les messages d'erreur ; variables d'environnement ou fichier de réglages hors
  du dépôt. Chercher : `git log -p | grep -iE "api[_-]?key|secret|token|password"`.
- **Données personnelles** : rien d'identifiant écrit sur le disque si le projet l'interdit ;
  vérifier les fichiers réellement produits, pas seulement le code.
- **Service d'IA** (OWASP Top 10 pour les applications LLM) : injection de consigne (ci-dessus),
  divulgation de données envoyées au fournisseur (conditions d'utilisation, entraînement), sortie
  non validée, coût non borné (taille des demandes, nombre d'appels). Le fournisseur et ses
  conditions sont-ils annoncés à l'utilisateur ?
