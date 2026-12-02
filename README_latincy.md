# latincy

Ce dépôt fait partie du projet **Les divinités païennes dans la patristique latine : une approche computationnelle**. Vue d'ensemble, conventions d'annotation et données : voir [DATA](https://github.com/[utilisateur]/DATA).

Il contient le script de reconnaissance d'entités nommées avec LatinCy et ses sorties brutes.

## Rôle dans le pipeline

Entrée : texte brut produit par [workflow](https://github.com/[utilisateur]/workflow).
Sorties : résultats en HTML (lecture et vérification) et en CSV (quantification).

Le CSV est ensuite déposé dans `DATA/csv/` pour la relecture manuelle.

## Contenu

```
latincy/
  scripts/       script de reconnaissance
  sorties/
    html/        résultats pour la lecture
    csv/         résultats pour la quantification
```

## Utilisation

[À compléter : commande exacte à lancer, fichier d'entrée, fichier de sortie.]

Colonnes du CSV produit : `ID`, `Token`, `Lemma`, `Entity LatinCy`. Les mots non reconnus ont `O` dans `Entity LatinCy`. Les colonnes de correction manuelle sont ajoutées ensuite dans [DATA](https://github.com/[utilisateur]/DATA), qui décrit toutes les colonnes.

## Versions

À remplir précisément : elles expliquent les différences de résultats d'une exécution à l'autre.

- Python : [version]
- spaCy : [version]
- LatinCy, modèle utilisé : [nom et version du modèle]
- Date de l'exécution : [date]

## Limites connues

- LatinCy ne dispose pas d'une étiquette pour les divinités : les noms divins sont souvent classés `PERSON` ou `NORP`, ou ne sont pas détectés. L'étiquette `DEITY` est ajoutée à la main dans la phase de correction.
- Les épithètes, périphrases et dérivés de noms divins (isiaca, Saturnalia) ne sont pas repérés.
- [À compléter : faux positifs fréquents observés, par exemple des mots courants étiquetés `PERSON`.]

[À vérifier : la liste exacte des étiquettes produites par la version utilisée.]

## Résultats obtenus avec

Version de DATA : [v0.x]
