"""Complete missing stamp-bed lift in the existing verified source importer.

REUSE CHECK: searched code inventory, source-support v9/v13, Stage C v34,
native source reader v2 and the saved bed audit. v13 owns bounded-RAM import;
the native reader owns the inherited rise equation. Extend that importer,
replaying the equation only on complete, preparation-trace-bound stamps.
Derivation and limitations: LP_BED_RISE_QUALIFICATION_RESULT_2026-10-29.md.
"""
import hashlib
import os
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / 'l3_source_support_v13.py'
TARGET = HERE / 'l3_source_support_v14.py'
EXPECTED = '26e241cd03012896c4f25c018f4d246fb3909a4227c9b2b45ace0eaa0d39aa68'

APPEND = r'''


def prepare_stamp_bed_completion(reader, contract, partition, legacy_reference, config):
    """Replay S(x) and complete its omitted interior, in metres before growth.

    Eligibility comes from the real driver's raised-bed preparation trace.
    The original 10-km band is unchanged. Outside it recorded A(x) must be
    zero; delta=S-A. Equal increments move starts and local constraints.
    The donor search and Gaussian support must be provably complete. No
    range-wide inference, cap interpretation, or bank/water edit is allowed.
    """
    from scipy import ndimage as nd
    root = Path(config['project_root'])
    def checked(ref):
        p = (root / ref['path']).resolve()
        if not p.is_relative_to(root) or _identity(p) != ref['sha256']:
            raise ValueError('Bed-completion input identity: ' + str(p))
        return p
    trace = json.loads(checked(config['trace']).read_text(encoding='utf-8'))
    plan = json.loads(checked(config['native_plan']).read_text(encoding='utf-8'))
    geometry = json.loads(checked(config['source_geometry']).read_text(encoding='utf-8'))
    if (trace['status'] != 'READ_ONLY_PREPARATION_TRACE_NO_GROWTH_NO_ADOPTION'
            or trace['driver_sha256'] != config['trace_driver']['sha256']):
        raise ValueError('Unqualified preparation trace')
    checked(config['trace_driver']); checked(config['source_field'])
    if config['rollout'] != contract['rollout']:
        raise ValueError('Bed-completion rollout differs from native source')
    dy, dx = float(geometry['dy_km']), float(geometry['dx_km'])
    sigma = 5. / ((dy + dx) / 2.)
    support = int(4 * sigma + .5)
    shape = tuple(contract['native_shape_yx'])
    labels, count = nd.label(partition['cls'] == 5, np.ones((3, 3), bool))
    objects = nd.find_objects(labels)
    groups = {t: g['group_number'] for g in plan['groups'] for t in g['tile_ids']}
    keys = list(dict.fromkeys(('legacy_cls', 'legacy_reference_m', 'legacy_lake_id',
        'z_start', 'ceiling', 'lone_target', 'upl_type', 'u_shape',
        'carrand_feature_shift_m', 'saral_native_land_shift_m',
        'stamp_base_applied_rise_m', 'stamp_base_nominal_rise_m', 'lone_stamp_label',
        'driver_protect', 'saral_design_fixed', 'saral_fixed_bank',
        'saral_native_bank_active', 'carrand_selected_water', 'carrand_reference_m', 'cls')))
    indices, increments, rows, sources = [], [], [], {}
    ids = [int(r['lone']) for r in trace['rows']]
    if len(ids) != len(set(ids)) or not ids:
        raise ValueError('Duplicate or empty bed eligibility')
    for row in trace['rows']:
        ident = int(row['lone']); sl = objects[ident - 1]
        mask0 = labels[sl] == ident
        full_count = int(mask0.sum())
        cy, cx = map(int, row['source_yx'])
        if labels[cy,cx] != ident:
            raise ValueError('Preparation source core registration changed')
        for pad in (100, 200):
            box = (max(0, sl[0].start-pad), min(shape[0], sl[0].stop+pad),
                   max(0, sl[1].start-pad), min(shape[1], sl[1].stop+pad))
            h, w = box[1]-box[0], box[3]-box[2]
            if h*w > 1500000:
                raise ValueError('Bed-completion context exceeds qualification budget')
            q = {}; covered = np.zeros((h,w), bool)
            for item in plan['tiles']:
                a,b,c,d = item['bbox']
                y0,y1,x0,x1 = max(a,box[0]),min(b,box[1]),max(c,box[2]),min(d,box[3])
                if y0>=y1 or x0>=x1: continue
                native,bounds = reader.read(groups[item['id']], item['id'], keys)
                if list(bounds) != item['bbox']: raise ValueError('Native plan registration')
                src = np.s_[y0-a:y1-a,x0-c:x1-c]
                dst = np.s_[y0-box[0]:y1-box[0],x0-box[2]:x1-box[2]]
                if covered[dst].any(): raise ValueError('Overlapping context ownership')
                covered[dst] = True
                for k,v in native.items():
                    if k not in q: q[k] = np.empty((h,w), v.dtype)
                    q[k][dst] = v[src]
                ref = reader._group_cache[groups[item['id']]][item['id']]['payload']
                sources[ref['path']] = ref
            if not covered.all(): raise ValueError('Incomplete verified context')
            iy,ix = cy-box[0],cx-box[2]
            mask = q['lone_stamp_label'] == q['lone_stamp_label'][iy,ix]
            if (mask.sum()!=full_count or mask[[0,-1],:].any() or mask[:,[0,-1]].any()
                    or not np.array_equal(mask, labels[box[0]:box[1],box[2]:box[3]]==ident)):
                raise ValueError('Incomplete or changed source stamp')
            cls = q['legacy_cls']; stamp = np.isin(cls,(4,5))
            donors = (q['upl_type']!=0)&~stamp&~np.isin(cls,(0,1,2))&(q['legacy_lake_id']==0)
            if not donors.any(): raise ValueError('Missing donor support')
            dist,(ny,nx) = nd.distance_transform_edt(~donors,sampling=(dy,dx),return_indices=True)
            yy,xx = np.indices((h,w))
            omitted = np.minimum.reduce(((yy+1)*dy,(h-yy)*dy,(xx+1)*dx,(w-xx)*dx))
            needed = nd.maximum_filter(mask,size=2*support+1,mode='constant')
            clearance = float((omitted-dist)[needed].min())
            if clearance>0: break
        if clearance<=0: raise ValueError('Incomplete donor/Gaussian support')
        active = mask&~q['driver_protect']&(q['u_shape']>0)&(q['cls']==5)
        if active.sum()!=row['px']: raise ValueError('Preparation active footprint changed')
        peak = np.unravel_index(np.argmax(np.where(active,q['carrand_reference_m'],-np.inf)),mask.shape)
        if peak != (iy,ix): raise ValueError('Native source core differs from preparation trace')
        original = q['ceiling']-q['carrand_feature_shift_m']-q['saral_native_land_shift_m']
        rise = np.where(donors,np.maximum(original-q['legacy_reference_m'],0),0)
        smooth = nd.gaussian_filter(rise[ny,nx],sigma)
        replay = np.where(stamp&(dist<=10),smooth,0)
        error = float(np.abs(replay-q['stamp_base_nominal_rise_m'])[mask].max())
        if error>=.001: raise ValueError('Inherited source rise replay mismatch')
        if not (mask&(q['stamp_base_applied_rise_m']>0)).any():
            raise ValueError('Driver bed eligibility lacks inherited source lift')
        writable = active&~q['saral_design_fixed']
        far = writable&(dist>10)
        if np.any(np.abs(q['stamp_base_applied_rise_m'][far])>.001):
            raise ValueError('Interior lift already applied')
        delta = np.where(far, np.maximum(smooth-q['stamp_base_applied_rise_m'],0), 0)
        changed = delta>0
        held = (q['saral_fixed_bank']|q['saral_native_bank_active']|
                q['carrand_selected_water']|np.isin(q['cls'],(0,1,2))|(q['u_shape']<=0))
        if np.any(changed&held): raise ValueError('Bed completion touches water/bank/held domain')
        if np.any((q['ceiling']+delta)[changed]>8424.):
            raise ValueError('Planetary cap requires interpretation')
        if not np.isfinite(delta).all(): raise ValueError('Nonfinite bed completion')
        gy,gx = np.nonzero(changed)
        indices.append((gy+box[0])*shape[1]+gx+box[2]); increments.append(delta[changed])
        rows.append(dict(lone=ident,source_yx=[cy,cx],footprint_cells=int(mask.sum()),
            active_footprint_cells=int(active.sum()),changed_cells=int(changed.sum()),donor_clearance_km=clearance,
            replay_error_m=error,core_added_rise_m=float(delta[iy,ix]),
            core_target_before_m=float(q['lone_target'][iy,ix]),
            core_target_after_m=float(q['lone_target'][iy,ix]+delta[iy,ix])))
    index = np.concatenate(indices); delta = np.concatenate(increments)
    order = np.argsort(index); index,delta=index[order],delta[order]
    if len(index)>1 and np.any(np.diff(index)<=0): raise ValueError('Duplicate changed cells')
    return dict(index=index,delta=delta,shape=shape,report=dict(
        schema='stamp-bed-completion-v1',config=config,rows=rows,
        changed_cells=len(index),source_tiles=list(sources.values()),
        source_metric_km=[dy,dx],raw_native_source_retained=True,
        effective_fields=('z_start','ceiling','lone_target'),
        terrain_complete=False,range_fields_changed=False))


def apply_stamp_bed_completion(tile, box, completion):
    """Apply sparse, qualified increments inside the existing tile import."""
    if completion is None: return tile
    y0,y1,x0,x1 = box; width = completion['shape'][1]
    index = completion['index']; lo,hi=np.searchsorted(index,[y0*width,y1*width])
    selected=index[lo:hi]; xs=selected%width; keep=(xs>=x0)&(xs<x1)
    ys=selected[keep]//width-y0; xs=xs[keep]-x0
    delta=np.zeros((y1-y0,x1-x0),np.float64)
    delta[ys,xs]=completion['delta'][lo:hi][keep]
    out=tile.copy()
    for key in ('z_start','ceiling','lone_target'):
        out[key]=tile[key].copy()
        out[key][ys,xs] += delta[ys,xs]
        if not np.allclose(out[key][ys,xs]-tile[key][ys,xs],delta[ys,xs],rtol=0,atol=1e-9):
            raise ValueError('Unequal start/constraint lift after dtype conversion')
    out['source_stamp_bed_completion_m']=delta
    return out
'''

def main():
    raw=SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=EXPECTED: raise SystemExit('Parent hash mismatch')
    body=raw.decode().replace('\r\n','\n')
    old='                                   work_dir, output_npz):'
    assert body.count(old)==1
    body=body.replace(old,'                                   work_dir, output_npz, bed_completion=None):',1)
    old="    work_dir, output_npz = Path(work_dir), Path(output_npz)"
    assert body.count(old)==1
    body=body.replace(old,"    completion = (prepare_stamp_bed_completion(reader, contract, partition, legacy_reference, bed_completion)\n                  if bed_completion is not None else None)\n"+old,1)
    old='                                                 native, priority)'
    assert body.count(old)==1
    body=body.replace(old,old+'\n            tile = apply_stamp_bed_completion(tile, box, completion)',1)
    old="    return dict(schema='verified-native-stage-c-import-v1', tiles=count, cells=int(coverage.sum()),"
    assert body.count(old)==1
    body=body.replace(old,old+"\n                **({'bed_completion': completion['report']} if completion is not None else {}),",1)
    body='# REUSE CHECK: v14 extends v13 verified import with optional missing-bed lift; see parent-pinned patcher.\n'+body+APPEND
    if TARGET.exists():
        if TARGET.read_text(encoding='utf-8')!=body:
            previous=HERE/'_scratch/bed_repair_draft_20261029_q3'/TARGET.name
            assert previous.read_bytes()==TARGET.read_bytes(), 'Changed draft not preserved'
            with TARGET.open('w',encoding='utf-8',newline='\n') as f:
                f.write(body);f.flush();os.fsync(f.fileno())
    else:
        with TARGET.open('x',encoding='utf-8',newline='\n') as f:
            f.write(body);f.flush();os.fsync(f.fileno())

if __name__=='__main__': main()
