"""Locate unsupported legacy-water context cells against approved source masks."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v4 import bound
from inspect_carrand_source_support_v1 import member_crops
from carrand_registered_datum_v1 import registered
from carrand_saral_terrain_reader_v13 import SaralSystemTerrain


def legacy_bound(ref):
    path=ROOT/ref['path'];actual=file_identity(path)
    assert actual['sha256']==ref['sha256']
    if 'bytes' in ref:assert actual['bytes']==ref['bytes']
    return path


def worker(report,profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    plan=load_json(bound(cfg['inputs']['plan']));base=load_json(bound(cfg['inputs']['background_profile']))
    binding=load_json(bound(base['inputs']['source_binding']));ledger=load_json(bound(base['inputs']['identities']))
    mask_profile=load_json(bound(cfg['inputs']['individual_mask_profile']));mb=mask_profile['crop_bbox_y0_y1_x0_x1']
    with np.load(legacy_bound(ledger['inputs']['mask']),allow_pickle=False) as z:mask=z['water_feature_id']
    boxes=[r['bbox'] for r in plan['tiles']]
    legacy=member_crops(legacy_bound(binding['inputs']['partition']),'lake_id',boxes)
    terrain=SaralSystemTerrain(bound(cfg['inputs']['terrain']));falls=terrain.base.falls
    replaced=sorted({r['legacy_lake_id'] for row in ledger['named_lakes'] for r in row['source_legacy_ids']})
    gathered={k:[] for k in ('native_y','native_x','legacy_lake_id','current_kind','current_feature','approved_mask_code','northern_water_m','northern_depth_m','original_wet','roundtrip_y_error','roundtrip_x_error')}
    counts=[]
    for tile,b,old in zip(plan['tiles'],boxes,legacy):
        iy,ix=np.nonzero(np.isin(old,replaced));y=iy+b[0];x=ix+b[2]
        kinds=[];features=[]
        for k in range(0,len(y),1024):
            value=terrain.sample_native(y[k:k+1024],x[k:k+1024]);kinds.append(value['kind']);features.append(value['feature_id'])
        if not len(y):counts.append(dict(tile=tile['id'],replaced_cells=0,unsupported_cells=0));continue
        kind=np.concatenate(kinds);feature=np.concatenate(features);bad=(kind!=1)&(kind!=2)
        counts.append(dict(tile=tile['id'],bbox=b,replaced_cells=len(y),unsupported_cells=int(bad.sum())))
        if not bad.any():continue
        yy,xx=y[bad],x[bad];cy,cx=iy[bad],ix[bad]
        north=registered(falls.levels['water_surface_m'],falls.levels['native_origin_yx'],b,np.nan)
        depth=registered(falls.depths['middle_depth_m'],falls.levels['native_origin_yx'],b,np.nan)
        wet=registered(falls.original_wet,falls.levels['native_origin_yx'],b,False)
        codes=registered(mask,[mb[0],mb[2]],b,0)
        en=terrain.base.native_to_en(yy,xx);ry,rx=falls._native(*en)
        values=dict(native_y=yy,native_x=xx,legacy_lake_id=old[cy,cx],current_kind=kind[bad],current_feature=feature[bad],approved_mask_code=codes[cy,cx],
                    northern_water_m=north[cy,cx],northern_depth_m=depth[cy,cx],original_wet=wet[cy,cx],roundtrip_y_error=ry-yy,roundtrip_x_error=rx-xx)
        for key,value in values.items():gathered[key].append(value)
    arrays={k:np.concatenate(v) if v else np.empty(0,np.float64) for k,v in gathered.items()}
    n=len(arrays['native_y']);assert n==sum(r['unsupported_cells'] for r in counts)
    payload=report.parent/'CARRAND_CONTEXT_LAKE_GAPS_v2.npz'
    with payload.open('xb') as z:np.savez_compressed(z,**arrays)
    def histogram(v):return {str(int(k)):int(c) for k,c in zip(*np.unique(v,return_counts=True))}
    examples=[{k:(float(v[i]) if np.isfinite(v[i]) else None) if v.dtype.kind=='f' else int(v[i]) for k,v in arrays.items()} for i in np.linspace(0,n-1,min(12,n),dtype=int)]
    bbox=[int(arrays['native_y'].min()),int(arrays['native_y'].max()+1),int(arrays['native_x'].min()),int(arrays['native_x'].max()+1)] if n else None
    doc=report.parent/'CARRAND_CONTEXT_LAKE_GAPS_v2.json'
    write_new_json(doc,dict(passed=True,inputs=cfg['inputs'],checks=dict(all_context_tiles_inspected=len(counts)==len(plan['tiles']),unsupported_count_exact=True,no_source_modified=True),
        tiles=counts,unsupported_cells=n,unsupported_bbox=bbox,legacy_counts=histogram(arrays['legacy_lake_id']),approved_mask_counts=histogram(arrays['approved_mask_code']),
        original_wet_cells=int(arrays['original_wet'].sum()),finite_northern_surface=int(np.isfinite(arrays['northern_water_m']).sum()),finite_northern_depth=int(np.isfinite(arrays['northern_depth_m']).sum()),
        max_roundtrip_error_cells=float(max(np.abs(arrays['roundtrip_y_error']).max(),np.abs(arrays['roundtrip_x_error']).max())) if n else 0,
        examples=examples,payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),repaired=False,
        scope='Every outer-context cell belonging to a replaced legacy lake checked against current physical sampling, approved individual masks and original northern wet/surface/depth fields. All unsupported coordinates retained; no lake ID, geometry, height or guard changed.'))
    write_new_json(report,dict(passed=True,control=dict(path=doc.relative_to(ROOT).as_posix(),**file_identity(doc))))
