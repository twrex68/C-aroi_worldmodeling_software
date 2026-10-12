"""Independent group reconstruction and direct approved northern-water values."""
import ast
import gc
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
from inspect_carrand_source_support_v1 import member_crops
from carrand_water_terrain_reader_v1 import WaterTerrain

PROFILE=PKG/'profiles/carrand_northern_growth_membership_verified_v1.json'


def worker(report):
    cfg=load_json(PROFILE)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    rec=read(cfg['inputs']['candidate']);a=arrays(rec['payload']);source=read(rec['inputs']['domain']);fixed=read(rec['inputs']['fixed'])
    assert rec['passed'] and fixed['passed'];box=rec['native_bbox'];width=box[3]-box[2]
    f=arrays(fixed['payload']);idx=a['fixed_native_index'];checks=dict(exact_saved_fixed_intersections=np.array_equal(idx,f['fixed_native_index']))
    native_w=source['native_shape'][1];yy=idx//native_w;xx=idx%native_w
    manifest=read(rec['inputs']['terrain']);water=WaterTerrain(ROOT/manifest['inputs']['water_terrain']['path']);falls=water.falls
    iy=yy-falls.levels['native_origin_yx'][0];ix=xx-falls.levels['native_origin_yx'][1]
    checks['every_intersection_in_approved_open_water_patch']=bool(falls.original_wet[iy,ix].all())
    # These four lie in the northern field. Verify directly from the approved
    # native level/depth arrays, independently of the composite reader's output.
    expected_water=falls.levels['water_surface_m'][iy,ix];expected_depth=falls.depths['middle_depth_m'][iy,ix]
    checks['water_levels_direct_from_approved_northern_array']=np.array_equal(expected_water,a['fixed_water_m'])
    checks['beds_direct_from_approved_northern_depth_array']=np.array_equal(expected_water-expected_depth,a['fixed_solid_m'])
    checks['water_depth_representation_consistent']=np.array_equal(a['fixed_water_m']-a['fixed_solid_m'],a['fixed_depth_m'])
    del water,falls;gc.collect()
    payload=source['payload'];assert file_identity(ROOT/payload['path'])['sha256']==payload['sha256']
    bb=[box[0],box[1],box[2]//8,(box[3]+7)//8];p=member_crops(ROOT/payload['path'],'packed_initial_source_domain',[bb])[0]
    offset=box[2]-bb[2]*8;mask=np.unpackbits(p,axis=1,bitorder='little')[:,offset:offset+width].astype(bool);del p
    mask[yy-box[0],xx-box[2]]=False
    actual=np.unpackbits(a['packed_current_source_context'],axis=1,count=width,bitorder='little').astype(bool)
    checks['every_current_context_bit_is_initial_minus_exact_fixed_cells']=np.array_equal(mask,actual)
    del actual
    near=np.zeros_like(mask)
    # Exact integer Euclidean disk, composed as independent horizontal interval
    # dilations. The producer uses the original floating distance transform.
    for dy in range(-4,5):
        radius=int(np.sqrt(16-dy*dy));line=ndi.maximum_filter1d(mask,size=2*radius+1,axis=1,mode='constant',cval=0)
        if dy<0:near[:dy]|=line[-dy:]
        elif dy>0:near[dy:]|=line[:-dy]
        else:near|=line
    del line
    labels,n=ndi.label(near,np.ones((3,3),bool));del near
    y,x=source['targets'][0]['seed_native_yx'];ident=int(labels[y-box[0],x-box[2]]);target=labels==ident;del labels
    own=target&mask
    checks['every_dilated_target_group_bit_independently_exact']=np.array_equal(target,np.unpackbits(a['packed_target_dilated_group'],axis=1,count=width,bitorder='little'))
    checks['every_target_growth_bit_independently_exact']=np.array_equal(own,np.unpackbits(a['packed_target_growth_domain'],axis=1,count=width,bitorder='little'))
    checks['target_group_and_context_totals_exact']=int(target.sum())==rec['target_dilated_cells'] and int(own.sum())==rec['target_growth_cells'] and int(mask.sum())==rec['context_growth_cells']
    checks['all_fixed_water_cells_outside_growth_domain']=not bool(own[yy-box[0],xx-box[2]].any())
    checks['target_has_no_contact_with_context_edge']=not bool(target[0].any() or target[-1].any() or target[:,0].any() or target[:,-1].any())
    assert all(checks.values()),checks
    out=report.parent/'CARRAND_NORTHERN_GROWTH_MEMBERSHIP_VERIFIED_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,target_growth_cells=int(own.sum()),target_dilated_cells=int(target.sum()),
        fixed_native_yx=np.column_stack((yy,xx)).tolist(),fixed_water_range_m=[float(expected_water.min()),float(expected_water.max())],
        scope='All saved northern membership bits checked by independent integer-disk reconstruction. Four fixed water values and beds read directly from the approved northern arrays and original wet patch. Numeric source/pre-growth construction and real growth/fitting remain; this proves membership and control dependencies only.'))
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
