"""lb19 probe worker: first level-plain calibration of the existing named form.

Runs the UNCHANGED producer form plains_feathered_graded_follow_level_v1 with
the measured level-class targets (lb19 envelope midpoints) in place of the
rolling-plain targets, on the frozen bf14 fixture (size 1, four seeds) and on
a manufactured 50 km analytical level plane (size 2, two seeds; 0.06 m per km
regional fall, the real inland figure). Every result is referee'd with the
existing v5 summary against the measured class envelope and reported, pass or
fail: this is calibration evidence, not acceptance. No production code, no
registered range, no real frame, no retry logic.
"""
import argparse, hashlib, json, math, sys, traceback
from pathlib import Path
import numpy as np

p = argparse.ArgumentParser()
for k in ('root', 'work', 'out'):
    p.add_argument('--' + k, type=Path, required=True)
a = p.parse_args(); a.work.mkdir(parents=True, exist_ok=True); a.out.mkdir(parents=True, exist_ok=True)
read = lambda q: json.loads(q.read_text(encoding='utf-8-sig'))

def sha(q):
    with q.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

try:
    import l3_plains_stage_v151 as producer
    from world_model.district_carver import METRICS, assess_generated_morphology
    from world_model.district_descriptors_v5 import generated_metric_summary
    from world_model.tests.test_witness_construction import raw_oracle
    d = Path(__file__).resolve().parent
    bank = read(d / 'measure_r2/out/LEVEL_BANK.json')
    env = bank['class_envelope_proposal']
    ranges = {k: env[k]['observed_range'] for k in METRICS}
    mid = {k: (ranges[k][0] + ranges[k][1]) / 2.0 for k in METRICS}
    # probe_r3 (retained): midpoint targets give slope p50 and relief inside
    # the class envelope, slope p90 below it and Hurst above it, on all four
    # fixture seeds. One bounded re-aim inside the envelope: the p90 target to
    # the upper envelope and the Hurst target toward the lower envelope. The
    # generated result is still gated against the unchanged class envelope.
    aimed = dict(mid, slope_p90_deg=0.50, structure_hurst=0.28)
    variants = dict(aimed=aimed, mid=mid)

    def run_case(name, base, authored, context, ports, frame, taper_m, seeds, variant):
        targets = variants[variant]
        construction = dict(form='plains_feathered_graded_follow_level_v1',
                            raise_relief_factor=2.0,
                            max_lower_m=1.55 * targets['relief_1km_mw_m'])
        rows = []
        _, metric = producer.district_latlon_geometry(frame, base.shape)
        distance = producer.district_control_distance(authored, context, frame)
        mask = distance >= taper_m
        for seed in seeds:
            try:
                z, stages, generation = producer.carve_reference_district_network_first_form(
                    base, authored, context, ports, dict(targets), seed=seed, taper_m=taper_m,
                    metric_frame=frame, enabled=True, construction=dict(construction))
                summary = generated_metric_summary(z, mask, frame)
                gate = assess_generated_morphology(summary['metrics'], ranges,
                                                   complete_support=summary['complete_contributor_support'])
                checks = dict(
                    controls_exact=bool(np.array_equal(z[authored | context], base[authored | context])),
                    drains=raw_oracle(z, ports) == z.size,
                    limits=bool(np.all(z >= stages['lower_m']) and np.all(z <= stages['upper_m'])),
                    mean_rise_m=float((z - base)[mask].mean()),
                    max_rise_m=float((z - base).max()), max_cut_m=float((base - z).max()))
                rows.append(dict(case=name, seed=seed, variant=variant, targets=targets,
                                 referee=summary['metrics'],
                                 complete_support=summary['complete_contributor_support'],
                                 gate_passed=gate['passed'],
                                 gate={k: v for k, v in gate['comparisons'].items()} if 'comparisons' in gate else gate,
                                 checks=checks))
            except Exception:
                rows.append(dict(case=name, seed=seed, variant=variant, failed=traceback.format_exc()[-1200:]))
        return rows

    rows = []
    # Size 1: the frozen bf14 fixture (about 25 km), four fixed seeds.
    frozen = d.parent / 'bf14/baseline_r1/out'
    cfg = read(frozen / 'CONFIG.json')
    assert sha(frozen / 'INPUTS.npz') == cfg['inputs_sha256']
    with np.load(frozen / 'INPUTS.npz', allow_pickle=False) as f:
        base, authored, context, ports = (f[k] for k in ('height_m', 'authored_fixed', 'context_fixed', 'outlets'))
    rows += run_case('fixture_25km', base, authored, context, ports, cfg['frame'],
                     cfg['taper_m'], list(range(cfg['seed'], cfg['seed'] + 4)), 'aimed')

    # Size 2: a manufactured analytical level plane with the real inland fall
    # (0.06 m per km), one-cell fixed collar, south edge receiving, at the
    # LARGEST interior distance the registered 262,144-cell component guard
    # allows: 509 by 509 cells, 12.7 km from fixed support against the
    # fixture's 8.6 km. A 50 to 100 km plane needs an author-released
    # execution scope and is recorded as the gate before integration.
    # Steps derive from the frozen fixture's own frame (the planet is Cearoi's,
    # not Earth's). The longer southward extent raises the parallel spacing by
    # cos(lat), so the parallel step is shrunk 1 percent to stay under 50 m.
    size = 509
    frame2 = dict(H=size, W=size, lat_n=cfg['frame']['lat_n'], lon_w=84.0,
                  dlat_deg=cfg['frame']['dlat_deg'],
                  dlon_deg=cfg['frame']['dlon_deg'] * 0.99)
    yy, xx = np.mgrid[0:size, 0:size]
    base2 = (300.0 + 0.06e-3 * 50.0 * ((size - 1 - yy) + (size - 1 - xx)) / 2.0).astype(np.float32)
    context2 = np.zeros(base2.shape, bool); context2[[0, -1], :] = True; context2[:, [0, -1]] = True
    authored2 = np.zeros(base2.shape, bool)
    ports2 = np.zeros(base2.shape, bool); ports2[-1, :] = True
    for variant in ('aimed', 'mid'):
        rows += run_case('plane_509', base2, authored2, context2, ports2, frame2,
                         1000.0, [20261119], variant)

    passed_rows = [r for r in rows if r.get('gate_passed')]
    report = dict(schema='level-form-calibration-v1',
                  form='plains_feathered_graded_follow_level_v1',
                  raise_relief_factor=2.0, max_lower_over_relief=1.55,
                  target_variants=variants, class_ranges=ranges,
                  envelope_source=str((d / 'measure_r2/out/LEVEL_BANK.json')),
                  envelope_sha256=sha(d / 'measure_r2/out/LEVEL_BANK.json'),
                  rows=rows, cases_passed=len(passed_rows), cases_total=len(rows),
                  meaning='First calibration of the unchanged named form against the measured level-class envelope; reported, not accepted.')
    (a.out / 'REPORT.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    print(json.dumps(dict(passed=len(passed_rows), total=len(rows))))
except BaseException:
    (a.out / 'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
    raise
