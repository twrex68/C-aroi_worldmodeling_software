"""Provisional source-role and complete-support registration, no admission.

Reuse cf13 rasterization and cn13 shared complete-window definitions. The only
manual inspection boxes are explicit conservative holds, never eligible cores.
"""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
from collections import Counter
import numpy as np
from rasterio.features import rasterize
from rasterio.enums import MergeAlg
from affine import Affine
from world_model.district_descriptors import _inner,MW_WINDOWS
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/gc13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
g1=read(D/'guadix_r1/out/REPORT.json');g2=read(D/'guadix_r2/out/REPORT.json');p=R/g2['geology']['path'];assert sha(p)==g2['geology']['sha256']
fs=read(p)['features'];assert len(fs)==1549 and g2['geology']['exact_id_set']
tr=Affine(*g1['transform'])*Affine.scale(2);sz=(780,780)
def burn(shapes,add=False,touch=False):
    return rasterize(shapes,out_shape=sz,transform=tr,dtype='uint32',all_touched=touch,merge_alg=MergeAlg.add if add else MergeAlg.replace) if shapes else np.zeros(sz,np.uint32)
units=burn([(f['geometry'],f['properties']['OBJECTID']) for f in fs]);counts=burn([(f['geometry'],1) for f in fs],True)
edges=[]
for f in fs:
    g=f['geometry'];assert g['type'] in ('Polygon','MultiPolygon')
    edges.extend((dict(type='LineString',coordinates=r),1) for poly in (g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]) for r in poly)
edge=burn(edges,touch=True).astype(bool)
def role(f):
    label=f['properties']['DLO'].upper()
    return 1 if 'CONOS DE DEYECCION' in label else 2 if 'GLACIS' in label else 3
fan_ids=[f['properties']['OBJECTID'] for f in fs if role(f)==1];glacis_ids=[f['properties']['OBJECTID'] for f in fs if role(f)==2]
fan=np.isin(units,fan_ids);glacis=np.isin(units,glacis_ids)
boxes=[dict(id='visible_rectangular_energy_works',rows=[414,499],cols=[332,410]),dict(id='visible_excavation_and_dark_water',rows=[480,532],cols=[270,320]),dict(id='visible_built_settlement',rows=[210,280],cols=[270,325])]
works=np.zeros(sz,bool)
for b in boxes:works[slice(*b['rows']),slice(*b['cols'])]=True
with np.load(D/'guadix_r1/out/NUMERIC_SUPPORT.npz') as q:numeric=q['complete_50m_numeric']
hold=~numeric|edge|(counts!=1)|works
masks=dict(numeric=numeric,unit_id=units,overlap_count=counts,mapped_edges=edge,inspection_works_hold=works,
    mapped_fan=fan,mapped_glacis=glacis,partial_hold=hold,fan_candidate=fan&~hold,glacis_context=glacis&~hold,qualified=np.zeros(sz,bool))
summary=[]
for name in ('fan_candidate','glacis_context'):
    mask=masks[name];ws=[]
    for length,stride in MW_WINDOWS:
        full=_inner(mask,int(length/50)//2);phase=np.zeros(sz,bool);step=int(stride/50);phase[::step,::step]=True
        chosen=full&phase;masks[f'{name}_{int(length)}m_centres']=chosen
        ws.append(dict(length_m=length,stride_m=stride,registered_centres=int(chosen.sum()),all_phase_centres=int(full.sum())))
    summary.append(dict(role=name,cells=int(mask.sum()),area_km2=float(mask.sum()/400),windows=ws,qualified=False))
np.savez_compressed(a.out/'GUADIX_ROLES.npz',**masks)
tables=[]
for f in fs:
    if role(f)==3:continue
    props=f['properties'];hit=units==props['OBJECTID'];kept=hit&~hold
    tables.append(dict(**props,role=role(f),mapped_cells=int(hit.sum()),partial_candidate_cells=int(kept.sum()),geometry_reaches_frame_edge=bool(hit[0].any() or hit[-1].any() or hit[:,0].any() or hit[:,-1].any())))
c=read(D/'canterbury_r3/out/REPORT.json');dacite_ids={f['id'] for f in c['intersecting_features']['geology'] if f['properties'].get('main_rock')=='dacite'}
dacite=[dict(row=r['row'],col=r['col'],component=r['component']) for r in c['windows'] if dacite_ids.intersection(r['intersections']['geology'])]
folds=[dict(row=r['row'],col=r['col'],component=r['component'],feature_ids=r['intersections']['folds']) for r in c['windows'] if r['intersections']['folds']]
out=dict(status='ROLE_AND_SUPPORT_PROPOSALS_NOT_ADMITTED',inputs=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p)) for p in [D/'guadix_r1/out/REPORT.json',D/'guadix_r2/out/REPORT.json',p,D/'canterbury_r3/out/REPORT.json']],
    guadix=dict(shape=list(sz),transform=list(tr)[:6],crs='EPSG:25830',native_frame_km2=1521,old_study_km2=900,complete_mapping_features=1549,
        summary=summary,unmapped_cells=int((units==0).sum()),overlap_cells=int((counts>1).sum()),mapped_edge_cells=int(edge.sum()),inspection_boxes=boxes,
        fan_features=len(fan_ids),glacis_features=len(glacis_ids),feature_table=tables,mask_sha256=sha(a.out/'GUADIX_ROLES.npz'),
        image_date='2022-07',image_date_scope='One GetFeatureInfo query at retained-frame centre only; date is not extrapolated to all image pixels.',
        source_detail='Retained 25 m terrain from MDT05 WCS AVERAGE; 50 m cells here are complete 2x2 source support, not acquired new terrain.'),
    canterbury=dict(registered_windows=110,fold_crossing_windows=folds,dacite_crossing_windows=dacite,
        interpretation='Approximate mapped anticline axes corroborate seven local structural leads; dacite intersections require a separate volcanic/mixed role. Neither all bedrock nor all mountain relief qualifies as D02-front.'),
    source_admissions=0,qualified_examples=0,qualified_banks=0,qualified_area_km2=0,
    limitations=['Guadix mapped fan polygons are depositional leads, not current intact fan surfaces or complete catchments.',
        'Glacis remains a separate mixed geomorphic role, not a synonym for a depositional fan.',
        'Three visual boxes hold obvious works at overview scale; complete works/land-cover exclusions and source uncertainty remain unresolved.',
        'Boundary-touched cells are a registration guard, not a numerical positional-error confidence band.',
        'The 39 km retained context is not an approved/admitted expansion of the old 30 km study.',
        'Canterbury source date, competing glacial/volcanic influences and D02 front-versus-hinterland identity still need role-specific binding.'])
save(a.out/'REPORT.json',out)
print(json.dumps(dict(guadix_support=summary,canterbury_fold_leads=len(folds),canterbury_dacite_windows=len(dacite),qualified_area_km2=0),indent=2))
