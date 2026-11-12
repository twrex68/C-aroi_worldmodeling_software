"""Registered complete-branch and context census, not target composition.
REUSE CHECK: S27 complete_source_features, E7 routing-only fill and the
6 November source_route_inventory context recipe. New input registration
preserves each accepted height and mask; different CRSs remain separate.
"""
from pathlib import Path
import argparse,hashlib,json,sys,traceback,time,os
import numpy as np
from scipy import ndimage
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--cache',type=Path,required=True);args=ap.parse_args();O=args.out;O.mkdir();started=time.monotonic();args.cache.mkdir(parents=True);os.environ['NUMBA_CACHE_DIR']=str(args.cache)
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
import cearoi_erosion_v7 as E
import l3_source_support_v27 as S
apath=B/'a1_selection_confirmation_20261112/out/APPROVAL.json';approval=read(apath);registration=B/'a1_selection_register_20261112/out/MANIFEST.json';registered=read(registration);assert registered['approval_sha256']==sha(apath);groups=registered['groups'];rows=[]
result=dict(status='REGISTERED_SOURCE_CONTEXT_CENSUS_RUNNING',approval_sha256=sha(apath),registration_sha256=sha(registration),groups=rows,layouts=0,terrain_attempts=0,source_height_changes=0,producer_sha256=sha(Path(S.__file__)),routing_engine_sha256=sha(Path(E.__file__)))
def save():(O/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
for gi,g in enumerate(groups):
    assert sha(R/g['payload'])==g['sha256'];shape=tuple(g['shape']);left,top=g['transform'][2],g['transform'][5];offsets=g['frames']
    with np.load(R/g['payload']) as f:z=f['height_m'];valid=f['valid'];eligible=f['eligible'];custody=f['custody']
    safe=ndimage.binary_erosion(eligible,np.ones((5,5),bool));boundary=~valid;boundary[[0,-1]]=True;boundary[:,[0,-1]]=True
    route_input=np.where(valid,z,float(z[valid].min())-1).astype(float);filled=E.fill_epsilon(route_input,boundary,1e-4,np.hypot(E.D8_DY,E.D8_DX),False).reshape(shape)
    metric={k:np.full(shape,value,np.float32) for k,value in dict(gyy=.025,gxy=0.,gyx=0.,gxx=.025).items()}
    labels,graph,features=S.complete_source_features(filled,valid,eligible,metric,np.full(shape,.000625),.09)
    bad=np.bincount(labels.ravel(),weights=(~safe).ravel(),minlength=int(labels.max())+1);integ=np.pad(eligible.astype(np.int64),1)[:-1,:-1].cumsum(0).cumsum(1)
    strict=[];observed=[];boundary_rejected=unsupported_core=0
    for feature in features['features']:
        y0,y1,x0,x1=feature['bbox_yxyx'];ry,rx=feature['receiver_yx'];a,b,c,d=min(y0,ry)-48,max(y1,ry+1)+48,min(x0,rx)-48,max(x1,rx+1)+48
        if min(a,c)<0 or b>shape[0] or d>shape[1]:boundary_rejected+=1;continue
        if bad[feature['label']]:unsupported_core+=1;continue
        item=dict(label=feature['label'],bbox_yxyx=[a,b,c,d],branch_bbox_yxyx=feature['bbox_yxyx'],branch_area_km2=feature['area_km2'],outlet_yx=feature['outlet_yx'],receiver_yx=feature['receiver_yx'],core_cells=feature['cells'])
        observed.append(item)
        if int(integ[b,d]-integ[a,d]-integ[b,c]+integ[a,c])==(b-a)*(d-c):strict.append(item)
    def union(contexts):
        delta=np.zeros((shape[0]+1,shape[1]+1),np.int32)
        for item in contexts:
            a,b,c,d=item['bbox_yxyx'];delta[a,c]+=1;delta[b,c]-=1;delta[a,d]-=1;delta[b,d]+=1
        return (delta.cumsum(0).cumsum(1)[:-1,:-1]>0)&safe
    strict_union=union(strict);observed_union=union(observed);path=O/f'group_{gi:02d}.npz'
    np.savez_compressed(path,eligible=eligible,valid=valid,custody=custody,labels=labels,receivers=graph['receivers'],routing_height_m=filled,strict_union=strict_union,observed_union=observed_union)
    depth=(filled-z)[eligible];row=dict(source_id=g['source_id'],group_index=gi,crs_wkt=g['crs_wkt'],shape=list(shape),transform=[25,0,left,0,-25,top],frames=offsets,payload=str(path.relative_to(R)),sha256=sha(path),admitted_km2=int(eligible.sum())/1600,safe_centre_km2=int(safe.sum())/1600,complete_branch_count=len(features['features']),complete_branch_km2=int((labels>0).sum())/1600,core_unsupported_count=unsupported_core,context_outside_frame_count=boundary_rejected,strict_contexts=strict,observed_context_candidates=observed,strict_context_count=len(strict),strict_union_safe_km2=int(strict_union.sum())/1600,observed_context_candidate_count=len(observed),observed_union_safe_km2=int(observed_union.sum())/1600,routing_only_raise_percentiles_m=np.percentile(depth,[50,95,100]).tolist(),raw_source_unchanged=True)
    rows.append(row);save();print(json.dumps(dict(source=g['source_id'],group=gi,strict=len(strict),observed=len(observed),strict_safe_km2=row['strict_union_safe_km2'],observed_safe_km2=row['observed_union_safe_km2'],seconds=time.monotonic()-started)),flush=True)
    del z,valid,eligible,custody,safe,filled,metric,labels,graph,features,integ,route_input,strict_union,observed_union
result.update(status='REGISTERED_CONTEXT_CENSUS_NOT_TARGET_ARRANGEMENT',distinct_sources=len({r['source_id'] for r in rows}),registered_groups=len(rows),admitted_km2=sum(r['admitted_km2'] for r in rows),strict_context_union_safe_km2=sum(r['strict_union_safe_km2'] for r in rows),observed_context_union_safe_km2=sum(r['observed_union_safe_km2'] for r in rows),seconds=time.monotonic()-started,limitations=['Routing-conditioned surfaces organize diagnostic trees only; sampled GIS heights remain unchanged.','0.09 km2 tree threshold and 48-cell context reproduce the existing inventory, not a new eligibility law.','Observed-context candidate census allows excluded context cells to stay unavailable, but this relaxation is not yet implemented or production-qualified.','Shared source context is unioned once; complete tree identity alone does not enforce physical nonreuse in placement.','Separate CRS groups for one source do not increase the distinct-example count.'])
assert abs(result['admitted_km2']-8133.145625)<1e-9;save()
