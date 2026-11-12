"""Apply unchanged conservative screens to recovered, registered source support.
REUSE CHECK: prior flags, manual boxes, distances and exact-ID feature receipts.
"""
from pathlib import Path
import argparse,ast,hashlib,json,sys,traceback
import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.warp import transform_geom,reproject,Resampling
from rasterio.transform import Affine,from_bounds
from scipy.ndimage import distance_transform_edt,label
from PIL import Image
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';S=Path(__file__).parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',required=True,type=Path);a=ap.parse_args();a.out.mkdir()
sys.stdout=(a.out/'stdout.txt').open('x',buffering=1);sys.stderr=(a.out/'stderr.txt').open('x',buffering=1)
receipts=[]
def load(row):
 p=R/row['path'];assert sha(p)==row['sha256'];receipts.append(row);return read(p)
ir=read(B/'uri12/out/REPORT.json');fr=read(B/'urf12/out/REPORT.json');lc=read(B/'url12/out/REPORT.json')['result'];assert lc['complete']
with rasterio.open(R/ir['source']['path']) as ds:z=ds.read(1);valid=ds.read_masks(1)>0;t=ds.transform;crs=ds.crs;shape=ds.shape
assert sha(R/ir['source']['path'])==ir['source']['sha256']
oldp=B/'uruguay_final_mask_r2_20261111/out/proposal_masks.npz'
with np.load(oldp) as f:old={k:f[k] for k in f.files}
photo=np.load(B/'uruguay_final_mask_r2_20261111/out/registered_imagery.npz')['photo']
flags={k:old['image_'+k].copy() for k in ('dark','bright','manual','coverage')}
new_boxes={'r960_c640':[(.20,.59,.68,1),(.77,.74,.98,.96)],'r1600_c640':[(.59,.24,.66,.31),(.90,.86,1,1)],'r960_c960':[(.82,.64,.94,.71)],'r1920_c960':[(.54,0,1,.35)],'r1920_c1600':[(.04,.04,.19,.16)]}
new_boxes['r1920_c1280']=[(.065,.43,.15,.52),(0,0,.15,.18)]
new_images=[]
for row in ir['assets']:
 if 'new_numeric_km2' not in row or 'path' not in row:continue
 p=R/row['path'];assert sha(p)==row['sha256']
 with Image.open(p) as im:rgb=np.asarray(im.convert('RGBA'))
 y0,y1,x0,x1=row['bbox_yxyx'];sl=np.s_[y0:y1,x0:x1];dt=t*Affine.translation(x0,y0);st=from_bounds(*row['bbox_wgs84'],1600,1600)
 maximum=rgb[:,:,:3].max(axis=2);labs,_=label(maximum<55,np.ones((3,3),bool));coherent=np.bincount(labs.ravel())>=40;coherent[0]=False
 raw=dict(dark=coherent[labs],bright=maximum>=200,manual=np.zeros((1600,1600),bool),coverage=rgb[:,:,3]==255)
 for left,top,right,bottom in new_boxes.get(row['id'],[]):raw['manual'][int(top*1600):int(np.ceil(bottom*1600)),int(left*1600):int(np.ceil(right*1600))]=True
 for key,src in raw.items():
  dst=np.zeros((y1-y0,x1-x0),'uint8');reproject(src.astype('uint8'),dst,src_transform=st,src_crs=4326,dst_transform=dt,dst_crs=crs,resampling=Resampling.min if key=='coverage' else Resampling.max,num_threads=1);flags[key][sl]=dst!=0
 for band in range(4):
  dst=np.zeros((y1-y0,x1-x0),'uint8');reproject(rgb[:,:,band],dst,src_transform=st,src_crs=4326,dst_transform=dt,dst_crs=crs,resampling=Resampling.average,num_threads=1);photo[band][sl]=dst
 new_images.append(dict(id=row['id'],path=row['path'],sha256=row['sha256'],manual_boxes=new_boxes.get(row['id'],[])))
def burn(rows):
 geoms=[transform_geom(4326,crs,f['geometry']) for f in rows if f['geometry']]
 return rasterize(((g,1) for g in geoms),out_shape=shape,transform=t,all_touched=True,fill=0,dtype='uint8').astype(bool) if geoms else np.zeros(shape,bool)
def buffer(m,d):return distance_transform_edt(~m,sampling=25)<=d if m.any() else m.copy()
cover=load(lc)['features'];allowed={'Herbaceo Natural','Cultivos > 4-5 ha','Cultivos Regados y de Secano < 4-5 ha'}
good=old['lc2015_good']|burn([f for f in cover if f['properties']['LABE_15'] in allowed]);other=old['lc2015_other']|burn([f for f in cover if f['properties']['LABE_15'] not in allowed])
for name in ('hydro','urban_roads','rural_roads'):assert fr['results'][name]['complete']
hydro=old['mapped_hydro_works']|burn(load(fr['results']['hydro'])['features'])
ur=load(fr['results']['urban_roads'])['features'];rural=load(fr['results']['rural_roads'])['features']
roads=old['mapped_roads']|burn(rural+[f for f in ur if f['id'].startswith('ejes_viales_ide.')]);urban=old['mapped_urban']|burn([f for f in ur if f['id'].startswith('areas_urbanizadas_3.')])
old_names=['2015_other_cover_150m_or_unmapped','ponds_canals_civil_works_100m','mapped_roads_100m','urban_250m','coherent_dark_1000m2_75m','fine_bright_75m','manual_concern_100m','imagery_boundary_100m']
old_hold=np.logical_or.reduce([old[k] for k in old_names])&old['image_coverage']
query=np.zeros(shape,bool);query[280:2320,280:2320]=True
query|=old['image_coverage']
edge=distance_transform_edt(np.pad(flags['coverage'],1),sampling=25)[1:-1,1:-1]<=100
cuts=dict(previous_observed_holds=old_hold,landcover=~good|buffer(other,150),hydro=buffer(hydro,100),roads=buffer(roads,100),urban=buffer(urban,250),dark=buffer(flags['dark'],75),bright=buffer(flags['bright'],75),manual=buffer(flags['manual'],100),image_boundary=edge,unqueried=~query)
candidate=valid&flags['coverage'];before=int(candidate.sum())/1600;removed={}
for name,cut in cuts.items():removed[name]=int((candidate&cut).sum())/1600;candidate&=~cut
with np.load(B/'aq12/out/uruguay_reference_screen.npz') as f:prior=f['candidate']
assert prior.shape==shape
payload=dict(height_m=z,valid=valid,candidate=candidate,photo=photo,image_coverage=flags['coverage'],previous_observed_holds=old_hold,**{k+'_cut':v for k,v in cuts.items()})
np.savez_compressed(a.out/'reference_package.npz',**payload)
groups,n=label(candidate,np.ones((3,3),bool));sizes=np.bincount(groups.ravel())[1:]/1600
blocks={}
for step in (40,200):
 rows=[]
 for y in range(0,shape[0]-step+1,step):
  for x in range(0,shape[1]-step+1,step):
   sl=np.s_[y:y+step,x:x+step]
   if valid[sl].all() and candidate[sl].any():
    q=np.percentile(z[sl],[5,95]);rows.append(dict(row=y,col=x,step=step,candidate_cells=int(candidate[sl].sum()),relief_p95_p05_m=float(q[1]-q[0])))
 blocks[str(step*25)]=rows
report=dict(status='PROPOSED_REFERENCE_MASK_AWAITING_AUTHOR',source=ir['source'],package=dict(path=str((a.out/'reference_package.npz').relative_to(R)),sha256=sha(a.out/'reference_package.npz')),transform=list(t),crs=crs.to_string(),numeric_km2=int(valid.sum())/1600,image_supported_numeric_km2=before,candidate_km2=int(candidate.sum())/1600,size_target_met=int(candidate.sum())>=1600000,removed_sequential_km2=removed,previous_screen_kept_km2=int((candidate&prior).sum())/1600,previous_screen_newly_held_km2=int((prior&~candidate).sum())/1600,components=int(n),largest_component_km2=float(sizes.max()),new_images=new_images,feature_receipts=receipts,neighborhoods=blocks,layouts=0,newly_admitted_area_km2=0,limitations=['Dated 2015 land cover and 2017-2018 aerial survey.','Conservative image/feature buffers are unchanged screening choices, not calibrated uncertainty.','Whole worked-feature boxes exclude visible uncertain terrain, without claiming its cause.','Mixed rolling uplands and valley context; no complete catchment claim.','No height fitting, calibrated influence, mask admission or terrain generation.'])
(a.out/'REPORT.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:report[k] for k in ('candidate_km2','size_target_met','numeric_km2','image_supported_numeric_km2','previous_screen_newly_held_km2','components')}))
