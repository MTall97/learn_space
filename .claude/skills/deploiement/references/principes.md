# Principes, options et plan de l'étude

Vérifiés le 11/12/2026 (documentation officielle consultée par le juge). Les noms de services et les
prix changent : revérifier et dater à chaque étude.

## Le schéma de base : zones et deux portes

```
Internet ── bordure (DNS, CDN, WAF, anti-DDoS) ── proxy ou répartiteur HTTPS ── appli (privée) ── base SQL (privée)
Administrateur ── porte d'identité (SSO + MFA) ─────────────────────────────── route admin de l'appli ──┘
```

- **Public** : seul le proxy est joignable (80, 443). L'appli n'écoute qu'en local (`127.0.0.1`)
  ou sur le réseau privé.
- **Admin** : sous-domaine à part (`admin.exemple.ml`) derrière une porte d'identité avec MFA ; le
  site public renvoie 404 sur toute route d'admin, **sans tenir compte de la casse** ni des `\`.
  L'appli revérifie le jeton (signature avec les clés du fournisseur, `iss`, `aud`, `exp`, rôle)
  et refuse ses routes d'admin quand l'hôte n'est pas celui de l'admin.
- **Porte en panne = admin fermé** (500 ou 502), jamais ouvert : à essayer.
- **Liste d'IP autorisées** : complément faible au Mali (CGNAT, adresses mobiles qui changent).
  Une limite de débit par IP bloque ensemble les clients d'un même opérateur : la garder large sur le
  proxy et limiter aussi par compte dans l'appli.

## Trois options

| | A. Serveur seul (VPS) | B. Architecture gérée | C. Sans serveur (Cloudflare Workers…) |
|---|---|---|---|
| Proxy | Nginx ou Caddy sur la machine | répartiteur de l'hébergeur | la plateforme |
| Base | PostgreSQL ou MySQL en local | base gérée en réseau privé | D1, base gérée externe |
| Admin | oauth2-proxy ou Cloudflare Tunnel + Access | ALB + Cognito (AWS), VPN (OVH) | Cloudflare Access + vérification du JWT |
| Entretien | mises à jour, sauvegardes, pare-feu à votre charge | moins de système, plus de réglages | presque rien côté système |
| Coûts fixes | un VPS | répartiteur, NAT, IPv4, base gérée : à l'heure | souvent gratuit au début |
| Pour qui | développeur seul, petit budget | trafic, disponibilité, équipe | site ou API légère |

Points d'attention :
- **B** : les serveurs privés ont besoin d'une sortie pour leurs mises à jour : Public Cloud Gateway
  (OVHcloud), NAT Gateway ou points de terminaison VPC (AWS). Un VPS OVHcloud n'entre a priori pas
  dans le vRack : à vérifier sur l'offre.
- **Coûts AWS** : ALB, NAT Gateway, IPv4 publiques et Verified Access se paient à l'heure même sans
  visiteur. Verified Access affiché à 0,27 $ par application et par heure le 11/12/2026 (près de
  200 $ par mois).
- **Cloudflare (Tunnel, proxy, Access)** déchiffre tout le trafic : à annoncer dans la politique de
  confidentialité ; s'il est devant un serveur, le serveur ne doit accepter que lui.

## Correspondance des couches

| Couche | OVHcloud | AWS |
|---|---|---|
| Bordure | anti-DDoS inclus, Edge Network Firewall ; CDN ou WAF externe | CloudFront, AWS WAF, Shield Standard, Route 53 |
| Répartiteur | Load Balancer OVHcloud | Application Load Balancer |
| Réseau privé | vRack, réseau privé Public Cloud | VPC, sous-réseaux privés, groupes de sécurité en chaîne |
| Sortie Internet | Public Cloud Gateway | NAT Gateway ou points de terminaison VPC |
| Appli | instances Public Cloud (VPS : option A) | ECS Fargate ou EC2 |
| Base SQL | bases gérées Public Cloud (MySQL, PostgreSQL) | RDS ou Aurora, accès public désactivé |
| Porte admin | VPN WireGuard, ou Cloudflare Access ou Tunnel | authentification OIDC de l'ALB (Cognito), Verified Access |
| Accès serveur | SSH par clé via VPN ou bastion ; secours : KVM, mode rescue | Session Manager ; secours : EC2 Serial Console |
| Secrets | KMS et Secret Manager OVHcloud (selon la région), ou fichier protégé | Secrets Manager, KMS |
| Sauvegardes | sauvegardes de la base gérée, Object Storage | sauvegardes RDS, AWS Backup, autre région |
| Journaux | Logs Data Platform | CloudTrail, CloudWatch, GuardDuty |

## Ce qui bloque chaque attaque (à reprendre dans l'étude)

| Attaque | Ce qui la bloque |
|---|---|
| Robot qui teste /admin | aucune route admin sur le site public (casse, `\`, `/api/admin`), porte d'identité |
| Mot de passe admin volé | MFA, jeton signé revérifié par l'appli |
| Force brute | limite sur /connexion, limite par compte, MFA |
| Données d'un autre client (IDOR) | contrôle de propriété à chaque requête |
| Injection SQL | requêtes paramétrées, compte SQL sans droit sur la structure |
| Base attaquée directement | aucune adresse publique, pare-feu |
| XSS, vol de session | cookie Secure HttpOnly SameSite, CSP stricte, échappement |
| CSRF | vérification de l'origine, jeton, SameSite |
| Faux en-tête Host | serveur par défaut qui refuse, liste d'hôtes dans l'appli |
| Fichier piégé | type et taille vérifiés, renommé, hors du dossier web |
| SSRF | liste d'adresses autorisées |
| Page d'erreur bavarde | débogage coupé, détail dans le journal seulement |
| Porte d'identité en panne | admin refusé, jamais ouvert |
| Secret dans Git ou une image | coffre, `.gitignore`, `.dockerignore`, rotation |
| Dépendance piégée | versions verrouillées avec empreintes, images à version fixe |
| Faille connue | mises à jour automatiques |
| Rançongiciel | sauvegardes hors du serveur, restauration testée |
| Attaque sans trace | journal des actions admin, alertes |
| DDoS | anti-DDoS et CDN |

Mots de passe des utilisateurs (minimum OWASP) : Argon2id 19 Mio et 2 passes, ou bcrypt coût 10,
ou PBKDF2-SHA256 600 000 itérations.

## Plan de `docs/DEPLOIEMENT.md`

1. **Ce qui est déployé** : composants, routes publiques et d'admin (renvoi à `DROITS_ET_ACCES.md`),
   données personnelles, secrets.
2. **Options étudiées** : tableau A / B / C pour ce projet, coûts vérifiés (date), risques.
3. **Choix de l'utilisateur** (date) et raisons ; ce qui est écarté.
4. **Schéma** de l'option retenue (Mermaid), avec les ports ouverts et fermés.
5. **Configurations** : liste des fichiers de `deploiement/`, avec pour chacun l'outil et la version
   qui l'ont testé, et ce qui n'a pas pu l'être.
6. **Mise en ligne, dans l'ordre** (ci-dessous) avec l'état de chaque étape.
7. **Secours** : s'enfermer dehors, restaurer une sauvegarde, couper l'admin.
8. **Entretien mensuel**.

## Mise en ligne, dans l'ordre

1. Compte de l'hébergeur : MFA, un utilisateur nominatif par personne, pas de clé sur le compte
   principal.
2. Option choisie par l'utilisateur.
3. Serveur : compte personnel avec sudo, clé SSH testée, puis SSH durci, puis pare-feu, chaque
   fois avec une 2e session ouverte.
4. Base et ses trois comptes ; sans adresse publique.
5. Appli sous son propre utilisateur, à l'écoute en local, débogage coupé.
6. Proxy en HTTP, certificat, puis HTTPS avec les en-têtes de sécurité.
7. Porte admin avec MFA, vérification du jeton dans l'appli, essai avec la porte arrêtée.
8. Secrets hors de Git, des images et des journaux.
9. Sauvegardes chiffrées hors du serveur et restauration testée.
10. Journaux et alertes.
11. Test d'intrusion sur une copie (skill `pentest`).

## Entretien mensuel

Mises à jour appliquées (système, images, dépendances) ; restauration d'essai ; revue des comptes
admin ; lecture du journal des actions admin et des refus ; `certbot renew --dry-run`.
