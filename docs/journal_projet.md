# Journal de projet
## 21 décembre 2026 — Réalisation et publication du projet

**Équipe :** Aminata Sy et Mamadou Sarr.

### Travaux réalisés
- Acquisition et préparation des données OpenStreetMap.
- Reprojection des couches en EPSG:32198.
- Évaluation de la qualité géométrique et attributaire.
- Calcul des indicateurs et réalisation des analyses spatiales.
- Production de neuf cartes thématiques.
- Création du projet QGIS et du tableau de bord.
- Exécution des tests automatisés.
- Rédaction du rapport scientifique.
- Publication des scripts, des résultats et des livrables sur GitHub.

### Difficultés rencontrées
- Échec de l'acquisition du thème leisure.
- Absence de référentiel indépendant pour évaluer l'exactitude externe.

### Prochaines étapes
- Relecture et validation du projet par les deux membres de l'équipe.
- Préparation de la présentation finale et remise du travail.
**Équipe : Aminata Sy et Mamadou Sarr.** Les actions techniques ci-dessous ont été effectuées sur l'archive reçue. La vérification et la validation finale par l'équipe restent à faire.

| Référence | Décision / résultat | Statut |
|---|---|---|
| M-01 | Inventaire de 16 GeoPackages, 97 481 enregistrements et intégrité des sources | Vérifié techniquement |
| D-001 | Garder les sources originales et filtrer sur la clé OSM explicite (4 274 exclusions) | Appliqué |
| D-002 | EPSG:32198, projection Québec Lambert métrique, pour mesures régionales | Appliqué |
| D-003 | Maillage 1 km sans limite officielle ; aucune inférence de couverture municipale absolue | Appliqué |
| D-004 | POI uniques par identifiant OSM, priorité des familles documentée | Appliqué |
| D-005 | Conserver les 13 répétitions WKB et les 154 lignes non simples comme alertes à contrôler | Appliqué |
| M-02 | Contrôles, calculs, GeoPackage harmonisé | Vérifié techniquement |
| M-03 | Projet QGIS, neuf cartes, rapport, dashboard | Produit |
| D-006 | leisure absent, limite officielle et référence indépendante absentes | À compléter si nécessaire |
| M-04 | Validation des interprétations et vérification par Aminata Sy et Mamadou Sarr | À faire par l'équipe |

## Prochaines actions recommandées
- Vérifier l'ouverture du projet sur l'ordinateur de l'équipe.
- Examiner les anomalies via les identifiants OSM.
- Ajouter une limite administrative officielle et des données de référence si l'évaluation absolue est requise.
- Relire et valider le rapport et les cartes avant remise.
