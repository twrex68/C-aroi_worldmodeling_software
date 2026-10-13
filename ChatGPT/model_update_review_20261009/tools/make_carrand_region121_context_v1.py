"""Generate versioned context successors without changing live pinned code."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def derive(old, new, changes):
    text = (ROOT/old).read_text(encoding='utf-8')
    for before, after in changes:
        assert text.count(before) == 1, (old, before)
        text = text.replace(before, after)
    with (ROOT/new).open('x', encoding='utf-8') as f:
        f.write(text)


def main():
    derive('export_carrand_preparation_context_v3.py', 'export_carrand_preparation_context_v4.py', [
        ('from carrand_native_land_priority_v1 import NativeLandPriority', 'from carrand_native_land_priority_v2 import NativeLandPriority'),
        ("    inv=read(cfg['inputs']['land_inventory']);assert inv['passed'];native_land=NativeLandPriority(arrays(inv['payload']))",
         "    bank=read(cfg['inputs']['native_bank_control']);valley=read(cfg['inputs']['native_valley_control'])\n"
         "    assert bank['passed'] and valley['passed'] and bank['approved'] and valley['approved']\n"
         "    assert terrain.record['inputs']['native_bank_control']==cfg['inputs']['native_bank_control']\n"
         "    assert terrain.record['inputs']['native_valley_control']==cfg['inputs']['native_valley_control']\n"
         "    native_land=NativeLandPriority(arrays(bank['payload']),arrays(valley['payload']))"),
        ("assert np.array_equal(bank_active,physical['bank_contributors']>0) and np.array_equal(valley_active,physical['valley_grade_applied'])",
         "assert np.array_equal(bank_active,physical['bank_contributors']>0) and np.array_equal(valley_active,physical['valley_grade_applied'])"),
        ("'CARRAND_PREPARATION_CONTEXT_PART_v3.json'", "'CARRAND_PREPARATION_CONTEXT_PART_v4.json'")])
    derive('carrand_fit_region_context_reader_v2.py', 'carrand_fit_region_context_reader_v3.py', [
        ('from carrand_fit_region_context_reader_v1 import context as original_context',
         'from carrand_fit_region_land_context_v1 import context as original_context')])
    derive('verify_carrand_fit_region_context_v2.py', 'verify_carrand_fit_region_context_v3.py', [
        ('from carrand_fit_region_context_reader_v2 import context',
         'from carrand_fit_region_context_reader_v3 import context\nfrom verify_carrand_context_land_v1 import verify_land'),
        ("    checks['released_passes_retained_in_domain']=bool(dom[a['ps_rel']].all())",
         "    land_checks,land_counts=verify_land(cfg,a,b,rows)\n    checks.update(land_checks)\n"
         "    checks['released_passes_retained_in_domain']=bool(dom[a['ps_rel']].all())"),
        ("'CARRAND_FIT_REGION_CONTEXT_GEOMETRY_v2.npz'", "'CARRAND_FIT_REGION_CONTEXT_GEOMETRY_v3.npz'"),
        ("'CARRAND_FIT_REGION_CONTEXT_VERIFIED_v2.json'", "'CARRAND_FIT_REGION_CONTEXT_VERIFIED_v3.json'"),
        ('ring_cells=sum(r[\'cells\'] for r in rows),', "ring_cells=sum(r['cells'] for r in rows),land_controls=land_counts,"),
        ('Current water/island precedence preserved;', 'Current water/island and fixed native-bank precedence preserved;')])
    print('Created exporter v4, land-context reader v3 and context verifier v3.')


if __name__ == '__main__':
    main()
