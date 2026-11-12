"""Independent saved-mask and raw-strip checks; no new source eligibility.
Reuse the saved receipt format, verify 6 km rectangles with minimum_filter
instead of the producer's integral sum, and derivatives by direct slices.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
import rasterio
from rasterio.windows import Window
from scipy.ndimage import minimum_filter
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
report=read(B/'a1_gap_preflight_20261111/out/REPORT.json');strips=read(B/'a1_gap_strips_20261111/out/REPORT.json')
for receipt in report['receipts']:assert sha(R/receipt['path'])==receipt['sha256']
checks=[]
def verify(name,m,row):
    safe=m[1:-1,1:-1].copy()
    for y in range(3):
        for x in range(3):safe &= m[y:y+m.shape[0]-2,x:x+m.shape[1]-2]
    assert np.count_nonzero(m)/1600==row['area_km2']
    assert np.count_nonzero(safe)/1600==row['derivative_3x3_support_km2']
    fits=minimum_filter(m,size=240,mode='constant',cval=0)
    # Even filter is centred with 120 preceding and 119 following samples.
    count=int(fits[120:m.shape[0]-118,120:m.shape[1]-118].sum())
    assert count==row['complete_6km_context_positions'],(name,count,row)
    checks.append(dict(id=name,area_km2=row['area_km2'],rectangle_positions=count))
base=read(B/'qualification_confirmation_20261110/APPROVAL.json')
with np.load(base['mask_path']) as f:
    for name,row in report['original_masks'].items():verify(name,f[name+'_proposed'],row)
approval=read(B/'spain_confirmation_20261111/out/APPROVAL.json')
for row in approval['additions']:
    with np.load(R/row['mask_path']) as f:verify(row['source_id']+'_addition',f[row['mask_key']],report['confirmed_additions'][row['source_id']])
with np.load(B/'uruguay_final_mask_r2_20261111/out/proposal_masks.npz') as f:
    u={k:f[k] for k in f.files}
verify('uruguay_addition',u['proposed_addition'],report['confirmed_additions']['uruguay_lomadas'])
with np.load(B/'district_qualification_capacity_r2_20261111/out/uruguay_lomadas_expanded.npz') as f:
    extra=f['diagnostic_eligible']&~f['prior_anchor']&~u['original_candidate']
keys=['2015_other_cover_150m_or_unmapped','ponds_canals_civil_works_100m','mapped_roads_100m','urban_250m',
      'coherent_dark_1000m2_75m','fine_bright_75m','manual_concern_100m','imagery_boundary_100m']
safe=extra&~np.logical_or.reduce([u[k] for k in keys])
assert int(safe.sum())/1600==report['uruguay_remaining']['existing_screen_upper_bound']['area_km2']
assert sum(c['area_km2'] for c in checks)==7559.235
verified=[]
for row in strips['sources']:
    assert sha(R/row['dem_path'])==row['dem_sha256'] and sha(R/row['old_grid'])==row['old_grid_sha256']
    with rasterio.open(R/row['dem_path']) as ds,rasterio.open(R/row['old_grid']) as old:
        new=ds.read(1,window=Window(400,0,1200,4));prior=old.read(1,window=Window(0,1196,1200,4))
        assert np.array_equal(new,prior) and np.array_equal(ds.read_masks(1,window=Window(400,0,1200,4)),old.read_masks(1,window=Window(0,1196,1200,4)))
        assert ds.xy(0,400)==old.xy(1196,0) and ds.xy(3,1599)==old.xy(1199,1199)
        valid=ds.read_masks(1)>0;valid[:4,400:1600]=False
        assert int(valid.sum())/1600==row['new_outer_numeric_km2']==502
        verified.append(dict(id=row['id'],new_raw_km2=502,exact_overlap_cells=4800))
result=dict(passed=True,mask_checks=checks,strip_checks=verified,uruguay_screen_upper_bound_km2=int(safe.sum())/1600,
    new_raw_strip_km2=1004,newly_admitted_km2=0,layouts=0,limitations='Independent implementation/registration checks; no mask qualification or selected-usable-area claim.')
(O/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,indent=2))
