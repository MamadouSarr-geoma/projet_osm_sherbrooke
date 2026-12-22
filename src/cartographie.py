#!/usr/bin/env python3
"""Projet et mises en page QGIS autonomes, avec chemins relatifs."""
import os,json,sqlite3
from pathlib import Path
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from qgis.core import *
from qgis.PyQt.QtGui import QColor,QFont
from qgis.PyQt.QtCore import Qt
root=Path(__file__).resolve().parents[1];gpk=root/'data/processed/sherbrooke_analyse.gpkg';cartes=root/'cartes';cartes.mkdir(exist_ok=True)
s=json.loads((root/'data/outputs/resultats.json').read_text())
app=QgsApplication([],False);app.initQgis()
p=QgsProject.instance();crs=QgsCoordinateReferenceSystem('EPSG:32198');p.setCrs(crs);p.setFilePathStorage(Qgis.FilePathType.Relative)
p.setTitle('Exploitation et qualité des données OpenStreetMap — Sherbrooke')
md=p.metadata();md.setTitle(p.title());md.setAuthor('Aminata Sy et Mamadou Sarr');md.setAbstract('Contrôle interne, cartographie et indicateurs descriptifs des extraits QuickOSM de décembre 2026. © contributeurs OpenStreetMap, ODbL.');p.setMetadata(md)
tree=p.layerTreeRoot()
analysis=tree.addGroup('01 • Analyse spatiale et qualité')
themes=tree.addGroup('02 • Données préparées — EPSG:32198')
raw=tree.addGroup('03 • Sources brutes — EPSG:4326')
groups={k:themes.addGroup(n) for k,n in [('building','Bâtiments'),('highway','Réseau viaire'),('amenity','Équipements'),('shop','Commerces'),('healthcare','Santé'),('tourism','Tourisme')]}
labels={'building':'Bâtiments','highway':'Voies','amenity':'Équipements','shop':'Commerces','healthcare':'Santé','tourism':'Tourisme'}
def add(layer,group,visible=False):
    assert layer.isValid(),layer.source()
    p.addMapLayer(layer,False);node=group.addLayer(layer);node.setItemVisibilityChecked(visible);node.setExpanded(False);return layer
def load(name,title,group,visible=False):
    return add(QgsVectorLayer(str(gpk)+'|layername='+name,title,'ogr'),group,visible)
def set_single(l,color,width=.24):
    t=l.geometryType()
    if t==Qgis.GeometryType.Polygon:sym=QgsFillSymbol.createSimple({'color':color,'outline_style':'no'})
    elif t==Qgis.GeometryType.Line:sym=QgsLineSymbol.createSimple({'line_color':color,'line_width':str(width),'capstyle':'round'})
    else:sym=QgsMarkerSymbol.createSimple({'name':'circle','color':color,'outline_style':'no','size':str(max(width,1.4))})
    l.renderer().setSymbol(sym);l.triggerRepaint()
cols={'building':'#365b78','highway':'#9ba9b6','amenity':'#467c9c','shop':'#d27c2c','healthcare':'#bd4860','tourism':'#2a936e'}
table_names=sqlite3.connect(gpk).execute("select table_name from gpkg_contents where data_type='features'").fetchall()
layers={}
for (name,) in table_names:
    if name in ['grille_1km','poi_uniques']:continue
    k,kind=name.rsplit('_',1);l=load(name,labels[k]+' — '+kind,groups[k],name in ['building_polygones','highway_lignes']);set_single(l,cols[k],.18);layers[name]=l
    for field,alias in [('osm_uid','Identifiant OSM'),('classe','Valeur de la clé OSM'),('nom','Nom'),('adresse_ok','Adresse rue + numéro'),('nb_tags','Nombre de tags renseignés'),('long_m','Longueur projetée (m)'),('aire_m2','Aire projetée (m²)')]:
        idx=l.fields().indexFromName(field)
        if idx>=0:l.setFieldAlias(idx,alias)
# réseau, classes agrégées
road=layers['highway_lignes']
groups_road=[('Axes structurants','#a44232',.70,['motorway','motorway_link','trunk','trunk_link','primary','primary_link','secondary','secondary_link','tertiary','tertiary_link']),('Voies locales','#536e8a',.33,['residential','unclassified','living_street']),('Voies de service','#aeb8bd',.16,['service']),('Chemins et sentiers','#599d82',.20,['footway','path','cycleway','pedestrian','steps','bridleway','track'])]
expr='CASE '+ ' '.join("WHEN \"classe\" IN ("+','.join("'"+v+"'" for v in vals)+") THEN '"+name+"'" for name,_,_,vals in groups_road)+" ELSE 'Autres voies' END"
roadleg=[(a,b) for a,b,_,_ in groups_road]+[('Autres voies','#777777')]
cats=[QgsRendererCategory(name,QgsLineSymbol.createSimple({'line_color':color,'line_width':str(w),'capstyle':'round'}),name) for name,color,w,_ in groups_road]
cats.append(QgsRendererCategory('Autres voies',QgsLineSymbol.createSimple({'line_color':'#777777','line_width':'0.16'}),'Autres voies'))
road.setRenderer(QgsCategorizedSymbolRenderer(expr,cats))
roadcontext=load('highway_lignes','Voies — contexte discret',analysis);set_single(roadcontext,'#a9b4be',.10)
poi=load('poi_uniques','POI uniques — famille principale',analysis,True)
poilegend=[('Équipements','#467c9c'),('Commerces','#d27c2c'),('Santé','#bd4860'),('Tourisme','#2a936e')]
poivals=['amenity','shop','healthcare','tourism']
poi.setRenderer(QgsCategorizedSymbolRenderer('famille',[QgsRendererCategory(k,QgsMarkerSymbol.createSimple({'name':'circle','color':c,'outline_color':'#ffffff','outline_width':'0.15','size':'1.85'}),n) for k,(n,c) in zip(poivals,poilegend)]))
palette=['#f1f5f6','#d9e8ec','#91c4ce','#3f91a8','#13516e']
qualitypalette=['#f5d9c5','#edaa83','#d88758','#92b9a5','#317d73']
def gridlayer(title,field,breaks,leglabels,colors,elig=None):
    l=load('grille_1km',title,analysis)
    cases=[]
    if elig:cases.append(f'WHEN NOT ({elig}) THEN 0')
    for i,upper in enumerate(breaks):cases.append(f'WHEN "{field}" <= {upper} THEN {i+1}')
    expr='CASE '+' '.join(cases)+f' ELSE {len(breaks)+1} END'
    cat=[]
    legends=[]
    if elig:
        cat.append(QgsRendererCategory(0,QgsFillSymbol.createSimple({'color':'#e6e9ea','outline_color':'#ffffff','outline_width':'0.08'}),'Non calculé'));legends.append(('Non calculé','#e6e9ea'))
    for i,(label,color) in enumerate(zip(leglabels,colors),1):
        sym=QgsFillSymbol.createSimple({'color':color,'outline_color':'#ffffff','outline_width':'0.08'})
        cat.append(QgsRendererCategory(i,sym,label));legends.append((label,color))
    l.setRenderer(QgsCategorizedSymbolRenderer(expr,cat));return l,legends
grid_b,leg_b=gridlayer('Densité — bâtiments / km²','batiments',[0,50,200,500],['0','1–50','51–200','201–500','501 et plus'],palette)
grid_p,leg_p=gridlayer('Densité — POI / km²','poi',[0,5,20,50],['0','1–5','6–20','21–50','51 et plus'],palette)
grid_r,leg_r=gridlayer('Densité — km de voies / km²','km_voies',[0,2,5,10],['0','>0–2','>2–5','>5–10','Plus de 10'],palette)
grid_a,leg_a=gridlayer('Qualité — adresse des bâtiments (%)','pct_adresse',[25,50,75],['0–25 %','>25–50 %','>50–75 %','>75–100 %'],['#e6a17d','#efcc94','#a2c7b4','#337b74'],'"batiments" >= 10')
grid_n,leg_n=gridlayer('Qualité — nom des POI (%)','pct_nom_poi',[25,50,75],['0–25 %','>25–50 %','>50–75 %','>75–100 %'],['#e6a17d','#efcc94','#a2c7b4','#337b74'],'"poi" >= 5')
grid_v,leg_v=gridlayer('Qualité — longueur avec vitesse (%)','pct_vitesse_km',[25,50,75],['0–25 %','>25–50 %','>50–75 %','>75–100 %'],['#e6a17d','#efcc94','#a2c7b4','#337b74'],'"km_principales" >= 1')
for f in sorted((root/'data/raw').glob('*.gpkg')):
    table=sqlite3.connect(f).execute('select table_name from gpkg_contents').fetchone()[0]
    add(QgsVectorLayer(str(f)+'|layername='+table,f.stem,'ogr'),raw,False)
raw.setExpanded(False);raw.setItemVisibilityChecked(False)
for g in groups.values():g.setExpanded(False)
themes.setExpanded(True)
# Add a tabular summary directly from GPKG via a no-geometry layer? CSV files visible in QGIS with delimited text provider.
# Portable results tables via OGR CSV, without external dependencies.
tables=tree.addGroup('04 • Tableaux de résultats (CSV)')
for fn in ['inventaire_qualite.csv','indicateurs_par_couche.csv','classes_osm.csv','poi_synthese.csv','attributs.csv','journal_anomalies.csv','grille_1km.csv']:
    l=QgsVectorLayer(str(root/'data/outputs'/fn),fn.replace('.csv','').replace('_',' '),'ogr')
    if l.isValid():add(l,tables,False)
tables.setExpanded(False)
ext=QgsRectangle(*s['extent']);ext.scale(1.04)
p.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(ext,crs))
def fmt(n,d=0):return f'{n:,.{d}f}'.replace(',',' ').replace('.',',')
def label(layout,text,x,y,w,h,size=10,bold=False,color='#233b4b'):
    it=QgsLayoutItemLabel(layout);it.setText(text);it.setFont(QFont('DejaVu Sans',size,QFont.Bold if bold else QFont.Normal));it.setFontColor(QColor(color));layout.addLayoutItem(it);it.attemptMove(QgsLayoutPoint(x,y));it.attemptResize(QgsLayoutSize(w,h));return it
def block(layout,x,y,w,h,c):
    r=QgsLayoutItemShape(layout);r.setShapeType(QgsLayoutItemShape.Rectangle);r.setSymbol(QgsFillSymbol.createSimple({'color':c,'outline_style':'no'}));layout.addLayoutItem(r);r.attemptMove(QgsLayoutPoint(x,y));r.attemptResize(QgsLayoutSize(w,h));return r
def make(n,title,subtitle,ls,legend,unit,notes,mode='fill',view_extent=None,scale_segment=2):
    layout=QgsPrintLayout(p);layout.initializeDefaults();layout.setName(n+' — '+title)
    layout.pageCollection().pages()[0].setPageSize('A4',QgsLayoutItemPage.Landscape);layout.renderContext().setDpi(180)
    block(layout,0,0,297,3,'#183e58')
    label(layout,'SHERBROOKE  /  OPENSTREETMAP',9,5,220,7,10,True,'#517187')
    label(layout,n+'  '+title,9,12,279,14,19,True)
    label(layout,subtitle,9,27,279,8,10)
    m=QgsLayoutItemMap(layout);layout.addLayoutItem(m);m.attemptMove(QgsLayoutPoint(9,39));m.attemptResize(QgsLayoutSize(205,151));m.setCrs(crs);m.setLayers(ls);m.setKeepLayerSet(True);m.setKeepLayerStyles(True);m.zoomToExtent(view_extent or ext);m.setFrameEnabled(True);m.setFrameStrokeColor(QColor('#a8b9c4'));m.setBackgroundColor(QColor('#f8fafb'))
    block(layout,220,39,68,151,'#f4f6f7')
    label(layout,'LÉGENDE',224,42,59,7,11,True)
    label(layout,unit,224,51,60,12,9)
    y=67
    for name,color in legend:
        if mode=='line': block(layout,224,y+3,9,1.7,color)
        else:block(layout,224,y+1,7,5,color)
        label(layout,name,235,y,50,8,9)
        y+=9
    label(layout,'LECTURE',224,y+3,60,8,10,True)
    label(layout,notes,224,y+12,60,max(16,168-y-10),9)
    label(layout,'↑ N (grille)',224,170,60,8,9,True)
    sb=QgsLayoutItemScaleBar(layout);sb.setStyle('Single Box');sb.setLinkedMap(m);sb.applyDefaultSize();sb.setUnits(Qgis.DistanceUnit.Kilometers);sb.setUnitsPerSegment(scale_segment);sb.setNumberOfSegments(2);sb.setNumberOfSegmentsLeft(0);sb.setUnitLabel('km');sb.setFont(QFont('DejaVu Sans',8));layout.addLayoutItem(sb);sb.attemptMove(QgsLayoutPoint(224,180))
    label(layout,'Source : © contributeurs OpenStreetMap, ODbL • extraits QuickOSM, déc. 2026 • NAD83 / Québec Lambert (EPSG:32198)',9,192,279,7,8)
    label(layout,'Aminata Sy et Mamadou Sarr  |  Emprise des données, pas une limite municipale officielle.',9,199,279,7,8)
    p.layoutManager().addLayout(layout)
    exporter=QgsLayoutExporter(layout);pdfsettings=QgsLayoutExporter.PdfExportSettings();pdfsettings.dpi=180
    imgset=QgsLayoutExporter.ImageExportSettings();imgset.dpi=160
    path=cartes/(n+'_'+title.lower().replace(' ','_').replace('é','e').replace('è','e').replace('ï','i').replace('’','').replace('/','_'))
    assert exporter.exportToPdf(str(path)+'.pdf',pdfsettings)==QgsLayoutExporter.Success
    assert exporter.exportToImage(str(path)+'.png',imgset)==QgsLayoutExporter.Success
    print('Carte exportée',path.name,flush=True)
make('01','Densité des bâtiments','Empreintes bâties par maille de 1 km × 1 km',[grid_b],leg_b,'Bâtiments / km²',fmt(s['grid_max_bat']['batiments'])+' objets au maximum\ndans une maille.\n\nLes zones blanches\nne prouvent pas\nune absence réelle.')
make('02','Réseau viaire','Classification simplifiée des objets linéaires portant highway',[road],roadleg,'Classes de voies',fmt(s['routes_km'],1)+' km de lignes.\n\nInclut chemins et\nvoies de service ;\npas un réseau\nexclusivement routier.',mode='line')
make('03','Densité du réseau','Longueur projetée des segments dans chaque maille',[grid_r],leg_r,'km de voies / km²',fmt(s['grid_max_voie']['km_voies'],1)+' km/km² au\nmaximum.\n\nLes longueurs sont\nréparties par\nintersection.')
make('04','Points d’intérêt','Représentation ponctuelle des identifiants OSM uniques',[poi,roadcontext],poilegend,'Famille principale',fmt(s['poi_total'])+' objets uniques.\n\nLes polygones et\nles lignes sont\nreprésentés par\nun point.')
make('05','Densité des points d’intérêt','Nombre d’identifiants POI uniques par maille',[grid_p],leg_p,'POI / km²',fmt(s['grid_max_poi']['poi'])+' POI au maximum\ndans une maille.\n\nConcentration des\nobjets cartographiés.')
make('06','Complétude des adresses','Part des polygones bâtis avec numéro ET rue',[grid_a],leg_a,'% de bâtiments', 'Seuil : au moins\n10 bâtiments.\n\nLes cases grises\nne sont pas\ninterprétées.')
make('07','Complétude des noms','Part des POI avec un nom dans chaque maille',[grid_n],leg_n,'% de POI', 'Seuil : au moins\n5 POI.\n\nLe nom n’est pas\npertinent pour tous\nles équipements.')
make('08','Complétude des vitesses','Part de la longueur des voies principales et locales avec maxspeed',[grid_v],leg_v,'% de longueur', 'Seuil : au moins\n1 km de voies\nretenues.\n\nPrésence du tag,\npas exactitude.')
# Zoom sur la maille la plus dense (identifiant calculé, pas de localisation arbitraire).
i,j=map(int,s['grid_max_bat']['cell_id'].split('_'))
zoom=QgsRectangle(i*1000-300,j*1000-300,(i+1)*1000+300,(j+1)*1000+300)
focus=load('grille_1km','Maille de densité bâtie maximale',analysis)
focus.setSubsetString("cell_id = '"+s['grid_max_bat']['cell_id']+"'")
focus.renderer().setSymbol(QgsFillSymbol.createSimple({'style':'no','outline_color':'#bc672f','outline_width':'0.65'}))
make('09','Empreintes bâties — détail','Zoom sur la maille de plus forte densité bâtie et ses environs',[focus,layers['building_polygones'],roadcontext],[('Maille analysée','#bc672f'),('Bâtiments',cols['building']),('Voies en contexte','#a9b4be')],'Objets vectoriels',fmt(s['grid_max_bat']['batiments'])+' bâtiments dans\nla maille centrale.\n\nLa zone affichée\ninclut les environs.',view_extent=zoom,scale_segment=.25)
# Initial view: poi + roads + buildings (analysis layers hidden).
p.setFileName(str(root/'Projet_OSM_Sherbrooke.qgz'));assert p.write()
print('Projet enregistré:',p.fileName(), 'couches',len(p.mapLayers()),'layouts',len(p.layoutManager().layouts()),flush=True)
