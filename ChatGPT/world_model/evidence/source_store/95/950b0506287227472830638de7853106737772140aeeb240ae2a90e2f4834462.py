"""Prepare complete source ownership for one verified northern fit dependency.

Retain held-saddle dependencies explicitly at the pre-driver source stage; driver
preparation, complete numerical context, geometry and erosion still follow.
"""
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v4 import bound
from carrand_saral_terrain_reader_v14 import SaralSystemTerrain


def worker(report, profile):
    cfg = load_json(profile)
    for r in cfg['inputs'].values():
        bound(r)
    dependencies = load_json(bound(cfg['inputs']['dependencies']))
    verification = load_json(bound(cfg['inputs']['verified']))
    assert dependencies['passed'] and verification['passed']
    label = int(cfg['initial_region'])
    row = next(r for r in dependencies['source_regions'] if r['label'] == label)
    held=load_json(bound(cfg['inputs']['held_passes']));assert held['passed']
    held_rows=[r for r in held['components'] if r['label'] in row['touching_held_passes']]
    assert [r['label'] for r in held_rows]==row['touching_held_passes']
    initial = load_json(bound(dependencies['inputs']['initial_domain']))
    b = row['source_buffer_bbox']; h, w = initial['native_shape']
    with np.load(bound(initial['payload']), allow_pickle=False) as f:
        packed = f['packed_initial_source_domain']
    domain = np.unpackbits(packed[b[0]:b[1]], axis=1, count=w, bitorder='little')[:, b[2]:b[3]].astype(bool)
    del packed
    near = ndi.distance_transform_edt(~domain) <= 4
    labels, _ = ndi.label(near, np.ones((3,3), bool))
    seed = row['first']; ident = labels[seed//w-b[0], seed%w-b[2]]
    assert ident > 0
    component = labels == ident
    assert int(component.sum()) == row['cells']
    owned = component & domain
    assert int(owned.sum()) == row['source_domain_cells']
    assert not (component[0].any() or component[-1].any() or component[:,0].any() or component[:,-1].any())
    y, x = np.where(owned); index = (y+b[0])*w+x+b[2]
    inventory=load_json(bound(cfg['inputs']['land_inventory'])); proof=load_json(bound(cfg['inputs']['land_carry_proof']))
    assert inventory['passed'] and proof['passed'] and inventory['native_bbox']==b
    assert proof['inputs']['inventory']==cfg['inputs']['land_inventory']
    terrain = SaralSystemTerrain(bound(cfg['inputs']['terrain']))
    kind = np.zeros(len(index), np.uint8); bank = np.zeros(len(index),bool); valley = np.zeros(len(index),bool)
    core_bank=np.zeros(len(index),bool)
    floor = np.full(len(index), np.nan, np.float64)
    fixed_rows = []
    for lo in range(0, len(index), 1024):
        q = index[lo:lo+1024]; sl = slice(lo,lo+len(q)); value = terrain.sample_native(q//w,q%w)
        kind[sl] = value['kind'];bank[sl] = value['bank_contributors'] > 0;valley[sl] = value['valley_grade_applied'];floor[sl] = value['minimum_land_m']
        core_bank[sl]=value['bank_core']&(value['bank_contributors']>0)
        fixed = value['kind'] > 0
        if fixed.any():
            fixed_rows.extend(dict(native_index=int(i),kind=int(k),feature_id=int(f),solid_m=float(s),water_m=float(a),depth_m=float(d))
                for i,k,f,s,a,d in zip(q[fixed],value['kind'][fixed],value['feature_id'][fixed],value['solid_m'][fixed],value['water_m'][fixed],value['depth_m'][fixed]))
    owned[y[(kind>0)|core_bank],x[(kind>0)|core_bank]] = False
    # The complete physical inventory and verified native priority operation
    # admit export. Full-buffer values and actual driver holds still need proof.
    checks = dict(complete_initial_component_reproduced=True,
        all_held_effect_boxes_inside_source_buffer=all(r['padded_bbox'][0]>=b[0] and r['padded_bbox'][1]<=b[1] and r['padded_bbox'][2]>=b[2] and r['padded_bbox'][3]<=b[3] for r in held_rows),
        all_source_members_sampled=len(index) == row['source_domain_cells'],
        approved_land_priority_prototype_verified=proof['passed'],
        complete_land_control_coverage_verified=inventory['passed'],
        fixed_inner_banks_excluded=not bool(owned[y[core_bank],x[core_bank]].any()),
        recognized_physical_controls=bool(np.isin(kind,(0,1,2)).all()),
        physical_fixed_cells_excluded=int(owned.sum()) == len(index)-int(((kind>0)|core_bank).sum()))
    # Retain the conservative source buffer. Actual D47 native/group tiling
    # will be measured after all numeric fields are assembled.
    tiles=[]
    for ty in range(b[0],b[1],128):
        for tx in range(b[2],b[3],384):
            box=[ty,min(ty+128,b[1]),tx,min(tx+384,b[3])]
            own=owned[box[0]-b[0]:box[1]-b[0],box[2]-b[2]:box[3]-b[2]]
            tiles.append(dict(id=f'fit_region_{label:03d}_{len(tiles):03d}',bbox=box,
                cells=(box[1]-box[0])*(box[3]-box[2]),source_owned_cells=int(own.sum())))
    parts=[dict(part=i//8+1,tiles=tiles[i:i+8]) for i in range(0,len(tiles),8)]
    checks['complete_buffer_and_owned_counts_scheduled'] = sum(t['cells'] for t in tiles) == owned.size and sum(t['source_owned_cells'] for t in tiles) == int(owned.sum())
    payload=report.parent/'CARRAND_FIT_REGION_SOURCE_PLAN_v4.npz'
    use=np.isfinite(floor)&(kind==0)
    with payload.open('xb') as f:
        np.savez_compressed(f,packed_source_ownership=np.packbits(owned,axis=1,bitorder='little'),
                            native_bbox=np.asarray(b),native_floor_index=index[use],native_floor_m=floor[use])
    dest=report.parent/'CARRAND_FIT_REGION_SOURCE_PLAN_v4.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},inputs=cfg['inputs'],
        initial_region=label,native_bbox=b,buffer_cells=int(owned.size),source_owned_cells=int(owned.sum()),
        excluded_fixed_cells=int((kind>0).sum()),fixed_controls=fixed_rows,finite_reader_floor_cells=int(use.sum()),
        excluded_fixed_inner_bank_cells=int(core_bank.sum()),land_inventory=cfg['inputs']['land_inventory'],land_carry_proof=cfg['inputs']['land_carry_proof'],held_pass_dependencies=held_rows,saddle_preparation_pending=bool(held_rows),source_ownership_stage='after_approved_inner_bank_exclusion_before_D47_held_saddles',actual_prepared_growth_region_verified=False,
        tiles=tiles,parts=parts,payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
        full_driver_prepared=False,terrain_grown=False,
        scope='Complete positive source component and current physical exclusions, with all buffer cells scheduled for bounded numeric source export. Ownership here is the pre-saddle source domain, not final erosion ownership. All held-pass effects remain pending; no unrelated component is made movable. Original D47 preparation, actual group closure, source/geometry/resource proofs and complete erosion remain.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
