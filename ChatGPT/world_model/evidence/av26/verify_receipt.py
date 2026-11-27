"""Read back the scoped archive diagnostic and verify its chain to the saved pilot."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_bytes())


def verify(job):
    diagnosis = read(HERE / job / 'out/RULINGS.json')
    gate = read(HERE / (job + '_owner.obligations.json'))
    owner = read(HERE / (job + '_owner.result.json'))
    assert owner['exit_code'] == 0 and owner['accounting']['active_processes'] == 0
    box = [4048, 3734, 4113, 3764]
    assert gate['allowed'] and gate['regions'] == [dict(sheet='lp', bbox=box)]
    field, = gate['results']
    assert field['cells'] == 1950 and not field['blocking']
    assert set(field['accepted']) == {'OBL-R43-1', 'OBL-R89-1'}
    assert diagnosis['native_bbox'] == box and diagnosis['attempt'] == 26 and not diagnosis['passed']
    assert diagnosis['registry_sha256'] == gate['registry_sha256']
    rows = {r['obligation_id']: r for r in diagnosis['results']}
    front, = rows['OBL-R89-1']['ranges']
    assert front['range_id'] == 'LP-R05' and front['status'] == rows['OBL-R89-1']['status'] == 'fail'
    assert front['expected_bearing_deg'] == 270 and front['front_placement']['observed_bearing_deg'] == 90
    assert front['physical_asymmetry']['status'] == rows['OBL-R43-1']['status'] == 'untested'
    historical = read(HERE.parent / 'jn21/candidate_r1/out/GENERATION.json')
    assert historical['terrain_sha256'] == diagnosis['terrain_sha256']
    assert historical['front_sha256'] == diagnosis['front_sha256']
    assert historical['d02']['changed'] == front['front_placement']['edited_cells']
    assert historical['d02']['toe_col'] == front['front_placement']['toe_col']
    return dict(native_cells=field['cells'], terrain_sha256=diagnosis['terrain_sha256'], range_front=front,
                tectonic_boundary=rows['OBL-R43-1']['status'], overall=diagnosis['status'])


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('job')
    print(json.dumps(verify(parser.parse_args().job), indent=2))
