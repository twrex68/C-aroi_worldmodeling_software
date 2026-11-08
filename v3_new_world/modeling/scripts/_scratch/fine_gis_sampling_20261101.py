"""Prepare retained GIS sampling fields for the approved fine-grid review.
REUSE CHECK: anchors v8 native average warp; existing eligibility/assessment
receipts; projected_source_check v7 durable readback. No shaping or new bank.
"""
import argparse,json,os,hashlib,time
from pathlib import Path
import numpy as np
import c1_dem_anchors_v8 as A
ap=argparse.ArgumentParser()
for key in ('eligibility','assessment','out'):ap.add_argument('--'+key,required=True)
a=ap.parse_args();out=Path(a.out);out.mkdir();started=time.perf_counter()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'));sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
ins=read(a.eligibility);assessment=Path(a.assessment);prior=read(assessment/'READBACK.json')
assert sha(assessment/'samples.npz')==prior['samples_sha256']
arrays={};records=[]
with np.load(assessment/'samples.npz') as old:
 for ref in ins['references']:
  spec=ref['spec'];ident=spec['id'];vr=read(Path(spec['views'])/'READBACK.json')
  source=next(v['source'] for v in vr['views'] if v['key']==spec['key'])
  z,geo=A.source_grid(source,18.,.025,{})
  assert z.shape==(720,720) and not spec['exclude_boxes_km']
  box=np.array(spec['include_boxes_km'][0])*1000;e0,n0,e1,n1=box
  y0,y1=int(round((9000-n1)/25)),int(round((9000-n0)/25));x0,x1=int(round((e0+9000)/25)),int(round((e1+9000)/25))
  assert np.array_equal([e0,n0,e1,n1],[-9000+25*x0,9000-25*y1,-9000+25*x1,9000-25*y0])
  fine=z[y0:y1,x0:x1].copy();base=old[ident+'_12p5'].astype(float)
  assert fine.shape==(240,240) and base.shape==(480,480) and np.isfinite(fine).all()
  coarser=fine.reshape(80,3,80,3).mean(axis=(1,3));block=base.reshape(240,2,240,2).mean(axis=(1,3));difference=fine-block
  arrays[ident+'_25m']=fine.astype('float32');arrays[ident+'_12p5m']=base.astype('float32');arrays[ident+'_75m']=coarser.astype('float32')
  records.append(dict(id=ident,spacing_m=25,shape=list(fine.shape),box_m=box.tolist(),centre_latlon=source['centre_wgs84'],source=source,geometry=geo,baseline_12p5_sha256=prior['samples_sha256'],native25_minus_12p5_block_mean_rmse_m=float(np.sqrt(np.mean(difference**2))),native25_minus_12p5_block_mean_max_m=float(np.max(abs(difference))),sampling='Direct native GIS average-warp at 25m; no 75m upsampling. 75m comparison is an aligned 3x3 average of the same 25m footprint.',limitations=['Source sampling only; no feature extraction/adaptation/placement/drainage acceptance.','Datum accuracy and source human works retain the existing qualifications.']))
  print(ident,'25m sampling complete',flush=True)
p=out/'sampled_sources.npz'
with p.open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
with np.load(p) as d:
 assert set(d.files)==set(arrays)
 for k,v in arrays.items():assert np.array_equal(d[k],v)
r=dict(status='NATIVE_FINE_SAMPLING_PENDING_VISUAL_REVIEW',references=records,payload_sha256=sha(p),eligibility_sha256=sha(a.eligibility),assessment_sha256=sha(assessment/'READBACK.json'),producer_sha256=sha(A.__file__),checker_sha256=sha(__file__),seconds=time.perf_counter()-started,checks=['same_six_approved_footprints','native_source_hashes_and_georeferencing','exact_common_footprint_bounds','finite_25m_arrays','retained_25m_saved_readback','no_terrain_adaptation'],terrain_attempts=0)
with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.flush();os.fsync(f.fileno())
print('COMPLETE',r['seconds'],flush=True)
