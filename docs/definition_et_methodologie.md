# Définition, analyse des données et conception

**Projet :** Exploitation et évaluation de la qualité des données géographiques OpenStreetMap à Sherbrooke.

**Équipe :** Aminata Sy et Mamadou Sarr.

## Objectifs

- Organiser les couches OSM de bâtiments, voies et POI.
- Évaluer leur qualité interne et leur richesse attributaire.
- Produire des indicateurs et cartes reproductibles.

## Acquisition

Les 16 GeoPackages proviennent de QuickOSM. Clés : building, highway, amenity, shop, healthcare, tourism. La requête leisure a échoué. Le nom heathcare est une faute présente dans les fichiers d'origine; il a été normalisé dans la base traitée. Les bytes des fichiers d'origine sont conservés et vérifiés par SHA-256. Le SCR brut est EPSG:4326. Les dates de sauvegarde ZIP ne sont pas des horodatages de contribution OSM.

## Conception

Acquisition → Inventaire → Sélection selon la présence de clé cible → Contrôles et projection → Indicateurs → Grille de densité → Cartes → Rapport et documentation.

La couche analytique conserve une sélection harmonisée des attributs d'usage; les champs originaux sont intégralement présents dans les GeoPackages sources. Les taux de remplissage par champ sont calculés sur tous les tags originaux. Les entités sont identifiables par fichier_src, fid_src et osm_uid.

## Dictionnaire des indicateurs

| Champ | Définition |
|---|---|
| brut | Nombre d'enregistrements originaux par fichier. |
| cle_absente, cle_no | Exclus pour clé cible absente ou valeur no. |
| retenues | Objets conservés après sélection et contrôle. |
| invalide_brut, vide_brut | Résultat du test GEOS / géométrie vide dans le brut. |
| geometrie_identique | Nombre d'occurrences WKB identiques à une précédente dans la même couche, conservées car identifiants distincts. |
| nb_tags | Champs de tags non vides, excluant fid, full_id, osm_id, osm_type. |
| adresse_ok | Présence de addr:housenumber ET addr:street (1) ou non (0). |
| nom_ok | Présence de name, name:fr ou name:en. |
| long_m, aire_m2 | Longueur / aire planimétrique après reprojection; 0 pour type non applicable. |
| batiments | Nombre d'empreintes polygonales affectées par point intérieur à la maille. |
| poi | Nombre d'identifiants uniques, affectés par point représentant l'objet. |
| km_voies | Longueur intersectée de toutes les lignes highway, en km, dans la maille. |
| km_principales | Longueur des classes motorway, trunk, primary, secondary, tertiary et leurs liens; residential, unclassified, living_street. |
| km_vitesse | Longueur des voies précédentes avec maxspeed non vide. |
| pct_adresse | Pourcentage de bâtiments avec adresse complète par maille. Null si aucun bâtiment. |
| pct_nom_poi | Pourcentage de POI avec nom dans la maille. Null si aucun POI. |
| pct_vitesse_km | Pourcentage de longueur des voies sélectionnées avec maxspeed. Null si aucune longueur éligible. |
| occupee | Au moins un bâtiment, POI ou une longueur de voie positive (1), sinon 0. |

Les POI uniques sont regroupés par full_id, qui inclut le type d'objet OSM. En cas d'appartenance multiple, l'ordre famille est santé > commerces > tourisme > équipements. Un polygone est représenté par un point intérieur, une ligne par un point à mi-longueur, un point par sa localisation. Aucune fusion fondée sur la seule proximité géographique n'a été imposée.

## Validation et limites

Tests : intégrité SQLite, empreintes SHA-256, cohérence SCR, validité GEOS, comptage brut/filtré, unicité POI, bilans de grille, relecture du projet. Les lignes non simples et coordonnées identiques sont journalisées. Pas de validation topologique complète, pas de base externe, pas de contour municipal ni de mesure d'exactitude absolue. Les résultats constituent une évaluation interne.
