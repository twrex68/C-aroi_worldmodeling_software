"""Extend the existing land-contact rule only to dry pixels that have no stored district or island."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import traceback

import numpy as np

from world_model.lp_coastal_dispatch import (
    CoastalDistricts, CoastDispatch, MATCHED_CONTACT, CURRENT_CONTACT, TIED_CONTACT, SHAPE,
)
from world_model.lp_terrain_bindings import FJORD
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent


def histogram(array):
    keys, counts = np.unique(array, return_counts=True)
    return {int(k): int(n) for k, n in zip(keys, counts)}


def run(args):
    data = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0, 0, *SHAPE], root=data)
    coast = CoastDispatch(HERE/'bind_r1/out/INDEX.json')
    assert coast.index['registry_sha256'] == declared.record()['registry_sha256']
    base = HERE/'read_r2/out'
    previous = load_json(base/'READBACK.json')
    assert file_identity(base/'PENDING_CELLS.npz')['sha256'] == previous['pending_positions_sha256']
    with np.load(base/'PENDING_CELLS.npz', allow_pickle=False) as cells:
        yy, xx, current = cells['native_y_x_component'].T
    rows = load_json(base/'UNRESOLVED.json')
    owner_for = np.zeros(int(current.max())+1, np.uint16)
    source_for = np.zeros_like(owner_for)
    for r in rows:
        contacts = {int(k): n for k, n in r['district_contact_cells'].items()}
        assert contacts
        maximum = max(contacts.values())
        winners = sorted(k for k, n in contacts.items() if n == maximum)
        assert winners == r['tied_contact_winners']
        i = r['current_component']
        # v7 uses np.bincount(ids).argmax(), including the lowest-index tie break.
        owner_for[i] = winners[0]
        if len(winners) > 1:
            source_for[i] = TIED_CONTACT
        elif winners == r['historical_districts']:
            source_for[i] = MATCHED_CONTACT
        else:
            source_for[i] = CURRENT_CONTACT
    output = np.column_stack((yy, xx, owner_for[current], source_for[current])).astype(np.uint16)
    assert len(np.unique(yy.astype(np.int64)*SHAPE[1]+xx)) == len(output) == 15277
    assert np.all(output[:, 2:] > 0)
    file = args.out/'CONTACTS.npz'
    np.savez_compressed(file, native_y_x_district_method=output)
    index = dict(schema='lp-current-district-contact-v1', face_sha256=coast.index['face_sha256'],
        contact_sha256=file_identity(file)['sha256'], rows=len(output), input_status='derived_from_current_native_dry_contacts',
        base_owner_lookup='FACES.npz paired with INDEX.json', fallback_rule='majority of dry pixels in one-pixel eight-connected ring; smallest instance wins ties (persisted v7 algorithm)',
        terrain_precedence='Explicit native and authored terrain including detailed fjord and rift masks take precedence over district background.',
        method_codes={2:'current majority matches unique surviving historical owner', 3:'unique current majority only',
                      4:'lowest instance among tied current majorities'},
        implementation='v3_new_world/modeling/scripts/l3_districts_v7_v1.py',
        implementation_sha256=file_identity(args.root/'v3_new_world/modeling/scripts/l3_districts_v7_v1.py')['sha256'],
        positions_input_sha256=previous['pending_positions_sha256'])
    (args.out/'CONTACTS.json').write_text(json.dumps(index, indent=2)+'\n', encoding='utf-8')
    product = CoastalDistricts(coast, args.out/'CONTACTS.json')
    counts = Counter()
    tie = {key: Counter() for key in ('native_class', 'geology', 'district', 'range_id', 'rough_id', 'sea_face')}
    source_owner = Counter()
    for row in coast.index['windows']:
        fields, district, method = product.window(row['bbox_yx'])
        dry = fields['native_class'] >= 4
        assert np.all((district > 0) | (fields['island'] > 0) | ~dry)
        assert not (district[~dry]>0).any()
        counts.update(histogram(method[dry]))
        tied = method == TIED_CONTACT
        source_owner.update(histogram(district[tied]))
        for key, hist in tie.items():
            hist.update(histogram(fields[key][tied]))
    assert sum(counts.values()) == previous['current_dry_cells_replayed'] == 841434
    assert counts[2] == 15038 and counts[3] == 132 and counts[4] == 107 and counts[1] == 666355
    assert counts[0] == 159802
    assert dict(source_owner) == {20: 107}
    out = dict(status='PASS', windows=len(coast.keys), dry_native_cells=sum(counts.values()),
        stored_or_derived_district_cells=sum(n for k, n in counts.items() if k > 0),
        inventory_island_without_district=counts[0], missing_both=0, district_source_counts=counts,
        tie_geometry=next(row for row in rows if len(row['tied_contact_winners'])>1),
        tied_schedule_districts=source_owner, tie_source_fields=tie,
        tied_detailed_fjord=sum(n for k,n in tie['geology'].items() if k&FJORD),
        inputs=[str(p.relative_to(HERE)).replace('\\','/') for p in (
            HERE/'bind_r1/out/INDEX.json', HERE/'bind_r1/out/FACES.npz',
            args.out/'CONTACTS.json', args.out/'CONTACTS.npz')])
    (args.out/'RESOLUTION.json').write_text(json.dumps(out, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for option in ('root', 'work', 'out'):
        parser.add_argument('--'+option, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
