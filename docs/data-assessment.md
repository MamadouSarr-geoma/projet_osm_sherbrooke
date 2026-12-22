# Analyse des données

## 1. Sources des données

Les données géographiques utilisées dans ce projet proviendront principalement d'OpenStreetMap (OSM). Elles concerneront les bâtiments, le réseau routier et les points d'intérêt (POI) de la ville de Sherbrooke.

| Jeu de données | Source ou lien | Format | Date des données | Licence ou conditions |
| --- | --- | --- | --- | --- |
| Bâtiments | OpenStreetMap – https://www.openstreetmap.org/ | À déterminer | À acquérir et documenter | ODbL 1.0 |
| Réseau routier | OpenStreetMap – https://www.openstreetmap.org/ | À déterminer | À acquérir et documenter | ODbL 1.0 |
| Points d'intérêt (POI) | OpenStreetMap – https://www.openstreetmap.org/ | À déterminer | À acquérir et documenter | ODbL 1.0 |
| Limite administrative de Sherbrooke | Source à identifier | À déterminer | À vérifier | À vérifier |

La date exacte d'acquisition, les formats et les éventuelles sources complémentaires seront précisés lors de la collecte des données.

## 2. Description et adéquation

Les trois principales catégories de données étudiées sont les bâtiments, le réseau routier et les points d'intérêt.

| Jeu de données | Contenu et variables utiles | Couverture géographique et temporelle | Pertinence pour les objectifs |
| --- | --- | --- | --- |
| Bâtiments | Géométrie, type de bâtiment, nom et autres attributs disponibles. | Ville de Sherbrooke ; état au moment de l'acquisition. | Permet d'examiner la répartition spatiale et les caractéristiques des bâtiments. |
| Réseau routier | Géométrie, type de voie, nom, sens de circulation et autres attributs disponibles. | Ville de Sherbrooke ; état au moment de l'acquisition. | Permet d'étudier la représentation et les caractéristiques du réseau routier. |
| Points d'intérêt (POI) | Géométrie, catégorie, nom et autres attributs disponibles. | Ville de Sherbrooke ; état au moment de l'acquisition. | Permet d'examiner la distribution spatiale et la diversité des lieux répertoriés. |
| Limite administrative | Géométrie délimitant le territoire étudié. | Ville de Sherbrooke ; période à vérifier. | Permet de délimiter la zone d'étude et de faciliter l'extraction des données. |

Les champs réellement disponibles seront vérifiés après l'acquisition des données.

## 3. Système de coordonnées et unités

- **CRS de chaque couche :** à vérifier après l'acquisition des données.
- **Unités utilisées :** les coordonnées géographiques peuvent être exprimées en degrés. Les mesures de distance et de superficie nécessiteront un système de coordonnées projeté approprié.
- **Compatibilité ou conversion nécessaire :** vérifier les systèmes de coordonnées de référence de chaque couche et effectuer les transformations nécessaires dans QGIS ou Python afin de garantir la cohérence des analyses spatiales.

Le système de coordonnées projeté définitif sera choisi en fonction du territoire étudié et des opérations à réaliser.

## 4. Qualité, limites et risques

- **Qualité et complétude :** les données OpenStreetMap peuvent présenter des attributs manquants, des géométries invalides, des objets incomplets ou des différences de niveau de détail.
- **Limites ou biais connus :** la couverture géographique et la richesse attributaire peuvent varier selon les secteurs de Sherbrooke. Les données étant collaboratives, leur actualisation et leur précision peuvent être inégales.
- **Effet possible sur les résultats :** les lacunes et les différences de qualité peuvent influencer les indicateurs descriptifs, les comparaisons spatiales et l'interprétation des cartes produites.

Une exploration initiale sera réalisée afin d'identifier les problèmes éventuels. Des vérifications géométriques et attributaires seront ensuite effectuées pour évaluer la qualité des données disponibles.

Les constats définitifs seront présentés après l'acquisition et l'analyse des jeux de données.

## Bilan final des données

Les données ont été acquises depuis OpenStreetMap à l'aide de QuickOSM et enregistrées dans 16 fichiers GeoPackage.

| Caractéristique | Résultat |
|---|---|
| Enregistrements bruts | 97 481 |
| Enregistrements retenus | 93 207 |
| Enregistrements exclus après sélection | 4 274 |
| SCR initial | EPSG:4326 |
| SCR de traitement | EPSG:32198 |
| Géométries invalides selon GEOS | 0 |
| Lignes non simples à examiner | 154 |
| Géométries identiques à examiner | 13 |

Les données brutes ont été conservées séparément des données traitées. Le corpus complet est disponible dans la release v1.0.0 du dépôt.

L'absence du thème leisure, d'une limite municipale officielle et de données de référence indépendantes constitue une limite de l'étude.
