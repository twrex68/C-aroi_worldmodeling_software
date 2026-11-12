"""Select fixed-split calibration support before observing new DSM residuals.
REUSE: gedi_pairing_plan_20261111 fixed UTM windows and verified GEDI custody.
"""
from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';O=B/'feedback_calibration_plan_r3_20261111/out';O.mkdir();O.with_name('work').mkdir();sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
import numpy as np
from pyproj import Transformer
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
p=B/'gedi_expansion_intake_20261111/out/screened_shots.npz'
with p.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
assert digest==read(p.with_name('REPORT.json'))['extracted_sha256']
with np.load(p) as f:d={k:f[k] for k in f.files}
lon=d['lon_lowestmode'];lat=d['lat_lowestmode'];z=d['ground_egm2008_tidefree'];orb=d['orbit'];hold=orb%5==0
x,y=Transformer.from_crs(4326,32753,always_xy=True).transform(lon,lat);gx=np.floor(x/10000).astype(int);gy=np.floor(y/10000).astype(int);windows=[];missing=[];occupied=set()
prior=read(B/'gedi_pairing_plan_20261111/out/PLAN.json');oldids=set(i for w in prior['windows'] for i in w['shot_numbers']);unseen=~np.isin(d['shot_number'],np.array(list(oldids),dtype=np.uint64));assert np.array_equal(~unseen,np.fromiter((int(v) in oldids for v in d['shot_number']),dtype=bool,count=len(d['shot_number'])));back=Transformer.from_crs(32753,4326,always_xy=True)
for name,mask in [('southern_coastal_candidate',(lat<-4.4)&(z>=0)&(z<50)),('lowland_candidate',(z>=50)&(z<250)),('hill_candidate',(z>=250)&(z<1000)),('upland_candidate',(z>=1000)&(z<3000)),('highland_candidate',z>=3000)]:
 cells=np.unique(np.stack([gx[mask&hold],gy[mask&hold]],axis=1),axis=0);choices=[]
 for xx,yy in cells:
  if (int(xx),int(yy)) in occupied:continue
  bb=[int(xx)*10000,int(yy)*10000,(int(xx)+1)*10000,(int(yy)+1)*10000];xs,ys=back.transform([bb[0],bb[2],bb[2],bb[0]],[bb[1],bb[1],bb[3],bb[3]]);bbox=[min(xs),min(ys),max(xs),max(ys)]
  if bbox[0]<132.70737 or bbox[1]<-4.89435 or bbox[2]>138.29269 or bbox[3]>-1.30571:continue
  inside=(gx==xx)&(gy==yy)
  if not unseen[inside].all():continue
  q=mask&inside;dev=q&~hold;val=q&hold;nd=len(np.unique(orb[dev]));nv=len(np.unique(orb[val]))
  if nd==0 or nv==0:continue
  choices.append((min(nd,nv),nd+nv,min(int(dev.sum()),int(val.sum())),int(q.sum()),-int(xx),-int(yy),bb,bbox,inside,nd,nv))
 if not choices:missing.append(dict(id=name,reason='No unseen in-box 10 km cell has both development and reserved-orbit support in this stratum'));continue
 choice=max(choices,key=lambda c:c[:6]);_,_,_,n,nx,ny,bb,bbox,inside,nd,nv=choice;occupied.add((-nx,-ny))
 windows.append(dict(id=name,epsg=32753,bounds_utm=bb,bbox_wgs84=bbox,centre_latlon=[(bbox[1]+bbox[3])/2,(bbox[0]+bbox[2])/2],stratum_shots=n,stratum_development_orbits=nd,stratum_validation_orbits=nv,total_screened_shots=int(inside.sum()),shot_numbers=[int(v) for v in d['shot_number'][inside]],qualified=False,selection='Fixed 10 km cell; maximize minimum split-orbit count, combined orbit count, balanced stratum shots, then deterministic grid tie break; no DSM residuals read'))
report=dict(source=str(p),source_sha256=digest,split='orbit % 5 == 0 reserved validation',source_total=len(orb),total_reserved_shots=int(hold.sum()),total_reserved_orbits=len(np.unique(orb[hold])),windows=windows,missing=missing,prior_inspected_shots_excluded=len(oldids),terrain_attempts=0,layouts=0)
(O/'PLAN.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in report.items() if k!='windows'}));print(json.dumps([{k:v for k,v in w.items() if k!='shot_numbers'} for w in windows]))
