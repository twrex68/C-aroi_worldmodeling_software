"""Close northern growth membership after current water/bank exclusions."""
import ast
import gc
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
from inspect_carrand_source_support_v1 import member_crops
from carrand_saral_terrain_reader_v13 import SaralSystemTerrain

PROFILE=PKG/'profiles/carrand_northern_growth_membership_v1.json'


def worker(report):
    cfg=load_json(PROFILE)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    source=read(cfg['inputs']['domain']);proof=read(cfg['inputs']['domain_verified']);fixed=read(cfg['inputs']['fixed']);passes=read(cfg['inputs']['pass_verified'])
    assert all(d['passed'] for d in (source,proof,fixed,passes))
    assert passes['checks']['every_possible_held_pass_effect_outside_24_pixel_target_buffer'] and passes['checks']['held_passes_cannot_join_target_through_4_pixel_group_dilation']
    box=fixed['native_bbox'];assert all(t['source_rectangle_with_24_cell_buffer']==box for t in source['targets'])
    payload=source['payload'];assert file_identity(ROOT/payload['path'])['sha256']==payload['sha256']
    bb=[box[0],box[1],box[2]//8,(box[3]+7)//8];p=member_crops(ROOT/payload['path'],'packed_initial_source_domain',[bb])[0]
    offset=box[2]-bb[2]*8;mask=np.unpackbits(p,axis=1,bitorder='little')[:,offset:offset+box[3]-box[2]].astype(bool);del p
    a=arrays(fixed['payload']);assert len(a['island_native_index'])==0
    idx=a['fixed_native_index'];native_w=source['native_shape'][1];yy=idx//native_w;xx=idx%native_w
    terrain=SaralSystemTerrain(ROOT/cfg['inputs']['terrain']['path']);sample=terrain.sample_native(yy,xx)
    checks=dict(all_fixed_intersections_are_approved_falls_water=bool(np.all((sample['kind']==1)&(sample['feature_id']==5))),
        fixed_water_levels_and_beds_finite=bool(np.isfinite(sample['water_m']).all() and np.isfinite(sample['solid_m']).all()),
        fixed_water_depths_positive=bool(np.all(sample['water_m']>sample['solid_m'])),
        no_native_saral_bank_controls_in_context=fixed['native_bank_controls_in_context']==0,
        no_current_island_source_intersections=fixed['island_source_cells']==0)
    controls={k:sample[k].copy() for k in ('feature_id','water_m','solid_m','depth_m')};del sample,terrain;gc.collect()
    original_at_fixed=mask[yy-box[0],xx-box[2]].copy();mask[yy-box[0],xx-box[2]]=False
    checks['all_fixed_cells_removed_from_initial_source']=bool(original_at_fixed.all())
    # D47's group threshold has finite radius. Evaluate original EDT in strips
    # with complete support, then label the complete rectangle in one call.
    near=np.zeros_like(mask)
    for y in range(0,len(mask),80):
        stop=min(len(mask),y+80);lo=max(0,y-4);hi=min(len(mask),stop+4)
        if mask[lo:hi].any():near[y:stop]=ndi.distance_transform_edt(~mask[lo:hi])[y-lo:stop-lo]<=4
    labels,n=ndi.label(near,np.ones((3,3),bool));del near
    target_ids=[]
    for t in source['targets']:
        y,x=t['seed_native_yx'];target_ids.append(int(labels[y-box[0],x-box[2]]))
    checks['all_three_target_mountains_still_one_group']=len(set(target_ids))==1 and target_ids[0]>0
    target=labels==target_ids[0];del labels
    own=target&mask;ys=np.flatnonzero(target.any(1));xs=np.flatnonzero(target.any(0))
    bbox=[int(ys[0]+box[0]),int(ys[-1]+box[0]+1),int(xs[0]+box[2]),int(xs[-1]+box[2]+1)]
    checks['complete_target_group_closed_inside_context']=not bool(target[0].any() or target[-1].any() or target[:,0].any() or target[:,-1].any())
    checks['new_group_inside_previous_proven_envelope']=all((bbox[i]>=source['targets'][0]['dilated_group_bbox'][i] if i%2==0 else bbox[i]<=source['targets'][0]['dilated_group_bbox'][i]) for i in range(4))
    checks['exact_four_current_water_exclusions']=len(idx)==4 and not bool(mask[yy-box[0],xx-box[2]].any())
    assert all(checks.values()),checks
    dest=report.parent/'CARRAND_NORTHERN_GROWTH_MEMBERSHIP_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,packed_current_source_context=np.packbits(mask,axis=1,bitorder='little'),
        packed_target_dilated_group=np.packbits(target,axis=1,bitorder='little'),packed_target_growth_domain=np.packbits(own,axis=1,bitorder='little'),
        native_bbox=np.asarray(box,np.int32),fixed_native_index=idx,**{'fixed_'+k:v for k,v in controls.items()})
    rows=[dict(native_yx=[int(y),int(x)],water_m=float(water),bed_m=float(bed),depth_m=float(depth))
          for y,x,water,bed,depth in zip(yy,xx,controls['water_m'],controls['solid_m'],controls['depth_m'])]
    out=report.parent/'CARRAND_NORTHERN_GROWTH_MEMBERSHIP_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,native_bbox=box,
        target_lones=sorted(t['lone'] for t in source['targets']),target_dilated_bbox=bbox,
        target_dilated_cells=int(target.sum()),target_growth_cells=int(own.sum()),
        context_growth_cells=int(mask.sum()),fixed_controls=rows,held_pass_preparation_cannot_reach_target=True,
        payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),
        scope='Northern source-domain membership with the approved fixed-water exclusions applied, and the unchanged held-pass exclusion proof. Source sign/membership and fixed geometry close this target growth group; complete numerical source/pre-growth fields, full fitting support, boundary references and actual terrain evolution still remain. Four physical water/bed controls are preserved for the eventual source assembler; this receipt does not pretend that assembler has run.'))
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
