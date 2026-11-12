"""Bind the author's exact two-plate confirmation without merging grid frames.

REUSE CHECK: qualification_confirmation_20261110 and uruguay_final_verify use
the same saved masks. This receipt adds the later approval, preserving both.
"""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import json
import numpy as np
import rasterio
from PIL import Image

R = Path(__file__).resolve().parents[4]
B = R/'ChatGPT/world_model/evidence/LP_R04_20261025'
ap = argparse.ArgumentParser()
ap.add_argument('--out', type=Path, required=True)
o = ap.parse_args().out
o.mkdir()
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
base = B/'qualification_confirmation_20261110/APPROVAL.json'
old = read(base)
assert sha(Path(old['mask_path'])) == old['mask_sha256']
with np.load(old['mask_path']) as f:
    areas = {k: int(f[k+'_proposed'].sum())/1600 for k in old['source_areas_km2']}
assert areas == old['source_areas_km2']
mask = B/'uruguay_final_mask_r2_20261111/out/proposal_masks.npz'
assert sha(mask) == 'b0deae0d5c11520b5e86ec4fc8224dd40df34dd68090d80bf4bb677e7004e7ba'
with np.load(mask) as f:
    addition = f['proposed_addition']
    assert not np.any(addition & ~f['original_candidate'])
    assert not np.any(addition & f['prior_anchor'])
    assert addition.shape == (2600, 2600) and int(addition.sum()) == 535360
grid = B/'district_qualification_capacity_r2_20261111/out/uruguay_combined_source_25m.tif'
assert sha(grid) == 'ab1ed095c5273b98997ee8c1f9e427c7b5c197144beb82c60d537a7fa419b40f'
with rasterio.open(grid) as ds:
    assert ds.shape == addition.shape and ds.res == (25, 25)
    assert np.isfinite(ds.read(1)[addition]).all()
    binding = dict(source_id='uruguay_lomadas', mask_path=str(mask.relative_to(R)),
                   mask_sha256=sha(mask), mask_key='proposed_addition', area_km2=334.6,
                   grid_path=str(grid.relative_to(R)), grid_sha256=sha(grid),
                   crs_wkt=ds.crs.to_wkt(), transform=list(ds.transform), shape=list(ds.shape))
plates = []
for folder, name, digest in [
    ('uruguay_final_plates_r2_20261111', 'confirm_uruguay_context.png', 'edd0a7bfaf9b7f4082e1d6b8ea58493f24630446c78a8aec6b1b1b3c84be2e3e'),
    ('uruguay_final_plates_20261111', 'confirm_uruguay_details.png', '4cedf6ef9d69542223d411d5cbafbc015b211e8944f1d44239da9bfd34f42d5a')]:
    p = B/folder/'out'/name
    assert sha(p) == digest
    with Image.open(p) as im:
        plates.append(dict(path=str(p.relative_to(R)), sha256=digest, dimensions=list(im.size)))
areas['uruguay_lomadas'] += 334.6
providers = dict(old['provider_areas_km2'])
providers['Uruguay IDE national MDT'] += 334.6
assert sum(areas.values()) == sum(providers.values()) == 7254.796875
record = dict(status='AUTHOR_CONFIRMED_SOURCE_MASK_ADDITION', written_utc=datetime.now(timezone.utc).isoformat(),
    author_reply_verbatim='go ahead and proceed', question_answered='Please confirm both plates or specify changes',
    interpretation='Confirms the exact two final Uruguay plates and bounded approved-source continuation; no new resource allowance.',
    base_approval=dict(path=str(base.relative_to(R)), sha256=sha(base), mask_sha256=old['mask_sha256']),
    addition=binding, plates=plates, admitted_area_km2=sum(areas.values()), source_areas_km2=areas,
    provider_areas_km2=providers, distinct_sources=8, shortfall_before_selection_losses_km2=519.203125,
    usgs_percent=100*providers['USGS 3DEP']/sum(areas.values()), global_land_target_m=50,
    storage_contract='Two independent registered mask frames; do not combine by array index or overwrite the original masks.',
    production_ready=False, layouts=0, terrain_attempts=0, resource_increment=0)
(o/'APPROVAL.json').write_text(json.dumps(record, indent=2)+'\n', encoding='utf-8')
print(json.dumps({k: record[k] for k in ('status', 'admitted_area_km2', 'shortfall_before_selection_losses_km2')}))
