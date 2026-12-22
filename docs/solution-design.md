# Conception de la solution

## 1. Résultats attendus

Le projet vise à produire des données géographiques organisées, des indicateurs descriptifs et des cartes permettant d'évaluer certaines caractéristiques des données OpenStreetMap sur le territoire de Sherbrooke.

| Résultat ou livrable | Description et format | Objectif auquel il répond |
| --- | --- | --- |
| Données géographiques des bâtiments | Couche vectorielle contenant les bâtiments extraits d'OpenStreetMap. Format à préciser après acquisition. | Extraire et organiser les données relatives aux bâtiments. |
| Données géographiques du réseau routier | Couche vectorielle représentant les routes et leurs attributs disponibles. Format à préciser après acquisition. | Examiner la représentation et les caractéristiques du réseau routier. |
| Données géographiques des points d'intérêt | Couche vectorielle des POI disponibles sur le territoire étudié. Format à préciser après acquisition. | Analyser la répartition et les attributs des points d'intérêt. |
| Tableau d'indicateurs descriptifs | Tableau présentant des informations sur la couverture, la géométrie et les attributs des données. Format à préciser. | Évaluer les caractéristiques et certaines dimensions de la qualité des données. |
| Cartes thématiques | Cartes produites avec QGIS pour représenter les bâtiments, les routes et les points d'intérêt. Format PDF ou image à préciser. | Visualiser la distribution spatiale des données et leurs particularités. |
| Rapport final | Document présentant la méthodologie, les résultats, les cartes et leur interprétation. Format PDF. | Présenter les résultats et les limites de l'évaluation. |

## 2. Flux de traitement

Le traitement sera réalisé à partir des données OpenStreetMap couvrant le territoire de Sherbrooke. Les principales étapes prévues sont les suivantes :

| Étape | Données d'entrée | Traitement prévu | Résultat |
| --- | --- | --- | --- |
| 1. Définition du territoire | Limite administrative de Sherbrooke | Définir et vérifier le périmètre de l'étude. | Zone d'étude délimitée. |
| 2. Acquisition des données | Données OpenStreetMap | Extraire les bâtiments, le réseau routier et les points d'intérêt. | Données géographiques brutes. |
| 3. Organisation des données | Données géographiques brutes | Classer les données par catégorie et vérifier les formats et systèmes de coordonnées. | Données organisées. |
| 4. Exploration des données | Couches de bâtiments, routes et POI | Examiner les géométries, les attributs et la distribution spatiale. | Première description des données. |
| 5. Évaluation de la qualité | Données organisées et explorées | Examiner la couverture, la cohérence géométrique et la richesse des attributs. | Indicateurs et constats sur la qualité des données. |
| 6. Production cartographique | Données traitées et indicateurs | Réaliser des cartes thématiques dans QGIS. | Cartes des différentes catégories de données. |
| 7. Interprétation | Tableaux, indicateurs et cartes | Interpréter les résultats et identifier les limites des données. | Analyse des résultats et conclusions. |

### Schéma du flux de traitement

```mermaid
flowchart TD
    A[Définition du territoire de Sherbrooke] --> B[Acquisition des données OpenStreetMap]
    B --> C[Extraction des bâtiments, routes et POI]
    C --> D[Organisation et préparation des données]
    D --> E[Exploration géométrique et attributaire]
    E --> F[Évaluation de la qualité]
    F --> G[Calcul des indicateurs descriptifs]
    G --> H[Production des cartes thématiques]
    H --> I[Interprétation des résultats]
    I --> J[Rapport final]
```

## 3. Tests et vérifications

Des vérifications seront réalisées à différentes étapes du traitement afin de s'assurer que les données utilisées sont exploitables et que les résultats produits sont cohérents.

| Vérification | Méthode prévue | Résultat attendu |
| --- | --- | --- |
| Vérification du périmètre | Comparer l'emprise des données avec la limite administrative de Sherbrooke. | Les données correspondent au territoire étudié. |
| Vérification des géométries | Examiner les géométries et rechercher les objets invalides ou vides dans QGIS. | Identifier les éventuelles anomalies géométriques. |
| Vérification des systèmes de coordonnées | Contrôler le système de coordonnées de chaque couche. | Utiliser des systèmes de coordonnées cohérents pour les analyses. |
| Vérification des attributs | Examiner les champs disponibles et repérer les valeurs manquantes. | Identifier les attributs incomplets ou absents. |
| Vérification des doublons | Rechercher les entités géographiques potentiellement dupliquées. | Repérer les éventuels doublons. |
| Vérification des résultats | Comparer les tableaux d'indicateurs et les représentations cartographiques avec les données sources. | Obtenir des résultats cohérents et interprétables. |

Les tests seront effectués après l'acquisition et la préparation des données. Les anomalies observées, les corrections éventuellement réalisées et les limites constatées seront documentées dans le rapport final.


## Solution finale mise en œuvre

La solution repose sur QGIS, Python et PyQGIS. Les traitements sont organisés selon une chaîne reproductible comprenant :

1. L'acquisition et l'inventaire des données OSM.
2. La sélection des entités selon leurs attributs thématiques.
3. La vérification des géométries et la reprojection en EPSG:32198.
4. Le calcul des indicateurs de qualité géométrique et attributaire.
5. L'analyse spatiale à partir d'une grille de 1 km.
6. La production cartographique.
7. La génération automatique du rapport et du tableau de bord.
8. La validation technique par des tests automatisés.

### Architecture des scripts

| Script | Fonction |
|---|---|
| traitement.py | Préparation et analyse des données |
| cartographie.py | Création du projet QGIS et des cartes |
| rapport.py | Génération du rapport scientifique |
| dashboard.py | Génération du tableau de bord |
| verification.py | Contrôles automatisés |

La solution finale comprend 46 couches QGIS, neuf mises en page cartographiques, les résultats statistiques et un rapport scientifique de 16 pages.

La portabilité du projet a été testée avec succès.
