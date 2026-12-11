# Grille du juge pour un déploiement

À joindre à la consigne du skill `juge`, avec `juge/references/securite-owasp-csp.md`. Le juge
**lance** les configurations (outils de `verification.md`) au lieu de les lire seulement, et passe
la porte d'identité dans un vrai navigateur.

1. **Copier-coller dans l'ordre** : un débutant peut-il s'enfermer dehors (SSH, pare-feu, root),
   laisser le mot de passe SSH actif sans le voir, ou croire un réglage appliqué alors que le fichier
   n'est jamais écrit ? Que dit le texte en cas d'échec ?
2. **Chaque fichier fonctionne-t-il tel qu'écrit** avec la version annoncée (syntaxe, ordre des
   étapes, certificat, droits des fichiers montés, chemins) ?
3. **Porte d'administration** : sans session → connexion → retour sur la page demandée avec le
   jeton, **dans un navigateur** ; jeton forgé remplacé ; porte arrêtée = refus ; aucune route
   d'admin joignable par le site public (casse, encodage, `\`, `/api/admin`, `Host`, SNI) ;
   injection d'en-têtes par `%0d%0a` en HTTP/1.1 ; redirection vers un autre site ; paramètres
   gardés au retour ; durée de session < durée **réelle** du jeton du fournisseur, et reconnexion
   quand l'appli refuse un jeton expiré ; comment le MFA est imposé et d'où vient le rôle.
4. **Base et secrets** : base sans adresse publique ; compte de l'appli sans droit sur la structure ;
   aucun secret dans Git, une image, un journal **ni affiché par une commande** (`cat`) ;
   `.gitignore` de `deploiement/` ; sauvegarde chiffrée et restauration **essayées**.
4 bis. **Qui fait quoi** : l'agent ne tape rien sur un serveur sans accord ; un push ne déploie
   rien par surprise (workflows, intégration Git de l'hébergeur) ; actions irréversibles confirmées.
4 ter. **Données personnelles et journaux** : IP et adresses complètes dans les journaux (proxy,
   porte, appli, CDN), durée de conservation, transferts hors du Mali, renvoi à la loi et à l'APDP.
5. **En-têtes** : CSP complète et cohérente (une seule), HSTS, `nosniff`, Referrer-Policy,
   Permissions-Policy, `noindex` et `no-store` sur l'admin ; héritage des `add_header` de Nginx.
6. **Exactitude** : noms de services, prix et affirmations vérifiés sur les sources officielles ;
   options comparées honnêtement (coûts fixes, entretien) ; ce qui n'est pas testé est dit ;
   l'hébergement réel du projet (Workers, mutualisé…) est couvert, pas seulement le VPS.
6 bis. **Confidentialité du skill et des avis** : aucun réglage de défense d'un produit réel ni
   chemin de session dans ce qui est copié dans un dépôt public.
7. **OWASP A01 à A10** : conforme / défaut / sans objet, avec la preuve.
8. **Pédagogie** : un développeur seul suit-il sans se tromper (ordre, commandes sur le PC ou sur le
   serveur, termes expliqués) ?
