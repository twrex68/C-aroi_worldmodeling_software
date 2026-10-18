"""Check retained v2 preparation against v1 and independently derive its clock mask."""
import numpy as np
from scipy import ndimage

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    old = load_json(bound(cfg['inputs']['pre_growth_v1']))
    new = load_json(bound(cfg['inputs']['pre_growth_v2']))
    halo = load_json(bound(cfg['inputs']['halo_context']))
    assert old['passed'] and new['passed'] and halo['passed']
    assert old['original_block_sha256'] == new['original_block_sha256']
    with np.load(bound(old['payload']),allow_pickle=False) as first, \
         np.load(bound(new['payload']),allow_pickle=False) as second, \
         np.load(bound(halo['payload']),allow_pickle=False) as source:
        checks = {}
        for key in first.files:
            checks['same_'+key] = np.array_equal(first[key],second[key],equal_nan=True)
        core = np.s_[80:284,80:390]
        dom = source['final_domain']
        upl = source['upl_type']
        cls = source['legacy_cls']
        UM = dom & (upl > 0)
        near = ndimage.binary_dilation(UM,np.ones((3,3),bool),3)
        lab_l,n_l = ndimage.label(cls == 5,np.ones((3,3),bool))
        touch_l = np.zeros(n_l+1,bool)
        touch_l[np.unique(lab_l[near & (lab_l > 0)])] = True
        touch_l[0] = False
        lone = touch_l[lab_l] & dom
        lab_h,n_h = ndimage.label(cls == 6,np.ones((3,3),bool))
        touch_h = np.zeros(n_h+1,bool)
        touch_h[np.unique(lab_h[near & (lab_h > 0)])] = True
        touch_h[0] = False
        hill = touch_h[lab_h] & dom & ~UM
        independent = (UM | lone | hill)[core]
        checks['clock_mask_exact'] = np.array_equal(independent,second['upland_clock'])
        checks['owner_clock_count'] = int((independent & second['owner_mask']).sum()) == 21692
        for code,labels in ((5,lab_l),(6,lab_h)):
            ids = np.unique(labels[core][(cls[core] == code) & dom[core]])
            ids = ids[ids > 0]
            edge_ids = np.unique(np.r_[labels[0],labels[-1],labels[:,0],labels[:,-1]])
            checks[f'core_class{code}_components_complete'] = not np.intersect1d(ids,edge_ids).size
        dist = ndimage.distance_transform_edt(~UM)
        checks['plateau_lone_donor_within_halo'] = float(dist[core][lone[core]].max()) < 80
        checks['plateau_hill_donor_within_halo'] = float(dist[core][hill[core]].max()) < 80
    assert all(checks.values()),checks
    control = report.parent/'CARRAND_TILE28_PRE_GROWTH_VERIFIED_v2.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],checks=checks,
                                owned_growth_cells=22182,owned_upland_clock_cells=21692,
                                original_block_unchanged=True,raw_growth_complete=False,
                                scope='Independent v1/v2 operand identity and exact plateau-stamp clock/donor geometry; no erosion or fit.'))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
