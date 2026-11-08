"""Independently calculate every owned type-2 start and clocked parameter."""
import numpy as np
from scipy import ndimage

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound

HALO = (3300, 3664, 4385, 4855)
CORE = (3380, 3584, 4465, 4775)


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    preparation = load_json(bound(cfg['inputs']['pre_growth']))
    halo = load_json(bound(cfg['inputs']['halo_context']))
    noise = load_json(bound(cfg['inputs']['halo_noise']))
    groups = load_json(bound(cfg['inputs']['global_groups']))
    assert all(row['passed'] for row in (preparation, halo, noise, groups))
    assert preparation['native_bbox'] == list(CORE) and halo['native_bbox'] == noise['native_bbox'] == list(HALO)
    group = next(row for row in groups['groups'] if row['group'] == 10118)
    assert group['upl_type'] == 2 and group['cells'] == 13161
    assert group['bbox'] == [3404,3560,4575,4751]
    with np.load(bound(halo['payload']), allow_pickle=False) as saved:
        f = {key:saved[key] for key in saved.files}
    with np.load(bound(noise['payload']), allow_pickle=False) as saved:
        n = {key:saved[key] for key in ('upland12','upland4')}
    with np.load(bound(preparation['payload']), allow_pickle=False) as saved:
        p = {key:saved[key] for key in saved.files}
    records = {row['name']:row for row in noise['fields']}
    core = np.s_[CORE[0]-HALO[0]:CORE[1]-HALO[0],
                 CORE[2]-HALO[2]:CORE[3]-HALO[2]]
    own = p['owner_mask']
    t2 = own & (f['upl_type'][core] == 2)
    assert int(t2.sum()) == 13161 and int(own.sum()) == 22182
    args = load_json(bound(cfg['inputs']['inherited_args']))['sheets']['lp']['driver']['args']
    def option(name):
        return args[args.index(name)+1]
    import sys
    sys.path.insert(0, str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_s12_sheet_geom_v2 as geometry
    step = float(np.mean(geometry.sheet_geom('lp',7572,8192).mean_step_km()))
    sigma = max(1.0,30.0/step)
    UM = f['final_domain'] & (f['upl_type'] > 0)
    u = np.asarray(f['u_shape'], np.float32)
    den = ndimage.gaussian_filter(UM.astype(np.float32),sigma)
    ubar = ndimage.gaussian_filter(np.where(UM,u,0.0).astype(np.float32),sigma)/np.maximum(den,1e-6)
    shape = u/np.maximum(ubar,1e-6)
    undulation = np.zeros(UM.shape,np.float32)
    for name,amp in (('upland12',0.06),('upland4',0.03)):
        row = records[name]
        normalized = (n[name]-row['driver_mean'])/max(row['driver_std'],1e-9)
        undulation += amp*np.clip(normalized,-2.5,2.5)
    q = np.clip(0.75+0.5*(shape[core][t2]-1.0)+undulation[core][t2],0.0,1.0)
    z0 = f['z_start'][core].astype(np.float32)[t2]
    peak = f['upl_peak'][core][t2]
    expected_start = np.maximum(z0,z0+np.maximum(peak-z0,0.0)*q).astype(np.float32)
    T = {1:35.0,2:8.0,3:4.0,4:25.0}
    for item in [value for value in option('--upl-t').split(',') if value]:
        code,value=item.split(':');T[int(code)]=float(value)
    factor=np.float32(T[2]/(int(option('--max-steps'))*float(option('--dt'))/1e6))
    expected_k=np.where(t2, f['k_mult'][core].astype(np.float32)*factor,
                        f['k_mult'][core].astype(np.float32)).astype(np.float32)[t2]
    expected_d=np.where(t2, f['d_mult'][core].astype(np.float32)*factor,
                        f['d_mult'][core].astype(np.float32)).astype(np.float32)[t2]
    uplift=np.where(t2, u[core]*0.06*factor, u[core]).astype(np.float32)
    headroom=f['upl_peak'][core][t2].astype(np.float64)-f['carrand_reference_m'][core][t2].astype(np.float64)
    mult=np.clip(headroom/1000.0,0.05,1.0)
    expected_u=(uplift[t2].astype(np.float64)*mult).astype(np.float32)
    c0=f['ceiling'][core][t2].astype(np.float64)
    expected_ceiling=np.where(np.isfinite(c0),np.maximum(c0,expected_start+1.0),c0)
    checks=dict(type2_group_complete_in_original_tile=True,
        global_noise_moments_bound=True,
        composed_gaussian_radius_inside_halo=int(4*sigma+0.5)+int(4*(10.0/step)+0.5)<80,
        type2_start_exact=np.array_equal(p['z_start'][t2],expected_start),
        type2_k_exact=np.array_equal(p['k_mult'][t2],expected_k),
        type2_diffusion_exact=np.array_equal(p['d_mult'][t2],expected_d),
        type2_uplift_exact=np.array_equal(p['u_shape'][t2],expected_u),
        type2_accumulation_exact=np.array_equal(p['acc_crit_km2'][t2],f['acc_crit_km2'][core][t2]),
        type2_ceiling_exact=np.array_equal(p['ceiling'][t2],expected_ceiling))
    assert all(checks.values()),checks
    control=report.parent/'CARRAND_TILE28_PRE_GROWTH_VERIFIED_v1.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],native_bbox=list(CORE),
                                owned_type2_cells=int(t2.sum()),checks=checks,
                                stamp_parameter_check_pending=True,raw_growth_complete=False,
                                scope='Independent exact start and clocked-parameter arithmetic on all owned type-2 cells; stamp cells require separate verification.'))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
