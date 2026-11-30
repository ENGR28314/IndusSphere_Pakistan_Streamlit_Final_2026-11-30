import ast, csv, json
from pathlib import Path
ROOT=Path(__file__).parent
src=(ROOT/'interactive_pakistan_map.py').read_text(encoding='utf-8')
tree=ast.parse(src)
const={}
for node in tree.body:
    if isinstance(node, ast.Assign):
        for target in node.targets:
            if isinstance(target, ast.Name) and target.id in {'LAKE_POINTS','GLACIER_POINTS','FOREST_POINTS','INDIA_PROJECT_COORDS','RIVER_PATHS','LINK_PATHS','CONFLUENCE_POINTS'}:
                const[target.id]=ast.literal_eval(node.value)
features=[]
def add(layer,name,lat,lon,description='',region='',source='Existing IndusSphere project inventory',kind='point'):
    if lat is None or lon is None: return
    try: lat=float(lat); lon=float(lon)
    except (ValueError,TypeError): return
    if not (-90<=lat<=90 and -180<=lon<=180): return
    features.append({'id':f'{layer}-{len(features)+1}','layer':layer,'name':str(name),'lat':lat,'lon':lon,'description':str(description or ''),'region':str(region or ''),'source':source,'geometry_type':kind,'location_quality':'representative' if kind=='point' else 'schematic'})
# Admin labels are approximate geographic locator points, NOT boundary polygons.
regions=[
 ('Punjab',31.17,72.70,'Province locator; not an administrative boundary'),
 ('Sindh',26.80,68.90,'Province locator; not an administrative boundary'),
 ('Khyber Pakhtunkhwa',34.15,71.75,'Province locator; not an administrative boundary'),
 ('Balochistan',28.50,66.50,'Province locator; not an administrative boundary'),
 ('Gilgit-Baltistan',35.90,74.30,'Administrative territory locator; not a boundary'),
 ('Azad Jammu & Kashmir',34.25,73.80,'Administrative territory locator; not a boundary'),
 ('Islamabad Capital Territory',33.69,73.06,'Capital territory locator; not a boundary'),
]
for n,lat,lon,d in regions: add('administrative_regions',n,lat,lon,d)
for name,pts in const.get('RIVER_PATHS',{}).items():
    features.append({'id':f'river-{len(features)+1}','layer':'rivers','name':name,'path':[[float(a),float(b)] for a,b in pts],'description':'Simplified display path from the existing project; not an engineering centreline.','source':'interactive_pakistan_map.py','geometry_type':'line','location_quality':'schematic'})
for name,pts in const.get('LINK_PATHS',{}).items():
    features.append({'id':f'canal-{len(features)+1}','layer':'canals','name':name,'path':[[float(a),float(b)] for a,b in pts],'description':'Simplified link-canal display path; not a surveyed alignment.','source':'interactive_pakistan_map.py','geometry_type':'line','location_quality':'schematic'})
for name,(lat,lon) in const.get('CONFLUENCE_POINTS',{}).items(): add('confluences',name,lat,lon,'Representative confluence locator')
for name,(lat,lon) in const.get('LAKE_POINTS',{}).items(): add('lakes',name,lat,lon,'Representative lake location; verify shoreline polygon from authoritative GIS data')
for name,(lat,lon) in const.get('FOREST_POINTS',{}).items(): add('forests',name,lat,lon,'Representative forest location; not forest extent')
for name,(lat,lon) in const.get('GLACIER_POINTS',{}).items(): add('glaciers',name,lat,lon,'Representative cryosphere location; not glacier outline')
# Curated dams and barrage coordinates already used in the existing map.
dams={'Tarbela Dam':(34.08,72.70),'Diamer Basha Dam':(35.62,73.62),'Dasu Hydropower Project':(35.25,73.55),'Mohmand Dam':(34.70,71.85),'Warsak Dam':(34.16,71.56),'Mangla Dam':(33.15,73.65),'Nai Gaj Dam':(27.65,67.50),'Naulong Dam':(29.35,67.65),'Kurram Tangi Dam':(32.93,70.25)}
barrages={'Nowshera Headworks':(34.01,72.00),'Chashma Barrage':(32.44,71.39),'Rasul Barrage':(32.77,73.45),'Marala Headworks':(32.67,74.46),'Khanki Barrage':(32.38,73.82),'Qadirabad Barrage':(32.27,73.71),'Trimmu Barrage':(31.24,72.12),'Balloki Headworks':(31.22,73.84),'Sidhnai Barrage':(30.49,72.21),'Sulemanki Barrage':(29.93,73.03),'Islam Barrage':(29.85,72.32),'Panjnad Barrage':(29.35,71.05),'Taunsa Barrage':(30.70,70.65),'Guddu Barrage':(28.43,69.74),'Sukkur Barrage':(27.71,68.86),'Kotri Barrage':(25.38,68.31),'Jinnah Barrage':(32.91853,71.52192)}
for n,(a,b) in dams.items(): add('dams',n,a,b,'Existing project map locator; confirm current project status from source records')
for n,(a,b) in barrages.items(): add('barrages',n,a,b,'Existing project map locator')
# Deserts: approximate representative locations, never polygons.
desert_locs={'Thar Desert':(24.9,70.2),'Cholistan Desert':(28.6,71.4),'Thal Desert':(31.2,71.4),'Kharan Desert':(28.6,65.4),'Katpana Cold Desert':(35.30,75.63),'Sarfaranga Cold Desert':(35.45,75.65)}
with (ROOT/'data/deserts.csv').open(encoding='utf-8-sig',newline='') as f:
    for row in csv.DictReader(f):
        p=desert_locs.get(row.get('name',''))
        if p: add('deserts',row['name'],p[0],p[1],f"{row.get('landscape','')}. {row.get('tourism_or_livelihood','')}",row.get('region',''),'data/deserts.csv')
# National parks / protected-area catalog, representative locator points.
park_locs={'Lal Suhanra National Park':(29.35,71.75),'Jallo Forest & Wildlife Park':(31.58,74.45),'Kirthar National Park':(25.9,67.6),'Khunjerab National Park':(36.85,75.45),'Chitral Gol National Park':(35.90,71.75),'Hingol National Park':(25.5,65.5),'Hazarganji-Chiltan National Park':(30.15,66.9),'Machiara National Park':(34.55,73.65),'Margalla Hills National Park':(33.74,73.05)}
with (ROOT/'data/parks_catalog.csv').open(encoding='utf-8-sig',newline='') as f:
    for row in csv.DictReader(f):
        p=park_locs.get(row.get('Park',''))
        if p: add('parks',row['Park'],p[0],p[1],row.get('Focus',''),row.get('Region',''),'data/parks_catalog.csv')
# Hydropower project locations from the existing project dataset.
with (ROOT/'data/india_indus_17_hydropower_projects.csv').open(encoding='utf-8-sig',newline='') as f:
    for row in csv.DictReader(f):
        add('hydropower_projects',row.get('project'),row.get('latitude'),row.get('longitude'),f"Status: {row.get('status','Not specified')}; Capacity: {row.get('capacity_mw','Not specified')} MW; River: {row.get('river','Not specified')}. {row.get('source_note','')}",row.get('basin',''),'data/india_indus_17_hydropower_projects.csv')
with (ROOT/'data/china_hydropower_catalog.csv').open(encoding='utf-8-sig',newline='') as f:
    for row in csv.DictReader(f):
        # Add only if a coordinate pair actually exists in the source file.
        add('hydropower_projects',row.get('project') or row.get('name'),row.get('latitude'),row.get('longitude'),row.get('source_note',''),row.get('basin',''),'data/china_hydropower_catalog.csv')
# Solar records are mapped only where coordinates are present in the source dataset.
with (ROOT/'data/pakistan_solar_projects.csv').open(encoding='utf-8-sig',newline='') as f:
    for row in csv.DictReader(f):
        add('solar_projects',row.get('project'),row.get('latitude'),row.get('longitude'),f"Status: {row.get('status','Not specified')}; Capacity: {row.get('capacity_mw') or 'Not specified'} MW; Type: {row.get('solar_type','')}. {row.get('source_note','')}",row.get('province_region',''),'data/pakistan_solar_projects.csv')
# A note for future SEBAL layer: no fabricated ET pixels. It activates only with user/GEE raster output.
metadata={
 'title':'IndusSphere Pakistan Geographic Intelligence Portal',
 'description':'Interactive reference map assembled from existing IndusSphere inventories and representative coordinates.',
 'coordinate_order':'latitude, longitude',
 'map_extent':{'west':60.0,'east':78.8,'south':23.0,'north':37.5},
 'layers':['administrative_regions','rivers','canals','confluences','dams','barrages','lakes','deserts','forests','parks','glaciers','hydropower_projects','solar_projects'],
 'feature_count':len(features),
 'limitations':['Administrative regions are representative locator points, not province or territory boundary polygons.','River and canal paths are simplified display traces, not surveyed engineering centerlines.','Lake, desert, forest, park, glacier, dam, barrage and project point locations are representative map locations, not surveyed extents.','No SEBAL ET raster is fabricated; add a genuine GEE export or user-uploaded geospatial raster/vector layer to display ET.']
}
out={'metadata':metadata,'features':features}
(ROOT/'data/geography_catalog.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'web/public').mkdir(parents=True,exist_ok=True)
(ROOT/'web/public/geography_catalog.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print('features',len(features))
from collections import Counter
print(Counter(x['layer'] for x in features))
