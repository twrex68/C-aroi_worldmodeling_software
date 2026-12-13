"""Bind the complete western and meridional cohorts and eligible eastern parcels to the LP inventory."""
import tempfile
from pathlib import Path

from world_model.evidence.ma33 import catalog
from world_model.evidence.nr34.regional_catalog import tile_identities
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
EV = HERE.parent


def main(args):
    store = Path(load_json(POLICY)['destination'])
    previous = load_json(EV / 'nr34/regional_r2/out/CATALOG.json')
    spec = dict(previous['integrated'])
    total = load_json(HERE/'verify_r1/out/VERIFIED.json')
    assert total['installed'] == total['processed'] == total['planned'] == 586
    assert not total['held'] and not total['remaining']
    district_samples = district_area = 0
    for cohort, key in [('la33','plain_interiors'),('ln33','meridional_plain_interiors')]:
        path = HERE / 'verify_r1/out' / cohort / 'VERIFIED.json'
        verified = load_json(path)
        assert verified['status'] == 'CHECKED' and not verified['remaining']
        spec[key] = path.relative_to(EV).as_posix()
        district_samples += verified['dry_samples']
        district_area += verified['dry_area_km2']
    assert district_samples == total['dry_samples']
    assert abs(district_area-total['dry_area_km2']) < 0.00001
    updates = load_json(HERE/'REGIONAL_SOURCES.json')
    fjords = load_json(EV / updates['fjords'])
    current = tile_identities(store, fjords)
    previous_fjords = tile_identities(store, load_json(EV / spec['fjords']))
    assert all(current.get(tile) == identity for tile, identity in previous_fjords.items())
    east = load_json(EV / updates['eastern_plain_coastal_joins'])
    assert east['status'] == 'CHECKED' and east['installed'] > 0
    manifest = load_json(store / east['manifest'])
    assert file_identity(store/east['index']) == manifest['files'][east['index']]
    spec.update(updates)
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        scratch = Path(folder)
        write(scratch/'CATALOG_SOURCES.json', spec)
        original = catalog.HERE
        try:
            catalog.HERE = scratch
            catalog.main(scratch,args.out)
        finally:
            catalog.HERE = original


if __name__=='__main__':
    dispatch(main)
