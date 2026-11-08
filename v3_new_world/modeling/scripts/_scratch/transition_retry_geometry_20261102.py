"""Read geometry with the installed terrain environment; no new transform.
REUSE CHECK: geometry3 and current profile. GIS environment intentionally lacks
Numba; transfer verified axes instead of installing or duplicating geometry.
"""
import os,json,hashlib
from pathlib import Path
import numpy as np
import cearoi_s12_sheet_geom_v3 as G
import cearoi_metric_v1 as M
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'transition_retry_gis_20261102';out.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
cfg=read(ev/'transition_retry_profile_20261102/profile.json');q=read(Path(cfg['qualification']));g=G.sheet_geom('lp',frame=q['frame']);h,w=q['frame']['H'],q['frame']['W']
lat,lon=g.latlon(np.array([0.,0.,1.]),np.array([0.,1.,0.]));latrow,lonrow=g.latlon(np.arange(h),np.zeros(h));latcol,loncol=g.latlon(np.zeros(w),np.arange(w))
p=out/'geometry_axes.npz'
with p.open('xb') as f:np.savez_compressed(f,lat=lat,lon=lon,latrow=latrow,lonrow=lonrow,latcol=latcol,loncol=loncol);f.flush();os.fsync(f.fileno())
with (out/'GEOMETRY.json').open('x') as f:json.dump(dict(payload_sha256=sha(p),qualification_sha256=sha(Path(cfg['qualification'])),frame=q['frame'],km_per_deg=M.KM_PER_DEG,producer_sha256=sha(Path(G.__file__))),f,indent=2);f.flush();os.fsync(f.fileno())
print('Existing geometry3 axes recorded in terrain environment',flush=True)

