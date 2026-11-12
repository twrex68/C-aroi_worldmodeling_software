"""Verify final plate identities and saved Spain probe registration; no render."""
from pathlib import Path
import argparse
import hashlib
import json
import sys
import xml.etree.ElementTree as ET
import numpy as np
import rasterio
from PIL import Image

R = Path(__file__).resolve().parents[4]
B = R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
ap = argparse.ArgumentParser()
ap.add_argument('--out', type=Path, required=True)
a = ap.parse_args()
a.out.mkdir()
plates = read(B/'uruguay_final_plates_r2_20261111/out/PLATES.json')
for row in plates['plates']:
    path = R/row['path']
    assert sha(path) == row['sha256']
    with Image.open(path) as im:
        assert list(im.size) == row['dimensions']
        im.verify()
assert len(plates['plates']) == 2 and plates['layouts_this_round'] == 3
probe = read(B/'uruguay_final_spain_probe_20261111/out/REPORT.json')
description = next(r for r in probe['results'] if r['id'] == 'describe')
assert sha(R/description['path']) == description['sha256']
tree = ET.fromstring((R/description['path']).read_bytes())
origin = next(e.text for e in tree.iter() if e.tag.endswith('}pos'))
ox, oy = map(float, origin.split())
native_step = [list(map(float, e.text.split())) for e in tree.iter() if e.tag.endswith('}offsetVector')]
assert native_step == [[25, 0], [0, -25]]
probes = []
for row in probe['results']:
    if not row.get('numeric_readback'):
        continue
    assert sha(R/row['path']) == row['sha256']
    with rasterio.open(R/row['path']) as ds:
        grid = ds.read(1)
        assert ds.shape == (256, 256) and ds.res == (25, 25)
        assert ds.crs.to_epsg() == 25830 and list(ds.bounds) == row['requested_bounds']
        assert np.isfinite(grid).all() and np.all(grid > 0)
        cx, cy = ds.transform*(.5, .5)
        phase = [(cx-ox) % 25, (cy-oy) % 25]
        assert phase == [12.5, 12.5]
        probes.append(dict(id=row['id'], sha256=row['sha256'], cells=int(grid.size),
                           native_origin_phase_difference_m=phase,
                           all_values_integral=bool(np.all(grid == np.rint(grid))),
                           qualified=False))
assert len(probes) == 2
notes = {
 'r0_c1280': 'Rolling pasture/crop, roads, small planted blocks, ponds and farm clusters.',
 'r0_c1600': 'Grass/crop; planted stands; meandering drainage and broader riparian context.',
 'r0_c1920': 'Reservoir, planted stands and thin windbreaks amid dendritic grass/crop terrain.',
 'r0_c2240': 'Large water context, cultivated slopes, shelters, ponds and farm works.',
 'r320_c1280': 'Village, plantations and pale southern scar; scar classification uncertain.',
 'r320_c1600': 'Plantation at northeast; crop fields, diagonal road and ambiguous dark fields.',
 'r320_c1920': 'Farm buildings, forest blocks and cultivated rolling drainage.',
 'r320_c2240': 'Planted blocks, roads and farms; contour cultivation.',
 'r640_c1280': 'Pasture, road and windbreaks; pale northern scars/outcrops left uncertain.',
 'r640_c1600': 'Coherent planted blocks at west/south; grass/crop and dissected drainage.',
 'r640_c1920': 'Small stands in pasture, crop fields and natural branching drainage.',
 'r640_c2240': 'Planted blocks and cleared/row-textured ground at northeast, farms and roads.',
 'r960_c1280': 'North-south road; cropland, plantation blocks, ponds and riparian corridors.',
 'r960_c1600': 'Large plantation/clearance complex at west/north and pasture to east.',
 'r960_c1920': 'Plantation blocks, road corridor and crop/pasture drainage.',
 'r960_c2240': 'Meandering streams, riparian vegetation, cultivated slopes and planted stands.',
 'r1280_c960': 'Only a tiny candidate fragment; farms, plantations and pale scars in context.',
 'r1280_c1280': 'Works complex near southern centre, road, ponds and broad riparian context.',
 'r1280_c1600': 'Rolling crop/pasture; two pale obscuration concerns; road and farm structures.',
 'r1280_c1920': 'Meandering riparian corridor, pasture/crop and eastern plantation context.',
 'r1280_c2240': 'Plantation and row-textured clearance at east/south; pasture at west.',
 'r1600_c960': 'Tiny candidate fragment; town, industrial/farm buildings, water and floodplain context.',
 'r1600_c1280': 'Airport at west, broad river corridor at south, road and farm buildings.',
 'r1600_c1600': 'Crop/pasture slopes, broad wooded riparian corridor and field tracks.',
 'r1600_c1920': 'Meandering wooded stream, crop/pasture, planted stands and pale scars.',
}
manifest = read(B/'uruguay_final_imagery_r2_20261111/out/MANIFEST.json')
assert set(notes) == {r['id'] for r in manifest['assets']}
review = [dict(id=r['id'], path=r['path'], sha256=r['sha256'], observation=notes[r['id']]) for r in manifest['assets']]
report = dict(passed=True, final_plates=plates['plates'], layouts_charged=3,
              visual_review='All 25 source tiles and both final plates were inspected by the assistant. This is not author confirmation.',
              tile_review=review, source_probe_checks=probes,
              probe_caution='Advertised range unit is radiance; exact product release/datum and native-cell correspondence remain unresolved.',
              newly_admitted_area_km2=0, author_confirmation=False)
(a.out/'REPORT.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print(json.dumps(dict(passed=True, plates=len(plates['plates']), source_tiles=len(review), probes=len(probes))))
