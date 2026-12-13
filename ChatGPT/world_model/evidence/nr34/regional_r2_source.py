"""Use the installed lake correction as the northeastern river layer in the whole-sheet catalogue."""
import tempfile
from pathlib import Path

from world_model.evidence.ma33 import catalog
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
EV = HERE.parent


def tile_identities(store, report):
    seal = load_json(store / report['release'])
    path = store / report['queue']
    assert file_identity(path) == seal['files'][report['queue']]
    return {tuple(row['tile']): row['identity'] for row in load_json(path)['completed']}


def main(args):
    prior = load_json(EV / 'ra34/snapshot_r3/out/CATALOG.json')
    spec = dict(prior['integrated'])
    choices = load_json(HERE / 'REGIONAL_SOURCES.json')
    store = Path(load_json(POLICY)['destination'])
    fjord_report = load_json(EV / choices['fjords'])
    signed = tile_identities(store, load_json(EV / spec['fjords']))
    release = tile_identities(store, fjord_report)
    assert all(release.get(cell) == identity for cell, identity in signed.items())
    spec['fjords'] = choices['fjords']

    fixed = load_json(EV / choices['north_divergent_arm'])
    route = load_json(EV / 'nr34/census_r4/out/CENSUS.json')
    assert fixed['status'] == route['status'] == 'PASS'
    assert fixed['registered_native_dry_held'] == [2034,6410]
    assert fixed['all_other_saved_gis_samples_identical'] and fixed['masked_lake_samples'] > 0
    assert fixed['actual_river_to_sea'] == load_json(EV / spec['north_divergent_arm'])['fine_channel_to_its_sea']
    record = load_json(store / fixed['release'])
    vrt = fixed['recommended_vrt']
    assert vrt != load_json(EV / spec['north_divergent_arm'])['vrt']
    assert file_identity(store / vrt) == record['files'][vrt]
    for path, identity in record['files'].items():
        assert file_identity(store / path) == identity
    assert fixed['fitted_centerline_km'] == route['fitted_centerline_km'] < route['registered_grade_chainage_km']
    assert fixed['registered_grade_guide_km'] == route['registered_grade_chainage_km']
    verified = dict(status='PASS', release=fixed['release'], vrt=vrt,
                    checked_open_river_samples=fixed['actual_river_to_sea'],
                    checked_dry_samples=fixed['actual_dry_to_water'],
                    corrected_lake_samples=fixed['masked_lake_samples'],
                    unassigned_bank_samples_in_shore_cell=fixed['held_unissued_bank_samples'],
                    areas=fixed['coverage'],
                    corrected_readback=choices['north_divergent_arm'],
                    corrected_readback_identity=file_identity(EV / choices['north_divergent_arm']),
                    fitted_river_length_km=route['fitted_centerline_km'],
                    registered_grade_guide_km=route['registered_grade_chainage_km'],
                    route_readback='nr34/census_r4/out/CENSUS.json',
                    fixed_shore=choices['shore_description'],
                    coverage='The river and banks are accounted separately from the district dry-area total.')
    normalized = args.out / 'NORTH.json'
    write(normalized,verified)
    spec['north_divergent_arm'] = normalized.resolve().relative_to(EV).as_posix()

    # Use two completed independent parcel inventories. Their product and parcel
    # identities are checked by the catalogue reader while later repairs run.
    for key in ('plain_interiors','meridional_plain_interiors'):
        if key in choices:
            frozen = load_json(EV / choices[key])
            assert frozen['status'] == 'CHECKED'
            assert frozen['installed'] >= load_json(EV / spec[key])['installed']
            spec[key] = choices[key]
    if choices.get('reopen_current_meridional'):
        from world_model.evidence.la33.verify import main as reopen_parcels
        checked = args.out / 'meridional'
        checked.mkdir()
        scratch_dir = args.work / 'meridional'
        scratch_dir.mkdir()
        reopen_parcels(scratch_dir,checked,round_dir=EV/'ln33',group_name='ln33')
        spec['meridional_plain_interiors'] = (checked/'VERIFIED.json').resolve().relative_to(EV).as_posix()
    with tempfile.TemporaryDirectory(dir=args.work) as scratch:
        scratch = Path(scratch)
        write(scratch/'CATALOG_SOURCES.json',spec)
        original = catalog.HERE
        try:
            catalog.HERE = scratch
            catalog.main(scratch,args.out)
        finally:
            catalog.HERE = original


if __name__=='__main__':
    dispatch(main)
