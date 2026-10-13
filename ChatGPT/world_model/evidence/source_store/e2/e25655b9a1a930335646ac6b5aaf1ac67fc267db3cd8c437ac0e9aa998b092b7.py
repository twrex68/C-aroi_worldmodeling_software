"""Retain the actual 15-km upland fitting denominator and complete crop support.

Uses the original driver spread on the complete native grid as the reference.
This stage supplies an operand for fitting; it does not fit unfinished growth.
"""
import ast
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for ref in cfg['inputs'].values():
        bound(ref)
    ack = load_json(bound(cfg['inputs']['boundary_ack']))
    assert ack['controller_pid'] == cfg['controller_pid'] and not ack['worker_active']
    assert ack['hold'] == cfg['inputs']['boundary_hold']
    membership = load_json(bound(cfg['inputs']['membership']))
    proof = load_json(bound(cfg['inputs']['membership_verified']))
    followers = load_json(bound(cfg['inputs']['followers']))
    follower_proof = load_json(bound(cfg['inputs']['followers_verified']))
    assert followers['passed'] and follower_proof['passed'] and follower_proof['inputs']['candidate']==cfg['inputs']['followers']
    support = load_json(bound(membership['inputs']['fit_support']))
    assert membership['passed'] and proof['passed'] and all(proof['checks'].values())
    assert proof['inputs']['candidate'] == cfg['inputs']['membership']
    post = load_json(bound(support['inputs']['postpass']))
    with np.load(bound(post['payloads']['group']), allow_pickle=False) as payload:
        groups = payload['upl_group']
    with np.load(bound(membership['payload']), allow_pickle=False) as payload:
        excluded = payload['excluded_source_index']
        extra = payload['added_prepared_index']
        unexplained = payload['unresolved_source_index']
    with np.load(bound(followers['expanded_core_payload']),allow_pickle=False) as payload:
        ids=payload['native_index'];gid=payload['source_group']
    h, w = groups.shape
    assert (h, w) == tuple(support['native_shape'])
    assert len(extra) == len(unexplained) == 0 and len(excluded) == 4
    assert np.array_equal(groups.ravel()[ids], gid) and np.all(np.diff(ids) > 0)
    selected = np.unique(gid)
    own = np.zeros((h, w), bool)
    own.ravel()[ids] = True
    # The global map is a conservative upper bound for every other group's U.
    # Removing protected cells can only shrink that external support.
    reference_u = groups > 0
    reference_u.ravel()[excluded] = False
    assert np.array_equal(np.flatnonzero(reference_u & np.isin(groups, selected)), ids)
    step = support['driver_native_step_km']
    sigma = max(1.0, 15.0 / step)
    radius = int(4 * sigma + .5)
    assert radius == support['source_smoothing_radius_pixels'] == 29
    near = ndimage.maximum_filter(own, size=2*radius+1, mode='constant', cval=0)
    external_contacts = int((near & reference_u & ~np.isin(groups, selected)).sum())
    assert external_contacts == 0, 'Actual fitting support touches an unprepared group'
    del near
    source = bound(cfg['inputs']['driver']).read_text(encoding='utf-8-sig')
    tree = ast.parse(source)
    spread_nodes = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name == 'spread']
    den_nodes = [node for node in ast.walk(tree) if isinstance(node, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == 'den_u' for t in node.targets)]
    sigma_nodes = [node for node in ast.walk(tree) if isinstance(node, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == 'sig_u' for t in node.targets)]
    assert len(spread_nodes) == len(den_nodes) == len(sigma_nodes) == 1
    assert ast.unparse(den_nodes[0].value) == 'ndimage.gaussian_filter(U.astype(np.float32), sig_u)'
    all_ids = np.flatnonzero(reference_u)
    positions = np.searchsorted(all_ids, ids)
    assert np.array_equal(all_ids[positions], ids)
    all_gid = groups.ravel()[all_ids]
    all_gs = np.unique(all_gid)
    env = dict(np=np, ndimage=ndimage, H=h, W=w, U=reference_u,
               gid=all_gid, gs_=all_gs, step=step)
    for node in [sigma_nodes[0], den_nodes[0], spread_nodes[0]]:
        exec(compile(ast.Module(body=[node], type_ignores=[]), str(bound(cfg['inputs']['driver'])), 'exec'), env)
    assert env['sig_u'] == sigma
    denominator = env['den_u'].ravel()[ids].copy()
    assert denominator.dtype == np.float32 and np.isfinite(denominator).all() and (denominator > 1e-6).all()
    # Vary scale and signed offset independently. These are operator probes,
    # never physical fitting coefficients or terrain elevations.
    scale = .25 + (all_gs % 17).astype(np.float64) / 7
    offset = ((all_gs.astype(np.int64) * 13) % 31).astype(np.float64) - 15
    scale[~np.isin(all_gs, selected)] = 12345
    offset[~np.isin(all_gs, selected)] = -54321
    probe_scale = env['spread'](scale)[positions].copy()
    probe_offset = env['spread'](offset)[positions].copy()
    windows = []
    for g in selected:
        member = ids[gid == g]
        y, x = member // w, member % w
        b = [int(y.min()), int(y.max())+1, int(x.min()), int(x.max())+1]
        crop = [max(0,b[0]-radius), min(h,b[1]+radius), max(0,b[2]-radius), min(w,b[3]+radius)]
        windows.append(dict(group=int(g), cells=len(member), member_bbox=b, crop_bbox=crop,
                            crop_cells=(crop[1]-crop[0])*(crop[3]-crop[2]),
                            native_boundary_reflection=[crop[0]==0,crop[1]==h,crop[2]==0,crop[3]==w]))
    old_spread=load_json(bound(cfg['inputs']['previous_spread']))
    with np.load(bound(old_spread['payload']),allow_pickle=False) as saved:
        old_ids=saved['native_index'];pos=np.searchsorted(ids,old_ids)
        assert np.array_equal(ids[pos],old_ids)
        assert np.array_equal(denominator[pos],saved['denominator'])
        assert np.array_equal(probe_scale[pos],saved['reference_probe_scale'])
        assert np.array_equal(probe_offset[pos],saved['reference_probe_offset'])
    output = report.parent / 'CARRAND_EXPANDED_SPREAD_v1.npz'
    with output.open('xb') as stream:
        np.savez_compressed(stream, native_index=ids, denominator=denominator,
                            reference_probe_scale=probe_scale, reference_probe_offset=probe_offset,
                            native_shape=np.asarray([h,w]))
    checks = dict(all_actual_members_exact=len(ids)==followers['expanded_core_cells'],
                  all55_groups_present=len(windows)==55, no_external_group_in_kernel=external_contacts==0,
                  exact_original_driver_operator_used=True, every_denominator_positive=True,
                  every_crop_contains_finite_support=True,previous51_group_operands_bit_exact=True,no_terrain_fitted=True)
    destination = report.parent / 'CARRAND_EXPANDED_SPREAD_v1.json'
    write_new_json(destination, dict(passed=all(checks.values()), checks=checks, inputs=cfg['inputs'],
        payload=dict(path=output.relative_to(ROOT).as_posix(), **file_identity(output)),
        native_shape=[h,w], prepared_fit_cells=len(ids), source_cells_excluded=excluded.tolist(),
        sigma_pixels=sigma, kernel_radius_pixels=radius, external_group_contacts=external_contacts,
        denominator_min=float(denominator.min()), denominator_max=float(denominator.max()), windows=windows,
        source_operator=ast.unparse(spread_nodes[0]), whole_fits_complete=False,
        scope='Expanded55-group denominator and per-group crop support for the original15-km spread. All previous51-group operands are unchanged. Global unselected source groups have no contact. Reference probes use the full native driver operator, not physical coefficients. Independent cropped verification, other post-fit operators, complete growth and whole fitting remain.'))
    write_new_json(report, dict(passed=all(checks.values()), control=dict(path=destination.relative_to(ROOT).as_posix(), **file_identity(destination))))
