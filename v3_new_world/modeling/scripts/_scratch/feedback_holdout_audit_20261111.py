"""Measure the retained fixed-split spatial support before further downloads."""
from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';O=B/'feedback_holdout_audit_20261111/out';O.mkdir();O.with_name('work').mkdir();sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
import numpy as np
with np.load(B/'gedi_expansion_intake_20261111/out/screened_shots.npz') as f:d={k:f[k] for k in f.files}
lon=d['lon_lowestmode'];lat=d['lat_lowestmode'];z=d['ground_egm2008_tidefree'];orbit=d['orbit'];hold=orbit%5==0
inside=(lon>=132.70737)&(lon<=138.29269)&(lat>=-4.89435)&(lat<=-1.30571)
def stats(m):
 return dict(shots=int(m.sum()),orbits=[int(v) for v in np.unique(orbit[m])],lat_range=[float(lat[m].min()),float(lat[m].max())] if m.any() else None,lon_range=[float(lon[m].min()),float(lon[m].max())] if m.any() else None,height_quantiles_m=[float(v) for v in np.percentile(z[m],[0,25,50,75,100])] if m.any() else None)
bands=[('below_zero',z<0),('0_to_50',(z>=0)&(z<50)),('50_to_250',(z>=50)&(z<250)),('250_to_1000',(z>=250)&(z<1000)),('1000_to_3000',(z>=1000)&(z<3000)),('3000_plus',z>=3000)]
report=dict(all_screened=stats(np.ones(len(z),bool)),inside_requested_box=stats(inside),reserved=stats(hold),reserved_inside_requested_box=stats(hold&inside),reserved_outside_requested_box=stats(hold&~inside),reserved_by_height={name:stats(hold&inside&mask) for name,mask in bands},status='SUPPORT_AUDIT_NO_NEW_DATA_NO_CALIBRATION',split_unchanged=True)
(O/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,indent=2))
