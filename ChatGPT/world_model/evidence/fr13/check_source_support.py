"""Quantify the remaining retained fan evidence gap without new masks or admission."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from scipy.ndimage import label
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();R=a.root
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
S=R/'ChatGPT/world_model/evidence/fd13/sector_r1/out/SECTOR.npz'
O=R/'ChatGPT/world_model/evidence/di13/masks_r1/out/REVIEW.npz'
with np.load(S) as f:s={k:f[k] for k in f.files}
with np.load(O) as f:old={k:f[k] for k in f.files}
fan=old['alluvial_after_review']&~s['new_observed_holds']
seen=fan&s['post_flood_complete_cell_support']
sector=s['mapped_sector_after_new_holds']
assert np.all(sector<=seen) and int(fan.sum())==48796 and int(sector.sum())==1168
unseen=fan&~s['post_flood_complete_cell_support']
components,n=label(unseen,structure=np.ones((3,3),bool))
counts=np.bincount(components.ravel());ids=np.argsort(counts[1:])[::-1][:8]+1
leads=[]
for i in ids:
 if not counts[i]:continue
 y,x=np.nonzero(components==i)
 leads.append(dict(component=int(i),cells=int(counts[i]),area_km2=float(counts[i]*.0025),
  row_bounds=[int(y.min()),int(y.max())+1],column_bounds=[int(x.min()),int(x.max())+1],
  centroid_local_m=[float(x.mean()*50-24975),float(24975-y.mean()*50)]))
# Registered 1 km squares anchored at the retained 50 km grid's northwest.
# Direct slicing and summed-area counts are independent arithmetic checks.
def windows(mask,side):
 direct=[];summed=np.pad(mask.astype(np.int64),((1,0),(1,0))).cumsum(0).cumsum(1)
 for y in range(0,mask.shape[0]-side+1,side):
  for x in range(0,mask.shape[1]-side+1,side):
   total=int(summed[y+side,x+side]-summed[y,x+side]-summed[y+side,x]+summed[y,x])
   assert total==int(mask[y:y+side,x:x+side].sum())
   if total==side*side:direct.append([y,x])
 return direct
areas={name:float(mask.sum()*.0025) for name,mask in dict(alluvial_remaining=fan,
 post_2023_image_supported_alluvial=seen,inspected_sector=sector,remaining_post_2023_image_gap=unseen).items()}
result=dict(passed=True,areas_km2=areas,registered_windows={name:{str(side*50):windows(mask,side)
 for side in (20,80)} for name,mask in dict(alluvial_remaining=fan,post_2023_image_supported=seen,inspected_sector=sector).items()},
 priority_missing_image_components=leads,missing_image_components=n,
 source_use='Retained relative landform context only; no radial profile, exact toe or change measurement qualified.',
 interpretation='Missing dated imagery is an observation gap, not occlusion, poor elevation or excluded terrain. Missing complete windows does not impose a D11 core minimum.',
 next='Inspect dated imagery over the largest listed existing candidate components, then map fan/channel/works boundaries before admitting measurements. No need for new elevation or a larger study.',
 layouts=0,terrain_attempts=0,new_masks=0,source_admissions=0,qualified_banks=0,
 files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p)) for p in (S,O)])
(a.out/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(areas))
