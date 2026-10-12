"""Evaluate current approved fixed controls on the complete northern source area."""
import ast
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
from inspect_carrand_source_support_v1 import member_crops
from carrand_saral_terrain_reader_v13 import SaralSystemTerrain

PROFILE=PKG/'profiles/carrand_northern_fixed_support_v1.json'


def worker(report):
    cfg=load_json(PROFILE)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    source=read(cfg['inputs']['domain']);assert source['passed'] and read(cfg['inputs']['domain_verified'])['passed']
    box=source['targets'][0]['source_rectangle_with_24_cell_buffer'];h,w=source['native_shape'];payload=source['payload']
    assert file_identity(ROOT/payload['path'])['sha256']==payload['sha256']
    bb=[box[0],box[1],box[2]//8,(box[3]+7)//8]
    packed=member_crops(ROOT/payload['path'],'packed_initial_source_domain',[bb])[0]
    offset=box[2]-bb[2]*8;mask=np.unpackbits(packed,axis=1,bitorder='little')[:,offset:offset+box[3]-box[2]].astype(bool);del packed
    terrain=SaralSystemTerrain(ROOT/cfg['inputs']['terrain']['path'])
    # Match the actual designed-source predicate: an analytic bank core is
    # fixed only where the approved native bank controls also exist.
    banks=arrays(read(cfg['inputs']['native_banks'])['payload']);bank_index=np.sort(banks['native_yx'][:,0].astype(np.int64)*w+banks['native_yx'][:,1]);del banks
    bank_in_context=bank_index[(bank_index>=box[0]*w)&(bank_index<box[1]*w)]
    bank_in_context=bank_in_context[(bank_in_context%w>=box[2])&(bank_in_context%w<box[3])]
    total=wet_count=bank_count=island_count=0;fixed_ids=[];island_ids=[];feature_counts={};finite=True
    for y0 in range(0,len(mask),32):
        yy,xx=np.nonzero(mask[y0:y0+32]);yy=yy+y0+box[0];xx=xx+box[2]
        for start in range(0,len(yy),1024):
            y=yy[start:start+1024];x=xx[start:start+1024];ids=y.astype(np.int64)*w+x;out=terrain.sample_native(y,x)
            wet=out['kind']==1;island=out['kind']==2
            loc=np.searchsorted(bank_index,ids);registered=loc<len(bank_index);registered[registered]&=bank_index[loc[registered]]==ids[registered]
            bank=out['bank_core']&registered&~wet;fixed=wet|bank
            total+=len(ids);wet_count+=int(wet.sum());bank_count+=int(bank.sum());island_count+=int(island.sum())
            if fixed.any():fixed_ids.append(ids[fixed])
            if island.any():island_ids.append(ids[island])
            finite &= bool(np.isfinite(out['water_m'][wet]).all() and np.isfinite(out['solid_m'][wet|island]).all())
            values,counts=np.unique(out['feature_id'][wet],return_counts=True)
            for value,count in zip(values,counts):feature_counts[str(int(value))]=feature_counts.get(str(int(value)),0)+int(count)
    fixed=np.concatenate(fixed_ids) if fixed_ids else np.empty(0,np.int64)
    islands=np.concatenate(island_ids) if island_ids else np.empty(0,np.int64)
    checks=dict(every_initial_source_cell_in_complete_context_sampled=total==int(mask.sum()),
        fixed_native_indices_unique=bool(np.all(np.diff(fixed)>0)),current_wet_or_island_heights_finite=finite,
        approved_native_bank_control_matches_manifest=terrain.record['inputs']['native_bank_control']==cfg['inputs']['native_banks'])
    assert all(checks.values()),checks
    dest=report.parent/'CARRAND_NORTHERN_FIXED_SUPPORT_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,fixed_native_index=fixed,island_native_index=islands,native_bbox=np.asarray(box,np.int32))
    out=report.parent/'CARRAND_NORTHERN_FIXED_SUPPORT_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,native_bbox=box,queried_source_cells=total,
        current_wet_source_cells=wet_count,fixed_bank_source_cells=bank_count,island_source_cells=island_count,
        native_bank_controls_in_context=len(bank_in_context),water_features=feature_counts,
        initial_source_domain_unchanged_by_current_fixed_controls=len(fixed)==0 and len(islands)==0,
        payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),
        scope='Current approved reader at every initial source cell within the full northern connected-group rectangle plus 24-cell buffer. Uses the actual wet-or-registered-inner-bank fixed predicate. This records intersections; an empty result proves these fixed controls cannot shrink this northern source group. It does not rebuild numeric terrain fields or certify later fitting operations.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    roots=(Path(__file__).parent,ROOT/'v3_new_world/modeling/scripts');seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=next((r/(name.split('.')[0]+'.py') for r in roots if (r/(name.split('.')[0]+'.py')).exists()),None)
                if child is not None and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
