#!/usr/bin/env python3
"""Traitement reproductible des GeoPackages QuickOSM. Exécuter avec Python QGIS 3.40."""
import os, sys, csv, json, math, hashlib, sqlite3, statistics
from pathlib import Path
from collections import Counter, defaultdict
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from qgis.core import *
from qgis.PyQt.QtCore import QVariant
root=Path(__file__).resolve().parents[1]
raw=root/'data/raw'; proc=root/'data/processed'; out=root/'data/outputs'
proc.mkdir(exist_ok=True,parents=True);out.mkdir(exist_ok=True,parents=True)
gpkg=proc/'sherbrooke_analyse.gpkg'
if gpkg.exists(): gpkg.unlink()
app=QgsApplication([],False);app.initQgis()
project=QgsProject.instance();crs=QgsCoordinateReferenceSystem('EPSG:32198');project.setCrs(crs)
geomnames={'polygones':'MultiPolygon','lignes':'MultiLineString','points':'MultiPoint'}
keys={'buildings':'building','routes':'highway','amenity':'amenity','shop':'shop','heathcare':'healthcare','tourism':'tourism'}
themes={'building':'Bâtiments','highway':'Réseau viaire','amenity':'Équipements','shop':'Commerces','healthcare':'Santé','tourism':'Tourisme'}
poi_keys=['amenity','shop','healthcare','tourism']
# Sélection des routes motorisables conventionnelles : pas un filtre réglementaire d'accès.
major={'motorway','motorway_link','trunk','trunk_link','primary','primary_link','secondary','secondary_link','tertiary','tertiary_link','unclassified','residential','living_street'}
def val(v):
    if v is None or QgsVariantUtils.isNull(v):return ''
    return str(v).strip()
def memory(geom,name,fields):
    l=QgsVectorLayer(geom+'?crs=EPSG:32198',name,'memory')
    l.dataProvider().addAttributes([QgsField(k,t) for k,t in fields]);l.updateFields();return l
S=QVariant.String; I=QVariant.Int; D=QVariant.Double
def write(layer,name):
    opt=QgsVectorFileWriter.SaveVectorOptions();opt.driverName='GPKG';opt.layerName=name
    if gpkg.exists():opt.actionOnExistingFile=QgsVectorFileWriter.CreateOrOverwriteLayer
    res=QgsVectorFileWriter.writeAsVectorFormatV3(layer,str(gpkg),project.transformContext(),opt)
    if res[0]!=QgsVectorFileWriter.NoError:raise RuntimeError(res)
    print('écrit',name,layer.featureCount(),flush=True)
def add(l,g,attrs):
    f=QgsFeature(l.fields());f.setGeometry(g);f.setAttributes(attrs);return f
def save_csv(name,rows):
    if not rows:return
    with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter=';');w.writeheader();w.writerows(rows)
def gridid(p):return (math.floor(p.x()/1000),math.floor(p.y()/1000))
def gridstr(c):return f'{c[0]}_{c[1]}'
def newcell():return dict(batiments=0,bat_adresse=0,poi=0,poi_nom=0,km_voies=0.,km_principales=0.,km_vitesse=0.)
grid=defaultdict(newcell); extent=QgsRectangle(); extent.setNull()
poi={}; cross=Counter(); inventories=[]; attributes=[]; categories=[]; exceptions=[]; quality=[]; geomdup=Counter()
theme_ids=defaultdict(set); summaries=defaultdict(Counter)
building_area=[]; road_lengths=[]; seen_geom=defaultdict(set)
common=[('nom',S),('adresse_num',S),('adresse_rue',S),('code_postal',S),('niveaux',S),('surface',S),('vitesse',S),('voies',S),('sens_unique',S),('horaires',S),('site_web',S),('telephone',S),('accessibilite',S)]
fields=[('osm_uid',S),('osm_type',S),('osm_id',S),('theme',S),('classe',S)]+common+[('nb_tags',I),('adresse_ok',I),('nom_ok',I),('repare',I),('long_m',D),('aire_m2',D),('fichier_src',S),('fid_src',I)]
# Priorité polygones, lignes, points pour les doublons d'identifiants intra-thème.
paths=sorted(raw.glob('*.gpkg'),key=lambda p:(p.name.split('_')[1], ['polygones','lignes','points'].index(p.stem.split('_')[-1])))
for p in paths:
    a=p.stem.split('_');key=keys[a[1]];kind=a[-1];lname=key+'_'+kind
    with sqlite3.connect(p) as conn:
        table=conn.execute('select table_name from gpkg_contents where data_type="features"').fetchone()[0]
        assert conn.execute('pragma integrity_check').fetchone()[0]=='ok'
    src=QgsVectorLayer(str(p)+'|layername='+table,p.stem,'ogr');assert src.isValid()
    xform=QgsCoordinateTransform(src.crs(),crs,project)
    layer=memory(geomnames[kind],lname,fields)
    counts=Counter(); tagcnt=Counter(); cats=Counter(); clslen=Counter(); clsarea=Counter()
    names=src.fields().names(); idx={n:i for i,n in enumerate(names)}
    attrnames=[n for n in names if n not in ('fid','full_id','osm_id','osm_type')]
    output=[]; total_tags=0; rawids=set()
    for f in src.getFeatures():
        counts['brut']+=1; attrs=f.attributes()
        def get(n):return val(attrs[idx[n]]) if n in idx else ''
        uid=get('full_id');tag=get(key);g=f.geometry()
        if uid in rawids:counts['doublon_id_brut']+=1
        rawids.add(uid)
        empty=g.isNull() or g.isEmpty()
        valid=not empty and g.isGeosValid()
        if empty:counts['vide_brut']+=1
        elif not valid:counts['invalide_brut']+=1
        # Conditions exclusives pour le bilan.
        reason=''
        if not tag or tag.lower()=='no': reason='cle_absente' if not tag else 'cle_no'
        elif not uid:reason='id_absent'
        elif uid in theme_ids[key]:reason='doublon_id'
        elif empty:reason='vide'
        if reason:
            counts[reason]+=1
            exceptions.append(dict(fichier=p.name,fid=f.id(),osm_uid=uid,theme=key,motif=reason))
            continue
        counts['etiquetes']+=1
        try:g.transform(xform)
        except Exception:reason='echec_projection'
        repaired=0
        if not reason and not g.isGeosValid():
            g=g.makeValid();repaired=1
            if QgsWkbTypes.geometryType(g.wkbType())!=src.geometryType():
                g.convertGeometryCollectionToSubclass(src.geometryType())
        if not reason and (g.isEmpty() or not g.isGeosValid() or QgsWkbTypes.geometryType(g.wkbType())!=src.geometryType()):reason='echec_geometrie'
        if reason:
            counts[reason]+=1;exceptions.append(dict(fichier=p.name,fid=f.id(),osm_uid=uid,theme=key,motif=reason));continue
        g.convertToMultiType()
        area=g.area() if kind=='polygones' else 0.; length=g.length() if kind=='lignes' else 0.
        if (kind=='polygones' and area<=0) or (kind=='lignes' and length<=0):
            counts['degeneree']+=1;exceptions.append(dict(fichier=p.name,fid=f.id(),osm_uid=uid,theme=key,motif='degeneree'));continue
        if repaired:counts['reparees']+=1;exceptions.append(dict(fichier=p.name,fid=f.id(),osm_uid=uid,theme=key,motif='reparee_conservee'))
        theme_ids[key].add(uid)
        h=hashlib.sha256(bytes(g.asWkb())).digest()
        if h in seen_geom[lname]:counts['geometrie_identique']+=1;exceptions.append(dict(fichier=p.name,fid=f.id(),osm_uid=uid,theme=key,motif='geometrie_identique_a_examiner'))
        seen_geom[lname].add(h)
        tagged=[n for n in attrnames if get(n)]
        tagcnt.update(tagged); nt=len(tagged);total_tags+=nt
        name=get('name') or get('name:fr') or get('name:en')
        address=bool(get('addr:housenumber') and get('addr:street'))
        n_ok=bool(name); speed=get('maxspeed')
        arr=[uid,get('osm_type'),get('osm_id'),key,tag,name,get('addr:housenumber'),get('addr:street'),get('addr:postcode'),get('building:levels'),get('surface'),speed,get('lanes'),get('oneway'),get('opening_hours'),get('website') or get('contact:website'),get('phone') or get('contact:phone'),get('wheelchair'),nt,int(address),int(n_ok),repaired,length,area,p.name,f.id()]
        output.append(add(layer,g,arr));counts['retenues']+=1;counts['nom']+=int(n_ok);counts['adresse']+=int(address);counts['tags']+=nt
        counts['heures']+=bool(get('opening_hours'));counts['web']+=bool(get('website') or get('contact:website'));counts['tel']+=bool(get('phone') or get('contact:phone'))
        cats[tag]+=1;clslen[tag]+=length;clsarea[tag]+=area
        extent.combineExtentWith(g.boundingBox())
        if key=='building' and kind=='polygones':
            pt=g.pointOnSurface().asPoint(); cell=grid[gridid(pt)];cell['batiments']+=1;cell['bat_adresse']+=int(address);building_area.append(area)
            counts['niveaux']+=bool(get('building:levels'));counts['type_precis']+=tag.lower()!='yes'
        if key=='highway' and kind=='lignes':
            road_lengths.append(length);counts['surface']+=bool(get('surface'));counts['vitesse']+=bool(speed);counts['voies']+=bool(get('lanes'))
            if tag in major:
                counts['principales']+=1;counts['principales_nom']+=int(n_ok);counts['principales_vitesse']+=bool(speed);counts['principales_surface']+=bool(get('surface'));counts['principales_km']+=length/1000;counts['principales_km_vitesse']+=length/1000*bool(speed)
            # Longueur répartie par intersection vraie. Les segments sur limites exactes sont rares, contrôlés par le bilan.
            bb=g.boundingBox();lo=gridid(QgsPointXY(bb.xMinimum(),bb.yMinimum()));hi=gridid(QgsPointXY(bb.xMaximum(),bb.yMaximum()))
            for i in range(lo[0],hi[0]+1):
                for j in range(lo[1],hi[1]+1):
                    rect=QgsRectangle(i*1000,j*1000,(i+1)*1000,(j+1)*1000)
                    ln=g.intersection(QgsGeometry.fromRect(rect)).length()
                    if ln>0:
                        cell=grid[(i,j)];cell['km_voies']+=ln/1000
                        if tag in major:cell['km_principales']+=ln/1000;cell['km_vitesse']+=ln/1000*bool(speed)
        if key in poi_keys:
            point=g.pointOnSurface() if kind=='polygones' else (g.interpolate(length/2) if kind=='lignes' else QgsGeometry.fromPointXY(g.asMultiPoint()[0]))
            # Identité OSM dédoublonnée toutes familles (priorité santé, commerce, tourisme, équipement).
            cross[uid]+=1
            priority=({'healthcare':4,'shop':3,'tourism':2,'amenity':1}[key],{'polygones':3,'lignes':2,'points':1}[kind])
            item=poi.get(uid)
            if item is None:poi[uid]=dict(priority=priority,point=point,arr=arr,tags={key},nom=name)
            else:
                item['tags'].add(key)
                if priority>item['priority']:item.update(priority=priority,point=point,arr=arr,nom=name or item['nom'])
                elif not item['nom']:item['nom']=name
        if len(output)>=2000: layer.dataProvider().addFeatures(output);output=[]
    if output:layer.dataProvider().addFeatures(output)
    layer.updateExtents()
    if counts['retenues']:write(layer,lname)
    row=dict(fichier=p.name,table=table,theme=key,geometrie=kind,scr=src.crs().authid(),champs_tags=len(attrnames),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),xmin=src.extent().xMinimum(),ymin=src.extent().yMinimum(),xmax=src.extent().xMaximum(),ymax=src.extent().yMaximum())
    for k in ['brut','vide_brut','invalide_brut','doublon_id_brut','cle_absente','cle_no','id_absent','doublon_id','vide','echec_projection','echec_geometrie','degeneree','reparees','geometrie_identique','retenues']:row[k]=counts[k]
    inventories.append(row)
    quality.append(dict(theme=key,geometrie=kind,**{k:counts[k] for k in ['retenues','nom','adresse','tags','heures','web','tel','niveaux','type_precis','surface','vitesse','voies','principales','principales_nom','principales_vitesse','principales_surface','principales_km','principales_km_vitesse']},moy_tags=total_tags/max(1,counts['retenues'])))
    for n in attrnames:attributes.append(dict(theme=key,geometrie=kind,attribut=n,renseigne=tagcnt[n],n=counts['retenues'],pct=round(100*tagcnt[n]/counts['retenues'],4) if counts['retenues'] else None))
    for c,n in cats.most_common():categories.append(dict(theme=key,geometrie=kind,classe=c,n=n,long_km=clslen[c]/1000,aire_m2=clsarea[c]))
    print('audit',p.name,dict(counts),flush=True)
# POI dédoublonnés
pl=memory('Point','poi_uniques',[('osm_uid',S),('famille',S),('classe',S),('nom',S),('themes',S),('nom_ok',I),('adresse_ok',I),('fichier_src',S)])
pf=[];pc=Counter();pn=Counter();pm=Counter()
for uid,item in poi.items():
    arr=item['arr'];p=item['point'];family=arr[3];name=item['nom'];cell=grid[gridid(p.asPoint())]
    cell['poi']+=1;cell['poi_nom']+=bool(name);pc[family]+=1;pn[family]+=bool(name);pm[len(item['tags'])]+=1
    pf.append(add(pl,p,[uid,family,arr[4],name,';'.join(sorted(item['tags'])),int(bool(name)),arr[19],arr[-2]]))
pl.dataProvider().addFeatures(pf);pl.updateExtents();write(pl,'poi_uniques')
# Grille sur emprise rectangulaire des données; pas de limite municipale fournie.
lo=gridid(QgsPointXY(extent.xMinimum(),extent.yMinimum()));hi=gridid(QgsPointXY(extent.xMaximum(),extent.yMaximum()))
gl=memory('Polygon','grille_1km',[('cell_id',S),('batiments',I),('bat_adresse',I),('poi',I),('poi_nom',I),('km_voies',D),('km_principales',D),('km_vitesse',D),('pct_adresse',D),('pct_nom_poi',D),('pct_vitesse_km',D),('occupee',I)])
gf=[];gr=[]
for i in range(lo[0],hi[0]+1):
    for j in range(lo[1],hi[1]+1):
        c=grid[(i,j)]; adr=100*c['bat_adresse']/c['batiments'] if c['batiments'] else None
        nom=100*c['poi_nom']/c['poi'] if c['poi'] else None
        vit=100*c['km_vitesse']/c['km_principales'] if c['km_principales'] else None
        occupied=int(bool(c['batiments'] or c['poi'] or c['km_voies']))
        props=[gridstr((i,j)),*c.values(),adr,nom,vit,occupied]
        gf.append(add(gl,QgsGeometry.fromRect(QgsRectangle(i*1000,j*1000,(i+1)*1000,(j+1)*1000)),props))
        gr.append(dict(zip(gl.fields().names(),props)))
gl.dataProvider().addFeatures(gf);gl.updateExtents();write(gl,'grille_1km')
# Assertions et statistiques
assert sum(r['brut'] for r in inventories)==sum(r['retenues']+sum(r[k] for k in ['cle_absente','cle_no','id_absent','doublon_id','vide','echec_projection','echec_geometrie','degeneree']) for r in inventories)
assert sum(r['batiments'] for r in gr)==len(building_area)
assert sum(r['poi'] for r in gr)==len(poi)
gridlength=sum(r['km_voies'] for r in gr);totlength=sum(road_lengths)/1000
assert abs(gridlength-totlength)<0.001,(gridlength,totlength)
save_csv('inventaire_qualite.csv',inventories);save_csv('attributs.csv',attributes);save_csv('classes_osm.csv',categories);save_csv('indicateurs_par_couche.csv',quality);save_csv('journal_anomalies.csv',exceptions);save_csv('grille_1km.csv',gr)
save_csv('poi_synthese.csv',[dict(famille=k,n=pc[k],nom=pn[k],pct_nom=round(100*pn[k]/pc[k],2)) for k in poi_keys])
summary=dict(inventaire=inventories,qualite=quality,categories=categories,poi_total=len(poi),poi_familles=dict(pc),poi_noms=dict(pn),poi_multithemes=dict(pm),poi_occurrences=sum(cross.values()),bat_aire_sum_m2=sum(building_area),bat_aire_mediane_m2=statistics.median(building_area),routes_km=totlength,grid_routes_km=gridlength,grid_n=len(gr),grid_occupee=sum(r['occupee'] for r in gr),grid_max_bat=max(gr,key=lambda r:r['batiments']),grid_max_poi=max(gr,key=lambda r:r['poi']),grid_max_voie=max(gr,key=lambda r:r['km_voies']),grid_n_bat=sum(r['batiments']>0 for r in gr),grid_n_poi=sum(r['poi']>0 for r in gr),grid_n_voie=sum(r['km_voies']>0 for r in gr),grid_adr_eligible=sum(r['batiments']>=10 for r in gr),grid_poi_eligible=sum(r['poi']>=5 for r in gr),extent=[gl.extent().xMinimum(),gl.extent().yMinimum(),gl.extent().xMaximum(),gl.extent().yMaximum()],qgis=Qgis.QGIS_VERSION)
(out/'resultats.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print('Terminé', {k:v for k,v in summary.items() if k not in ('inventaire','qualite','categories')},flush=True)
# Pas d'exitQgis: évite la destruction des fournisseurs avant les couches.
