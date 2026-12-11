# Documentation d'architecture, de fonctionnement, de droits et de sécurité

Demande de l'utilisateur du 11/12/2026 : chaque projet doit avoir une documentation qui montre
l'arborescence, les liens entre fichiers et fonctions, le fonctionnement complet, les diagrammes
de classes et de cas d'utilisation, les droits de chaque utilisateur et un registre de sécurité.

Tout va dans `docs/architecture/` (sauf `docs/SECURITE.md`). Diagrammes en **Mermaid** dans le
Markdown : GitHub les affiche, ce sont du texte (on voit les changements dans Git) et il n'y a rien
à installer. Au-delà d'une cinquantaine d'éléments, découper en plusieurs diagrammes. Chaque
document dit d'où il vient (fichier et ligne) et ce qui n'a pas été vérifié.

| Fichier | Contenu | Mise à jour |
|---|---|---|
| `CARTE_DU_CODE.md` | Arborescence, liens entre fichiers, fonctions, qui appelle qui (y compris les tests) | Généré : relancer le script avant un commit qui ajoute, renomme ou supprime des fonctions |
| `FONCTIONNEMENT.md` | La solution de bout en bout, en mots simples | À la main, quand un parcours change |
| `CLASSES.md` | Diagramme de classes et des structures de données | Quand une classe, une table ou un format change |
| `CAS_D_UTILISATION.md` | Acteurs et ce que chacun peut faire | Quand un parcours ou un rôle change |
| `DROITS_ET_ACCES.md` | Droits de chaque rôle, portée de chaque fonction ou route | À chaque route, commande ou rôle ajouté |
| `docs/SECURITE.md` | Registre : éléments testés, risques, tests d'intrusion, suggestions des juges | Après chaque test, juge ou correction |

## 1. Carte du code (`CARTE_DU_CODE.md`)

```
python .claude/skills/exigences/scripts/cartographier.py . --sortie docs/architecture/CARTE_DU_CODE.md
```

Sans dépendance. Il ne lit que les fichiers suivis par Git, donc jamais les données ignorées. Il
produit l'arborescence, un graphe Mermaid des liens entre fichiers (imports, `<script src>`), et pour
chaque fichier ses fonctions et classes avec leur ligne, ce qu'elles appellent et qui les appelle.
Python est analysé exactement ; JavaScript par motifs (approximatif : la carte le dit). `--json`
écrit aussi le graphe pour un outil.

**Graphify** (outil tiers, à installer seulement si l'utilisateur le veut) : graphe interactif
(`graph.html`), rapport `GRAPH_REPORT.md` et questions sur le code. Utile pour explorer un gros
projet, pas pour la documentation suivie par Git. Précautions (vérifiées le 11/12/2026) :
- dépôt officiel `github.com/Graphify-Labs/graphify`, paquet PyPI `graphifyy` (deux « y »). Il existe
  beaucoup de copies au nom proche : n'installer que celui-là, à une version épinglée
  (`uv tool install graphifyy==<version>`). Licence non vérifiée ;
- le code est lu sur la machine (tree-sitter), mais les documents et les images sont envoyés au
  service d'IA pour en tirer les concepts : jamais sur un dossier qui contient des données réelles
  ou des secrets ;
- `graphify-out/` reste hors de Git (`.gitignore`) ; pas de crochet Git (`graphify hook install`)
  sans accord de l'utilisateur.

## 2. Fonctionnement (`FONCTIONNEMENT.md`)

Pour quelqu'un qui découvre le projet :
1. **Les morceaux** et où ils tournent (PC de l'utilisateur, cloud, navigateur, services tiers),
   dans un `flowchart`.
2. **Le trajet des données** : ce qui entre, ce qui est gardé (où, combien de temps), ce qui sort,
   ce qui n'est jamais écrit. Une flèche par flux, avec le format (fichier, JSON, requête).
3. **Les parcours principaux** en `sequenceDiagram` (par exemple : une analyse, une commande, un
   dépôt de rapport, une connexion), avec les contrôles de sécurité sur le trajet.
4. **Les commandes** pour lancer chaque partie, et l'ordre des scripts.

## 3. Diagramme de classes (`CLASSES.md`)

`classDiagram` Mermaid des classes et `dataclass` (attributs typés, méthodes publiques, liens :
composition, héritage, `Protocol` et ses implémentations), des tables de la base et des formats
échangés (JSON, CSV). Pour un code sans classes (modules JavaScript), un diagramme des modules et
de leurs fonctions exportées. Citer le fichier et la ligne de chaque classe.

```mermaid
classDiagram
  class Commande {
    +str reference
    +str etat
    +list~Ligne~ lignes
    +payer(montant)
  }
  class Ligne {
    +str produit
    +int prix_fcfa
  }
  Commande "1" *-- "n" Ligne
```

## 4. Cas d'utilisation (`CAS_D_UTILISATION.md`)

Mermaid n'a pas de diagramme de cas d'utilisation : utiliser un `flowchart LR`, acteurs à gauche
(`(( ))`), cas dans un cadre « Système », un trait de chaque acteur vers ses cas. Acteurs à
prévoir : visiteur, client, analyste, administrateur, tâche planifiée, services tiers (IA, paiement,
hébergeur). Puis un tableau, un cas par ligne : acteur, but, conditions, étapes, résultat, droit
requis, route ou fonction, test qui le joue.

```mermaid
flowchart LR
  client((Client))
  admin((Administrateur))
  subgraph Systeme["Système"]
    c1([Commander un rapport])
    c2([Télécharger ses rapports])
    c3([Livrer un rapport])
  end
  client --- c1
  client --- c2
  admin --- c3
```

## 5. Droits et accès (`DROITS_ET_ACCES.md`)

1. **Rôles** : qui ils sont, comment on le devient, comment on le prouve (session, jeton, Access),
   combien de temps.
2. **Matrice** : chaque point d'entrée (route HTTP avec sa méthode, commande, bouton, tâche
   planifiée, fonction publique d'un module appelé de l'extérieur) en ligne, chaque rôle en colonne.
   Dans chaque case : refusé, ou autorisé avec sa **portée** (ses propres données, celles de tous,
   lecture seule, un seul fichier…). Puis où c'est contrôlé (`fichier:ligne`) et le test qui le
   prouve ; « non testé » sinon.
3. **Règles** : refus par défaut ; moindre privilège ; aucun point d'entrée absent de la matrice
   (le juge et le pentest le vérifient, un test peut comparer la liste des routes du code à celle du
   document).
4. **Secrets et comptes techniques** : quelle clé donne quel pouvoir, qui la détient, où elle est
   rangée (jamais sa valeur), comment la changer.

## 6. Registre de sécurité (`docs/SECURITE.md`)

Un seul endroit pour savoir ce qui a été testé et ce qui reste. Les avis des juges restent recopiés
tels quels dans `docs/AVIS_DU_JUGE.md`, les rapports de pentest dans `docs/pentest/` : le registre
les résume et y renvoie.

1. **Éléments testés** : un élément par ligne (route, formulaire, fichier reçu, cookie, en-tête,
   secret, dépendance, service tiers).

   | Élément | Risque (OWASP) | Gravité | Protection (`fichier:ligne`) | Vérifié par | Résultat | Date, commit | Reste |
   |---|---|---|---|---|---|---|---|

   « Vérifié par » nomme un test automatique, un pentest daté ou un juge daté. Sans preuve, écrire
   « non vérifié », jamais « sûr ».
2. **Risques connus et acceptés** : risque, pourquoi il est accepté, par qui (l'utilisateur
   seulement), jusqu'à quand.
3. **Tests d'intrusion** : date, commit, périmètre, environnement (conteneurs ou instance locale),
   verdict, lien vers le rapport.
4. **Suggestions des juges et des pentests** : une ligne par point (date, source, identifiant du
   point, résumé, état : corrigé avec le commit, plus tard avec la raison, refusé avec la raison,
   à décider par l'utilisateur).
