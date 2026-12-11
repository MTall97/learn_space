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
   d'admin joignable par le site public (casse, encodage, `\`, `/api/admin`, `Host`, SNI).
4. **Base et secrets** : base sans adresse publique ; compte de l'appli sans droit sur la structure ;
   aucun secret dans Git, une image, un journal ; sauvegarde et restauration prévues.
5. **En-têtes** : CSP complète et cohérente (une seule), HSTS, `nosniff`, Referrer-Policy,
   Permissions-Policy, `noindex` et `no-store` sur l'admin ; héritage des `add_header` de Nginx.
6. **Exactitude** : noms de services, prix et affirmations vérifiés sur les sources officielles ;
   options comparées honnêtement (coûts fixes, entretien) ; ce qui n'est pas testé est dit.
7. **OWASP A01 à A10** : conforme / défaut / sans objet, avec la preuve.
8. **Pédagogie** : un développeur seul suit-il sans se tromper (ordre, commandes sur le PC ou sur le
   serveur, termes expliqués) ?
