"""Compare the previous proposal to source paint, then query the repaired LP registry by place."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from scipy import ndimage

HERE = Path(__file__).resolve().parent
OBL = HERE.parents[1]
ROOT = OBL.parents[2]
sys.path.insert(0, str(OBL))
from registry_lib import Registry, parse_place


def read(path):
    return json.loads(path.read_bytes())


def verify(data_root):
    source = read(HERE / 'source_masks.json')
    registration = read(HERE / 'registration.json')
    affine = np.asarray(registration['screenshot_center_to_native_center_xy'])
    mask_shape = (source['height'], source['width'])
    masks = {}
    for key, rows in source['layers'].items():
        mask = np.zeros(mask_shape, dtype=bool)
        for y, spans in rows:
            for l, r in spans:
                mask[y, l:r] = True
        assert int(mask.sum()) == source['counts'][key]
        masks[key] = mask
    assert np.array_equal(masks['fjord_uplift_overlap'], masks['fjord_country'] & masks['uplifted_seabed'])

    prior = ROOT / 'ChatGPT/world_model/evidence/bn26/render_r1/out/CANDIDATE.json'
    geometry = read(prior)['geometry']
    xx, yy = [], []
    for y, runs in geometry['selected_mask_y_xruns']:
        for l, r in runs:
            xx.extend(range(l, r))
            yy.extend([y] * (r-l))
    source_xy = np.linalg.solve(affine[:, :2], np.stack([xx, yy]) - affine[:, 2:3])
    x, y = np.floor(source_xy + .5).astype(int)
    assert (0 <= x).all() and (x < mask_shape[1]).all() and (0 <= y).all() and (y < mask_shape[0]).all()
    # Include a separate edge band for registration residual and hatch/stipple mixing.
    pixels = int(np.ceil(registration['locator_margin_native_px'] / min(np.linalg.svd(affine[:, :2], compute_uv=False)))) + 2
    interiors = {key: int((ndimage.distance_transform_edt(mask)[y, x] > pixels).sum()) for key, mask in masks.items()}
    assert interiors['high_plains'] > 0 and interiors['uplifted_seabed'] > 0
    prior_result = dict(source=str(prior.relative_to(ROOT).as_posix()),
        native_samples=geometry['selected_native_cells'], edge_allowance_source_pixels=pixels,
        centre_matches={key:int(mask[y,x].sum()) for key,mask in masks.items()}, interior_matches=interiors)
    assert len(x) == prior_result['native_samples']

    regfile = OBL / 'REGISTRY.json'
    reg = Registry(str(data_root))
    byid = {r['obligation_id']:r for r in reg.rows}
    lookup = {r['map_layer']:r for r in reg.rows if r['obligation_id'].startswith('OBL-D107-')}
    assert set(lookup) == set(masks)
    with (OBL / 'REGISTRY.csv').open(encoding='utf-8', newline='') as f:
        exported = list(csv.DictReader(f))
    assert len(exported) == len(byid)
    for row in exported:
        expected = byid[row['obligation_id']]
        assert row['decision'] == expected['decision'] and row['source_file'] == expected['source_file']
    controls = []
    for sample in source['controls']:
        native_x, native_y = np.rint(affine @ [*sample['xy'], 1]).astype(int)
        report = reg.check({'bbox':[int(native_y), int(native_x), int(native_y+1), int(native_x+1)]})
        hits = sorted(r['map_layer'] for oid,r in byid.items() if oid in report['blocking'] and oid.startswith('OBL-D107-'))
        expected = list(sample['classes'])
        if 'fjord_country' in expected and 'uplifted_seabed' in expected:
            expected.append('fjord_uplift_overlap')
        assert set(expected) == set(hits), (sample, hits)
        controls.append(dict(place=sample['place'], source_xy=sample['xy'], native_yx=[int(native_y),int(native_x)],
                             source_classes=expected, map_gate_hits=hits))
    places = {}
    for name in ('LP-E021','Wuran','Osul','Riftlands','LP-8',*(row['place'] for row in lookup.values())):
        region, how = parse_place(reg,name)
        report = reg.check(region)
        places[name] = dict(locator=how, native_cells=report['cells'], map_gate_hits=[
            byid[oid]['map_layer'] for oid in report['blocking'] if oid.startswith('OBL-D107-')])
    for key, row in lookup.items():
        assert key in places[row['place']]['map_gate_hits']
    assert {'high_plains', 'uplifted_seabed'}.issubset(places['LP-E021']['map_gate_hits'])
    assert all('fjord_uplift_overlap' in places[name]['map_gate_hits'] for name in ('Wuran','Osul'))
    assert 'rift_seabed' in places['Riftlands']['map_gate_hits']
    return dict(registry_sha256=hashlib.sha256(regfile.read_bytes()).hexdigest(), prior_proposal=prior_result,
                map_controls=controls, native_lookups=places, terrain_changed=False,
                extent_note='Lookup uses conservative footprints, including a band around mapped shores. Lake hits identify the vicinity of a shore; painted land and authored water keep distinct controls.')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('data_root', type=Path)
    results = verify(p.parse_args().data_root)
    (HERE / 'READBACK.json').write_bytes((json.dumps(results,ensure_ascii=False,indent=2)+'\n').encode())
    print(json.dumps(results['prior_proposal']))
