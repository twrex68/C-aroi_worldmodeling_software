"""Independently trace and measure every accepted whole watershed and any adjoining seam."""
import argparse,json,os,traceback
from pathlib import Path
import numpy as np
from scipy import ndimage
from cearoi_metric_v1 import KM_PER_DEG
from cearoi_native_geom_v1 import NativeTransform
from world_model.checkpoint import CheckpointStore
from world_model.district_carver import LEVEL_PLAIN_PROFILE,LEVEL_PLAIN_PROFILE_SHA256
from world_model.district_descriptors_v5 import generated_metric_summary
from world_model.lp_district_window import INPUTS,grid_window
from world_model.lp_level_plain_bindings import AcceptedPlains
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]


def check_item(row,source,root,tr,scalar):
    j=ROOT/row['journal']
    cp=j/'commit-000001.json'
    assert file_identity(cp)==row['commit']
    commit=load_json(cp)
    assert CheckpointStore(j,commit['signature'],max_blob_bytes=6500000,max_entries=1).recover()==[commit]
    blob=j/commit['blob']['path']
    assert file_identity(blob)['sha256']==row['blob']['sha256']
    native=HERE/'census_r2/out'/source['packet']
    checked_sha(native,source['identity']['sha256'])
    with np.load(native) as na:
        coords=na['native_yx'].astype(np.int32)
        area=float(np.sum(na['area_km2']))
    with np.load(blob) as a:
        field={k:a[k] for k in a.files}
    z=field['land_height_m'];stage=field['water_surface_m'];collar=field['divide_collar_m']
    dry=np.isfinite(z);wet=np.isfinite(stage)
    assert np.all((~dry)|~wet) and np.all(stage[wet]==0)
    full=np.where(dry,z,np.where(wet,stage,collar))
    yy=field['native_y'].astype(np.int32);xx=field['native_x'].astype(np.int32)
    box=list(map(int,[yy.min(),xx.min(),yy.max()+1,xx.max()+1]))
    declared.require_inside('lp',box,root=root)
    cls=grid_window(root/INPUTS['partition'][0],'cls',box)[yy-box[0],xx-box[1]]
    eligible=AcceptedPlains().window(box)[0]['accepted_level_plain'][yy-box[0],xx-box[1]]
    assert np.all(eligible[dry]) and np.all(cls[dry]==12) and np.all(cls[wet]==0)
    native_ids,cnt=np.unique((yy*8192+xx)[dry],return_counts=True)
    assert np.array_equal(native_ids,np.sort(coords[:,0]*8192+coords[:,1]))
    assert np.all(cnt==45*28) and row['fine_cells']==int(dry.sum())
    # Every subcell lies within its signed native ownership and tiles each native cell exactly.
    lat,lon=field['latitude'],field['longitude']
    north,south=tr.latlon(yy-.5,xx)[0],tr.latlon(yy+.5,xx)[0]
    west,east=tr.latlon(yy,xx-.5)[1],tr.latlon(yy,xx+.5)[1]
    assert np.all((lat[:,None]<north)&(lat[:,None]>south)&(lon[None,:]>west)&(lon[None,:]<east))
    pitch=np.diff(lon).mean()*np.cos(np.radians(lat))*1000*KM_PER_DEG
    dy=float(-np.diff(lat).mean()*1000*KM_PER_DEG)
    fine_area=float(np.sum(dry*pitch[:,None])*dy/1.e6)
    assert abs(area-fine_area)/area<3.e-6
    # Compute raw local slopes on the complete two-cell exterior. An external dry source
    # is allowed to choose its real outward receiver, making plume closure testable.
    h,w=z.shape
    ids=np.arange(z.size,dtype=np.int32).reshape(z.shape)
    edges=np.pad(full,1,constant_values=np.nan)
    directed=np.full(z.shape,-1,np.int32)
    best=np.zeros(z.shape)
    for v,u in [(-1,0),(0,-1),(0,1),(1,0),(-1,-1),(-1,1),(1,-1),(1,1)]:
        d=(full-edges[1+v:h+1+v,1+u:w+1+u])/np.hypot(dy*v,pitch[:,None]*u)
        chosen=np.isfinite(full)&(cls!=0)&(d>best)
        best[chosen]=d[chosen]
        directed[chosen]=ids[chosen]+v*w+u
    assert np.array_equal(directed[dry],field['receiver'][dry])
    assert np.all(directed[dry]>=0) and np.all(full.ravel()[directed[dry]]<z[dry])
    ext=ndimage.binary_dilation(dry,np.ones((3,3)))&~dry&np.isfinite(full)&(cls!=0)
    valid_ext=directed[ext]>=0
    assert not np.any(dry.ravel()[directed[ext][valid_ext]])
    rec=directed.ravel().copy()
    tails=rec<0;rec[tails]=np.flatnonzero(tails)
    for _ in range(rec.size.bit_length()):rec=rec[rec]
    terminals=np.unique(rec[dry.ravel()])
    assert wet.ravel()[terminals].all() and np.all((dry|wet).ravel()[directed[dry]])
    native_out=np.unique((yy*8192+xx).ravel()[terminals])
    py,px=row['outlet_yx']
    assert py*8192+px in native_out
    measured=row['selected']['metrics']
    assert all(scalar[k][0]<=v<=scalar[k][1] for k,v in measured.items())
    # The signed geometry supplies the core definition. Recover it with the public sampler
    # below to independently measure the saved field with exactly the same spatial support.
    return dict(tile=row['id'],frame=row['frame'],journal=row['journal'],commit=row['commit'],blob=row['blob'],
        outlet_yx=row['outlet_yx'],native_cells=len(coords),dry_samples=int(dry.sum()),fine_area_km2=fine_area,
        native_area_km2=area,mesh_area_difference_fraction=(fine_area-area)/area,complete_native_fraction=1.,
        marine_samples=int(wet.sum()),wet_terminal_count=len(terminals),native_marine_contacts=[[int(v//8192),int(v%8192)] for v in native_out],
        raw_dry_leaks=0,external_dry_donors=0,metrics=measured,seed=row['seed'],whole_mesh_verified=True,
        global_origin=row['global_fine_origin'],native_bbox=row['native_bbox']),field,full


def run(out):
    from world_model.lp_plain_catchment import PlainCatchments
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    checked_sha(root/TRANSFORM,TRANSFORM_SHA)
    tr=NativeTransform.from_json(root/TRANSFORM)
    verifier=PlainCatchments(root)
    sources={tuple(r['outlet_yx']):r for r in load_json(HERE/'census_r2/out/CENSUS.json')['candidates']}
    files=os.environ['LP_CHECK_BASIN_BUILDS'].split(',')
    rows_by_outlet={}
    prior_checks=os.environ.get('LP_PREVIOUS_SHARED_CHECK','').split(',')
    provisional={tuple(p) for previous in prior_checks if previous
                 for p in load_json(HERE/previous/'out/READY.json')['excluded_for_pairwise_seam']}
    for f in files:
        for r in load_json(HERE/f/'out/BUILD.json')['rows']:
            key=tuple(r['outlet_yx'])
            assert key not in rows_by_outlet or not rows_by_outlet[key]['accepted'] or key in provisional
            rows_by_outlet[key]=r
    rows=list(rows_by_outlet.values())
    all_rows=[];stores={};unsupported=[]
    for row in rows:
        if not row['accepted']:
            unsupported.append(row);continue
        key=tuple(row['outlet_yx'])
        item,fields,full=check_item(row,sources[key],root,tr,verifier.ranges)
        geo=verifier.sample(key,6)
        divide,coast=row.get('plain_core_m',[500,500])
        core=geo['dry']&(geo['dist']>divide)&(geo['coastdist']>coast)
        metrics=generated_metric_summary(full,core,item['frame'])['metrics']
        assert all(np.isclose(metrics[k],v,atol=1.e-8,rtol=0) for k,v in item['metrics'].items())
        all_rows.append(item)
        stores[key]=(item,fields,full)
    seams=[]
    for i,(k,(u,uf,uz)) in enumerate(stores.items()):
        for l,(v,vf,vz) in list(stores.items())[i+1:]:
            ay,ax=u['global_origin'];by,bx=v['global_origin']
            t=max(ay,by);w=max(ax,bx);s=min(ay+uz.shape[0],by+vz.shape[0]);e=min(ax+uz.shape[1],bx+vz.shape[1])
            if t>=s or w>=e:continue
            ua=np.s_[t-ay:s-ay,w-ax:e-ax];vb=np.s_[t-by:s-by,w-bx:e-bx]
            ur=np.isfinite(uf['land_height_m'][ua]);vr=np.isfinite(vf['land_height_m'][vb])
            assert not (ur&vr).any()
            # These are independent predictions for the identical geographic samples at the divide.
            near=(ur&np.isfinite(vf['divide_collar_m'][vb]))|(vr&np.isfinite(uf['divide_collar_m'][ua]))
            if not near.any():continue
            err=float(np.max(abs(uz[ua][near]-vz[vb][near])))
            seams.append(dict(a=list(k),b=list(l),samples=int(near.sum()),max_error_m=err))
    # Keep the better-established, higher-ranked partner if any paired edge still differs.
    losers=set()
    for seam in seams:
        if seam['max_error_m']>1.e-6 and tuple(seam['a']) not in losers:
            losers.add(tuple(seam['b']))
    accepted=[r for r in all_rows if tuple(r['outlet_yx']) not in losers]
    summary=dict(verified_whole_catchments=len(accepted),dry_samples=sum(r['dry_samples'] for r in accepted),
        dry_area_km2=sum(r['fine_area_km2'] for r in accepted),marine_samples=sum(r['marine_samples'] for r in accepted))
    summary.update(dry_area_by_block_km2={'24/74':summary['dry_area_km2']},dry_samples_by_block={'24/74':summary['dry_samples']})
    (out/'READY.json').write_text(json.dumps(dict(status='PASS',summary=summary,accepted=accepted,
        shape_or_drainage_unqualified=unsupported,excluded_for_pairwise_seam=[list(k) for k in sorted(losers)],
        shared_samples=seams),indent=2,allow_nan=False)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();a.out.mkdir(exist_ok=True,parents=True)
    try:run(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
