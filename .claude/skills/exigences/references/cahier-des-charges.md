# Cahier des charges : ce que l'utilisateur a demandé

Les demandes de l'utilisateur, datées, qui valent pour **tous ses projets**. Les demandes propres
à un projet sont dans `cahier-des-charges-<projet>.md` à côté de ce fichier, quand il existe.

**Le tenir à jour** : chaque nouvelle demande s'ajoute ici, datée, avec ses mots quand ils comptent.
Ce qui ne vaut que pour un projet va dans le cahier de ce projet. Une demande déjà détaillée dans une
autre référence n'est pas recopiée : on renvoie à cette référence.

## Façon de travailler

- **Le français, des mots simples**, et un compte rendu court : ce qui est fait et vérifié, ce qui
  ne l'est pas, les décisions qui lui reviennent.
- **Lui laisser ses choix** : offre, prix, design, textes, juridique, données personnelles. Poser
  la question avec des options et une recommandation.
- **Demande contraire à une règle** (par exemple des pseudos ou un profilage) (08/12/2026) : le
  dire, proposer des pistes qui respectent la règle, le laisser choisir, puis consigner son choix.
- **Juge indépendant** à chaque étape importante (07/12/2026). Après des corrections, un **juge
  neuf** vérifie les points bloquants. Avant d'écrire « corrigé », revérifier chaque point : le
  10/12/2026, un carnet a dit « tous corrigés » à tort, et c'est le second juge qui l'a vu.
- **Carnet de bord** à chaque décision (07/12/2026) : quoi, pourquoi, comment en mots simples, ce
  qui est écarté, qui décide, ce qui est vérifié. Le carnet raconte aussi les **difficultés
  rencontrées, les réflexions et les solutions** (11/12/2026) : ce qui a bloqué, ce qu'on a compris,
  ce qui a été fait, et la leçon à retenir.
- **Ce cahier des charges** reçoit ses nouvelles demandes (11/12/2026).
- **Pull requests** : en ouvrir ou en fusionner une seulement quand il le demande ; consigner la
  fusion dans le carnet.

## Documentation et sécurité (11/12/2026)

Le détail est dans `documentation.md` et dans le skill `pentest`.

- **Carte du code** : arborescence, liens entre fichiers et fonctions, qui appelle qui, à la manière
  de Graphify (script `scripts/cartographier.py` sans dépendance ; Graphify en option, avec ses
  précautions).
- **Fonctionnement complet** de la solution, en mots simples, avec ses parcours.
- **Diagrammes de classes et de cas d'utilisation**.
- **Droits et accès** : ce que chaque utilisateur peut faire, avec la portée de chaque fonction,
  méthode ou route, où c'est contrôlé et le test qui le prouve.
- **Registre de sécurité** : chaque élément testé, ses risques, les tests d'intrusion et les
  suggestions des juges, avec leur état.
- **Agent autonome de test d'intrusion** sur ses applications, dans des conteneurs isolés.

## Déploiement sécurisé (11/12/2026)

Le détail est dans le skill `deploiement`.

- **Schéma pour publier une appli web avec base SQL et panneau admin**, sécurisé, chez OVH et
  AWS : fait (page « Publier une appli sécurisée », jugée deux fois, version 4).
- **Proxy inverse, configuration Linux et Docker** : fait, configurations testées (Nginx, Caddy,
  oauth2-proxy dans un navigateur, systemd, PostgreSQL, Compose sans démon).
- **Un skill où l'agent étudie comment déployer l'application de façon sécurisée**, ajouté aux
  skills de chaque projet : fait (`deploiement`, séparé de `exigences` : construire et mettre en
  ligne ne se font pas au même moment ; les configurations d'un projet vont dans son dossier
  `deploiement/`, l'étude dans `docs/DEPLOIEMENT.md`). Jugé le 11/12/2026 et corrigé le même jour
  (Workers et mutualisé, sauvegardes, données personnelles, « qui fait quoi ») ; pas encore relu
  par un juge neuf.
- **Variante « admin seulement par WireGuard »** sur un VPS : proposée le 11/12/2026, en attente de
  sa réponse.

## Interface et textes

Le détail est dans `ux-ui.md`. Ses demandes, dans l'ordre :

- **Simple à installer et guidé** (06/12/2026) : un double-clic, une consigne et un bouton par écran.
- **Professionnel**, ni « enfantin » ni « cheap » quand le public est une entreprise ; aucun motif
  d'interface « générée par IA » (07/12/2026).
- **Responsive** de 320 px à l'écran large (07/12/2026, « respecte le responsive »).
- **Police du système** plutôt qu'une police « qui fait IA » (07/12/2026).
- **Thème clair et sombre**, avec un bouton pour changer (08/12/2026).
- **Style d'écriture et mise en page** (08/12/2026) : voir `ux-ui.md`.
- **Sans consigne de design**, aller voir les sites de référence du projet ou lui demander.

## Chiffres, graphiques et rapports (10/12/2026)

- **Ne rien promettre que l'outil ne produit pas** : un modèle de rapport montré aux clients doit
  pouvoir sortir de l'outil. Il a choisi de faire produire les graphiques par l'outil plutôt que
  d'appauvrir le modèle.
- **Les chiffres sont calculés par le code**, jamais par le service d'IA. Les calculs restent à part
  de la mise en forme, pour être testés seuls.
- **Graphiques sans bibliothèque lourde** et sous la CSP du projet. Un rapport à envoyer s'ouvre
  seul (aucun script, rien chargé d'Internet) et s'imprime en PDF.
- **Données exploitées dans le temps** : quand les fiches le permettent, ajouter des graphiques
  d'évolution par mois ; pour un abonnement, un tableau de bord mensuel dans l'espace client.
- **Honnêteté des chiffres** (règles nées des avis du juge) :
  - un chiffre tiré d'un petit échantillon est marqué « fragile » et n'est pas coloré en bon ou mauvais ;
  - un mois sans donnée laisse un trou sur la courbe, et l'année est écrite ;
  - les pourcentages affichés font 100 ;
  - une même définition pour un même indicateur partout (rapport, site, méthode) ;
  - un seuil écrit à deux endroits (par exemple en Python et en JavaScript) est comparé par un test.
- **Le site ne reçoit que des chiffres agrégés**, contrôlés et reconstruits par le serveur ; jamais
  les fiches ni un texte de commentaire.
