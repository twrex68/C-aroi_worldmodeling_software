"""Read-only LP target inventory. REUSE CHECK: joins existing control inventories; no terrain producer is changed."""
from pathlib import Path
import hashlib, json, os

root = Path(__file__).resolve().parents[4]
out = root / 'Review/overlays and ai output/LP_target_manifest_20261019'
out.mkdir(parents=True, exist_ok=True)
rf = root / 'v3_new_world/modeling/intermediates/rf1'
paths = {
    'ranges': rf/'range_atlas_20260924_v1/range_atlas.json',
    'types': rf/'range_types_ruled_20260925_v4/range_types_ruled.json',
    'passes': rf/'lp_manual_passes.json',
    'partition': rf/'partition_20260924_v17d_lp/lp_partition.json',
    'lones': root/'v3_new_world/modeling/scripts/_scratch/lp_lone_components_review.json',
    'islands': rf/'island_inventory_20261001_v3/inventory.json',
    'regions': rf/'rough_region_bindings_20260926_v2/rough_region_bindings_all_v2.json',
    'provinces': rf/'rough_country_locator_20260926_v1/ledger.json',
    'fjords': root/'Review/overlays and ai output/S13_compositions/control_LPF-b1_full.json',
    'lakes': root/'ChatGPT/world_model/profiles/carrand_named_lake_beds_approval_v1.json',
    'falls': root/'ChatGPT/world_model/profiles/carrand_falls_geography_approval_v1.json',
    'basins': rf/'basin_routing_20261004_v1/basin_routing_final.json',
}
read_paths=paths.copy()
if os.environ.get('LP_FJORD_CONTROL_READ_COPY'):
    read_paths['fjords']=Path(os.environ['LP_FJORD_CONTROL_READ_COPY'])
d = {k: json.load(open(read_paths[k], encoding='utf-8')) for k in paths}
print('sources loaded', flush=True)
def loc(y,x):
    wy = ((y+.5)*946/7572-8+.5)*262/938-.5+10
    wx = ((x+.5)*1024/8192-3+.5)*284/1014-.5+50
    return round(84.375-(wy+.5)*168.75/481,3), round(((wx+.5)*360/1024)%360,3)
def row(id_,y,x,**kw):
    a,b=loc(y,x)
    return {'id':id_,'native_y':round(y,2),'native_x':round(x,2),'lat':a,'lon':b,**kw}
tabs={}
types={v['atlas_id']:v for v in d['types']['ranges'] if v['sheet']=='lp'}
tabs['Ranges']=[row(v['atlas_id'],*v['centroid_yx'],family=types[v['atlas_id']]['type'],front_bearing_deg=types[v['atlas_id']].get('front_bearing_deg'),area_km2=v['area_km2'],crest_p99_m=v['crest_p99_m'],plate='RG-01',standing='type ruled; terrain proof pending') for v in d['ranges']['sheets']['lp']['ranges']]
tabs['Mountain facets']=[]
for family,source,pass_source in [('Andean','LP-R01','LP-P1, LP-P3'),('Himalayan','LP-R04, LP-R05','LP-P5, LP-P7'),('Alpine','LP-R02, LP-R03, LP-R06, LP-R07, LP-R11','LP-P2, LP-P6; LP-P4 ambiguous'),('Lone','LP-LONE-C0001…C0252 (candidate components)','route around an individual lone; site not yet bound')]:
    for facet in ['front land','hinterland','deep mountain','pass / traversable route']:
        tabs['Mountain facets'].append({'id':'LP-MF-'+family.upper()[:3]+'-'+str(len(tabs['Mountain facets'])%4+1),'family':family,'facet':facet,'candidate_source':pass_source if facet.startswith('pass') else source,'plate':'MF-01','standing':'required review target; exact local window and physical proof pending'})
family={1:'LP-R01 Andean',2:'LP-R02 alpine',3:'LP-R01 Andean',4:'LP-R02/04 ambiguous',5:'LP-R04 Himalayan',6:'LP-R03 alpine',7:'LP-R05 Himalayan'}
tabs['Author passes']=[row('LP-P'+str(v['id']),v['centroid_xy'][1],v['centroid_xy'][0],associated_range=family[v['id']],length_native_px=v['length_px'],width_native_px=v['width_px'],hull_xy=v['hull_xy'],plate='PA-01',standing='author footprint; route proof pending') for v in d['passes']['passes']]
tabs['Derived corridors']=[row('LP-COR-'+str(v['corridor_id']).zfill(2),*v['throat_yx'],associated_range='LP-R'+str(v['range_id']).zfill(2),width_note='derived corridor, separate from author pass',plate='CO-01',standing='historical derivation; review before reuse') for v in d['partition']['pass_corridors']]
tabs['Lone components']=[row(v['id'],*v['centroid_yx'],pixels=v['pixels'],bbox_yxyx=v['bbox_yxyx'],plate='LN-'+str(i//16+1).zfill(2),slot=i%16+1,standing='derived component ID; not an author stamp ID') for i,v in enumerate(d['lones']['components'])]
isl=[v for v in d['islands']['islands'] if v['sheet']=='lp']; isl.sort(key=lambda v:(v['centroid_yx'][0],v['centroid_yx'][1]))
tabs['Islands']=[row('LP-BODY-'+str(v['body']).zfill(3),*v['centroid_yx'],gazetteer_id=v.get('gazetteer_id'),name=v.get('name'),group=v.get('group'),area_km2=v['area_km2'],bbox_yxyx=v['bbox_yxyx'],size_bin=v['size_bin'],plate='IS-'+str(i//16+1).zfill(2),slot=i%16+1,standing=v['status']) for i,v in enumerate(isl)]
prov={v['patch']:v for v in d['provinces']['sheets']['lp']['patches']}
tabs['Rough regions']=[]
for k,v in d['regions']['regions'].items():
    if v['sheet']!='lp': continue
    ps=[prov[p] for p in v['provinces'] if p in prov]; w=sum(p['province_km2'] for p in ps)
    y=sum(p['centroid_yx'][0]*p['province_km2'] for p in ps)/w; x=sum(p['centroid_yx'][1]*p['province_km2'] for p in ps)/w
    tabs['Rough regions'].append(row(k,y,x,kind=v['kind'],provinces=', '.join(v['provinces']),plate='RR-01',standing=v.get('binding','source binding')))
tabs['Plains']=[row('LP-PL-'+n,y,x,kind=k,plate='PL-01',standing='accepted review site; physical terrain pending') for n,y,x,k in [('C',3904,1728,'coastal'),('M',3392,4096,'mountain adjacent'),('I',3456,5440,'isolated')]]
tabs['Riftlands']=[row('LP-RIFT',3001,5232,kind='riftland basin and canyon',bbox_yxyx=[2540,4789,3462,5676],plate='RF-01',standing='author outline; rebuilt terrain pending')]
tabs['Fjord trunks']=[]; tabs['Fjord branches']=[]
for v in d['fjords']['features']:
    cl=v['centreline_native']; p=cl[len(cl)//2]; q=v.get('r136_2c',{}); j=v.get('joins') or {}
    z=row(v['id'],p['y'],p['x'],tier=v['tier'],role=q.get('role'),parent_id=q.get('parent_id') or j.get('parent_id'),length_km=q.get('total_length_km'),plate='FJ-OV',standing='current R145c control; terrain carve pending')
    tabs['Fjord trunks' if v['kind']=='trunk_valley' else 'Fjord branches'].append(z)
for key,code in [('Fjord trunks','FJ-DET-01'),('Fjord branches','FB-DET-01')]:
    ordered=sorted(tabs[key],key=lambda r:r['native_x'])
    for q in (.1,.37,.63,.9):ordered[int((len(ordered)-1)*q)]['plate']=code
tabs['Carrand lakes']=[{'id':'LP-LAKE-'+v['lake'].upper(),'name':v['lake'].title(),'surface_m':v['surface_m'],'area_km2':round(v['area_km2'],2),'mean_depth_m':round(v['mean_depth_m'],2),'bed_minimum_m':round(v['bed_minimum_m'],2),'plate':'CA-'+v['lake'].upper(),'standing':'approved bed; integration fit pending'} for v in d['lakes']['accepted_lakes']]
tabs['Carrand links']=[
    {'id':'CL-WO','connection':'Wuran and Osul combine','plate':'CA-01','standing':'broad author flow guidance; exact junction/grade unresolved'},
    {'id':'CL-WOC','connection':'combined Wuran/Osul water meets northbound Carrand','plate':'CA-01','standing':'broad author flow guidance; exact junction/grade unresolved'},
    {'id':'CL-CF','connection':'combined water turns northeast toward Falls','plate':'CA-02','standing':'broad author flow guidance; exact current geometry unresolved'},
    {'id':'CL-SC','connection':'Saral mapped reach connects to Carrand network','plate':'CA-01','standing':'four-neighbour source adjacency; physical transfer unresolved'},
    {'id':'CL-FS','connection':'Falls outlet through brackish reach to sea','plate':'CA-02','standing':'author-approved geography; physical transfer/tailwater unresolved'},
]
tabs['Falls']=[{'id':'cearoi.falls.carrand','sequence':'two isolated, then three close','plate':'CA-02','standing':'author-approved geography; numerical drops/width pending'}]
tabs['Basins']=[]
for key,c in d['basins']['continents'].items():
    if c['sheet']!='lp': continue
    for b in c['basins'].values():
        tabs['Basins'].append(row(c['name']+'-'+b['index'],b['sink_y'],b['sink_x'],continent=c['name'],status=b['status'],terminal_kind=b.get('terminal',{}).get('kind'),plate='BA-01',standing='v1 ledger; reconcile R130 before run'))
for i,v in enumerate(tabs['Basins']):v['plate']='BA-'+str(i//16+1).zfill(2)
tabs['Seas']=[{'id':'LIBERA','footprint':'author-accepted P1c source-map outline','plate':'SE-01','standing':'final shoreline GIS polygon held'}, {'id':'KUNIS','footprint':'author-accepted P1e yellow-mark interpretation','plate':'SE-02','standing':'final shoreline GIS polygon held'}]
tabs['Coasts']=[{'id':'LP-COAST-LIBERA','adjacent_sea':'LIBERA','plate':'SE-01','standing':'final native shoreline and GIS coast line pending'}, {'id':'LP-COAST-KUNIS','adjacent_sea':'KUNIS','plate':'SE-02','standing':'final native shoreline and GIS coast line pending'}]
print('rows built', {k:len(v) for k,v in tabs.items()}, flush=True)
sources={k:{'path':str(p.relative_to(root)).replace('\\','/'),'bytes':p.stat().st_size} for k,p in paths.items()}
sources['fjords']['sha256']='6bcdb052972b936a12403a0f3b3a2dacb491945c5eab5b37a11b45eba255794c'
sources['fjords']['hash_basis']='documented current control registration; not recomputed here'
meta={'schema':'lp-target-review-manifest-v1','date':'2026-10-19','scope':'LP full-sheet target review; not terrain or GIS acceptance','coordinate_frame':'LP native 7572 x 8192; lat/lon approximate from registered source transform','sources':sources,'counts':{k:len(v) for k,v in tabs.items()},'tabs':tabs}
(out/'LP_feature_manifest.json').write_text(json.dumps(meta,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print(meta['counts'])
