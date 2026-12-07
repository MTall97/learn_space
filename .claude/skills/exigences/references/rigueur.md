# Rigueur des analyses, des chiffres et des modèles

- **Honnêteté d'abord** : distinguer ce qui est mesuré, estimé, supposé ; dire « non vérifié »,
  « échantillon », « seuil non calibré » ; donner la taille de l'échantillon et la période.
- **Citer exactement** : une source par son identifiant (message, publication, commit) ; ne
  jamais compléter une citation, ni présenter un commentaire comme un fait ou un résultat.
- **Comparer à un témoin** : toute règle ou stratégie est comparée à une référence naïve (toute
  bougie, niveaux décalés, hasard, modèle en cascade) ; vérifier que ce qui est supposé arriver
  pouvait vraiment arriver (prix réellement atteint, données disponibles à la date).
- **Ne pas mélanger les époques ou les populations** sans le dire ; résultats par période.
- **Apprentissage automatique** : découpage entraînement/test par groupe (série, chaîne,
  producteur), jamais par segment ; le jeu de test n'est jamais filtré par un score du système
  comparé ; évaluation humaine du sens, pas seulement BLEU ; données synthétiques marquées et
  jamais en test. Ne pas annoncer un modèle « fiable » sans ce jeu de test.
- **Sources inaccessibles** (réseau bloqué, clé absente) : le dire, ne pas deviner, proposer ce
  que l'utilisateur peut lancer chez lui.
- **Exemples inventés** dans le dépôt quand les données réelles sont personnelles ou sous droits.
- **Chiffres d'un rapport** : reproductibles par un script nommé ; figures avec légende et source.
