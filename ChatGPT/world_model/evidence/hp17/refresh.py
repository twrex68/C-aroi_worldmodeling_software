"""Refresh stale measurement-code identities by executing existing consumers.

README step 3 prerequisite. Reuse the unchanged v3 source worker and independent
verifier, then require exact equality of every historical descriptor/report
field except the code identity list. No range edits, new source or new method.
Expected 40-120 seconds, existing 600 s / 4 GiB / four CPU limits.
"""
import argparse
import hashlib
import json
from pathlib import Path
import runpy
import sys
import traceback

p = argparse.ArgumentParser()
for key in ('root', 'work', 'out'):
    p.add_argument('--'+key, type=Path, required=True)
a = p.parse_args(); a.work.mkdir()
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
try:
    sys.argv = ['district_descriptor_worker_v3', '--project', str(a.root),
        '--manifest', 'ChatGPT/world_model/profiles/lp_production_manifest_v6.json',
        '--profile', 'ChatGPT/world_model/profiles/reference_use_a1_v1.json', '--out', str(a.out)]
    runpy.run_module('world_model.tools.district_descriptor_worker_v3', run_name='__main__')
    old_path = a.root/'ChatGPT/world_model/evidence/LP_R04_20261025/dqi12/measure_r1/out/DESCRIPTORS.json'
    fresh_path = a.out/'DESCRIPTORS.json'
    old, fresh = read(old_path), read(fresh_path)
    assert old.keys() == fresh.keys()
    for key in old:
        if key != 'code':
            assert old[key] == fresh[key], 'Changed historical measurement field: '+key
    assert [v['path'] for v in old['code']] == [v['path'] for v in fresh['code']]
    sys.argv = ['verify_district_descriptors', '--project', str(a.root), '--report', str(fresh_path),
                '--out', str(a.out/'verification')]
    runpy.run_module('world_model.tools.verify_district_descriptors', run_name='__main__')
    from world_model.district_carver import condition_targets
    assert condition_targets(old, 20261112) == condition_targets(fresh, 20261112)
    result = dict(passed=True, historical_fields_identical_except_code=True, registered_ranges_unchanged=True,
        seeded_targets_and_mixture_unchanged=True, code_before=old['code'], code_after=fresh['code'],
        original_report_sha256=hashlib.sha256(old_path.read_bytes()).hexdigest(),
        refreshed_report_sha256=hashlib.sha256(fresh_path.read_bytes()).hexdigest(),
        independent_verification=read(a.out/'verification/REPORT.json'), new_sources=0,
        new_qualified_banks=0, terrain_generated=False)
    (a.out/'REPORT.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
except BaseException:
    a.out.mkdir(exist_ok=True)
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8'); raise
