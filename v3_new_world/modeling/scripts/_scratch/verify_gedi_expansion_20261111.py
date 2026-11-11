"""Independent source readback of the streamed larger GEDI subset.
REUSE: verify_gedi_20261111 hashes and exact field equality, streamed by beam.
"""
from pathlib import Path
import json,sys,hashlib
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';O=B/'gedi_expansion_verify_20261111/out';O.with_name('work').mkdir();sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1);O.mkdir()
import h5py
import numpy as np
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
I=B/'gedi_expansion_intake_20261111/out';r=read(I/'REPORT.json');assert sha(I/'screened_shots.npz')==r['extracted_sha256']
with np.load(I/'screened_shots.npz') as f:d={k:f[k] for k in f.files}
with np.load(B/'gedi_intake_r4_20261111/out/shots.npz') as f:prior_ids=f['shot_number']
with np.load(B/'gedi_residual_20261111/out/diagnostic.npz') as f:oldstrict=f['shot_number'][f['strict']];oldholdout=f['shot_number'][f['strict']&f['holdout']]
assert len(d['shot_number'])==len(np.unique(d['shot_number']))==97154 and d['shot_number'].dtype==np.uint64
seen=np.zeros(len(d['shot_number']),bool);total=0;fields=0;raw_frame_ids=[];sourcebytes=0;beamgroups=0
for fi,rec in enumerate(r['files']):
 p=Path(r['source_folder'])/rec['name'];s=p.stat();assert s.st_size==rec['bytes'] and s.st_mtime_ns==rec['mtime_ns'] and sha(p)==rec['sha256'];sourcebytes+=s.st_size
 with h5py.File(p,'r') as f:
  counted=0
  for bn in sorted(k for k in f if k.startswith('BEAM')):
   b=f[bn];raw=b['shot_number'][:];n=len(raw);counted+=n;beamgroups+=1;lat=b['lat_lowestmode'][:];lon=b['lon_lowestmode'][:]
   frame=(lon>=137.707374)&(lon<=138.292697)&(lat>=-2.894350)&(lat<=-2.305710);raw_frame_ids.append(raw[frame]);beam=int(b['beam'][0]);take=np.flatnonzero((d['granule_index']==fi)&(d['beam']==beam))
   if not len(take):continue
   order=np.argsort(raw);pos=np.searchsorted(raw[order],d['shot_number'][take]);assert (pos<n).all();ix=order[pos];assert np.array_equal(raw[ix],d['shot_number'][take]);seen[take]=True
   for key in d:
    if key in ['orbit','granule_index','selected_mode_present','ground_egm2008_tidefree']:continue
    field=key.replace('__','/');values=b['rh'][:,98] if key=='rh98' else b[field][:];assert np.array_equal(values[ix],d[key][take]),(rec['name'],bn,key);fields+=1
   desc=b.attrs['description'];desc=desc.decode() if isinstance(desc,bytes) else str(desc);assert 'power' in desc.lower()
  assert counted==rec['shots'];total+=counted
assert seen.all() and total==r['unique_shots']==9435853 and sourcebytes==980075799
for key in ['degrade_flag','elevation_bias_flag']:assert (d[key]==0).all()
assert (d['l2a_quality_flag_rel3']==1).all() and (d['solar_elevation']<0).all() and (d['sensitivity']>.98).all() and (d['sensitivity']<1).all()
assert np.array_equal(d['ground_egm2008_tidefree'],d['elev_lowestmode'].astype(float)-d['geophys_corr__geoid'].astype(float))
frameids=np.concatenate(raw_frame_ids);assert len(frameids)==len(np.unique(frameids));frame_new=np.setdiff1d(frameids,prior_ids);old_missing=np.setdiff1d(prior_ids,frameids)
strict_in_new=np.intersect1d(oldstrict,d['shot_number']);holdout_in_new=np.intersect1d(oldholdout,d['shot_number']);assert len(strict_in_new)==2011 and len(holdout_in_new)==14
result=dict(passed=True,files_checked=len(r['files']),source_bytes_checked=sourcebytes,raw_shots_counted=total,beam_groups_checked=beamgroups,screened_shots_bit_exact=int(seen.sum()),field_arrays_checked=fields,original_frame_raw_shots=len(frameids),new_raw_shots_in_original_frame=len(frame_new),original_frame_prior_shots_missing=len(old_missing),prior_strict_observations_preserved=len(strict_in_new),prior_holdout_observations_preserved=len(holdout_in_new),screened_npz_sha256=sha(I/'screened_shots.npz'),newly_admitted_area_km2=0,limitations='No source DEM or land-cover verification outside the original frame; height bands do not establish coast/mountain class.')
(O/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
