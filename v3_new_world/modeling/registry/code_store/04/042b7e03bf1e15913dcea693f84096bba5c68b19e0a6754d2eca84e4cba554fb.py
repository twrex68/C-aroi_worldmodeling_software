"""Small counterexamples and metadata checks for the S9 audit; no layer solve."""
from pathlib import Path
import ast
import hashlib
import json
import zipfile
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'ChatGPT/physical_model/outputs/s9_audit_20260922_01'
RF=ROOT/'v3_new_world/modeling/intermediates/rf1'
out={}

# Exactly the trench update at c1_bathymetry_stageb_v5.py:308-311.
dist=np.array([0.,105.,315.,600.,1000.,2000.])
prof=np.exp(-.5*(dist/105.)**2)
add=(12000.-4250.)*prof
out['trench_counterexample']={'initial_shelf_depth_m':100.,'distance_from_axis_km':dist.tolist(),'added_gaussian_m':add.tolist(),'result_depth_m':np.where(add>0,np.maximum(100.,4250.+add),100.).tolist(),'meaning':'Any positive Gaussian tail replaces the existing bed with at least the abyssal baseline, rather than tending to the pre-existing bed.'}

with np.load(RF/'bathymetry_20260921_v5/bathymetry_v5.npz') as z:
    bed=z['z_bed']; land=z['land']; coast=z['d_coast']; owner=z['owner']; tag=z['sea_tag']
    shelf_window=(~land)&(coast<150)
    out['coastal_bed_diagnostic']={'wet_cells_with_stored_coast_distance_lt150km':int(shelf_window.sum()),'of_those_depth_gt3000m':int((shelf_window&(bed<-3000)).sum()),'note':'Diagnostic only: not every steep margin is a defect; the counterexample proves the operator problem independently.','sea_tag_values_counts':dict(zip(*[x.tolist() for x in np.unique(tag,return_counts=True)]))}
    rows=land.shape[0]; caprows=round(5.625*rows/168.75)
    padded=np.vstack([np.zeros((caprows,land.shape[1]),np.float32),land.astype(np.float32),np.ones((caprows,land.shape[1]),np.float32)])
    solve_land=np.asarray(Image.fromarray(padded).resize((1312,656),Image.Resampling.BOX))>.5
    edges=np.radians(np.linspace(90,-90,657))
    area_weight=np.sin(edges[:-1])-np.sin(edges[1:])
    out['solver_land_fraction']={'area_weighted_full_sphere_pct':float((solve_land.sum(1)*area_weight).sum()/(2*1312)*100),'reported_author_area_preserving_pct':28.9,'meaning':'Geometry retained per R45; the physics mask still carries the dilation. Do not confuse scalar reporting correction with physical fractions.'}

# Exactly the legacy runoff fraction (18_l8_hydrology_c.py).
phi=np.array([0.,1.,10.,100.,1000.,1e6])
fraction=np.clip(1-phi/(1+phi)**1.2,0,.7)
out['legacy_runoff_counterexample']={'PET_div_P':phi.tolist(),'runoff_fraction':fraction.tolist(),'meaning':'The supposed Budyko-Fu fraction rises toward the 0.7 cap in the dry limit instead of tending to zero.'}
out['legacy_month_basis']={'year_days':620,'nominal_month_days':30,'N_MON':round(620/30),'nominal_integrated_days':30*round(620/30),'time_overcount_pct':(30*round(620/30)/620-1)*100,'summer_bins':round(620/30)//2,'winter_bins':round(620/30)-round(620/30)//2,'note':'Legacy fields are 21 samples labeled as 30-day bins but sampled uniformly across 620 days; integration and duration thresholds require explicit phase/bin weights.'}

# Source provenance checks of the prior v24 generation against current v20 source files.
prov=json.loads((ROOT/'modeling/cearoi_model/reports/chain_v24_PROVENANCE.json').read_text())
comp=[]
for f in prov['files']:
    p=ROOT/'modeling/cearoi_model/scripts'/f['src']
    h=hashlib.sha256(p.read_bytes()).hexdigest()[:16]
    comp.append({'file':f['src'],'frozen_v24_source_sha16':f['src_sha256_16'],'current_sha16':h,'matches':h==f['src_sha256_16']})
out['prior_source_hash_comparison']=comp

# Save exact findings source lines without executing any production module.
spec={
 'port':'v3_new_world/modeling/scripts/c1_l4_ocean_repointed_v1.py',
 'wind':'v3_new_world/modeling/scripts/c1_l5_winds_v1.py',
 'bed':'v3_new_world/modeling/scripts/c1_bathymetry_stageb_v5.py',
 'gates':'v3_new_world/modeling/scripts/c1_bathymetry_gates_v1.py',
 'old_ocean':'modeling/cearoi_model/scripts/l4_ocean_v20_islands.py',
 'old_ebm':'modeling/cearoi_model/scripts/ebm_v20.py',
 'old_l6':'modeling/cearoi_model/scripts/l6_precip.py',
 'old_l7':'modeling/cearoi_model/scripts/l7_koppen.py',
 'old_l8':'modeling/scripts/18_l8_hydrology_c.py',
 'old_l9':'modeling/scripts/14_l9_storms.py',
 'thermo':'modeling/cearoi_model/scripts/thermo_constants_v20.py',
 'sea':'modeling/cearoi_model/scripts/sea_temperature_v20.py',
 'qocean':'modeling/cearoi_model/scripts/q_ocean_v20.py',
 'render':'v3_new_world/modeling/render/core.py'}
snapshot=OUT/'reviewed_source'
snapshot.mkdir(exist_ok=False)
out['sources']={}
for key, rel in spec.items():
    p=ROOT/rel
    body=p.read_bytes()
    out['sources'][key]={'path':rel,'sha256':hashlib.sha256(body).hexdigest()}
    (snapshot/(key+'.py.txt')).write_bytes(body)

out['archive_inventory']={}
for p in (ROOT/'backups').glob('**/*.zip'):
    with zipfile.ZipFile(p) as z:
        out['archive_inventory'][str(p.relative_to(ROOT))]={'members':len(z.namelist()),'names':z.namelist()}

(OUT/'supplement.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps({k:v for k,v in out.items() if k not in ('sources','archive_inventory')},indent=2))
