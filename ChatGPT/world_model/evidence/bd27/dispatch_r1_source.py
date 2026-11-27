"""Exercise the real, read-only production entry on the author's ten map witnesses."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import traceback

import numpy as np

from world_model.district_carver import execute
from world_model.obligations import declared
from binding_inputs import verify_inputs


GEO = Path('ChatGPT/world_model/obligations/records/lp_geology_20261127')
BITS = {'uplifted_seabed': 1, 'high_plains': 2, 'rift_seabed': 4, 'fjord_country': 8}


def read(path):
    return json.loads(path.read_bytes())


def run(args):
    root = Path(os.environ['CEAROI_ROOT']).resolve()
    prior = read(args.root / GEO / 'READBACK.json')
    manifest = verify_inputs()
    assert manifest['registry_sha256'] == prior['registry_sha256']
    records = []
    for index, sample in enumerate(prior['map_controls']):
        y, x = sample['native_yx']
        expected = sum(BITS[k] for k in sample['source_classes'] if k in BITS)
        small = None
        for radius in (2, 8):
            box = [y-radius, x-radius, y+radius+1, x+radius+1]
            declared.require_inside('lp', box, root=root)
            name = f'case_{index:02d}_{radius}'
            req = args.work / (name + '.json')
            req.write_text(json.dumps(dict(schema='district-carver-lp-bindings-v1', operation='bind', native_bbox=box)), encoding='utf-8')
            out = args.out/name
            report = execute(req, root, out)
            assert not report['real_unit_generated'] and not report['scientific_acceptance']
            assert report['request']['native_bbox'] == box
            journal, = (out/'journal').glob('commit-*.json')
            commit = read(journal)
            blob = journal.parent / commit['blob']['path']
            assert sha256(blob.read_bytes()).hexdigest() == commit['blob']['sha256']
            with np.load(blob, allow_pickle=False) as data:
                fields = {key:data[key] for key in data.files}
            land = fields['land']
            assert land.shape == (2*radius+1,2*radius+1) and fields['source_bits'][radius,radius] == expected
            assert fields['covered'].all()
            assert not np.any(fields['bound_bits'][~land]) and not np.any(fields['held_bits'][~land])
            assert not np.any(fields['bound_bits'] & fields['held_bits'])
            source = fields['source_bits']
            # Independent formula using the four physical control fields in the persisted journal.
            for bit, fine in [(1,land),(2,land),(4,fields['rift_floor']),(8,fields['fjord_district'])]:
                mask = (source & bit) != 0
                np.testing.assert_array_equal((fields['bound_bits'] & bit) != 0, land & mask & fine)
                if bit in (4,8):
                    np.testing.assert_array_equal((fields['held_bits'] & bit) != 0, land & (mask != fine))
            if small is None:
                small = fields
            else:
                for key, field in fields.items():
                    np.testing.assert_array_equal(field[radius-2:radius+3,radius-2:radius+3], small[key])
                records.append(dict(place=sample['place'], native_yx=[y,x], source_bits=expected,
                    bound_bits=int(fields['bound_bits'][radius,radius]), held_bits=int(fields['held_bits'][radius,radius]),
                    dry=bool(land[radius,radius]), fine_control_disagreements=report['fine_control_disagreement_cells']))
    assert sum(r['source_bits'] == 9 for r in records) == 2
    for record in records:
        if record['place'].startswith('open water'):
            assert not record['dry'] and record['bound_bits'] == 0
    return dict(registry_sha256=prior['registry_sha256'], entry_point='world_model.district_carver.execute',
                windows=2*len(records), window_sizes=[5,17], exact_shared_fields=True, witnesses=records,
                real_height_attempts=0)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for param in ('root','out','work'):
        parser.add_argument('--'+param, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    try:
        results = run(args)
        (args.out/'DISPATCH.json').write_text(json.dumps(results, indent=2)+'\n', encoding='utf-8')
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
