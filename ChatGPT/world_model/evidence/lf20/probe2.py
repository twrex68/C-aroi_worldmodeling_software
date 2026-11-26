"""lf20 probe_r2: the frozen producer form plains_level_interior_v1 through the v152 wrapper.

The producer route runs on the frozen bf14 fixture (four seeds) and the 509 by
509 analytical plane with the lb19 aimed targets, gated against the REGISTERED
level-plain ranges. Each referee must equal the matching probe_r1 direct-
constructor row exactly: the named form reproduces the window-tested setting.
Calibration evidence, not acceptance.
"""
import argparse, hashlib, json, traceback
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
    import l3_plains_stage_v152 as producer
    from world_model.district_carver import METRICS, assess_generated_morphology
    from world_model.district_descriptors_v5 import generated_metric_summary
    from world_model.tests.test_witness_construction import raw_oracle
    d = Path(__file__).resolve().parent
    first = read(d / 'probe_r1/out/REPORT.json')
    targets = dict(first['targets'])
    ranges = first['registered_ranges']
    assert set(ranges) == set(METRICS)
    lower = 1.55*float(targets['relief_1km_mw_m'])
    construction = dict(form='plains_level_interior_v1', raise_relief_factor=2.0, max_lower_m=lower)
    direct_rows = {(r['case'], r['seed']): r for r in first['rows'] if r.get('texture') == 0.2 and 'referee' in r}

    def run_case(name, base, authored, context, ports, frame, taper_m, seed):
        distance = producer.district_control_distance(authored, context, frame)
        mask = distance >= taper_m
        z, stages, generation = producer.carve_reference_district_network_first_form(
            base, authored, context, ports, dict(targets), seed=seed, taper_m=taper_m,
            metric_frame=frame, enabled=True, construction=dict(construction))
        summary = generated_metric_summary(z, mask, frame)
        gate = assess_generated_morphology(summary['metrics'], ranges,
                                           complete_support=summary['complete_contributor_support'])
        return dict(case=name, seed=seed, referee=summary['metrics'], gate_passed=gate['passed'],
                    matches_probe_r1=bool(summary['metrics'] == direct_rows[(name, seed)]['referee']),
                    checks=dict(controls=bool(np.array_equal(z[authored | context], base[authored | context])),
                                drains=raw_oracle(z, ports) == z.size,
                                limits=bool(np.all(z >= stages['lower_m']) and np.all(z <= stages['upper_m'])),
                                mean_rise_m=float((z.astype(float)-base)[mask].mean()),
                                textured_cells=generation['constructor']['textured_cells'],
                                form=generation['form'], texture_share=generation['constructor']['texture_share']))

    rows = []
    frozen = d.parent / 'bf14/baseline_r1/out'
    cfg = read(frozen / 'CONFIG.json')
    assert sha(frozen / 'INPUTS.npz') == cfg['inputs_sha256']
    with np.load(frozen / 'INPUTS.npz', allow_pickle=False) as f:
        base, authored, context, ports = (f[k] for k in ('height_m', 'authored_fixed', 'context_fixed', 'outlets'))
    for seed in range(cfg['seed'], cfg['seed']+4):
        try:
            rows.append(run_case('fixture_25km', base, authored, context, ports, cfg['frame'], cfg['taper_m'], seed))
        except Exception:
            rows.append(dict(case='fixture_25km', seed=seed, failed=traceback.format_exc()[-900:]))

    size = 509
    frame2 = dict(H=size, W=size, lat_n=cfg['frame']['lat_n'], lon_w=84.0,
                  dlat_deg=cfg['frame']['dlat_deg'], dlon_deg=cfg['frame']['dlon_deg']*0.99)
    yy, xx = np.mgrid[0:size, 0:size]
    base2 = (300.0 + 0.06e-3*50.0*((size-1-yy)+(size-1-xx))/2.0).astype(np.float32)
    context2 = np.zeros(base2.shape, bool); context2[[0, -1], :] = True; context2[:, [0, -1]] = True
    authored2 = np.zeros(base2.shape, bool)
    ports2 = np.zeros(base2.shape, bool); ports2[-1, :] = True
    try:
        rows.append(run_case('plane_509', base2, authored2, context2, ports2, frame2, 1000.0, 20261119))
    except Exception:
        rows.append(dict(case='plane_509', seed=20261119, failed=traceback.format_exc()[-900:]))

    passed = [r for r in rows if r.get('gate_passed') and r.get('matches_probe_r1')]
    report = dict(schema='level-interior-producer-calibration-v1', form='plains_level_interior_v1',
                  construction=construction, targets=targets, registered_ranges=ranges,
                  producer_sha256=sha(a.root / 'v3_new_world/modeling/scripts/l3_plains_stage_v152.py'),
                  probe_r1_sha256=sha(d / 'probe_r1/out/REPORT.json'),
                  rows=rows, cases_passed=len(passed), cases_total=len(rows),
                  meaning='The frozen named form through the v152 producer route; reported, not accepted.')
    (a.out / 'REPORT.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    print(json.dumps(dict(passed=len(passed), total=len(rows))))
except BaseException:
    (a.out / 'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
    raise
