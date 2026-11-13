"""Bind complete imagery, conservative native-cover footprints and source rules.

Reuse gc13 frozen roles and established integral-window arithmetic. The new
native classification footprint is conservative; it is not a calibrated band.
"""
import argparse,hashlib,json,sys,traceback,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
from affine import Affine
from pyproj import Transformer
from PIL import Image
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/gs13';G=R/'ChatGPT/world_model/evidence/gc13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
inputs=[]
def bind(p):
    inputs.append(dict(path=p.relative_to(R).as_posix(),sha256=sha(p)));return p
old=read(bind(G/'integrate_r1/out/REPORT.json'));sr=read(bind(D/'sources_r1/out/REPORT.json'));lr=read(bind(D/'landcover_r1/out/REPORT.json'));cr=read(bind(D/'screening_r1/out/REPORT.json'))
with np.load(bind(G/'integrate_r1/out/GUADIX_ROLES.npz')) as q:m={k:q[k] for k in q.files}
tr=Affine(*old['guadix']['transform']);sz=m['numeric'].shape
cover=[]
for v in cr['responses']:
    if v['kind']!='cover':continue
    assert v['status']=='RETAINED' and sha(R/v['path'])==v['sha256']
    with np.load(bind(R/v['path'])) as q:cover.append((q['classes'],Affine(*q['transform'][:6])))
assert len(cover)==2 and cover[0][0].shape[0]==cover[1][0].shape[0]
assert abs((cover[0][1]*(cover[0][0].shape[1],0))[0]-cover[1][1].c)<1e-10
native=np.concatenate([x[0] for x in cover],axis=1);nt=cover[0][1]
yy,xx=np.indices((sz[0]+1,sz[1]+1));lon,lat=Transformer.from_crs(25830,4326,always_xy=True).transform(tr.c+xx*50,tr.f-yy*50)
cc=(lon-nt.c)/nt.a;rr=(lat-nt.f)/nt.e
corners=lambda v:np.stack([v[:-1,:-1],v[1:,:-1],v[:-1,1:],v[1:,1:]])
x0=np.floor(corners(cc).min(0)).astype('int32')-1;x1=np.ceil(corners(cc).max(0)).astype('int32')+1
y0=np.floor(corners(rr).min(0)).astype('int32')-1;y1=np.ceil(corners(rr).max(0)).astype('int32')+1
assert x0.min()>=0 and y0.min()>=0 and x1.max()<=native.shape[1] and y1.max()<=native.shape[0]
codes=dict(unknown=[0],tree=[10],built=[50],water=[80],wetland=[90,95],snow=[70],crop=[40])
holds={}
for name,values in codes.items():
    s=np.pad(np.isin(native,values).astype('int32'),((1,0),(1,0))).cumsum(0,dtype='int32').cumsum(1,dtype='int32')
    holds[name]=(s[y1,x1]-s[y0,x1]-s[y1,x0]+s[y0,x0])>0
screen_hold=np.logical_or.reduce([v for k,v in holds.items() if k!='crop'])
combined=m['partial_hold']|screen_hold
roles=dict(landscape_context=m['numeric']&~combined,fan_candidate=m['fan_candidate']&~screen_hold,glacis_context=m['glacis_context']&~screen_hold)
def windows(mask,radius,step):
    n=2*radius+1;s=np.pad(np.pad(mask.astype('int32'),radius),((1,0),(1,0))).cumsum(0).cumsum(1)
    ok=(s[n:,n:]-s[:-n,n:]-s[n:,:-n]+s[:-n,:-n])==n*n;phase=np.zeros_like(ok);phase[::step,::step]=True
    return ok&phase,int(ok.sum())
summary=[];wm={}
for name,mask in roles.items():
    row=dict(role=name,cells=int(mask.sum()),area_km2=float(mask.sum()*.0025),qualified=False,windows=[])
    for length,step in [(1000,5),(4000,20)]:
        v,n=windows(mask,length//100,step);wm[f'{name}_{length}m']=v
        row['windows'].append(dict(length_m=length,registered_centres=int(v.sum()),all_phase_centres=n))
    summary.append(row)
images=[v for v in lr['responses'] if v['id'].startswith('image_') and v['status']=='RETAINED']+[v for v in cr['responses'] if v['kind']=='image' and v['status']=='RETAINED']
rgb=np.zeros((3900,3900,3),np.uint8);seen=np.zeros((3900,3900),bool);imrows=[]
for v in images:
    assert sha(R/v['path'])==v['sha256'];bind(R/v['path']);arr=np.array(Image.open(R/v['path']).convert('RGB'))
    assert arr.shape==(v['height'],v['width'],3)
    left,bottom,right,top=v['bounds'];x=int(round((left-tr.c)/10));y=int(round((tr.f-top)/10));h,w=arr.shape[:2]
    assert not seen[y:y+h,x:x+w].any();rgb[y:y+h,x:x+w]=arr;seen[y:y+h,x:x+w]=True
    imrows.append(dict(path=v['path'],sha256=v['sha256'],window=[x,y,w,h]))
assert seen.all()
crops=[]
for fid in (692903,708140,708443,708444):
    ys,xs=np.where(m['unit_id']==fid);y0c=max(0,int(ys.min())*5-25);y1c=min(3900,(int(ys.max())+1)*5+25);x0c=max(0,int(xs.min())*5-25);x1c=min(3900,(int(xs.max())+1)*5+25)
    p=a.out/f'fan_{fid}_raw.png';Image.fromarray(rgb[y0c:y1c,x0c:x1c]).save(p)
    crops.append(dict(objectid=fid,path=p.relative_to(R).as_posix(),sha256=sha(p),window=[x0c,y0c,x1c-x0c,y1c-y0c]))
np.savez_compressed(a.out/'SCREENING.npz',**holds,screen_hold=screen_hold,combined_hold=combined,**roles,**wm,qualified=np.zeros(sz,bool),x0=x0,x1=x1,y0=y0,y1=y1,image_coverage_50m=seen.reshape(780,5,780,5).all((1,3)))
meta=ET.parse(bind(D/'sources_r1/out/mdt05_metadata/response.bin')).getroot();txt=' '.join(meta.itertext());cov=ET.parse(bind(D/'sources_r1/out/mdt_coverage/response.bin')).getroot()
assert 'clase terreno' in txt and 'CC-BY 4.0' in txt and 'rango=[0,50]' in txt and 'Resolución vertical: 0,001 m' in txt
units=[e.attrib['code'] for e in cov.iter() if e.tag.endswith('}uom')]
assert units==['W.m-2.Sr-1']
dates=[]
for v in sr['responses']:
    if v['id'].startswith('date_'):
        p=bind(R/v['path']);props=read(p)['features'][0]['properties'];dates.append(dict(id=v['id'],properties=props))
report=dict(status='SOURCE_IDENTITY_AND_PARTIAL_SCREENING_VERIFIED_QUALIFICATION_OPEN',inputs=inputs,
    source_class='MDT05 first coverage ground-class PNOA lidar DTM per official product lineage; retained WCS values at 25 m',
    licence='MDT05-cob1 2008-2015 CC-BY 4.0 scne.es',provider_claims=dict(vertical_accuracy_cm_range=[0,50],vertical_resolution_m=.001,local_calibration=False),
    metadata_conflict=dict(wcs_unit=units[0],issue='Elevation coverage carries a radiance unit; field semantics conflict with product identity.',resolved=False),
    source_use=dict(allowed_now=['Source identity and context screening'],not_released=['Qualified numerical terrain descriptors','Absolute height fusion','Inverse-error weights','Erosion-rate calibration','Earth-patch seeding']),
    image=dict(shape=[3900,3900],pixels=int(seen.size),resolution_m=10,tiles=imrows,crops=crops,dates=dates,date_scope='Four near-corner queries plus prior centre; not complete per-pixel dating'),
    landcover=dict(native_shape=list(native.shape),native_pixels=int(native.size),screening_cells=int(screen_hold.sum()),class_any_cells={k:int(v.sum()) for k,v in holds.items()},
        policy='Every native class in a transformed cell-corner envelope plus one native pixel guard; crop presence reported separately, never automatic leveling.',local_accuracy_unknown=True),
    summary=summary,mask_path=(a.out/'SCREENING.npz').relative_to(R).as_posix(),mask_sha256=sha(a.out/'SCREENING.npz'),
    canterbury=dict(finer_structural_targets=[232,277],fold_intersecting_windows=[2,5],classification='Two distinct morphology leads; explicit cores and D02 front/hinterland roles remain open'),
    qualified_area_km2=0,source_admissions=0,new_elevation_bytes=0,new_layouts=0,new_terrain_attempts=0,
    limitations=['Classification omits small works and may be wrong; screens are conservative partial holds, not complete eligibility.',
        'Terrain capture date is a product range, not a verified local survey date; imagery and classification are newer.',
        'Regional unit and fold contacts have unknown local positional error; a pixel guard is not a confidence interval.',
        'Old 900 km2 study fails sample-size law; retained 1521 km2 context is still only a candidate inside the accepted roster window.',
        'Missing complete broad windows limit those descriptors, not D11 evidence as a whole.'])
(a.out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(summary=summary,screened_cells=int(screen_hold.sum()),image_pixels=int(seen.size),native_cover_pixels=int(native.size))))
