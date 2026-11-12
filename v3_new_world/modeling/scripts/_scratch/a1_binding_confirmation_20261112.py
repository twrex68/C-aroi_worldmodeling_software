"""Bind the author's exact mask confirmation to separate registered frames.
Reuse the preceding Spanish approval and independent saved-mask verification.
No terrain selection, height edit, composition or fit occurs here.
"""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json,os
import numpy as np
import rasterio
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
previous=B/'spain_confirmation_20261111/out/APPROVAL.json';old=read(previous)
up=R/old['base_approval']['path'];assert sha(up)==old['base_approval']['sha256'];u=read(up)
bp=R/u['base_approval']['path'];assert sha(bp)==u['base_approval']['sha256'];base=read(bp)
assert sha(Path(base['mask_path']))==base['mask_sha256']
refs=read(B/'qualification_screen_20261110/out/READBACK.json')['references'];frames=[]
with np.load(base['mask_path']) as f:
    for row in refs:
        name=row['id'];area=int(f[name+'_proposed'].sum())/1600;assert area==base['source_areas_km2'][name]
        assert sha(Path(row['grid']))==row['grid_sha256']
        frames.append(dict(frame_id=name+'_original',source_id=name,grid_path=row['grid'],grid_sha256=row['grid_sha256'],height_key='height_m',mask_path=base['mask_path'],mask_sha256=base['mask_sha256'],mask_key=name+'_proposed',area_km2=area,transform=row['transform'],crs_wkt=row['crs_wkt'],shape=row['shape']))
for row in [u['addition']]+old['additions']:
    assert sha(R/row['mask_path'])==row['mask_sha256'] and sha(R/row['grid_path'])==row['grid_sha256']
    with np.load(R/row['mask_path']) as f:assert int(f[row['mask_key']].sum())/1600==row['area_km2']
    frames.append(dict(row,frame_id=row['source_id']+'_prior_addition',height_key='height_m' if str(row['grid_path']).endswith('.npz') else None))
mp=B/'a1_strip_masks_final_20261112/out/REPORT.json';masks=read(mp)
pp=B/'a1_strip_plates_20261112/out/REPORT.json';plates=read(pp);assert sha(mp)==plates['mask_report_sha256']
vp=B/'a1_strip_verify_20261112/out/REPORT.json';verified=read(vp);assert verified['passed']
expected={'campina_cordoba':(32.5225,'e445f90f3b3ba0897044c44c14840e6dd02b9b21e2a73ff3d9061f9c7a7e4909'),'campina_guadalete':(186.53875,'e23c8ebb8fbfbebfd13d0bd9bd37d67a3e53950bf580a6a54c815fdc71186562')}
areas=dict(old['source_areas_km2']);providers=dict(old['provider_areas_km2']);additions=[]
for plate in plates['plates']:
    area,digest=expected[plate['source']];assert sha(R/plate['path'])==plate['sha256']==digest and plate['proposed_addition_km2']==area
    assert sum(f['area_km2'] for f in plate['mask_frames'])==area
    for bound in plate['mask_frames']:
        row=next(x for x in masks['results'] if x['id']==bound['id'])
        assert sha(R/bound['path'])==bound['sha256']==row['masks_sha256'] and sha(R/row['grid_path'])==row['grid_sha256']
        with np.load(R/bound['path']) as f:mask=f['proposed_addition'];assert mask.dtype==bool and int(mask.sum())/1600==bound['area_km2']
        with rasterio.open(R/row['grid_path']) as ds:
            assert ds.shape==mask.shape and ds.res==(25,25) and list(ds.transform)==row['transform']
            assert (ds.read_masks(1)[mask]>0).all() and np.isfinite(ds.read(1)[mask]).all()
            item=dict(frame_id=row['id'],source_id=plate['source'],grid_path=row['grid_path'],grid_sha256=row['grid_sha256'],height_key=None,mask_path=bound['path'],mask_sha256=bound['sha256'],mask_key='proposed_addition',area_km2=bound['area_km2'],transform=list(ds.transform),crs_wkt=ds.crs.to_wkt(),shape=list(ds.shape))
        additions.append(item)
        if item['area_km2']:frames.append(item)
    areas[plate['source']]+=area
providers['Spain IGN/CNIG']+=219.06125
assert abs(sum(areas.values())-7778.29625)<1e-9 and abs(sum(providers.values())-7778.29625)<1e-9 and abs(sum(f['area_km2'] for f in frames)-7778.29625)<1e-9
result=dict(status='AUTHOR_CONFIRMED_STRIP_MASKS',written_utc=datetime.now(timezone.utc).isoformat(),author_local_date='2026-11-12',author_reply_verbatim='Confirm both masks',question_answered='Confirm both new Spanish source masks: Cordoba +32.522500 km2 and Guadalete +186.538750 km2, with recorded limitations; permits usable-area and 50 m arrangement checks; arrangement approval still precedes fitting.',base_approval=dict(path=str(previous.relative_to(R)),sha256=sha(previous)),plates=plates['plates'],additions=additions,registered_frames=frames,independent_exclusion_check=dict(path=str(vp.relative_to(R)),sha256=sha(vp)),source_areas_km2=areas,provider_areas_km2=providers,admitted_area_km2=7778.29625,newly_admitted_km2=219.06125,gross_surplus_km2=4.29625,distinct_sources=8,usgs_percent=100*providers['USGS 3DEP']/7778.29625,global_land_target_m=50,selection_coverage_verified=False,arrangement_confirmed=False,production_ready=False,production_fitting_authorized=False,layouts=0,terrain_attempts=0,limitations='Qualification limits from A1_STRIP_QUALIFICATION_2026-11-12.md persist; separate registered frames, no array-index union across CRSs, no additional distinct examples or target novelty claim.')
with (O/'APPROVAL.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
print(json.dumps(dict(admitted_km2=result['admitted_area_km2'],registered_frames=len(frames),distinct_sources=8)))
