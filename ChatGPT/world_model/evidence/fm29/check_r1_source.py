"""Read back the final directed profiles and sample their production 50 m beds at every repaired contact."""
import argparse
from collections import Counter,defaultdict
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path
import os
import sys
import traceback
import numpy as np
from plan import HERE,MODEL,load_json,save,file_identity
from build import ship
from world_model.lp_fjord_terrain import project,BLOCK
from world_model.obligations import declared
from cearoi_native_geom_v1 import NativeTransform

def run(args):
    base=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=base)
    nc=HERE.parent/'nc29';sys.path.insert(0,str(nc))
    sp=spec_from_file_location('production_fjord_raster',nc/'build.py');atlas=module_from_spec(sp);sp.loader.exec_module(atlas)
    store,policy,segments,water,profile,ident,key=atlas.get_inputs()
    tf=NativeTransform.from_json(base/atlas.FRAME)
    decision=load_json(store/'drainage/fjords/s13/shore-extensions-v1.json')
    assert file_identity(store/'drainage/fjords/s13/shore-extensions-v1.json')==load_json(store/'releases/lp-fjord-shore-extensions-v1.json')['files']['drainage/fjords/s13/shore-extensions-v1.json']
    with np.load(store/'drainage/fjords/s13/carve-profiles-v1.npz') as p:
        chain,sourcest,parents=p['chainage_m'],p['source_start_m'],p['parent_index']
    results=[];grid=[];offsets=[0]
    for item in decision['roots']:
        i=item['feature_index'];lo,hi=profile['feature_offsets'][i:i+2];xy=profile['native_yx'][lo:hi];kk=chain[lo:hi]
        assert profile['stage_m'][i]==item['receiving_stage_m']
        assert parents[i]==item.get('receiver_feature_index',-1)
        assert np.allclose(xy[0],item['seaward_to_source_native_yx'][0],atol=1e-8,rtol=0)
        q=np.arange(0.,sourcest[i]+10.,10.).clip(max=sourcest[i])
        coords=np.column_stack([np.interp(q,kk,xy[:,j]) for j in range(2)])
        np.testing.assert_allclose(coords[-1],item['seaward_to_source_native_yx'][-1],atol=1e-7,rtol=0)
        y,x,_=project(*tf.latlon(*coords.T));cells=np.floor(np.stack((y,x),axis=1)).astype(int)
        cells=cells[np.r_[True,np.any(np.diff(cells,axis=0),axis=1)]]
        grid.extend(cells);offsets.append(len(grid))
        results.append(dict(id=item['id'],feature_index=i,receiver=item['kind'],physical_connection_km=float(sourcest[i]/1000),samples=len(cells)))
    grid=np.asarray(grid);roles=np.full(len(grid),-1,np.int8);depth=np.full(len(grid),np.nan,np.float32);stages=depth.copy();owner=np.full(len(grid),-1,np.int32)
    blockids=grid//BLOCK
    for by,bx in np.unique(blockids,axis=0):
        k=np.flatnonzero(np.all(blockids==[by,bx],axis=1));yy,xx=(grid[k]%BLOCK).T
        bed,win,other,alt,_=segments.render(by,bx)
        role,owners,z,labels=water.roles(by,bx,bed,win,other,alt,segments.stage)
        valid=role==1;bb=np.full(role.shape,np.nan,np.float32);bb[valid]=z
        ow=np.full(role.shape,-1,np.int32);ow[valid]=owners
        roles[k]=role[yy,xx];owner[k]=ow[yy,xx];depth[k]=bb[yy,xx];active=k[roles[k]==1];stages[active]=segments.stage[owner[active]]
    for row,a,b in zip(results,offsets,offsets[1:]):
        v=roles[a:b];active=v==1
        row['roles']=dict(Counter(map(int,v)))
        row['all_water']=bool(np.all(active))
        if active.any():
            assert np.all(np.isfinite(depth[a:b][active])&(depth[a:b][active]<stages[a:b][active]))
            assert np.all(stages[a:b][active]==0.)
            row['minimum_depth_m']=float(np.min(stages[a:b][active]-depth[a:b][active]))
    payload=args.work/'shore-contact-50m.npz'
    np.savez_compressed(payload,feature_index=np.array([v['feature_index'] for v in results]),offset=np.array(offsets),grid_row_col=grid,
                        role=roles,bed_m=depth,stage_m=stages,winning_feature=owner)
    result=dict(verified_profile_sha256=ident['sha256'],atlas_identity=key,roots=results,
          sampled_actual_cells=len(grid),all_installed_water=sum(r['all_water'] for r in results),
          roles=dict(Counter(map(int,roles))),protected795=load_json(HERE/'passage_r1/out/PASSAGE.json'))
    save(args.out/'CHECK.json',result)
    rec=ship('lp-fjord-shore-contact-check-50m-v1',{'drainage/fjords/s13/shore-contact-50m.npz':payload,
             'restart/fjords/s13/shore-contact-50m.json':args.out/'CHECK.json'},dict(samples=len(grid),all_installed_water=result['all_installed_water']),policy,args.work)
    save(args.out/'PUBLICATION.json',rec)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();a.out.mkdir(exist_ok=True,parents=True);a.work.mkdir(exist_ok=True,parents=True)
    try:run(a)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
