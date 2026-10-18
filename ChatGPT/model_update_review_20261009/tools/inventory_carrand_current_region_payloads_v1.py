"""Bind current postfit regions to their saved native preparation payloads.

Metadata-only provenance and NPZ-member inspection; no array values are loaded.
This inventory does not certify whole-sheet overlap or fitting inputs.
"""
import collections
import datetime
import json
import zipfile

from prepare_carrand_region143_context_v3 import ROOT, E, read, ref
from carrand_durable_metadata_v1 import save


def archive(reference):
    assert ref(reference['path']) == reference
    with zipfile.ZipFile(ROOT / reference['path']) as z:
        names = [entry.filename for entry in z.infolist()]
    assert names and len(names) == len(set(names))
    assert all(name.endswith('.npy') for name in names)
    return dict(reference=reference, members=sorted(name[:-4] for name in names))


def payloads(control):
    found = []
    if isinstance(control.get('payload'), dict) and control['payload']['path'].endswith('.npz'):
        found.append(archive(control['payload']))
    for item in (control.get('payloads') or {}).values():
        if isinstance(item, dict) and item.get('path', '').endswith('.npz'):
            found.append(archive(item))
    return found


def build():
    readiness_ref = ref(E + 'carrand_whole_fit_readiness_v4.json')
    readiness = read(readiness_ref['path'])
    assert readiness['passed'] and not readiness['numerical_execution_admissible']
    source_plan_ref = readiness['inputs']['source_plan']
    source_plan = read(source_plan_ref['path'])
    inventory_ref = source_plan['inputs']['current_postfit_inventory']
    verified_ref = source_plan['inputs']['current_postfit_verified']
    assert ref(inventory_ref['path']) == inventory_ref
    assert ref(verified_ref['path']) == verified_ref
    inventory = read(inventory_ref['path'])
    verified = read(verified_ref['path'])
    assert inventory['passed'] and verified['passed']
    assert len(inventory['regions']) == 126
    rows = []
    members = collections.Counter()
    region_ids = set()
    for region in inventory['regions']:
        region_id = int(region['region'])
        assert region_id not in region_ids
        region_ids.add(region_id)
        source_ref, prep_ref = region['source'], region['preparation']
        assert ref(source_ref['path']) == source_ref
        assert ref(prep_ref['path']) == prep_ref
        source, prep = read(source_ref['path']), read(prep_ref['path'])
        assert source['passed'] and prep['passed']
        source_arrays, prep_arrays = payloads(source), payloads(prep)
        for record in source_arrays + prep_arrays:
            members.update(record['members'])
        rows.append(dict(region=region_id, bbox=region['bbox'],
                         owned_cells=region['owned_cells'],
                         source_control=source_ref, preparation_control=prep_ref,
                         source_arrays=source_arrays, preparation_arrays=prep_arrays))
    assert len(rows) == 126 and sum(x['owned_cells'] for x in rows) == 7098556
    return dict(schema='carrand-current-region-payload-inventory-v1', passed=True,
        written_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        metadata_only=True, inputs=dict(readiness=readiness_ref,
             postfit_inventory=inventory_ref, postfit_verified=verified_ref),
        native_shape=inventory['native_shape'], region_count=len(rows),
        owned_cells=sum(x['owned_cells'] for x in rows), regions=rows,
        member_occurrences=dict(sorted(members.items())),
        array_values_read=False, overlap_values_compared=False,
        complete_full_sheet_state=False, whole_fits_complete=False,
        numerical_execution_admissible=False,
        scope='Current region controls and NPZ member names only; a later numerical worker must prove exact source values, ownership, overlap and full-native fields.')


if __name__ == '__main__':
    output = E + 'carrand_current_region_payload_inventory_v1.json'
    result = build()
    save(output, result)
    print(json.dumps(dict(output=output, regions=result['region_count'],
                          owned_cells=result['owned_cells'],
                          distinct_member_names=len(result['member_occurrences']))))
