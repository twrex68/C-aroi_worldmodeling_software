"""lf20 probe worker: texture_share window tests against the REGISTERED ranges.

Direct network_first.construct calls with the follow_level form settings plus
the new opt-in texture_share, at two settings (the stop limit: 0.2 and 0.35),
on the frozen bf14 fixture (four seeds) and the 509 by 509 analytical plane
(one seed per setting). A null case (texture_share None) on one seed must
equal the lb19 probe_r6 referee exactly: the opt-in's bit-exact null path on
real construction, not only unit fixtures. Gate: the REGISTERED level-plain
ranges from profiles/level_plain_registered_ranges_v1.json. Reported, pass or
fail; no form table entry is written by this probe.
"""
import argparse, hashlib, json, sys, traceback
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
    from world_model import network_first
    from world_model.district_carver import METRICS, assess_generated_morphology
    from world_model.district_descriptors_v5 import generated_metric_summary
    from world_model.tests.test_witness_construction import raw_oracle
    d = Path(__file__).resolve().parent
    registered = read(a.root / 'ChatGPT/world_model/profiles/level_plain_registered_ranges_v1.json')
    ranges = registered['referee_ranges']
    assert set(ranges) == set(METRICS)
    old = read(d.parent / 'lb19/probe_r6/out/REPORT.json')
    targets = dict(next(r for r in old['rows'] if r['case'] == 'fixture_25km' and r['seed'] == 20261112)['targets'])
    FORM = dict(channel_relief_share=0.6667, channel_profile='saturating', upland_ratio=0.65,
                cost_contrast=2., hillslope_form='graded', floor_mode='surface', level_channel_quantile=0.9)
    relief = float(targets['relief_1km_mw_m'])
    design, limit, lower = 1.5*relief, 2.0*relief, 1.55*relief

    def construct_case(base, authored, context, ports, frame, taper_m, seed, texture):
        noise, _ = producer.district_metric_noise(frame, seed, targets['structure_hurst'])
        distance = producer.district_control_distance(authored, context, frame)
        _, metric = producer.district_latlon_geometry(frame, base.shape)
        z, stages, rep = network_first.construct(base, authored & ~context, context, ports, metric, noise, distance,
            targets=dict(targets), max_raise_m=limit, max_lower_m=lower, taper_m=taper_m,
            design_relief_m=design, texture_share=texture, **FORM)
        mask = distance >= taper_m
        summary = generated_metric_summary(z, mask, frame)
        gate = assess_generated_morphology(summary['metrics'], ranges,
                                           complete_support=summary['complete_contributor_support'])
        return z, stages, rep, summary, gate, mask

    rows = []
    frozen = d.parent / 'bf14/baseline_r1/out'
    cfg = read(frozen / 'CONFIG.json')
    assert sha(frozen / 'INPUTS.npz') == cfg['inputs_sha256']
    with np.load(frozen / 'INPUTS.npz', allow_pickle=False) as f:
        base, authored, context, ports = (f[k] for k in ('height_m', 'authored_fixed', 'context_fixed', 'outlets'))

    # Null case: texture_share None on the first fixture seed must equal the
    # UNCHANGED v151 producer wrapper bit for bit (the opt-in's null path on
    # real construction) and reproduce the retained lb19 probe_r6 referee.
    z0, st0, rep0, summary0, gate0, _ = construct_case(base, authored, context, ports, cfg['frame'], cfg['taper_m'], cfg['seed'], None)
    zw, _, _ = producer.carve_reference_district_network_first_form(
        base, authored, context, ports, dict(targets), seed=cfg['seed'], taper_m=cfg['taper_m'],
        metric_frame=cfg['frame'], enabled=True,
        construction=dict(form='plains_feathered_graded_follow_level_v1',
                          raise_relief_factor=2.0, max_lower_m=lower))
    old_row = next(r for r in old['rows'] if r['case'] == 'fixture_25km' and r['seed'] == cfg['seed'])
    null_exact = (np.array_equal(z0, zw) and summary0['metrics'] == old_row['referee']
                  and rep0['texture_share'] is None and rep0['textured_cells'] == 0)
    rows.append(dict(case='fixture_null', seed=cfg['seed'], texture=None, referee=summary0['metrics'],
                     wrapper_bit_exact=bool(np.array_equal(z0, zw)),
                     referee_equals_lb19=bool(summary0['metrics'] == old_row['referee']),
                     null_equals_lb19=bool(null_exact), gate_passed=gate0['passed']))
    del z0, st0, zw

    size = 509
    frame2 = dict(H=size, W=size, lat_n=cfg['frame']['lat_n'], lon_w=84.0,
                  dlat_deg=cfg['frame']['dlat_deg'], dlon_deg=cfg['frame']['dlon_deg']*0.99)
    yy, xx = np.mgrid[0:size, 0:size]
    base2 = (300.0 + 0.06e-3*50.0*((size-1-yy)+(size-1-xx))/2.0).astype(np.float32)
    context2 = np.zeros(base2.shape, bool); context2[[0, -1], :] = True; context2[:, [0, -1]] = True
    authored2 = np.zeros(base2.shape, bool)
    ports2 = np.zeros(base2.shape, bool); ports2[-1, :] = True

    for texture in (0.2, 0.35):
        for seed in range(cfg['seed'], cfg['seed']+4):
            try:
                z, stages, rep, summary, gate, mask = construct_case(base, authored, context, ports, cfg['frame'], cfg['taper_m'], seed, texture)
                rows.append(dict(case='fixture_25km', seed=seed, texture=texture, referee=summary['metrics'],
                                 gate_passed=gate['passed'],
                                 checks=dict(controls=bool(np.array_equal(z[authored | context], base[authored | context])),
                                             drains=raw_oracle(z, ports) == z.size,
                                             limits=bool(np.all(z >= stages['lower_m']) and np.all(z <= stages['upper_m'])),
                                             mean_rise_m=float((z.astype(float)-base)[mask].mean()),
                                             textured_cells=rep['textured_cells'],
                                             breached=rep['breached_cells'], lifted=rep['lifted_pits'])))
            except Exception:
                rows.append(dict(case='fixture_25km', seed=seed, texture=texture, failed=traceback.format_exc()[-900:]))
        try:
            z, stages, rep, summary, gate, mask = construct_case(base2, authored2, context2, ports2, frame2, 1000.0, 20261119, texture)
            rows.append(dict(case='plane_509', seed=20261119, texture=texture, referee=summary['metrics'],
                             gate_passed=gate['passed'],
                             checks=dict(drains=raw_oracle(z, ports2) == z.size,
                                         limits=bool(np.all(z >= stages['lower_m']) and np.all(z <= stages['upper_m'])),
                                         mean_rise_m=float((z.astype(float)-base2)[mask].mean()),
                                         textured_cells=rep['textured_cells'],
                                         breached=rep['breached_cells'], lifted=rep['lifted_pits'])))
        except Exception:
            rows.append(dict(case='plane_509', seed=20261119, texture=texture, failed=traceback.format_exc()[-900:]))

    passed = [r for r in rows if r.get('gate_passed') and r.get('case') != 'fixture_null']
    report = dict(schema='level-form-texture-window-v1', targets=targets,
                  registered_ranges=ranges, registered_profile_sha256=sha(a.root / 'ChatGPT/world_model/profiles/level_plain_registered_ranges_v1.json'),
                  form_settings=FORM, design_relief_m=design, max_raise_m=limit, max_lower_m=lower,
                  rows=rows, cases_passed=len(passed), cases_total=len([r for r in rows if r.get('case') != 'fixture_null']),
                  null_equals_lb19=bool(rows[0]['null_equals_lb19']),
                  meaning='Window tests of the texture_share opt-in at the stop limit; no form entry written, no acceptance.')
    (a.out / 'REPORT.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    print(json.dumps(dict(null_exact=rows[0]['null_equals_lb19'], passed=len(passed))))
except BaseException:
    (a.out / 'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
    raise
