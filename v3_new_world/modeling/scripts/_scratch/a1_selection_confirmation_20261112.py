"""Bind the exact confirmed Kansas addition without altering any source array.
Reuse the registered-frame confirmation contract and independent mask receipt.
"""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json,os,sys,traceback
import numpy as np
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
bp=B/'a1_binding_confirmation_20261112/out/APPROVAL.json';base=read(bp);pp=B/'a1_expansion_plate_r2_20261112/out/REPORT.json';plate=read(pp);mp=B/'a1_expansion_masks_20261112/out/REPORT.json';m=read(mp);vp=B/'a1_expansion_verify_20261112/out/REPORT.json';v=read(vp)
assert sha(mp)==plate['proposal_report_sha256'] and sha(vp)==plate['independent_verification_sha256'] and v['passed']
assert sha(R/plate['plate'])==plate['plate_sha256']=='2542f9cd8d427b792f1a9b6a1f53d6bac398ca8578018d385105e065f855cfdd'
assert sha(R/m['mask'])==m['mask_sha256']==plate['mask_sha256']=='b35b825274c50ad7e492697f32e69eb130af330c3282d31ca57fd4e1ec118614'
assert sha(R/m['grid'])==m['grid_sha256']==plate['grid_sha256']
with np.load(R/m['mask']) as f:mask=f['proposed'];assert mask.dtype==bool and mask.sum()/1600==354.849375
with np.load(R/m['grid']) as f:assert not (mask&f['old_view']).any() and np.isfinite(f['height_m'][mask]).all()
frames=base['registered_frames'].copy();frames.append(dict(frame_id='kansas_west_confirmed_expansion_20261112',source_id='kansas_west',grid_path=m['grid'],grid_sha256=m['grid_sha256'],height_key='height_m',mask_path=m['mask'],mask_sha256=m['mask_sha256'],mask_key='proposed',area_km2=354.849375,transform=m['transform'],crs_wkt=m['crs_wkt'],shape=m['shape']))
areas={k:0 for k in base['source_areas_km2']}
for frame in frames:
    assert sha(R/frame['grid_path'])==frame['grid_sha256'] and sha(R/frame['mask_path'])==frame['mask_sha256']
    with np.load(R/frame['mask_path']) as f:count=int(f[frame['mask_key']].sum());assert count/1600==frame['area_km2'];areas[frame['source_id']]+=count
areas={k:v/1600 for k,v in areas.items()};providers=base['provider_areas_km2'].copy();providers['USGS 3DEP']+=354.849375;total=sum(areas.values());assert abs(total-8133.145625)<1e-9 and len(areas)==8
result=dict(status='AUTHOR_CONFIRMED_KANSAS_SOURCE_MASK',written_utc=datetime.now(timezone.utc).isoformat(),author_local_date='2026-11-12',author_reply_verbatim='Confirm Kansas mask',question_answered='Confirm the magenta Kansas source-mask addition of 354.849375 km2 with its dated-imagery and accuracy limitations; usable coverage and arrangement approval still precede fitting; no additional resources requested.',base_approval=dict(path=str(bp.relative_to(R)),sha256=sha(bp)),plate=dict(path=plate['plate'],sha256=plate['plate_sha256']),independent_verification=dict(path=str(vp.relative_to(R)),sha256=sha(vp)),registered_frames=frames,source_areas_km2=areas,provider_areas_km2=providers,admitted_area_km2=total,newly_admitted_km2=354.849375,gross_surplus_km2=total-7774,distinct_sources=8,usgs_percent=100*providers['USGS 3DEP']/total,global_land_target_m=50,selection_coverage_verified=False,arrangement_confirmed=False,production_ready=False,production_fitting_authorized=False,layouts=0,terrain_attempts=0,limitations=m['limitations'])
with (O/'APPROVAL.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
print(json.dumps(dict(admitted_km2=total,registered_frames=len(frames),distinct_sources=8,usgs_percent=result['usgs_percent'])))
