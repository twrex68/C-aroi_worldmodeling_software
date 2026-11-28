"""Reconcile accepted eastern coastal parcels with the whole-sheet checkpoint."""
import tempfile
from pathlib import Path

from world_model.evidence.ma33 import catalog
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
EV = HERE.parent


def main(args):
    store = Path(load_json(POLICY)['destination'])
    previous = load_json(EV/'lc34/regional_r1/out/CATALOG.json')
    spec = dict(previous['integrated'])
    base = load_json(EV / spec['eastern_plain_coastal_joins'])
    fits = load_json(HERE/'audit_r1/out/VERIFIED.json')
    assert base['status'] == 'CHECKED' and base['registry'] == fits['registry']
    for readback in (base, fits):
        seal = load_json(store/readback['manifest'])
        assert file_identity(store/readback['index']) == seal['files'][readback['index']]
    for manifest, identity in fits['manifests'].items():
        assert file_identity(store/'releases'/manifest) == identity

    restored = {key.rsplit('-',1)[-1]: row for key,row in fits['complete'].items()}
    held = {key.rsplit('-',1)[-1] for key in fits['held']}
    river = 'b24_74_00'
    assert not (restored.keys() & held) and river not in restored and river not in held
    assert set(base['held']) == set(restored) | held | {river}
    count = base['installed'] + len(restored)
    assert count + len(held) + 1 == base['census']
    by_block = dict(base['dry_samples_by_block'])
    areas = dict(base['dry_area_km2_by_block'])
    for row in restored.values():
        seal = load_json(store/'releases'/row['source_manifest'])
        for path in (row['terrain'], row['receiver_and_restart']):
            assert file_identity(store/path) == seal['files'][path]
        block = row['block']
        by_block[block] = by_block.get(block,0) + row['samples']
        areas[block] = areas.get(block,0.) + row['area_km2']
    accepted = dict(status='CHECKED', registry=base['registry'], census=base['census'],
                    installed=count, original_uncontested=base['installed'], corrected=len(restored),
                    dry_samples=sum(by_block.values()), dry_area_km2=sum(areas.values()),
                    dry_samples_by_block=by_block, dry_area_km2_by_block=areas,
                    previous_index=base['index'], corrected_index=fits['index'],
                    partial_coastal_parcels=sorted(held), reserved_river_site=river,
                    accounting='Eastern parcels are measured apart from the whole-sheet district dry-area table.')
    summary = args.out/'EASTERN.json'
    write(summary,accepted)
    spec['eastern_plain_coastal_joins'] = summary.resolve().relative_to(EV).as_posix()
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        scratch = Path(folder)
        write(scratch/'CATALOG_SOURCES.json',spec)
        original = catalog.HERE
        try:
            catalog.HERE = scratch
            catalog.main(scratch,args.out)
        finally:
            catalog.HERE = original
    assert load_json(args.out/'CATALOG.json')['dry'] == previous['dry']


if __name__ == '__main__':
    dispatch(main)
