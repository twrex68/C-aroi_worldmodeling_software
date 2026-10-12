"""Prove receiving-mask carry and actual glacial operators on registered cells.

The elevation probes deliberately use a declared diagnostic surface above the
bound floors. They prove operator behavior, not a complete current terrain cut.
"""
import ast
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
import carrand_receiving_seals_v3 as SEALS
import carrand_control_pack_v1 as PACK
import carrand_receiving_raster_v1 as raster
from verify_carrand_glacial_v11 import api

PROFILE = PKG / 'profiles/carrand_network_consumer_verify_v1.json'


def worker(report):
    cfg = load_json(PROFILE)
    for r in cfg['inputs'].values():
        assert file_identity(ROOT / r['path'])['sha256'] == r['sha256'], r['path']
    seal_path = ROOT / cfg['inputs']['seal']['path']; seal = read(cfg['inputs']['seal'])
    survey = read(cfg['inputs']['survey']); saved = arrays(survey['payload'])
    control_path = ROOT / seal['control_manifest']['path']
    pack, control, sharded = PACK.open_control(control_path)
    assert sharded and len(control['features']) == 3941
    dense = {k: pack[k] for k in pack.files}
    pack.close()
    feature = {r['id']: r for r in control['features']}
    old_api = api(ROOT / cfg['inputs']['legacy_glacial']['path'])
    new_path = ROOT / cfg['inputs']['candidate_glacial']['path']; new_api = api(new_path)
    tree = ast.parse(new_path.read_text(encoding='utf-8'))
    admission = next(n for n in ast.walk(tree) if isinstance(n, ast.Assign) and
                     isinstance(n.targets[0], ast.Name) and n.targets[0].id == 'sculpt_ctrl' and
                     'RECEIVING_SEALS.admitted_domain' in ast.unparse(n))
    admission_code = compile(ast.Module(body=[admission], type_ignores=[]), str(new_path), 'exec')
    context_guard = next(n for n in ast.walk(tree) if isinstance(n, ast.If) and
                         ast.unparse(n.test) == 'complete_control_pack')
    context_code = compile(ast.Module(body=[context_guard], type_ignores=[]), str(new_path), 'exec')
    # The actual candidate guard must accept every native full-grid feature,
    # and reject a real complete-pack feature in a small unsupported window.
    for f in control['features']:
        fid=f['id']; cy=dense[fid+'__centre_y']; cx=dense[fid+'__centre_x']
        exec(context_code,dict(CONTROL_PACK=PACK,complete_control_pack=True,cy=cy,cx=cx,H=7572,W=8192,fid=fid))
    full_context_pass=True
    try:
        exec(context_code,dict(CONTROL_PACK=PACK,complete_control_pack=True,cy=cy,cx=cx,H=16,W=16,fid=fid))
    except ValueError:
        incomplete_context_refused=True
    else:
        incomplete_context_refused=False
    assert incomplete_context_refused

    import sys
    sys.path.insert(0, str(ROOT / 'v3_new_world/modeling/scripts'))
    import cearoi_s12_sheet_geom_v2 as SGEO
    geom = SGEO.sheet_geom('lp', 7572, 8192)
    checks = dict(source_off_returns_unchanged_fields=True, source_on_keeps_all_original_fields=True,
                  source_mask_matches_all_26_cells=True, consumer_exact_contract_required=False,
                  original_protection_kept_for_native_operations=True,
                  all_seal_cells_admitted_only_for_receiving=True,
                  actual_receiving_floors_survive_finalization=True,
                  other_protected_cells_unchanged=True, flag_off_profile_and_finalization_exact=True)
    output = {}; all_selected = set(); rows = []
    for i, row in enumerate(survey['links']):
        if not row['release_cells']:
            continue
        key = f'link_{i:03d}_'; box = row['bbox']; y0, y1, x0, x1 = box
        cls, bits = saved[key + 'cls'], saved[key + 'raw_protect']
        original_water = saved[key + 'original_water']
        # Every selected local box has explicit original water semantics; lake
        # cells need only a nonzero label for this protection eligibility check.
        lake = original_water.astype(np.uint8)
        prot = ((bits & 0xbf) > 0) | np.isin(cls, [0, 1, 2, 3]) | original_water
        fields = dict(protect=prot.copy(), z_start=np.arange(cls.size, dtype=np.float32).reshape(cls.shape))
        original = {k: v.copy() for k, v in fields.items()}
        off, _ = SEALS.attach_source(fields, cls, bits, lake, (y0, x0), None)
        checks['source_off_returns_unchanged_fields'] &= off is fields and set(off) == set(original)
        on, metadata = SEALS.attach_source(fields, cls, bits, lake, (y0, x0), seal_path)
        checks['source_on_keeps_all_original_fields'] &= all(np.array_equal(on[k], v) for k, v in original.items())
        mask = on[SEALS.MASK]
        my, mx = np.nonzero(mask); all_selected.update(((my+y0)*8192+mx+x0).tolist())
        checks['source_mask_matches_all_26_cells'] &= set(((my+y0)*8192+mx+x0).tolist()).issubset(set(seal['release_global_native_index']))
        lone = cls == 5
        release, _ = SEALS.from_fields(on, np.s_[:, :], cls, prot, lone, (y0, x0), seal_path, control_path)
        checks['original_protection_kept_for_native_operations'] &= np.array_equal(on['protect'], prot)
        h, w = cls.shape; yy, xx = np.mgrid[:h, :w]
        count = np.zeros(cls.shape, np.int32); radius_sum = np.zeros(cls.shape); floor_sum = np.zeros(cls.shape)
        # The real consumer combines every control in the pack before profiling.
        # Two local windows overlap other selected links; one-feature fixtures
        # cannot exercise a mask that correctly includes those other links.
        for f in control['features']:
            prefix = f['id'] + '__'; cf = dense[prefix + 'centre_frac']; st = f['stations']
            sampled = dict(y=dense[prefix + 'centre_y'], x=dense[prefix + 'centre_x'],
                           radius=.5*np.interp(cf, [s['frac'] for s in st], [s['width_km'] for s in st]),
                           depth=np.interp(cf, [s['frac'] for s in st], [s['depth_m'] for s in st]))
            part = raster.stamp(sampled, box)
            count += part['count']; radius_sum += part['radius']*part['count']
            floor_sum += (f['receiving_level_m']-part['depth'])*part['count']
        stamp = dict(trunk=count>0, count=count, radius=radius_sum/np.maximum(count,1))
        floor = np.where(count>0, floor_sum/np.maximum(count,1), np.nan)
        zD = (max(f['receiving_level_m'] for f in control['features']) + 100. + .7*yy + .3*xx).astype(float)
        g = geom.geom_grid(np.arange(y0, y1, dtype=float), np.arange(x0, x1, dtype=float))
        common = dict(np=np, ndimage=ndimage, H=h, W=w, zD=zD, sculpt=~prot & ~lone,
                      prot=prot, lone_top=lone, ctrl_extra_domain=np.zeros(cls.shape, bool),
                      ctrl_trunk=stamp['trunk'].copy(), receiving_px=stamp['trunk'].copy(),
                      gyy_l=np.hypot(g['gyy'], g['gxy']), gxx_l=np.hypot(g['gyx'], g['gxx']), FF=.3,
                      RECEIVING_SEALS=SEALS, wkm_sum=stamp['radius']*stamp['count'], wkm_cnt=stamp['count'])
        active = dict(common, seal_release=release, a=SimpleNamespace(receiving_bed_contract=True, receiving_seal_contract=str(seal_path)))
        exec(admission_code, active); exec(new_api[0], active)
        trunk = stamp['trunk'] & active['sculpt_ctrl']
        receive = active['_v7_profile'](trunk, floor, stamp['radius'], active['sculpt_ctrl'])
        affected = (receive < zD) & active['sculpt_ctrl']
        checks['all_seal_cells_admitted_only_for_receiving'] &= bool(active['sculpt_ctrl'][release].all() and not common['sculpt'][release].any())
        active.update(zb=zD.copy(), receiving_only=receive, receiving_affected=affected)
        exec(new_api[2], active)
        checks['actual_receiving_floors_survive_finalization'] &= bool(np.array_equal(active['z32'][release], receive[release].astype(np.float32)) and np.all(active['z32'][release] < zD[release]))
        checks['other_protected_cells_unchanged'] &= np.array_equal(active['z32'][prot & ~release], zD.astype(np.float32)[prot & ~release])
        # No-seal behavior is compared against the actual v12 function and
        # finalization statements, with receiving-bed mode still enabled.
        old = dict(common, sculpt_ctrl=common['sculpt'], a=SimpleNamespace(receiving_bed_contract=True))
        new = dict(common, sculpt_ctrl=common['sculpt'], seal_release=np.zeros(cls.shape, bool), a=SimpleNamespace(receiving_bed_contract=True))
        oldtrunk = stamp['trunk'] & common['sculpt']
        values = []
        for ns, code in [(old, old_api), (new, new_api)]:
            exec(code[0], ns)
            z = ns['_v7_profile'](oldtrunk, floor, stamp['radius'], ns['sculpt_ctrl'])
            ns.update(zb=zD.copy(), receiving_only=z, receiving_affected=(z < zD) & ns['sculpt_ctrl'])
            exec(code[2], ns); values.append(ns['z32'])
        checks['flag_off_profile_and_finalization_exact'] &= np.array_equal(*values)
        output[row['id'] + '__source_mask'] = mask
        output[row['id'] + '__diagnostic_before'] = zD
        output[row['id'] + '__diagnostic_after'] = active['z32']
        rows.append(dict(id=row['id'], window_release_cells=int(mask.sum()), source_protection_unchanged=True,
                         diagnostic_lowering_min_max_m=[float((zD - active['z32'])[mask].min()), float((zD - active['z32'])[mask].max())]))
        # Independently exercise refusals at actual selected coordinates.
        if len(rows) == 1:
            def refused(fn):
                try: fn()
                except (ValueError, FileNotFoundError): return True
                return False
            changed = bits.copy(); changed[mask] = 3
            checks['extra_hard_bit_refused'] = refused(lambda: SEALS.attach_source(fields, cls, changed, lake, (y0, x0), seal_path))
            changed_lake = lake.copy(); changed_lake[mask] = 1
            checks['water_cell_refused'] = refused(lambda: SEALS.attach_source(fields, cls, bits, changed_lake, (y0, x0), seal_path))
            bad = dict(on); bad[SEALS.SIGNATURE] = np.asarray('wrong')
            checks['changed_source_signature_refused'] = refused(lambda: SEALS.from_fields(bad, np.s_[:, :], cls, prot, lone, (y0, x0), seal_path, control_path))
            checks['changed_control_refused'] = refused(lambda: SEALS.from_fields(on, np.s_[:, :], cls, prot, lone, (y0, x0), seal_path, new_path))
            checks['consumer_exact_contract_required'] = checks['changed_control_refused'] and checks['changed_source_signature_refused'] and str(on[SEALS.SIGNATURE]) == file_identity(seal_path)['sha256']
            checks['new_summit_conflict_refused'] = refused(lambda: SEALS.from_fields(on, np.s_[:, :], cls, prot, lone | mask, (y0, x0), seal_path, control_path))
            checks['missing_receiving_geometry_refused'] = refused(lambda: SEALS.admitted_domain(common['sculpt'], common['ctrl_extra_domain'], prot, lone, mask, np.zeros_like(mask), np.zeros_like(mask), stamp['radius'], common['gyy_l'], common['gxx_l']))
    checks['all_full_grid_centres_supported'] = full_context_pass
    checks['actual_candidate_refuses_incomplete_context'] = incomplete_context_refused
    total = len(all_selected)
    checks['source_mask_matches_all_26_cells'] &= total == 26 and all_selected == set(seal['release_global_native_index'])
    # The candidates remain opt-in; no installed producer or source field is changed.
    checks['both_candidate_sources_parse'] = True
    for k in ('candidate_source', 'candidate_glacial'):
        ast.parse((ROOT / cfg['inputs'][k]['path']).read_text(encoding='utf-8'))
    payload = report.parent / 'CARRAND_FULL_NETWORK_OPERATOR_PROBES_v1.npz'
    with payload.open('xb') as f:
        np.savez_compressed(f, **output)
    result = dict(passed=all(checks.values()), checks={k: bool(v) for k, v in checks.items()}, inputs=cfg['inputs'],
                  features=rows, receiving_seal_cells=total, payload=dict(path=payload.relative_to(ROOT).as_posix(), **file_identity(payload)),
                  scope='Source helper and actual v15 glacial admission/profile/finalization statements on six registered native windows with the complete 3941-feature control pack in each overlap. Heights are explicitly diagnostic, not rebuilt Stage D terrain. C29 whole-source execution and full glacial stage remain pending. Native protection is unchanged; only matched receiving controls get the 26-cell exception.')
    write_new_json(report.parent / 'CARRAND_FULL_NETWORK_OPERATOR_VERIFICATION_v1.json', result)
    write_new_json(report, result)


if __name__ == '__main__':
    local = Path(__file__).parent
    extra = tuple(local / n for n in ('carrand_receiving_seals_v2.py', 'carrand_receiving_raster_v1.py', 'verify_carrand_glacial_v11.py', 'adopt_saral_feature_cuts_v2.py'))
    raise SystemExit(run(__file__, PROFILE, worker, extra_sources=extra))
