"""Refresh the regional terrain catalogue from the selected independent physical readbacks."""
import json
import tempfile
from pathlib import Path

from world_model.evidence.ma33 import catalog
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE.parent


def main(args):
    spec = load_json(EVIDENCE / 'ma33/CATALOG_SOURCES.json')
    additions = load_json(HERE / 'SOURCES.json')
    if additions.pop('refresh_directional_census', False):
        from world_model.evidence.lc34.verify import main as verify_directional
        destination = args.out / 'plains'
        destination.mkdir()
        verify_directional(args.work / 'plains', destination)
        for cohort, key in [('la33', 'plain_interiors'), ('ln33', 'meridional_plain_interiors')]:
            verified = destination / cohort / 'VERIFIED.json'
            additions[key] = verified.resolve().relative_to(EVIDENCE).as_posix()
    spec.update(additions)
    store = Path(load_json(POLICY)['destination'])
    east = load_json(EVIDENCE / spec['eastern_plain_coastal_joins'])
    assert east['status'] == 'CHECKED' and east['installed'] > 0
    assert east['registry'] == load_json(EVIDENCE / spec['ruling'])['registry_sha256']
    seal = load_json(store / east['manifest'])
    assert file_identity(store / east['index']) == seal['files'][east['index']]
    assert all(file_identity(store/'releases'/name)==identity for name, identity in east['source_manifests'].items())
    if 'north_divergent_arm' in spec:
        arm = load_json(EVIDENCE / spec['north_divergent_arm'])
        assert arm['status'] == 'PASS' and 'north-arm-v2/' in arm['vrt']
        assert arm['fine_channel_to_its_sea'] > 0 and arm['all_dry_drain_to_measured_wet'] > 0
        seal = load_json(store / arm['release'])
        assert file_identity(store / arm['vrt']) == seal['files'][arm['vrt']]
    # The new eastern and polar charts have their own measurements. Only cohorts with
    # proven distinct dry ownership enter the whole-sheet area and per-block tables.
    with tempfile.TemporaryDirectory(dir=args.work) as work:
        scratch = Path(work)
        write(scratch / 'CATALOG_SOURCES.json',spec)
        previous_here = catalog.HERE
        try:
            catalog.HERE = scratch
            catalog.main(scratch,args.out)
        finally:
            catalog.HERE = previous_here


if __name__ == '__main__':
    dispatch(main)
