"""Independent geometric and all-cell readback of the source decisions.

Works boxes use analytical pixel intervals; polygon cells use ray crossing and
segment clipping, not GDAL rasterization. Window support uses summed areas.
"""
import argparse,hashlib,json,sys,traceback,math
from pathlib import Path
import numpy as np
from affine import Affine
from pyproj import Transformer
from PIL import Image
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/gq13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=read(D/'binding_r1/out/REPORT.json');an=read(D/'ANNOTATIONS.json')
for p in r['inputs']:assert sha(R/p['path'])==p['sha256'],p['path']
assert sha(R/r['support_path'])==r['support_sha256']
with np.load(R/r['support_path']) as q:m={k:q[k] for k in q.files}
with np.load(R/'ChatGPT/world_model/evidence/gs13/binding_r1/out/SCREENING.npz') as q:g={k:q[k] for k in q.files}
with np.load(R/'ChatGPT/world_model/evidence/cf13/compare_r3/out/MAPPING_CHECKS.npz') as q:c={k:q[k] for k in q.files}
def dilate(v):
    p=np.pad(v,1);h,w=v.shape;return np.logical_or.reduce([p[dy:dy+h,dx:dx+w] for dy in range(3) for dx in range(3)])
def erode(v):
    p=np.pad(v,1);h,w=v.shape;return np.logical_and.reduce([p[dy:dy+h,dx:dx+w] for dy in range(3) for dx in range(3)])
gh=[];pixels=0
for i,v in enumerate(an['guadix']):
    assert sha(R/v['path'])==v['sha256'];im=np.array(Image.open(R/v['path']));assert im.shape[:2]==tuple(v['image_shape']);pixels+=im.shape[0]*im.shape[1]
    t=Affine(*v['transform']);x0,y0=t*tuple(v['box_xyxy'][:2]);x1,y1=t*tuple(v['box_xyxy'][2:]);x0,x1=(x0-476075)/50,(x1-476075)/50;y0,y1=(4142100-y0)/50,(4142100-y1)/50
    v=np.zeros((780,780),bool);v[math.floor(y0):math.ceil(y1),math.floor(x0):math.ceil(x1)]=True;h=dilate(v);assert np.array_equal(h,m[f'guadix_hold_{i}']);gh.append(h)
hold=np.logical_or.reduce(gh);assert np.array_equal(hold,m['guadix_observed_work_hold'])
for role in ('landscape_context','fan_candidate','glacis_context'):assert np.array_equal(g[role]&~hold,m['guadix_'+role])
cp=read(R/'ChatGPT/world_model/evidence/cf13/compare_r3/out/REPORT.json');ct=Affine(*cp['transform']);iv=an['canterbury'];it=Affine(*iv['transform']);tx=Transformer.from_crs(iv['crs'],cp['crs'],always_xy=True)
assert sha(R/iv['path'])==iv['sha256'];im=np.array(Image.open(R/iv['path']));assert im.shape[:2]==tuple(iv['image_shape']);pixels+=im.shape[0]*im.shape[1]
def gridpoly(xy):
    xy=[it*(x,y) for x,y in xy];px,py=tx.transform([p[0] for p in xy],[p[1] for p in xy]);return np.array([(~ct)*(x,y) for x,y in zip(px,py)])
def inside(x,y,poly):
    result=False
    for p,q in zip(poly[:-1],poly[1:]):
        if (p[1]>y)!=(q[1]>y) and x<(q[0]-p[0])*(y-p[1])/(q[1]-p[1])+p[0]:result=not result
    return result
def crosses(p,q,x,y):
    lo,hi=0.,1.
    for axis,mn in ((0,x),(1,y)):
        delta=q[axis]-p[axis]
        if delta==0:
            if p[axis]<mn or p[axis]>mn+1:return False
        else:
            aa=(mn-p[axis])/delta;bb=(mn+1-p[axis])/delta;lo=max(lo,min(aa,bb));hi=min(hi,max(aa,bb))
    return lo<=hi
def raster(poly,full):
    mask=np.zeros((1040,1040),bool)
    for y in range(max(0,math.floor(poly[:,1].min())-1),min(1040,math.ceil(poly[:,1].max())+1)):
        for x in range(max(0,math.floor(poly[:,0].min())-1),min(1040,math.ceil(poly[:,0].max())+1)):
            hit=any(crosses(p,q,x,y) for p,q in zip(poly[:-1],poly[1:]));centre=inside(x+.5,y+.5,poly)
            mask[y,x]=(centre and not hit) if full else (centre or hit)
    return mask
core=erode(raster(gridpoly(iv['core_polygon_image_xy']),True))&c['bedrock_candidate'];margin=np.zeros_like(core)
for x0,y0,x1,y1 in iv['margin_boxes_xyxy']:margin|=raster(gridpoly([(x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0)]),False)
margin=dilate(margin);core&=~margin
assert np.array_equal(core,m['canterbury_core_proposal']) and np.array_equal(margin,m['canterbury_margin_hold'])
def windows(mask,length,step):
    n=length//50+1;rad=n//2;s=np.pad(np.pad(mask.astype('int32'),rad),((1,0),(1,0))).cumsum(0).cumsum(1);v=(s[n:,n:]-s[:-n,n:]-s[n:,:-n]+s[:-n,:-n])==n*n
    p=np.zeros_like(mask);p[::step,::step]=True;return v&p
for name,mask in [('guadix_fan',m['guadix_fan_candidate']),('canterbury_core',core)]:
    for length,step in [(1000,5),(4000,20)]:assert np.array_equal(windows(mask,length,step),m[f'{name}_{length}m_centres'])
assert not m['qualified_guadix'].any() and not m['qualified_canterbury'].any()
assert abs(m['guadix_landscape_context'].sum()*.0025-r['guadix']['context_after_observed_holds_km2'])<1e-9
assert core.sum()==155 and r['canterbury']['core_proposal_cells']==155
for w in r['guadix']['registered_fan_windows']:
    y,x=w['row'],w['col'];assert hold[y-10:y+11,x-10:x+11].sum()==w['observed_hold_cells'] and not w['complete_after_hold']
local=read(D/'local_r1/out/REPORT.json');p=R/local['faults_path'];assert sha(p)==local['faults_sha256'];centre=np.array(local['canterbury_centre']);results=[]
txf=Transformer.from_crs(4326,32759,always_xy=True)
for f in read(p)['features']:
    if not any('reverse' in str(f['properties'].get(k,'')).lower() for k in ('dom_sense','sub_sense')):continue
    coords=f['geometry']['coordinates'];lines=coords if f['geometry']['type']=='MultiLineString' else [coords];best=float('inf')
    for line in lines:
        lon,lat=zip(*[(q[0],q[1]) for q in line]);xs,ys=txf.transform(lon,lat)
        pts=np.column_stack([xs,ys])
        for a0,a1 in zip(pts[:-1],pts[1:]):
            delta=a1-a0;u=centre-a0;v=centre-a1;ln=np.linalg.norm(delta)
            if ln==0:dist=np.linalg.norm(u)
            elif np.dot(u,delta)<=0:dist=np.linalg.norm(u)
            elif np.dot(v,delta)>=0:dist=np.linalg.norm(v)
            else:dist=abs(delta[0]*u[1]-delta[1]*u[0])/ln
            best=min(best,float(dist))
    results.append((best,f['id']))
lookup={fid:dist for dist,fid in results}
comparison=[dict(id=v['id'],reported=v['distance_m'],independent=lookup[v['id']],delta=v['distance_m']-lookup[v['id']]) for v in local['nearest_reverse_faults']]
(a.out/'FAULT_COMPARISON.json').write_text(json.dumps(comparison,indent=2)+'\n')
for row in comparison:assert abs(row['delta'])<1e-6,row
cutoff=sorted(x[0] for x in results)[4]
assert len({v['id'] for v in local['nearest_reverse_faults']})==5
assert all(lookup[v['id']]<=cutoff+1e-6 for v in local['nearest_reverse_faults'])
out=dict(passed=True,all_guadix_cells_verified=780*780,all_canterbury_cells_verified=1040*1040,raw_inspected_image_pixels_hashed=pixels,
    independent_rectangle_and_polygon_geometry=True,complete_window_masks_verified=4,nearest_reverse_faults_verified=5,
    guadix_context_km2=r['guadix']['context_after_observed_holds_km2'],guadix_fan_candidate_km2=r['guadix']['fan_candidate_km2'],canterbury_core_proposal_km2=.3875,
    source_admissions=0,inputs=[dict(path=q.relative_to(R).as_posix(),sha256=sha(q)) for q in [D/'ANNOTATIONS.json',D/'binding_r1/out/REPORT.json',D/'local_r1/out/REPORT.json']],
    limitation='Independent arithmetic verifies the registered interpretations; it does not prove their scientific completeness or turn a small proposal into a qualified landscape.')
(a.out/'VERIFY.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,indent=2))
