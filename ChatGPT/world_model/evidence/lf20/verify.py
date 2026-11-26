"""lf20 independent verification: the variant's evidence rechecked without the probe code.

Checks, by direct byte, text and arithmetic work (no probe function reused):
the v152 producer is v151 byte for byte plus the one appended entry; the
adapter binds v152 and nothing older; every probe_r1 and probe_r2 gate is
recomputed from the registered profile; the stop-limit decision stands in the
evidence (all 0.2 cases pass, 0.35 fails); probe_r2 referees equal probe_r1's;
the focused and full suites passed with zero skips.
"""
import argparse, hashlib, json, re, traceback
from pathlib import Path

p = argparse.ArgumentParser()
for k in ('root', 'work', 'out'):
    p.add_argument('--' + k, type=Path, required=True)
a = p.parse_args(); a.work.mkdir(parents=True, exist_ok=True); a.out.mkdir(parents=True, exist_ok=True)
read = lambda q: json.loads(q.read_text(encoding='utf-8-sig'))

def sha(q):
    with q.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

try:
    d = Path(__file__).resolve().parent
    checks = {}
    def check(name, ok):
        checks[name] = bool(ok)
        assert ok, name

    old = (a.root / 'v3_new_world/modeling/scripts/l3_plains_stage_v151.py').read_bytes()
    new = (a.root / 'v3_new_world/modeling/scripts/l3_plains_stage_v152.py').read_bytes()
    added = new[len(old):].decode('utf-8')
    check('v152_is_v151_plus_appendix', new.startswith(old) and len(new) > len(old))
    check('appendix_clean', '\r' not in added and '—' not in added)
    check('appendix_is_the_one_entry', re.search(
        r"NETWORK_FIRST_PLAINS_FORMS\['plains_level_interior_v1'\] = dict\(\s*"
        r"NETWORK_FIRST_PLAINS_FORMS\['plains_feathered_graded_follow_level_v1'\], texture_share=0\.2\)", added)
        is not None and added.count('NETWORK_FIRST_PLAINS_FORMS[') == 2)
    adapter = (a.root / 'ChatGPT/world_model/district_carver.py').read_text(encoding='utf-8')
    check('adapter_binds_v152', "l3_plains_stage_v152.py" in adapter
          and 'import l3_plains_stage_v152 as metric_plains' in adapter and 'v151' not in adapter)

    registered = read(a.root / 'ChatGPT/world_model/profiles/level_plain_registered_ranges_v1.json')
    ranges = registered['referee_ranges']
    gate = lambda referee: all(ranges[k][0] <= referee[k] <= ranges[k][1] for k in ranges)

    r1 = read(d / 'probe_r1/out/REPORT.json')
    check('probe_r1_profile_identity', r1['registered_profile_sha256'] ==
          sha(a.root / 'ChatGPT/world_model/profiles/level_plain_registered_ranges_v1.json'))
    rows1 = [r for r in r1['rows'] if 'referee' in r]
    check('probe_r1_no_failed_rows', len(rows1) == len(r1['rows']))
    check('probe_r1_gates_recomputed', all(gate(r['referee']) == r['gate_passed'] for r in rows1))
    null = [r for r in rows1 if r['case'] == 'fixture_null']
    check('null_path_exact', len(null) == 1 and null[0]['wrapper_bit_exact']
          and null[0]['referee_equals_lb19'] and null[0]['null_equals_lb19'] and not null[0]['gate_passed'])
    low = [r for r in rows1 if r.get('texture') == 0.2]
    high = [r for r in rows1 if r.get('texture') == 0.35]
    check('setting_point_two_passes_everywhere', len(low) == 5 and all(r['gate_passed'] for r in low)
          and {r['case'] for r in low} == {'fixture_25km', 'plane_509'})
    check('setting_point_three_five_fails', len(high) == 5 and not all(r['gate_passed'] for r in high))
    check('probe_r1_obligations', all(r['checks']['drains'] and r['checks']['limits']
          and r['checks']['textured_cells'] > 0 for r in low+high)
          and all(r['checks']['controls'] for r in low+high if r['case'] == 'fixture_25km'))

    r2 = read(d / 'probe_r2/out/REPORT.json')
    check('probe_r2_identities', r2['probe_r1_sha256'] == sha(d / 'probe_r1/out/REPORT.json')
          and r2['producer_sha256'] == sha(a.root / 'v3_new_world/modeling/scripts/l3_plains_stage_v152.py'))
    rows2 = [r for r in r2['rows'] if 'referee' in r]
    direct = {(r['case'], r['seed']): r['referee'] for r in low}
    check('probe_r2_no_failed_rows', len(rows2) == len(r2['rows']) == 5)
    check('producer_route_equals_direct', all(r['referee'] == direct[(r['case'], r['seed'])] for r in rows2))
    check('probe_r2_gates_recomputed', all(gate(r['referee']) and r['gate_passed'] for r in rows2))
    check('probe_r2_obligations', all(r['checks']['drains'] and r['checks']['limits']
          and r['checks']['form'] == 'plains_level_interior_v1' and r['checks']['texture_share'] == 0.2
          and r['checks']['textured_cells'] > 0 for r in rows2))
    check('probe_r2_targets_match', r2['targets'] == r1['targets'])

    focused = read(d / 'tests_r1/out/REPORT.json')
    check('focused_tests', focused['passed'] and focused['skipped'] == 0
          and focused['failures'] == 0 and focused['errors'] == 0 and focused['tests'] >= 32)
    # tests_r2 is the RETAINED failure: the D-50 profile was unclassified in profiles/INDEX.json.
    held = read(d / 'tests_r2/out/TESTS.json')
    check('retained_suite_failure_was_the_index_only', not held['passed'] and held['errors'] == []
          and held['skipped'] == [] and len(held['failures']) == 1
          and 'test_every_profile_file_is_classified' in held['failures'][0][0])
    index = read(a.root / 'ChatGPT/world_model/profiles/INDEX.json')
    import fnmatch
    check('registered_profile_classified', any(
        fnmatch.fnmatchcase('level_plain_registered_ranges_v1.json', r['pattern'])
        and r['category'] == 'world_policy' for r in index['rules']))
    suite = read(d / 'tests_r3/out/TESTS.json')
    check('full_suite', suite['passed'] and suite['skipped'] == [] and suite['failures'] == []
          and suite['errors'] == [] and suite['tests_run'] >= 484)
    validator = read(d / 'tests_r3/out/VALIDATOR.json')
    check('manifest_not_production', validator['manifest_valid'] and not validator['production_ready'])

    report = dict(schema='level-form-variant-verification-v1', checks=checks,
                  checks_passed=sum(checks.values()), checks_total=len(checks),
                  passed=all(checks.values()), full_suite_tests=suite['tests_run'],
                  meaning='Independent recheck of the lf20 evidence; no acceptance, no range movement.')
    (a.out / 'VERIFY.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(passed=report['passed'], checks=report['checks_passed'])))
except BaseException:
    (a.out / 'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
    raise
