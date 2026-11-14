"""Apply inspected partial holds and issue explicit retained-source decisions.

Reuses existing GDAL boundary guards and complete-window arithmetic. Neither
annotations nor support arithmetic independently establish source fitness.
"""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
import numpy as np
from affine import Affine
from rasterio.features import rasterize
from rasterio.warp import transform_geom
from scipy.ndimage import binary_dilation,binary_erosion,minimum_filter1d
from PIL import Image
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/gq13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
paths=[D/'ANNOTATIONS.json',R/'ChatGPT/world_model/evidence/gs13/binding_r1/out/SCREENING.npz',R/'ChatGPT/world_model/evidence/gs13/decisions_r1/out/SENSITIVITY_AND_ROLES.npz',R/'ChatGPT/world_model/evidence/cf13/compare_r3/out/MAPPING_CHECKS.npz',R/'ChatGPT/world_model/evidence/cf13/compare_r3/out/REPORT.json']
an=read(paths[0]);maps={}
for tag,p in zip(('g','d','c'),paths[1:4]):
    with np.load(p) as q:maps[tag]={k:q[k] for k in q.files}
g,d,c=maps['g'],maps['d'],maps['c'];cp=read(paths[4]);gt=Affine(50,0,476075,0,-50,4142100);ct=Affine(*cp['transform'])
def polygon(coords,t):return dict(type='Polygon',coordinates=[[list(t*(x,y)) for x,y in coords]])
def box(b,t):
    x0,y0,x1,y1=b;return polygon([(x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0)],t)
def burn(gs,sz,tr):return rasterize([(v,1) for v in gs],out_shape=sz,transform=tr,all_touched=True,dtype='uint8').astype(bool)
images=[];gholds=[]
for v in an['guadix']:
    p=R/v['path'];assert sha(p)==v['sha256'];arr=np.asarray(Image.open(p));assert list(arr.shape[:2])==v['image_shape'];images.append(dict(path=v['path'],sha256=v['sha256'],pixels=int(arr.shape[0]*arr.shape[1])))
    gholds.append(binary_dilation(burn([box(v['box_xyxy'],Affine(*v['transform']))],(780,780),gt),np.ones((3,3),bool)))
gh=np.logical_or.reduce(gholds);land=g['landscape_context']&~gh;fan=g['fan_candidate']&~gh;glacis=g['glacis_context']&~gh
v=an['canterbury'];p=R/v['path'];assert sha(p)==v['sha256'];arr=np.asarray(Image.open(p));assert list(arr.shape[:2])==v['image_shape'];images.append(dict(path=v['path'],sha256=v['sha256'],pixels=int(arr.shape[0]*arr.shape[1])))
it=Affine(*v['transform']);pg=transform_geom(v['crs'],cp['crs'],polygon(v['core_polygon_image_xy'],it));edge=dict(type='LineString',coordinates=pg['coordinates'][0])
inside=rasterize([(pg,1)],out_shape=(1040,1040),transform=ct,dtype='uint8').astype(bool);touch=burn([edge],(1040,1040),ct)
core=binary_erosion(inside&~touch,np.ones((3,3),bool),border_value=0)&c['bedrock_candidate']
margin=burn([transform_geom(v['crs'],cp['crs'],box(b,it)) for b in v['margin_boxes_xyxy']],(1040,1040),ct)
margin=binary_dilation(margin,np.ones((3,3),bool));core&=~margin
def wins(mask,length,step):
    n=length//50+1;v=minimum_filter1d(minimum_filter1d(mask.astype('uint8'),n,0,mode='constant',cval=0),n,1,mode='constant',cval=0)>0
    ph=np.zeros_like(mask);ph[::step,::step]=True;return v&ph
out=dict(guadix_observed_work_hold=gh,guadix_landscape_context=land,guadix_fan_candidate=fan,guadix_glacis_context=glacis,canterbury_core_proposal=core,canterbury_margin_hold=margin,qualified_guadix=np.zeros_like(fan),qualified_canterbury=np.zeros_like(core))
for i,h in enumerate(gholds):out[f'guadix_hold_{i}']=h
for prefix,mask in [('guadix_fan',fan),('canterbury_core',core)]:
    for length,step in [(1000,5),(4000,20)]:out[f'{prefix}_{length}m_centres']=wins(mask,length,step)
before=g['fan_candidate_1000m'];after=out['guadix_fan_1000m_centres'];assert before.sum()==2 and not (after&~before).any()
table=[]
for y,x in zip(*np.where(before)):
    hit=gh[y-10:y+11,x-10:x+11];table.append(dict(row=int(y),col=int(x),observed_hold_cells=int(hit.sum()),complete_after_hold=bool(after[y,x])))
np.savez_compressed(a.out/'FINAL_SUPPORT.npz',**out)
report=dict(status='EXPLICIT_DEFERRALS_WITH_BOUNDED_CORE_PROPOSAL',inputs=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p)) for p in paths],images=images,
    guadix=dict(decision='DEFER_PRIMARY_D11_EXAMPLE_KEEP_SUPPLEMENTAL_CONTEXT',source_type='ground-class lidar DTM, not canopy DSM',
        context_after_observed_holds_km2=float(land.sum()*.0025),fan_candidate_km2=float(fan.sum()*.0025),glacis_context_km2=float(glacis.sum()*.0025),
        new_observed_hold_km2=float(gh.sum()*.0025),context_removed_km2=float((g['landscape_context']&gh).sum()*.0025),
        conditional_size_shortfall_km2=max(0.,1000-land.sum()*.0025),tree_only_uncertainty_km2=float(d['tree_only_uncertainty'].sum()*.0025),
        registered_fan_windows=table,registered_1km_windows_after=int(after.sum()),
        rationale='Strict retained context remains below the 1000 km2 landscape law; tree/works uncertainty cannot be cleared from one DTM. Observed works invalidate the two former complete 1 km fan opportunities. This is not rejection of all small D11 features or a claim that cultivation always levels terrain.',
        reopen_only_with='Evidence-supported additional eligible context and natural fan sectors; no repeated generic imagery pass or blanket tree release.',
        next_priority='The already accepted preferred Death Valley fans roster lead; inspect its exact source/role/quality availability before any bounded acquisition. Its catalogue is not admission.'),
    canterbury=dict(decision='STRUCTURAL_FRONT_CONTEXT_SUPPORTED_EXACT_CORE_NOT_YET_QUALIFIED',core_proposal_cells=int(core.sum()),core_proposal_km2=float(core.sum()*.0025),
        registered_1km_windows=int(out['canterbury_core_1000m_centres'].sum()),registered_4km_windows=int(out['canterbury_core_4000m_centres'].sum()),
        interpretation='Older dissected structural-spur context supported by mapped Rakaia greywacke/anticline and nearby named reverse faults; not an active-fold, complete-catchment or exact ridge-genesis claim.',
        unresolved=['Local core position/works/source-use uncertainty and full representative landscape qualification','No automatic D02-hinterland double count','Component277 remains mixed bedrock/scree/glacial context']),
    qualified_examples=0,qualified_banks=0,admitted_area_km2=0,new_layouts=0,new_terrain_attempts=0,new_elevation_bytes=0,
    support_path=(a.out/'FINAL_SUPPORT.npz').relative_to(R).as_posix(),support_sha256=sha(a.out/'FINAL_SUPPORT.npz'),
    limitations=['Operational grid guards are not measured positional-error bands.','The tree sensitivity stays unadmitted; a conditional screen deficit is not final proof that all possible support is absent.','Finer second image failed twice; its hold uses retained 10 m evidence.','A window smaller than standard descriptor support is not declared scientifically worthless.'])
(a.out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(guadix=report['guadix'],canterbury=report['canterbury']),indent=2))
