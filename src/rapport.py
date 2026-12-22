#!/usr/bin/env python3
"""Génère le rapport PDF à partir des résultats et cartes déjà calculés."""
from pathlib import Path
import json,csv,math
from collections import Counter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.colors import HexColor,white
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from xml.sax.saxutils import escape
R=Path(__file__).resolve().parents[1]; O=R/'data/outputs'; S=json.loads((O/'resultats.json').read_text()); I=S['inventaire']; Q=S['qualite']; C=S['categories']
out=R/'docs/Rapport_OSM_Sherbrooke.pdf'
for name,file in [('D','DejaVuSans.ttf'),('DB','DejaVuSans-Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+file))
pdfmetrics.registerFontFamily('D',normal='D',bold='DB',italic='D',boldItalic='DB')
W,H=letter; M=43; CW=W-2*M; navy='#173a51'; teal='#2c7880'; muted='#57707d'; light='#edf3f5'; dark='#21323e'
c=canvas.Canvas(str(out),pagesize=letter);c.setTitle('Exploitation et évaluation de la qualité des données géographiques OpenStreetMap à Sherbrooke');c.setAuthor('Aminata Sy et Mamadou Sarr')
page=0;y=0
def col(s):return HexColor(s)
def fmt(v,d=0):return f'{v:,.{d}f}'.replace(',',' ').replace('.',',')
def pct(n,d):return fmt(100*n/d,1)+' %' if d else 'n. a.'
def q(theme,g):return next(r for r in Q if r['theme']==theme and r['geometrie']==g)
B=q('building','polygones');V=q('highway','lignes')
BR=sum(r['brut'] for r in I);RET=sum(r['retenues'] for r in I);EX=BR-RET
NPOI=S['poi_total'];NAM=sum(S['poi_noms'].values())
NONS=list(csv.DictReader((O/'lignes_non_simples.csv').open(encoding='utf-8-sig'),delimiter=';'))
def pstyle(size=10.6,leading=None,color=dark,bold=False):
    return ParagraphStyle('x',fontName='DB' if bold else 'D',fontSize=size,leading=leading or size*1.38,textColor=col(color),spaceAfter=0)
def par(txt,size=10.6,color=dark,bold=False,gap=8):
    global y
    p=Paragraph(txt,pstyle(size,color=color,bold=bold));_,h=p.wrap(CW,1000)
    if y-h<47:raise RuntimeError(f'Overflow page {page}: {txt[:60]}')
    p.drawOn(c,M,y-h);y-=h+gap
def heading(txt):
    global y
    y-=5;par(txt,13,navy,True,6)
def bar(title,num,den,detail=None):
    global y
    c.setFillColor(col(dark));c.setFont('DB',9.6);c.drawString(M,y,title)
    c.setFont('D',9.7);c.drawRightString(W-M,y,pct(num,den));y-=10
    c.setFillColor(col('#e5ecef'));c.roundRect(M,y-7,CW,7,3,fill=1,stroke=0)
    c.setFillColor(col(teal));c.roundRect(M,y-7,max(1,CW*num/den),7,3,fill=1,stroke=0);y-=18
    if detail:par(detail,8.5,muted,gap=5)
def table(headers,rows,widths,font=9.2):
    global y
    def cell(v,head=False):
        return Paragraph(escape(str(v)),pstyle(font,leading=font*1.28,color='#ffffff' if head else dark,bold=head))
    data=[[cell(v,True) for v in headers]]+[[cell(v) for v in row] for row in rows]
    t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),col(navy)),('ROWBACKGROUNDS',(0,1),(-1,-1),[white,col('#f1f5f6')]),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('LINEBELOW',(0,-1),(-1,-1),.5,col('#a9bac0'))]))
    _,h=t.wrap(CW,1000)
    if y-h<47:raise RuntimeError(f'Table overflow {page}')
    t.drawOn(c,M,y-h);y-=h+10
def page_start(section,title,sub=None):
    global page,y
    if page:c.showPage()
    page+=1
    c.setFillColor(col(navy));c.rect(0,H-8,W,8,fill=1,stroke=0)
    c.setFont('DB',9);c.setFillColor(col(muted));c.drawString(M,H-35,'SHERBROOKE   |   ANALYSE DES DONNÉES OSM');c.drawRightString(W-M,H-35,section.upper())
    c.setStrokeColor(col('#d3dee2'));c.line(M,38,W-M,38)
    c.setFont('D',8);c.setFillColor(col(muted));c.drawString(M,24,'Aminata Sy et Mamadou Sarr  •  Décembre 2026');c.drawRightString(W-M,24,f'{page:02d}')
    y=H-57
    par(title,18,navy,True,8)
    if sub:par(sub,10,muted,gap=12)
def map_img(n):
    global y
    f=next((R/'cartes').glob(f'{n:02d}_*.png'));im=ImageReader(str(f));iw,ih=im.getSize();mw=CW-56;hh=mw*ih/iw
    if y-hh<47:raise RuntimeError(f'Carte overflow {page}')
    c.drawImage(im,M+28,y-hh,width=mw,height=hh,mask='auto');c.setStrokeColor(col('#cad6db'));c.rect(M+28,y-hh,mw,hh,stroke=1,fill=0);y-=hh+8
    par(f'Figure {n}. Carte produite dans QGIS à partir des données fournies. Version A4 et mise en page modifiable dans le dossier cartes et le projet QGIS.',8.3,muted,gap=7)
def metric_cards(items):
    global y
    w=(CW-16)/3
    for i,(v,l) in enumerate(items):
        x=M+i*(w+8);c.setFillColor(col(light));c.roundRect(x,y-78,w,77,6,stroke=0,fill=1)
        c.setFillColor(col(teal));c.setFont('DB',19);c.drawString(x+10,y-28,v)
        pp=Paragraph(l,pstyle(9.4,color=dark));_,hh=pp.wrap(w-20,60);pp.drawOn(c,x+10,y-38-hh)
    y-=92
page_start('Rapport scientifique','Exploitation et évaluation de la qualité des données géographiques OpenStreetMap à Sherbrooke','Rapport de projet en géomatique • Analyse descriptive et contrôle interne')
par('Présenté par <b>Aminata Sy et Mamadou Sarr</b>',13,navy,True)
par('Décembre 2026 | Sherbrooke, Québec, Canada',10,muted)
heading('Résumé')
par('Ce projet étudie la représentation des bâtiments, du réseau viaire et de quatre familles de points d’intérêt (POI) à Sherbrooke dans OpenStreetMap (OSM). Les 16 GeoPackages transmis ont été inventoriés, contrôlés, filtrés selon leur clé thématique, reprojetés et analysés dans QGIS et Python. Les résultats sont fondés sur les données réellement fournies.')
metric_cards([(fmt(B['retenues']),'Polygones bâtis retenus'),(fmt(S['routes_km'],1)+' km','Longueur de toutes les lignes highway'),(fmt(NPOI),'Identifiants OSM uniques de POI')])
par(f'Le corpus comprend {fmt(BR)} enregistrements bruts, dont {fmt(RET)} retenus (soit {pct(RET,BR)}). Aucun objet brut n’a une géométrie vide ou invalide selon le test GEOS. Toutefois, {fmt(len(NONS))} lignes viaires ne sont pas simples et nécessitent une inspection. Les attributs sont inégalement documentés : {pct(B["adresse"],B["retenues"])} des empreintes bâties disposent d’un numéro et d’une rue ; {pct(V["principales_vitesse"],V["principales"])} des segments de voies principales et locales ont un tag maxspeed.')
heading('Conclusion principale')
par('Les données offrent une représentation détaillée pour la cartographie et l’exploration spatiale. Elles ne suffisent cependant pas à établir une couverture exhaustive, une exactitude positionnelle ou une aptitude au routage sans référence indépendante. L’étude propose neuf cartes, un projet QGIS autonome et des résultats reproductibles.')
par('Mots-clés : OpenStreetMap, QGIS, qualité géographique, complétude attributaire, densité, Sherbrooke.',9,muted)

page_start('01 — Cadrage','Contexte, problématique et objectifs')
heading('Contexte et intérêt scientifique')
par('OpenStreetMap est une base géographique collaborative : les objets sont décrits par des éléments (nœuds, chemins et relations) et des couples clé-valeur appelés tags [1, 2]. La souplesse de ce modèle permet d’étudier des thèmes très différents, mais la présence d’un objet ou d’un tag ne garantit pas son exactitude ni son actualité.')
heading('Problématique')
par('Dans quelle mesure les données OpenStreetMap permettent-elles de représenter les bâtiments, le réseau viaire et les points d’intérêt de Sherbrooke ? Quelles sont leurs principales qualités et limites en matière de couverture observée, de cohérence géométrique et de richesse attributaire ?')
heading('Objectifs opérationnels')
par('<b>1.</b> Inventorier et organiser les données OSM en distinguant les géométries et les tags effectivement présents.<br/><b>2.</b> Évaluer la qualité interne : géométries, identifiants, présence d’attributs et anomalies à examiner.<br/><b>3.</b> Quantifier les volumes, les longueurs, les surfaces et la répartition des objets sur un maillage régulier.<br/><b>4.</b> Fournir des cartes, un projet QGIS portable, des scripts et des résultats documentés.')
heading('Périmètre')
par('Le territoire demandé est la ville de Sherbrooke, Québec. Les données proviennent des requêtes QuickOSM réalisées par l’équipe. Aucun fichier de limite municipale n’est fourni : l’analyse utilise l’emprise rectangulaire des données, et non une frontière administrative. Les résultats ne doivent donc pas être rapportés à une superficie officielle de la municipalité.')
heading('Données et licence')
par('Les fichiers fournis indiquent des dates de sauvegarde du 8 décembre 2026 pour les bâtiments et du 21 décembre 2026 pour les autres thèmes. Ces dates de fichier ne prouvent pas l’horodatage exact de la base OSM, et les thèmes peuvent ne pas être synchrones. Les données dérivées sont attribuées aux contributeurs OpenStreetMap sous ODbL [3].')
par('Logiciels : QGIS 3.40.6, PyQGIS, SQLite, Python et ReportLab. Les résultats sont produits hors ligne à partir de l’archive reçue.',9,muted)

page_start('02 — Données','Inventaire des couches et bilan de sélection','Toutes les couches sources ont un SCR EPSG:4326 (WGS 84). Les fichiers bruts sont conservés séparément.')
pretty={'building':'Bâtiments','highway':'Réseau viaire','amenity':'Équipements','shop':'Commerces','healthcare':'Santé','tourism':'Tourisme'}
rows=[]
for t in ['building','highway','amenity','shop','healthcare','tourism']:
    for r in [r for r in I if r['theme']==t]:
        rows.append([pretty[t],r['geometrie'],fmt(r['brut']),fmt(r['cle_absente']),fmt(r['cle_no']),fmt(r['retenues'])])
rows.append(['TOTAL','16 fichiers',fmt(BR),fmt(sum(r['cle_absente'] for r in I)),fmt(sum(r['cle_no'] for r in I)),fmt(RET)])
table(['Thème','Géométrie','Brut','Clé absente','Clé = no','Retenu'],rows,[119,87,76,83,70,91],8.8)
par('Tableau 1. Les unités sont des enregistrements thématiques et non des objets physiques distincts. Les deux couches de lignes bâtiments et tourisme sont entièrement dépourvues de leur clé cible ; elles sont conservées comme sources, mais exclues des couches d’analyse.',9.5,muted)
heading('Couverture thématique')
par('Les POI sont définis opérationnellement par les clés amenity, shop, healthcare et tourism. Le téléchargement leisure a échoué et aucune couche correspondante n’a été fournie. Les loisirs ne sont donc pas étudiés comme thème autonome. Des classes de loisirs peuvent cependant être présentes dans les données d’autres thèmes.')

page_start('03 — Méthodes','Chaîne de traitement et indicateurs')
table(['Étape','Opération et choix méthodologique'],[
['M-01 Acquisition','Archive QuickOSM fournie ; 16 GeoPackages. Contrôle SQLite, nom de table, SCR, emprise, nombre d’objets et SHA-256.'],
['M-02 Sélection','Conserver les objets avec une valeur non vide de la clé cible, différente de no. Contrôler les identifiants full_id par thème ; priorité polygones, lignes, points si répétition.'],
['M-03 Géométrie','Contrôler les géométries vides et la validité GEOS [4]. Reprojeter en NAD83 / Québec Lambert (EPSG:32198), en mètres [5]. Réparer si nécessaire puis revérifier.'],
['M-04 Analyse','Calculer aire et longueur planimétriques, nombre de tags non vides, nom et adresse. Regrouper le POI par identifiant OSM.'],
['M-05 Maillage','Grille de 1 km × 1 km alignée sur les coordonnées métriques. Affecter les bâtiments par point intérieur, les POI par point représentatif et les voies par intersection réelle.'],
['M-06 Restitution','Projet QGIS relatif, cartes, tableaux CSV et contrôles automatisés. Les anomalies sont journalisées sans écraser les sources.']
],[108,CW-108],9.5)
heading('Définition des indicateurs')
par('<b>Taux de renseignement (%) = 100 × nombre d’objets avec le champ renseigné / nombre d’objets admissibles.</b> Une adresse complète exige simultanément addr:housenumber et addr:street ; un nom accepte name, name:fr ou name:en. La richesse est le nombre moyen de champs de tags non vides, clé thématique incluse, hors identifiants techniques.')
par('<b>Densité spatiale :</b> nombre de polygones bâtis ou de POI par km² de maille ; pour les voies, longueur (km) intersectant la maille, divisée par 1 km². Les taux locaux de renseignement utilisent des seuils de 10 bâtiments, 5 POI et 1 km de voies principales/locales, pour limiter les valeurs instables.')
par('Le choix d’EPSG:32198 permet des mesures métriques cohérentes dans toute l’emprise. Il s’agit de mesures projetées, non de mesures géodésiques ni de résultats de levés cadastraux.',9,muted)

page_start('04 — Qualité','Contrôle géométrique et des identifiants')
metric_cards([(fmt(EX),'Enregistrements écartés par le filtre'),('0','Géométries brutes invalides ou vides'),(fmt(len(NONS)),'Lignes viaires non simples à examiner')])
table(['Test','Résultat','Interprétation'],[
['Clé absente',fmt(sum(r['cle_absente'] for r in I)),'Objets présents dans l’extraction, mais non étiquetés selon le thème.'],
['Clé no',fmt(sum(r['cle_no'] for r in I)),'Commerces explicitement négatifs ; exclus du jeu d’analyse.'],
['Identifiant répété intra-thème','0','Aucune répétition intra-thème identifiée ; le même objet peut avoir plusieurs thèmes.'],
['Géométrie vide/invalide (GEOS)','0 / 97 481','Tous les objets satisfont le test interne ; aucune réparation nécessaire.'],
['Géométrie WKB identique (même couche)','13','12 points amenity et 1 point shop. Identifiants différents : conservés, à vérifier.'],
['Lignes viaires non simples',f'{fmt(len(NONS))} / {fmt(V["retenues"])} ({pct(len(NONS),V["retenues"])})','Auto-intersections ou autres configurations non simples ; ne prouvent pas une erreur.']
],[162,115,CW-277],9.3)
heading('Analyse')
par('Les 4 274 exclusions représentent '+pct(EX,BR)+' du corpus. Un comptage automatique des couches sans filtrer sur la clé aurait donc surestimé les volumes thématiques. Le cas des bâtiments ponctuels illustre le problème : 61 objets retenus sur 1 526 enregistrements bruts.')
par('La validité GEOS décrit la conformité géométrique formelle. La simplicité est un test complémentaire pour les lignes, non une validation complète de la topologie routière. Les connexions, sens de circulation, franchissements dénivelés et recouvrements n’ont pas été contrôlés de façon exhaustive.')
par('Les fichiers journal_anomalies.csv et lignes_non_simples.csv permettent de retrouver les objets à examiner grâce aux identifiants OSM et aux sources.',9.2,muted)

page_start('05 — Bâtiments','Empreintes bâties : structure et densité')
map_img(1)
par(f'{fmt(B["retenues"])} polygones représentent une aire cumulée de {fmt(S["bat_aire_sum_m2"]/1e6,2)} km² (sans dissolution des recouvrements) ; l’aire médiane est {fmt(S["bat_aire_mediane_m2"],1)} m². On observe des concentrations plus fortes dans la partie centrale et certaines zones périphériques.')
rows=[]
for r in [r for r in C if r['theme']=='building' and r['geometrie']=='polygones'][:5]:
    rows.append([r['classe'],fmt(r['n']),pct(r['n'],B['retenues'])])
table(['Type building','Nombre','Part'],rows,[250,130,CW-380],8.8)
par('Le tag building=detached domine. Certaines classes (shed, garage) ne correspondent pas à des logements ; les polygones ne doivent jamais être assimilés à des unités de résidence.',9.2,muted)

page_start('05 — Bâtiments','Vue détaillée du secteur le plus dense')
map_img(9)
heading('Interprétation cartographique')
par(f'La maille {S["grid_max_bat"]["cell_id"]} contient {fmt(S["grid_max_bat"]["batiments"])} empreintes bâties, maximum observé dans le maillage. La carte montre une emprise élargie autour de cette cellule afin de situer les bâtiments par rapport aux voies.')
par('À grande échelle, la géométrie vectorielle permet des observations fines des formes bâties. Toutefois, les bâtiments peuvent être fractionnés, groupés ou représentés différemment selon les contributions. Une comparaison à des empreintes de référence est nécessaire pour valider l’exhaustivité.')
heading('Richesse attributaire des bâtiments')
bar('Type renseigné autre que yes',B['type_precis'],B['retenues'])
bar('Adresse complète : numéro + rue',B['adresse'],B['retenues'])
bar('Nombre de niveaux renseigné',B['niveaux'],B['retenues'])
par(f'Richesse moyenne : {fmt(B["moy_tags"],2)} tags par polygone. La faible présence des niveaux est une limite pour une analyse 3D.',9.1,muted)

page_start('06 — Réseau viaire','Réseau linéaire et catégories de voies')
map_img(2)
par(f'Les {fmt(V["retenues"])} entités linéaires totalisent {fmt(S["routes_km"],1)} km. La clé highway inclut aussi des pistes, sentiers, escaliers et voies de service ; ce volume n’est pas la longueur du seul réseau automobile.')
rows=[]
for r in [r for r in C if r['theme']=='highway' and r['geometrie']=='lignes'][:5]:
    rows.append([r['classe'],fmt(r['n']),fmt(r['long_km'],1),pct(r['long_km'],S['routes_km'])])
table(['Type highway','Segments','Long. (km)','Part longueur'],rows,[205,92,108,CW-405],8.8)
par('Les voies service et residential constituent ensemble environ la moitié de la longueur observée. Les segments OSM ne sont ni des rues uniques ni nécessairement des tronçons entre intersections.',9.1,muted)

page_start('06 — Réseau viaire','Densité et complétude du réseau')
map_img(3)
par(f'{fmt(S["grid_n_voie"])} cellules comportent des lignes highway. La maille la plus dense ({S["grid_max_voie"]["cell_id"]}) atteint {fmt(S["grid_max_voie"]["km_voies"],2)} km/km². Le contrôle de somme confirme que la longueur distribuée dans la grille est égale à la longueur des lignes, à moins de 1 m.')
heading('Présence d’attributs sur toutes les lignes')
bar('Surface',V['surface'],V['retenues'])
bar('Nombre de voies (lanes)',V['voies'],V['retenues'])
bar('Vitesse maximale (maxspeed)',V['vitesse'],V['retenues'])
par('Les faibles taux de lanes ou maxspeed sur l’ensemble highway s’expliquent en partie par la présence de voies non motorisées. Une sous-population pertinente est donc étudiée séparément (page 14).',9.1,muted)

page_start('07 — POI','Points d’intérêt : dédoublonnage et familles')
map_img(4)
par(f'Les quatre thèmes totalisent {fmt(S["poi_occurrences"])} occurrences, mais seulement {fmt(NPOI)} identifiants OSM uniques : {fmt(S["poi_multithemes"]["2"])} objets portent deux des clés étudiées. Un seul symbole par identifiant est affiché, avec priorité santé, commerce, tourisme, équipement. Les appartenances multiples restent en attribut.')
rows=[]
for k in ['amenity','shop','healthcare','tourism']:
    rows.append([pretty[k],fmt(S['poi_familles'][k]),pct(S['poi_familles'][k],NPOI),pct(S['poi_noms'][k],S['poi_familles'][k])])
table(['Famille principale','POI uniques','Part','Nom présent'],rows,[218,110,90,CW-418],9.2)
par('Il s’agit de représentations cartographiques, non d’un registre de commerces ou d’établissements. Des objets physiques distincts peuvent partager une localisation.',9.1,muted)

page_start('07 — POI','Répartition et couverture observée des POI')
map_img(5)
heading('Lecture spatiale')
par(f'Les POI sont présents dans {fmt(S["grid_n_poi"])} mailles, avec un maximum de {fmt(S["grid_max_poi"]["poi"])} objets dans la maille {S["grid_max_poi"]["cell_id"]}, qui est aussi celle de densité viaire maximale. Ce résultat suggère une concentration des objets cartographiés dans des secteurs bien desservis, sans démontrer une relation causale.')
heading('Limite de la catégorie amenity')
par(f'L’équipement domine avec {fmt(S["poi_familles"]["amenity"])} identifiants de famille principale ({pct(S["poi_familles"]["amenity"],NPOI)}). La couche amenity contient notamment 2 300 polygones parking et 274 points bench. Ces éléments ont souvent peu d’attributs nominaux, alors qu’un commerce ou une clinique est généralement nommé.')
par(f'L’ensemble de la grille contient {fmt(S["grid_n"])} cellules, dont {fmt(S["grid_occupee"])} occupées par au moins un des trois indicateurs, soit {pct(S["grid_occupee"],S["grid_n"])} de l’emprise rectangulaire. Ce taux n’est pas un pourcentage de couverture municipale.',9.2,muted)

page_start('08 — Attributs','Adresses bâties : une complétude spatialement contrastée')
map_img(6)
heading('Résultat')
par(f'{fmt(B["adresse"])} des {fmt(B["retenues"])} polygones bâtis possèdent une adresse renseignée avec numéro et rue, soit {pct(B["adresse"],B["retenues"])}. Le nom d’un bâtiment est renseigné dans {fmt(B["nom"])} cas ({pct(B["nom"],B["retenues"])}), mais n’est pas attendu pour toutes les résidences.')
par(f'Le seuil cartographique de 10 bâtiments ouvre l’analyse de {fmt(S["grid_adr_eligible"])} cellules. Les contrastes entre secteurs peuvent refléter des différences de typologie bâtie, de disponibilité des adresses ou d’intensité des contributions.')
heading('Précaution')
par('Les adresses peuvent être portées par des nœuds distincts dans OSM plutôt que par les empreintes. Le taux calculé mesure uniquement la présence des deux tags sur les polygones eux-mêmes. Il ne mesure donc pas la complétude de toutes les adresses de Sherbrooke.')

page_start('08 — Attributs','Noms des points d’intérêt : importance du type d’objet')
map_img(7)
par(f'Un nom est présent sur {fmt(NAM)} des {fmt(NPOI)} identifiants POI uniques ({pct(NAM,NPOI)}). La carte affiche les {fmt(S["grid_poi_eligible"])} mailles comportant au moins cinq POI. Les valeurs faibles ne signifient pas systématiquement que les données sont mauvaises.')
for k in ['amenity','shop','healthcare','tourism']:
    bar(pretty[k],S['poi_noms'][k],S['poi_familles'][k])
par('La comparaison entre familles révèle que l’absence de nom dépend fortement de la nature des objets. Les équipements sans nom propre (stationnement, banc, corbeille) ne sont pas directement comparables aux cliniques ou commerces.',9.1,muted)

page_start('08 — Attributs','Vitesses sur les voies principales et locales')
map_img(8)
par(f'La sous-population retient {fmt(V["principales"])} segments et {fmt(V["principales_km"],1)} km : motorway, trunk, primary, secondary, tertiary et leurs liens, residential, unclassified et living_street. Il ne s’agit pas d’une validation de l’accès motorisé.')
bar('Nom renseigné (par segment)',V['principales_nom'],V['principales'])
bar('Surface renseignée (par segment)',V['principales_surface'],V['principales'])
bar('Maxspeed renseigné (par segment)',V['principales_vitesse'],V['principales'])
bar('Longueur de voies avec maxspeed',V['principales_km_vitesse'],V['principales_km'])
par(f'Le taux pondéré par longueur ({pct(V["principales_km_vitesse"],V["principales_km"])}) est inférieur au taux par segment. Les segments renseignés tendent donc à être plus courts en moyenne. La présence du champ ne valide pas sa valeur.',9.1,muted)

page_start('09 — Discussion','Discussion, limites et recommandations')
heading('Ce que démontrent les résultats')
par('Les extraits sont utilisables pour de la cartographie descriptive. Les volumes sont élevés et les géométries valides selon GEOS. La richesse attributaire dépend du thème : environ 2,26 tags par polygone bâti, 4,25 par ligne viaire et davantage dans les couches de commerces et santé. L’occupation du maillage est très hétérogène. Le filtrage thématique et le dédoublonnage rendent ces résultats plus interprétables.')
heading('Ce que les résultats ne démontrent pas')
table(['Dimension','Limite méthodologique'],[
['Exhaustivité','Aucune base indépendante de bâtiments, routes ou POI ne permet de calculer un taux d’omission ou de commission.'],
['Exactitude positionnelle','Pas de référence géodésique, cadastrale, orthophotographique ou de terrain ; aucune RMSE calculable.'],
['Actualité','Dates de fichiers différentes et absence d’horodatage OSM par objet ; les changements récents ne sont pas mesurés.'],
['Topologie','Validité et simplicité ne prouvent pas la connectivité du graphe ou la possibilité de routage.'],
['Périmètre','Pas de limite administrative officielle fournie. Les cellules à zéro peuvent être hors ville ou dépourvues de données.'],
['Représentation','Les objets multiplement cartographiés par des identifiants différents ne sont pas fusionnés ; leisure absent.']
],[140,CW-140],9.2)
heading('Recommandations')
par('<b>Priorité 1.</b> Acquérir une limite municipale officielle et découper de façon cohérente les couches ; documenter les dates de référence.<br/><b>Priorité 2.</b> Comparer les empreintes bâties et axes viaires à des référentiels indépendants, puis mesurer les omissions, les écarts spatiaux et les divergences thématiques.<br/><b>Priorité 3.</b> Vérifier les 154 lignes non simples et les 13 géométries identiques, au cas par cas. Éviter toute suppression automatique.<br/><b>Priorité 4.</b> Compléter leisure et vérifier les tags manquants dans les secteurs prioritaires.')
heading('Conclusion')
par('OSM constitue une base utile et riche pour examiner Sherbrooke, mais son aptitude dépend de la finalité : les cartes exploratoires sont possibles immédiatement ; des usages réglementaires, de navigation ou de mesure précise nécessitent des validations externes.')

page_start('10 — Documentation','Reproductibilité, livrables et références')
heading('Organisation des livrables')
table(['Élément','Contenu'],[
['Projet_OSM_Sherbrooke.qgz','46 couches QGIS, groupes thématiques, tables, 9 mises en page ; chemins relatifs.'],
['data/raw','16 GeoPackages originaux, conservés sans modification.'],
['data/processed','GeoPackage harmonisé, couches thématiques et analyses.'],
['data/outputs','Inventaire, taux attributaires, classes, POI, grille, anomalies, résultats JSON.'],
['cartes','9 cartes en PDF et PNG ; mises en page éditables dans QGIS.'],
['src et tests','Scripts PyQGIS, génération du rapport, vérifications automatisées.'],
['dashboard','Tableau de bord HTML local et données JSON.']
],[160,CW-160],9.3)
heading('Références')
par('[1] OpenStreetMap Wiki. <i>Elements</i> (modèle de données). https://wiki.openstreetmap.org/wiki/Data_model',9.2)
par('[2] OpenStreetMap Wiki. <i>Map features</i> (documentation des tags). https://wiki.openstreetmap.org/wiki/Map_features',9.2)
par('[3] OpenStreetMap. <i>Copyright and License</i> (ODbL). https://www.openstreetmap.org/copyright',9.2)
par('[4] QGIS Documentation 3.40. <i>Vector geometry</i> (contrôle de validité et géométrie). https://docs.qgis.org/3.40/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html',9.2)
par('[5] EPSG Geodetic Parameter Dataset. <i>NAD83 / Quebec Lambert</i>, EPSG:32198. https://epsg.io/32198',9.2)
par('[6] OpenStreetMap Wiki. <i>Quality assurance</i>. https://wiki.openstreetmap.org/wiki/Quality_assurance',9.2)
par('Les références Web ont été consultées le 21 décembre 2026. Source des résultats : archive Projet_OSM_Sherbrooke.zip fournie par l’équipe ; résultats produits par les scripts inclus. © contributeurs OpenStreetMap, ODbL.',9,muted)
c.save()
print(out,page,'pages')
