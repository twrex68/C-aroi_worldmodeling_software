"""Replay the software and spatial-gate receipts for the first LP ruling-test revision."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
MODEL = HERE.parents[1]
ROOT = MODEL.parents[1]
CODE = 'ae80c45c997b1f73eda63039ebec3407e606b3c6'
REG = 'ChatGPT/world_model/obligations/REGISTRY.json'


def document(path):
    return json.loads(path.read_bytes())


def committed(path):
    return subprocess.check_output(['git', 'show', CODE + ':' + path], cwd=ROOT)


def verify():
    registry_hash = sha256(committed(REG)).hexdigest()
    archive = document(HERE.parent / 'ar25/committed.obligations.json')
    field = archive['results'][0]
    assert archive['registry_sha256'] == registry_hash and not archive['allowed']
    assert field['cells'] == 1950 and not field['accepted']
    assert set(field['blocking']) == {'OBL-R43-1', 'OBL-R89-1'}
    assert len(field['unresolved_route_corridors']) == 15
    checked = []
    for name in ('tests_r1', 'tests_r2'):
        result = document(HERE / name / 'out/TESTS.json')
        owner = document(HERE / (name + '_owner.result.json'))
        gate = document(HERE / (name + '_owner.obligations.json'))
        assert owner['exit_code'] == 0 and owner['accounting']['active_processes'] == 0
        assert result['passed'] and result['tests_run'] > 0 and not any(result[k] for k in ('skipped', 'errors', 'failures'))
        assert gate['allowed'] and gate['declaration']['kind'] == 'software_test'
        if name == 'tests_r2':
            assert gate['registry_sha256'] == registry_hash
            for entry in result['test_sources']:
                path = 'ChatGPT/world_model/' + entry['path']
                assert sha256(committed(path)).hexdigest() == entry['sha256'], path
        checked.append(dict(job=name, tests=result['tests_run'], modules=len(result['test_sources']),
                            elapsed_seconds=owner['elapsed_seconds'], registry_sha256=gate['registry_sha256']))
    log = HERE / 'COMMITTED_RASTER_CHECKS.log'
    text = log.read_text(encoding='utf-8-sig')
    assert text.rstrip().endswith('OK') and 'Ran 13 tests in ' in text and text.count(' ... ok') == 13
    return dict(code=CODE, suite=checked, native_raster_checks=13, native_log_sha256=sha256(log.read_bytes()).hexdigest(),
                withheld_archive=field['blocking'], accepted_terrain=False)


if __name__ == '__main__':
    print(json.dumps(verify(), indent=2))
