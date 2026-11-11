"""Independent saved-observation checks, with separate existing runtimes.
REUSE: hash-bound raw-source custody plus scipy's independent interpolator.
"""
from pathlib import Path
import argparse,json,hashlib,sys
ap=argparse.ArgumentParser();ap.add_argument('--phase',choices=['hdf','raster'],required=True);a=ap.parse_args()
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';O=B/f'gedi_verify_{a.phase}_20261111/out';O.mkdir();O.with_name('work').mkdir();sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
import numpy as np
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
I=B/'gedi_intake_r4_20261111/out';ir=read(I/'REPORT.json');assert sha(I/'shots.npz')==ir['extracted_sha256']
with np.load(I/'shots.npz') as f:d={k:f[k] for k in f.files}
checks=[]
if a.phase=='hdf':
 import h5py
 offset=0;beam_count=0;field_count=0;absent=0
 for fi,row in enumerate(ir['files']):
  p=I/'raw'/row['name'];assert sha(p)==row['sha256']
  with h5py.File(p,'r') as f:
   assert f.attrs['short_name']=='GEDI_L2A' or f.attrs['short_name']==b'GEDI_L2A'
   identity=f['METADATA/DatasetIdentification'].attrs['fileName'];identity=identity.decode() if isinstance(identity,bytes) else str(identity);assert identity.endswith('_V003.h5')
   for bn in sorted(k for k in f if k.startswith('BEAM')):
    b=f[bn];n=len(b['shot_number']);end=offset+n;beam_count+=1
    assert (d['granule_index'][offset:end]==fi).all()
    for key in d:
     if key in ['orbit','granule_index','power_beam','selected_mode_present']:continue
     field=key.replace('__','/')
     if field not in b:
      assert field=='selected_mode' and bn=='BEAM0010';assert not d['selected_mode_present'][offset:end].any();assert (d[key][offset:end]==255).all();absent+=n;continue
     assert np.array_equal(b[field][:],d[key][offset:end]),(row['name'],bn,field);field_count+=1
    offset=end
 assert offset==len(d['shot_number'])==ir['shots']==192769 and absent==24059
 assert len(np.unique(d['shot_number']))==offset and d['shot_number'].dtype==np.uint64
 checks=[dict(raw_files=31,beam_groups=beam_count,field_arrays_equal=field_count,exact_shots=offset,optional_missing_shots=absent)]
else:
 import rasterio
 from pyproj import Transformer
 from scipy.ndimage import map_coordinates
 P=B/'gedi_residual_20261111/out';pr=read(P/'REPORT.json');assert sha(P/'diagnostic.npz')==pr['output_sha256']
 with np.load(P/'diagnostic.npz') as f:q={k:f[k] for k in f.files}
 assert np.array_equal(q['shot_number'],d['shot_number']);assert np.array_equal(q['ground_egm2008_tidefree'],d['elev_lowestmode'].astype(float)-d['geophys_corr__geoid'].astype(float))
 with rasterio.open(pr['sources']['dem']) as ds:
  assert sha(Path(pr['sources']['dem']))==pr['sources']['dem_sha256'];x,y=Transformer.from_crs(4326,ds.crs,always_xy=True).transform(q['lon'],q['lat']);rows,cols=rasterio.transform.rowcol(ds.transform,x,y)
  assert np.array_equal(rows,q['row']) and np.array_equal(cols,q['col'])
  ix=np.flatnonzero(q['strict']);sampled=np.array([s[0] for s in ds.sample(zip(x[ix],y[ix]))]);assert np.array_equal(sampled,q['dem_cell'][ix])
  coordinates=np.vstack(((y[ix]-ds.transform.f)/ds.transform.e-.5,(x[ix]-ds.transform.c)/ds.transform.a-.5));other=map_coordinates(ds.read(1).astype(float),coordinates,order=1,prefilter=False)
  assert np.allclose(other,q['dem_bilinear'][ix],rtol=0,atol=1e-7);assert np.allclose(other-q['ground_egm2008_tidefree'][ix],q['residual'][ix],rtol=0,atol=1e-7)
 assert np.array_equal(q['holdout'],(d['orbit']%5)==0)
 assert np.all(d['power_beam'][ix]) and np.all(d['solar_elevation'][ix]<0) and np.all(d['sensitivity'][ix]>.98) and np.all(d['sensitivity'][ix]<1)
 assert np.all(d['l2a_quality_flag_rel3'][ix]==1) and np.all(d['degrade_flag'][ix]==0) and np.all(d['elevation_bias_flag'][ix]==0)
 assert int(q['strict'].sum())==2011 and int((q['strict']&q['holdout']).sum())==14
 assert abs(float(np.median(q['residual'][ix]))-pr['groups']['strict_power_night_sensitivity_gt098']['median_m'])<1e-10
 checks=[dict(independent_raster_samples=len(ix),independent_interpolated_samples=len(ix),all_shot_rows_cols_checked=len(rows),holdout_shots=14)]
(O/'REPORT.json').write_text(json.dumps(dict(passed=True,phase=a.phase,checks=checks),indent=2)+'\n',encoding='utf-8')
