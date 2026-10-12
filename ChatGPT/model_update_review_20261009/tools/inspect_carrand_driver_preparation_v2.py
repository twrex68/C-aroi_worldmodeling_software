"""Assemble saved native driver dependencies and measure actual support needs."""
import hashlib
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v3 import bound

KEYS = ('z_start','u_shape','k_mult','d_mult','acc_crit_km2','cls','protect','outlets','lem_extra',
        'upl_type','upl_group','upl_mean','upl_peak','ceiling','lone_target','pass_col','family',
        'carrand_reference_m','carrand_minimum_land_height_m','carrand_feature_shift_m')


def assemble(control):
    old = load_json(bound(control['inputs']['movable_source'])); b = control['native_bbox']; shape = tuple(control['native_shape'])
    out = {}; seen = np.zeros(shape, bool); own_saved = np.zeros(shape, bool)
    fixed = np.zeros(shape, bool); wet = np.zeros(shape, bool); island = np.zeros(shape, bool)
    for movable, rows in ((True, old['tiles']), (False, control['background_tiles'])):
        for row in rows:
            with np.load(bound(row['payload']), allow_pickle=False) as f:
                ids = f['native_index']; yy, xx = ids//8192-b[0], ids%8192-b[2]
                assert np.all((yy >= 0)&(yy < shape[0])&(xx >= 0)&(xx < shape[1])) and not seen[yy, xx].any()
                seen[yy, xx] = True; own_saved[yy, xx] = movable
                for key in KEYS:
                    a = f[key]
                    if key not in out: out[key] = np.empty(shape, a.dtype)
                    assert out[key].dtype == a.dtype; out[key][yy, xx] = a
                if not movable:
                    fixed[yy, xx] = f['saral_design_fixed']; wet[yy, xx] = f['carrand_selected_water']; island[yy, xx] = f['carrand_island_active']
    assert seen.all()
    out.update(saved_own=own_saved, fixed=fixed, wet=wet, island=island)
    return out


def worker(report, profile):
    cfg = load_json(profile)
    for ref in cfg['inputs'].values(): bound(ref)
    source = load_json(bound(cfg['inputs']['source'])); a = assemble(source); b = source['native_bbox']
    prot = a['protect'].astype(bool) | a['fixed']
    dom = ~prot & (a['u_shape'] > 0) & (np.isin(a['cls'], (4,5,6,11)) | a['lem_extra'])
    all_dom = dom
    near = ndi.distance_transform_edt(~all_dom) <= 4
    labels, _ = ndi.label(near, np.ones((3,3),bool))
    selected = np.unique(labels[a['saved_own']]); assert len(selected) == 1 and selected[0] > 0
    dom = all_dom & (labels == selected[0])
    unrelated = all_dom & ~dom
    del labels, near
    um = all_dom & (a['upl_type'] > 0)
    checks = dict(complete_native_source_cells=dom.size == 7746264,
                  original_ownership_exact=np.array_equal(dom, a['saved_own']),
                  all_water_held=not (dom&a['wet']).any(), all_islands_held=not (dom&a['island']).any(),
                  all_source_floors_met=np.all(a['z_start'] >= a['carrand_minimum_land_height_m']-.002))
    binding = load_json(bound(cfg['inputs']['source_binding']))
    groups = []
    for group in np.unique(a['upl_group'][um]):
        m = um & (a['upl_group'] == group); yy, xx = np.where(m)
        groups.append(dict(group=int(group), cells=int(m.sum()), types=np.unique(a['upl_type'][m]).tolist(), bbox=[int(yy.min()+b[0]),int(yy.max()+b[0]+1),int(xx.min()+b[2]),int(xx.max()+b[2]+1)]))
    stamps = {}
    for cls, key in ((5,'lones'),(6,'hills')):
        lab, n = ndi.label(a['cls'] == cls, np.ones((3,3),bool)); near = ndi.binary_dilation(um, iterations=3, structure=np.ones((3,3),bool))
        labels = np.unique(lab[near&(lab > 0)]); records = []
        for ident in labels:
            mask = lab == ident; yy, xx = np.where(mask)
            records.append(dict(local_id=int(ident), cells=int(mask.sum()), movable=int((mask&dom).sum()), bbox=[int(yy.min()+b[0]),int(yy.max()+b[0]+1),int(xx.min()+b[2]),int(xx.max()+b[2]+1)], touches_tile_edge=bool(mask[0].any() or mask[-1].any() or mask[:,0].any() or mask[:,-1].any())))
        stamps[key] = records
    fixed = a['fixed']; fld = np.isfinite(a['carrand_minimum_land_height_m']) & dom
    # This is a preparation inventory, not local execution of full-sheet operators.
    digests = {k:dict(shape=list(v.shape),dtype=v.dtype.str,sha256=hashlib.sha256(memoryview(np.ascontiguousarray(v))).hexdigest()) for k,v in a.items()}
    payload = report.parent/'CARRAND_PREPARATION_SUPPORT_v2.npz'
    with payload.open('xb') as f: np.savez_compressed(f,native_bbox=np.array(b),packed_dom=np.packbits(dom,axis=1,bitorder='little'),packed_um=np.packbits(um,axis=1,bitorder='little'),floor_native_index=(np.flatnonzero(fld)//dom.shape[1]+b[0])*8192+np.flatnonzero(fld)%dom.shape[1]+b[2],floor_m=a['carrand_minimum_land_height_m'][fld])
    checks = {k:bool(v) for k,v in checks.items()}; assert all(checks.values()),checks
    dest = report.parent/'CARRAND_DRIVER_PREPARATION_INVENTORY_v2.json'
    write_new_json(dest,dict(passed=True,checks=checks,inputs=cfg['inputs'],native_bbox=b,native_shape=list(dom.shape),movable_cells=int(dom.sum()),unrelated_buffer_domain_cells=int(unrelated.sum()),all_buffer_domain_cells=int(all_dom.sum()),upland_cells=int(um.sum()),upland_types={str(int(v)):int((um&(a['upl_type']==v)).sum()) for v in np.unique(a['upl_type'][um])},family_rough_cells={str(v):int((dom&(a['family']==v)&(a['cls']==4)&~um).sum()) for v in (3,5,18)},groups=groups,stamp_contacts=stamps,movable_floor_cells=int(fld.sum()),fixed_cells=int(fixed.sum()),fields=digests,payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),full_driver_prepared=False,whole_fits_complete=False,terrain_grown=False,scope='Full saved native dependency assembly and exact initial driver domain. Gaussian and nearest-upland donors outside this tile, global noise normalization and whole stamp/group reductions must be completed before pre-growth transforms. No local edge becomes an outlet.'))
    write_new_json(report,dict(passed=True,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
