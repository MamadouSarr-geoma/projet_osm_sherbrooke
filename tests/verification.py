#!/usr/bin/env python3
"""Vérifie l'intégrité des données et la portabilité du projet."""
import os, sqlite3, json, hashlib, csv
from pathlib import Path
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from qgis.core import *
root=Path(__file__).resolve().parents[1]
s=json.loads((root/'data/outputs/resultats.json').read_text())
app=QgsApplication([],False);app.initQgis();p=QgsProject.instance()
assert p.read(str(root/'Projet_OSM_Sherbrooke.qgz'))
invalid=[l.name() for l in p.mapLayers().values() if not l.isValid()]
assert not invalid,invalid
assert p.crs().authid()=='EPSG:32198'
assert len(p.layoutManager().layouts())==9
for r in s['inventaire']:
    f=root/'data/raw'/r['fichier']; assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256']
    with sqlite3.connect(f) as c:assert c.execute('pragma integrity_check').fetchone()[0]=='ok'
with sqlite3.connect(root/'data/processed/sherbrooke_analyse.gpkg') as c:
    assert c.execute('pragma integrity_check').fetchone()[0]=='ok'
    for r in s['inventaire']:
        name=r['theme']+'_'+r['geometrie']
        if r['retenues']:assert c.execute(f'SELECT count(*) FROM "{name}"').fetchone()[0]==r['retenues']
    assert c.execute('select count(distinct osm_uid),count(*) from poi_uniques').fetchone()==(s['poi_total'],s['poi_total'])
    b,po,km=c.execute('select sum(batiments),sum(poi),sum(km_voies) from grille_1km').fetchone()
    assert b==59484 and po==s['poi_total'] and abs(km-s['routes_km'])<.001
# Contrôle géométrique des données finales. Les auto-intersections de lignes sont un signal,
# pas une faute systématique (boucles et franchissements possibles).
gpk=root/'data/processed/sherbrooke_analyse.gpkg'
counts={};nosimple=[]
for r in s['inventaire']:
    if not r['retenues']:continue
    name=r['theme']+'_'+r['geometrie']
    l=QgsVectorLayer(str(gpk)+'|layername='+name,name,'ogr');assert l.isValid()
    assert l.crs().authid()=='EPSG:32198'
    count=0
    for f in l.getFeatures():
        geom=f.geometry()
        assert not geom.isEmpty() and geom.isGeosValid(),(name,f.id())
        count+=1
        if r['geometrie']=='lignes' and not geom.isSimple():
            nosimple.append({'couche':name,'osm_uid':f['osm_uid'],'classe':f['classe'],'fid_traite':f.id()})
    counts[name]=count
with (root/'data/outputs/lignes_non_simples.csv').open('w',encoding='utf-8-sig',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=['couche','osm_uid','classe','fid_traite'],delimiter=';');w.writeheader();w.writerows(nosimple)
print('Projet QGIS :',len(p.mapLayers()),'couches valides;',len(p.layoutManager().layouts()),'mises en page.')
print('Intégrité SQLite, SHA-256 des bruts, SCR, identifiants POI et bilans de grille : OK.')
print('Géométries traitées vérifiées:',sum(counts.values()),'; lignes non simples à examiner:',len(nosimple))
print('Toutes les assertions sont réussies.')
