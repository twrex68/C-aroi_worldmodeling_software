"""Confirm exact saved Spanish masks, extending the Uruguay confirmation recipe."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json
import numpy as np
import rasterio
R=Path(__file__).resolve().parents[4]; B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
ap=argparse.ArgumentParser(); ap.add_argument('--out',type=Path,required=True); o=ap.parse_args().out; o.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
base=B/'uruguay_confirmation_20261111/out/APPROVAL.json'; assert sha(base)=='0d433a3f2dc8e3515eef8e35f98f927eff8fdfaf568051a6089c5a6a32dc956a'; old=read(base)
initial=read(R/old['base_approval']['path']); assert sha(Path(initial['mask_path']))==initial['mask_sha256']
with np.load(initial['mask_path']) as f:assert {k:int(f[k+'_proposed'].sum())/1600 for k in initial['source_areas_km2']}==initial['source_areas_km2']
prior=old['addition']; assert sha(R/prior['mask_path'])==prior['mask_sha256'] and sha(R/prior['grid_path'])==prior['grid_sha256']
with np.load(R/prior['mask_path']) as f:assert int(f[prior['mask_key']].sum())/1600==prior['area_km2']
review=read(B/'spain_review_checkpoint_20261111/REVIEW.json'); masks=read(B/'spain_review_masks_r2_20261111/out/REPORT.json'); proofpath=B/'spain_review_verify_20261111/out/REPORT.json'; assert read(proofpath)['passed']
areas=dict(old['source_areas_km2']); providers=dict(old['provider_areas_km2']); additions=[]
expected={'campina_cordoba':(117.905,'9253ac72ecac154fd010414f8aa011e7b79ce8ad7ce9451800899a565fac9cfe','09a88bd005a0b5376020833c8ede6ea43e221e3ee671347608272d5852c1a7a9'),'campina_guadalete':(186.533125,'305692e79f8f827cc1f1c8ea434d7f068d3e695d23ece39bf4b940a89985b65b','d0bef3c21681ab365e6db53af9d3bd55d8d2aafccb49fd01c77811e433ed7b5c')}
for plate in review['plates']:
    name=plate['source']; area,ph,mh=expected[name]; assert sha(R/plate['path'])==ph and sha(R/plate['masks'])==mh
    row=next(v for v in masks['results'] if v['id']==name); src=row['source']; assert sha(R/src['path'])==src['sha256']
    with np.load(R/plate['masks']) as f:addition=f['proposed_addition']; assert addition.dtype==bool and int(addition.sum())/1600==area
    with rasterio.open(R/src['path']) as ds:
        assert ds.res==(25,25) and ds.shape==addition.shape and list(ds.transform)==row['transform']; assert (ds.read_masks(1)[addition]>0).all() and np.isfinite(ds.read(1)[addition]).all()
        additions.append(dict(source_id=name,mask_path=plate['masks'],mask_sha256=mh,mask_key='proposed_addition',area_km2=area,grid_path=src['path'],grid_sha256=src['sha256'],crs_wkt=ds.crs.to_wkt(),transform=list(ds.transform),shape=list(ds.shape)))
    areas[name]+=area
providers['Spain IGN/CNIG']+=sum(v['area_km2'] for v in additions)
assert abs(sum(areas.values())-7559.235)<1e-9 and abs(sum(providers.values())-7559.235)<1e-9
result=dict(status='AUTHOR_CONFIRMED_SPANISH_SOURCE_ADDITIONS',written_utc=datetime.now(timezone.utc).isoformat(),author_reply_verbatim='Confirm both masks',base_approval=dict(path=str(base.relative_to(R)),sha256=sha(base)),additions=additions,plates=review['plates'],independent_exclusion_check=dict(path=str(proofpath.relative_to(R)),sha256=sha(proofpath)),admitted_area_km2=7559.235,source_areas_km2=areas,provider_areas_km2=providers,distinct_sources=8,shortfall_before_selection_losses_km2=214.765,usgs_percent=100*providers['USGS 3DEP']/7559.235,global_land_target_m=50,storage_contract='Separate registered addition frames; preserve originals and prior approvals; never combine by array index.',qualification_limits='Dated imagery, partial roads, unavailable SIOSE and local survey-detail limits remain as recorded in SPANISH_SOURCE_REVIEW_2026-11-11.md.',production_ready=False,production_fitting_authorized=False,layouts=0,terrain_attempts=0)
(o/'APPROVAL.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8'); print('Exact Spanish masks confirmed: 7559.235 km2 total; 214.765 km2 short.')
