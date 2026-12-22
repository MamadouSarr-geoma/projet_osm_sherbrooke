Exploitation et évaluation de la qualité des données géographiques OpenStreetMap à Sherbrooke

## Présentation

Ce projet porte sur l'exploitation des données géographiques collaboratives OpenStreetMap (OSM) sur le territoire de la ville de Sherbrooke, au Québec. Il vise à extraire, organiser et évaluer la qualité des données relatives aux bâtiments, au réseau routier et aux points d'intérêt (POI), à l'aide de QGIS et de Python.

### Problématique

Dans quelle mesure les données OpenStreetMap permettent-elles de représenter les bâtiments, le réseau routier et les points d'intérêt de la ville de Sherbrooke ? Quelles sont leurs principales qualités et limites en matière de couverture, de cohérence géométrique et de richesse attributaire ?

### Objectifs

- Extraire et organiser les données OpenStreetMap relatives aux bâtiments, au réseau routier et aux points d'intérêt de Sherbrooke.
- Explorer les données et évaluer leur qualité géométrique et attributaire.
- Produire des indicateurs descriptifs et des cartes thématiques permettant d'illustrer les caractéristiques et les limites des données étudiées.
  
### Périmètre et limites

- **Territoire étudié :** ville de Sherbrooke, Québec. Les données seront étudiées selon leur état à la date de leur acquisition.
- **Résultats attendus :** couches géographiques organisées, tableaux descriptifs, indicateurs de qualité, cartes thématiques et interprétation des résultats.
- **Limites :** couverture potentiellement incomplète, attributs parfois absents, qualité variable selon les secteurs et absence de validation exhaustive sur le terrain.
  
## Architecture du système

```mermaid
flowchart TD
    A[Définition du territoire de Sherbrooke] --> B[Identification des données OpenStreetMap]
    B --> C[Acquisition des données]
    C --> D[Extraction des bâtiments, routes et POI]
    D --> E[Exploration et préparation des données]
    E --> F[Contrôle de la qualité géométrique et attributaire]
    F --> G[Calcul des indicateurs descriptifs]
    G --> H[Cartographie thématique]
    H --> I[Interprétation des résultats]
    I --> J[Documentation et présentation finale]

### Projet en équipe

| Membre | Rôle ou responsabilités |
| --- | --- |
| Mamadou Sarr | Acquisition, exploration et traitement des données OpenStreetMap, participation à l'évaluation de la qualité. |
| Aminata Sy | Documentation des sources, analyse des attributs, participation aux indicateurs et à la cartographie. |

Les responsabilités pourront être ajustées selon l'avancement du projet et les décisions prises en équipe.

## Bien démarrer

1. **Clarifier le projet** dans [la définition du projet](docs/project-definition.md) : problématique, objectifs, territoire étudié et méthodologie générale.
2. **Inventorier les données** dans [l'analyse des données](docs/data-assessment.md) : sources OpenStreetMap, types de données, formats, dates d'acquisition, licences et qualité.
3. **Décrire l'approche** dans [la conception de la solution](docs/solution-design.md) : acquisition, extraction, préparation, contrôle qualité et production cartographique.
4. **Préparer l'environnement** : configurer Python, QGIS et les bibliothèques nécessaires au traitement des données géographiques.
5. **Avancer par petites étapes** : vérifier les données et les résultats à chaque étape, puis consigner les décisions et les prochaines actions dans [le journal du projet](docs/project-journal.md).

Ne supposez pas que les données sont compatibles parce qu'elles s'ouvrent : vérifiez notamment leur CRS, leur emprise, leurs unités et leurs limites avant de les analyser.

### Validation des développements

Après chaque étape de traitement, les membres de l'équipe vérifient et valident les résultats obtenus.

Les vérifications portent notamment sur :
- La bonne acquisition et l'ouverture des données OpenStreetMap.
- La cohérence des géométries et des attributs.
- La validité des systèmes de coordonnées (CRS).
- La fiabilité des indicateurs descriptifs calculés.
- La conformité des cartes et des résultats aux objectifs du projet.

Une tâche ou une étape ne passe au statut `Terminé` qu'après vérification et validation par l'équipe.

Si les tests automatisés ne sont pas disponibles, des vérifications manuelles sont réalisées dans QGIS ou à l'aide de scripts Python.

## Données et reproductibilité

Les données géographiques utilisées dans ce projet proviendront principalement d'OpenStreetMap (OSM).

Les informations suivantes seront documentées afin de faciliter la reproductibilité des analyses :

- **Source des données :** OpenStreetMap.
- **Territoire :** ville de Sherbrooke, Québec, Canada.
- **Thèmes étudiés :** bâtiments, réseau routier et points d'intérêt (POI).
- **Date d'acquisition :** date exacte à laquelle les données seront téléchargées.
- **Formats des données :** formats géographiques adaptés aux traitements réalisés.
- **Préparation :** description des opérations de nettoyage, de vérification et de transformation effectuées.
- **Traitements :** scripts Python, outils QGIS et paramètres utilisés.
- **Résultats :** tableaux, indicateurs de qualité et cartes thématiques produits.

Les données brutes seront conservées séparément des données traitées et des résultats afin de faciliter le suivi des différentes étapes du projet.

Les sources, les licences et les éventuelles limites des données seront précisées dans la documentation.

### Sources des données du projet

Les données géographiques seront principalement issues d'OpenStreetMap.

Les catégories de données envisagées sont :
- Bâtiments.
- Réseau routier.
- Points d'intérêt (POI).

Pour chaque jeu de données, l'équipe documentera :
- La source et le lien d'accès.
- La date d'acquisition.
- Le format des données.
- La licence applicable.
- Le système de coordonnées de référence (CRS).
- Les limites et les problèmes de qualité identifiés.
NB: Les catégories et les sources restent à confirmer après l'exploration des données.

## Travail avec Git

### Pour tous les projets

- Au début de chaque séance de travail, récupérez les changements du dépôt distant avec `git pull --ff-only`. Si vous avez des modifications locales non enregistrées ou si Git signale un conflit, sauvegardez votre travail et résolvez la situation avant de poursuivre ; ne l’écrasez pas.
- Après validation des changements, publiez-les dans le dépôt distant avec des commits structurés : un changement cohérent par commit et un message concis, par exemple `docs: préciser le démarrage` ou `feat: suivre les décisions`.
- L’assistant IA peut aider à vérifier l’état Git, préparer les messages et exécuter les commandes si le dépôt le permet et si vous l’autorisez.
- Ne remplacez pas le travail d’une autre personne sans en discuter.
- Gardez les décisions sur les données, le CRS, les unités et les méthodes documentées.

### En équipe

- Décidez ensemble de la répartition des tâches et de la façon de signaler les blocages.
- Si vous connaissez les branches Git, utilisez une branche par tâche et faites relire les changements avant de les intégrer à la branche principale.
- Évitez de modifier simultanément les mêmes fichiers ; prévenez l’équipe si un fichier partagé doit changer.
- En cas de conflit, comparez les changements et convenez de la version à conserver au lieu de choisir au hasard.


## Structure du dépôt

Adaptez cette structure si le projet le nécessite.

```text
.
├── data/
│   ├── raw/         # Données OSM originales
│   ├── processed/   # Données préparées
│   └── outputs/     # Résultats produits
├── docs/            # Documentation du projet
├── src/             # Scripts Python
├── tests/           # Vérifications
└── dashboard/       # Page HTML et données du tableau de bord
    ├── index.html
    └── dashboard-data.json
```

## Afficher le tableau de bord

La page charge automatiquement `dashboard-data.json`. Pour l’afficher dans un navigateur :

1. Installez l’extension **Live Server** dans VS Code, si nécessaire.
2. Ouvrez `dashboard/index.html`, puis cliquez sur **Go Live** dans la barre d’état ou choisissez **Open with Live Server** dans le menu contextuel.
3. La page s’ouvre dans votre navigateur. Vous pouvez aussi ouvrir l’adresse locale fournie par Live Server dans le navigateur intégré de VS Code, si disponible.

Les milestones qui contiennent des sous-étapes se replient et se déplient en cliquant sur leur titre. Survolez leur nom pour afficher l’indication « Cliquer pour voir les sous-étapes ». Un seul milestone peut être ouvert à la fois.

## Identifiants de suivi

Utilisez des identifiants stables dans le journal et le tableau de bord : `M-01` pour une milestone, `T-001` pour une tâche et `D-001` pour une décision. Attribuez les numéros dans l’ordre, ne les réutilisez pas et conservez-les si le libellé ou le statut change.

Les sous-étapes du cadrage reprennent les rubriques des documents de définition, d’analyse des données et de conception. Les autres milestones contiennent des sous-étapes génériques à adapter. Modifiez `dashboard/dashboard-data.json` pour ajuster chaque statut (`À faire`, `En cours`, `Terminé`), ainsi que la phase et la progression globale.

Les décisions à suivre sont les choix qui ont un impact structurant sur l’architecture de la solution, les formats de données ou le flux de traitement ; les petits choix opérationnels n’ont pas besoin d’être listés. Utilisez le statut `Confirmée`, `En attente`, `Reportée` ou `Suspendue`. Le tableau sépare les décisions confirmées des points à suivre ; les décisions ouvertes ne sont pas présentées comme des choix pris. Le tableau de bord contient quatre décisions marquées `EXEMPLE FICTIF` pour illustrer les statuts : supprimez-les ou remplacez-les avant de l’utiliser pour un projet réel.

```json
{
  "id": "D-001",
  "date": "AAAA-MM-JJ",
  "decision": "[Décision confirmée]",
  "status": "Confirmée",
  "reason": "[Raison de la décision]"
}
```

Ajoutez les décisions confirmées et les points structurants à suivre au journal, en distinguant clairement leur statut. Laissez `decisions` vide si le projet n’a encore aucun de ces éléments.

## Outils et exécution

- **Langage ou environnement :** Python 3.
- **Bibliothèques et logiciels :** QGIS, Python, OSMnx et GeoPandas (selon les besoins du projet).
- **Installation :** La configuration de l'environnement Python et l'installation des bibliothèques nécessaires seront documentées au fur et à mesure du projet.
- **Exécution :** Les étapes d'acquisition, de préparation, d'analyse et de cartographie des données seront documentées afin de permettre la reproduction des traitements.
  
## Documentation du projet

- [Définition du projet](docs/project-definition.md)
- [Analyse des données](docs/data-assessment.md)
- [Conception de la solution](docs/solution-design.md)
- [Journal du projet](docs/project-journal.md)

## Références et remerciements

Les données géographiques utilisées dans ce projet proviendront principalement d'OpenStreetMap.

Les sources de données, les licences, les références méthodologiques et les contributions externes seront précisées dans la documentation du projet.

Nous remercions les contributeurs d'OpenStreetMap pour la mise à disposition des données géographiques collaboratives.


## Résultats et livrables

Projet réalisé par **Aminata Sy et Mamadou Sarr**.

L'étude repose sur 97 481 enregistrements OpenStreetMap, dont 93 207 ont été retenus après préparation et sélection thématique.

| Indicateur | Résultat |
|---|---:|
| Polygones de bâtiments | 59 484 |
| Longueur du réseau viaire | 2 996,4 km |
| Points d'intérêt uniques | 4 907 |
| Cartes thématiques | 9 |

## Téléchargement du projet complet

Le projet QGIS, les données géographiques, les scripts, les cartes et le rapport sont disponibles dans la section **Releases**, version **v1.0.0**.

Pour consulter le projet, télécharger l'archive ZIP, la décompresser entièrement et ouvrir `Projet_OSM_Sherbrooke.qgz` dans QGIS.

## Validation technique

Les contrôles automatisés portent sur l'intégrité des données, la validité géométrique, les systèmes de coordonnées, les identifiants, la cohérence des indicateurs et la portabilité du projet QGIS.

Les scripts et les résultats des tests sont disponibles dans les dossiers `src` et `tests`.

## Limites

L'évaluation concerne la qualité interne des données OSM. L'exhaustivité et l'exactitude positionnelle n'ont pas été validées à l'aide d'un référentiel indépendant. Les données du thème `leisure` n'ont pas été acquises.

## Source des données

© Contributeurs OpenStreetMap — Licence ODbL.

https://www.openstreetmap.org/copyright
