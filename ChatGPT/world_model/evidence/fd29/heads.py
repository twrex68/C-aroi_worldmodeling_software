"""Retain dry fjord thalweg cells only where measured descending neighbours lead to the signed submerged reach."""
import argparse
from collections import Counter
from functools import lru_cache
import os
from pathlib import Path
import traceback

import numpy as np
from scipy.spatial import cKDTree
from world_model.lp_fjord_terrain import project,inverse,BLOCK
from world_model.lp_mega_rivers import REFERENCE
from world_model.safe_io import file_identity,load_json,resolve_asset
from world_model.obligations import declared
from world_model.lp_production_store import publish
from inlet import HERE,E,atlas,save,NativeTransform,SOURCE,TERRAIN,mask_atlas
CODE=2**30
INDEX='restart/fjords/s13/exposed-thalwegs-v1.json'
TILE='terrain/fjords/s13/exposed-thalwegs-50m.npz'

def encode(rc):return rc[:,0].astype(np.int64)*CODE+rc[:,1].astype(np.int64)

def sampled(p,tf,slots):
    owner=[];centres=[];levels=[];distance=[]
    for i in slots:
        a,b=p['feature_offsets'][i:i+2];line=p['native_yx'][a:b];arc=p['chainage_m'][a:b]
        start=max(0,float(p['wet_length_m'][i])-500.)
        k=np.unique(np.r_[start,np.arange(start,arc[-1],10.),arc[arc>=start],arc[-1]])
        pts=np.array([np.interp(k,arc,line[:,d]) for d in (0,1)])
        rows,cols,_=project(*tf.latlon(*pts));grid=np.floor(np.column_stack((rows,cols))).astype(np.int32)
        err=(rows-grid[:,0]-.5)**2+(cols-grid[:,1]-.5)**2
        keys=encode(grid);seq=np.lexsort((err,keys));keys=keys[seq]
        take=seq[np.r_[True,np.diff(keys)!=0]]
        owner.append(np.full(len(take),i,np.int32));centres.append(grid[take]);distance.append(k[take])
        levels.append(np.interp(k[take],arc,p['floor_m'][a:b]).astype(np.float32))
    return np.concatenate(owner),np.concatenate(centres),np.concatenate(levels),np.concatenate(distance)

def external_waters(store,base,tf,grid,native):
    protected=np.zeros(len(grid),bool);found=Counter()
    # Independent registered 50 m water strips and turning basins may cut a native dry pixel.
    for path in sorted((store/'water/inland').glob('*/*.npz')):
        if path.parent.name=='carrand-passage':continue # native lake 1 protects this entire route
        with np.load(path) as z:
            if not {'native_y','native_x','wet'}.issubset(z.files):continue
            y,x=z['native_y'],z['native_x'];wet=z['wet']
            if wet.ndim==1 and y.ndim==2:wet=np.broadcast_to(wet[:,None],y.shape)
            if not np.any(wet):continue
            y,x=np.broadcast_arrays(y,x)
            y=y[wet];x=x[wet]
            keep=np.flatnonzero((native[:,0]>=y.min()-1)&(native[:,0]<=y.max()+1)&(native[:,1]>=x.min()-1)&(native[:,1]<=x.max()+1))
            if len(keep):
                ry,rx,k=project(*tf.latlon(y,x));pts=np.column_stack((ry,rx))
                dist,_=cKDTree(pts).query(grid[keep]+.5)
                hit=keep[dist<=1.5*max(float(k.max()),1.)]
                protected[hit]=True;found[path.parent.name]+=len(hit)
    # Where the ink is coarser than a source cell, conservatively reserve every intersected native
    # cell and one adjacent native cell. Unresolved river geometry cannot supply a dry fjord floor.
    ref=resolve_asset(E.parents[2],REFERENCE['path']);assert file_identity(ref)['sha256']==REFERENCE['sha256']
    allpix=[]
    for edge in load_json(ref)['edges']:
        line=np.asarray(edge['native_yx'])
        for a,b in zip(line,line[1:]):
            n=max(2,int(np.max(abs(b-a))*4)+2)
            allpix.extend(np.floor(np.linspace(a,b,n)+.5).astype(int))
    raw=np.unique(allpix,axis=0);d,_=cKDTree(raw).query(native,p=np.inf)
    found['authored_mega_river_native_band']=int((d<=1.51).sum());protected|=d<=1.51
    return protected,dict(found)

def route(grid,z,owners,wet_root,stages,roots,parents,allow):
    key=encode(grid)
    order=np.argsort(key);by_key=key[order]
    moved=[(dy*CODE+dx,dy,dx) for dy in (-1,0,1) for dx in (-1,0,1) if dy or dx]
    neighbors=[]
    for off,dy,dx in moved:
        k=np.searchsorted(by_key,key+off)
        ok=k<len(key);k=k.clip(max=len(key)-1);ok&=by_key[k]==key+off
        neighbors.append(np.where(ok,order[k],-1).astype(np.int32))
    neighbors=np.column_stack(neighbors)
    pred=np.full(len(grid),-2,np.int32);sinks=np.full(len(grid),-1,np.int32)
    @lru_cache(maxsize=None)
    def ancestors(i):
        if i<0:return frozenset()
        return ancestors(int(parents[i]))|{i}
    for j in np.argsort(z,kind='stable'):
        if not allow[j]:continue
        f=owners[j];root=roots[f];stage=stages[f];candidates=neighbors[j];candidates=candidates[candidates>=0]
        # Actual atlas water on the requested receiving tree outranks a geometrically nearby dry leg.
        w=candidates[(wet_root[candidates]==root)]
        if len(w):
            target=int(w[np.argmin(np.sum((grid[w]-grid[j])**2,axis=1))])
            if z[j]>stage:pred[j]=-1;sinks[j]=target
            continue
        dry=candidates[(pred[candidates]>=-1)&(z[candidates]<z[j])]
        dry=[k for k in dry if int(owners[k]) in ancestors(int(f))]
        if dry:
            lengths=np.linalg.norm(grid[dry]-grid[j],axis=1);slopes=(z[j]-z[dry])/lengths
            target=dry[int(np.argmax(slopes))];pred[j]=target;sinks[j]=sinks[target]
    return pred,sinks

def main(args):
    base=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=base)
    store,policy,seg,water,_,identity,atlas_key=atlas.get_inputs();tf=NativeTransform.from_json(base/atlas.FRAME)
    with np.load(store/SOURCE) as z:p={k:z[k] for k in ('feature_id','root_index','parent_index','feature_offsets','native_yx','chainage_m','floor_m','stage_m','wet_role','wet_length_m','source_role','plate','status')}
    fixed=np.flatnonzero(p['feature_id']=='LP_trunk_795').item()
    slots=np.flatnonzero((p['wet_role']>1)&(p['root_index']!=fixed)&(p['status']==0))
    features,coords,levels,arc=sampled(p,tf,slots)
    grid,loc=np.unique(coords,axis=0,return_inverse=True)
    lat,lon=inverse(grid[:,0]+.5,grid[:,1]+.5)
    y,x=(lat-water.y0)/water.dy,(lon-water.x0)/water.dx;native=np.column_stack((y,x))
    cl=water.cls[np.floor(y+.5).astype(int),np.floor(x+.5).astype(int)];lakes=water.lake[np.floor(y+.5).astype(int),np.floor(x+.5).astype(int)]
    protected=(lakes>0)|(cl<=3)
    for b in water.boxes:protected|=(y>=b['y0'])&(y<=b['y1'])&(x>=b['x0'])&(x<=b['x1'])
    for face,mat,box,charts in water.r13:
        protected|=(y>=box[0]-8)&(y<=box[2]+8)&(x>=box[1]-8)&(x<=box[3]+8)
    inland,near=external_waters(store,base,tf,grid,native);protected|=inland
    with np.load(store/TERRAIN) as z:
        excluded=np.r_[encode(z['dry_grid_rc']),encode(z['inlet_grid_rc'])]
    d121=np.isin(encode(grid),excluded);protected|=d121
    roles,installed=mask_atlas(seg,water,grid);wet_root=np.full(len(grid),-1,np.int32)
    wet=roles==1;wet_root[wet]=p['root_index'][installed[wet]]
    own=np.full(len(grid),-1,np.int32);level=np.full(len(grid),np.inf,np.float32);station=np.full(len(grid),np.nan)
    dryrec=levels>p['stage_m'][features]
    # For a cell revisited along the same receiving tree, expose the lower of the registered surfaces.
    # A coincidence of different roots cannot specify a dry divide and is explicitly left open.
    idx=np.flatnonzero(dryrec);order=idx[np.lexsort((features[idx],levels[idx],loc[idx]))]
    selections=order[np.r_[True,np.diff(loc[order])!=0]]
    j=loc[selections];own[j]=features[selections];level[j]=levels[selections];station[j]=arc[selections]
    different=np.zeros(len(grid),bool)
    bad=idx[p['root_index'][features[idx]]!=p['root_index'][own[loc[idx]]]]
    different[loc[bad]]=True
    available=(own>=0)&~different&~protected&(roles==0)
    pred,sink=route(grid,level,own,wet_root,p['stage_m'],p['root_index'],p['parent_index'],available)
    ok=np.flatnonzero(pred>=-1);not_ok=np.flatnonzero(available&(pred==-2))
    lookup=np.full(len(grid),-1,np.int32);lookup[ok]=np.arange(len(ok))
    dest=pred[ok].copy();linked=dest>=0;dest[linked]=lookup[dest[linked]]
    terminal,which=np.unique(sink[ok],return_inverse=True)
    assert len(ok)>0 and (level[ok[linked]]>level[ok[dest[linked]]]).all()
    assert (wet_root[terminal[which]]==p['root_index'][own[ok]]).all()
    assert np.all((~protected[ok])&(roles[ok]==0))
    fn=args.work/'heads.npz';np.savez_compressed(fn,grid_rc=grid[ok],height_m=level[ok],feature=own[ok],physical_source_station_m=station[ok],
        dry_receiver_index=dest,terminal_index=which.astype(np.int32),terminal_water_grid_rc=grid[terminal],terminal_water_owner=installed[terminal],
        terminal_water_stage_m=p['stage_m'][installed[terminal]],source_role=p['source_role'][own[ok]],plate=p['plate'][own[ok]],
        source_root=p['root_index'][own[ok]],unconnected_grid_rc=grid[not_ok],unconnected_source_feature=own[not_ok])
    c=Counter(map(int,own[ok]));represented=set(c)
    record=dict(schema='lp-fjord-exposed-thalwegs-v1',source=SOURCE,source_identity=identity,terrain=TILE,atlas_key=atlas_key,
         role='Dry 50 m floor center samples retaining the signed positive inland grades. Sources are the directed final profiles. Wider landforms and sidewalls remain unresolved.',
         water_precedence='Exclude all winning or contested wet-atlas cells, the explicit D121 family, native waterbodies, clear-sea and revised shoreline areas, actual inland cargo strips and authored river corridors. Later wet terrain takes precedence on a common 50 m grid cell.',
         receiver_rule='Index >=0 points to a strictly lower adjacent dry cell on the same feature or one of its upstream-to-downstream ancestors. Index -1 exits into an adjacent installed wet-atlas cell whose final winning feature belongs to the same directed root. terminal_index identifies the ultimate installed wet cell for every dry start.',
         original_exposed_features=len(slots),source_path_observations=len(coords),unique_checked_cells=len(grid),original_dry_candidates=int((own>=0).sum()),
         dry_cells=len(ok),admitted_source_features=len(c),members_without_an_admitted_cell=[str(p['feature_id'][i]) for i in slots if i not in represented],
         actual_wet_terminals=len(terminal),raw_unconnected_dry_cells=len(not_ok),cross_family_collisions=int(different.sum()),
         wet_or_otherwise_protected_dry_candidates=int(np.sum((own>=0)&(protected|(roles!=0)))),
         foreign_water_protection=near,explicit_795_overlap=int(d121.sum()),wet_atlas_roles=dict(Counter(map(int,roles))),
         accepted_by_plate=dict(Counter(map(int,p['plate'][own[ok]]))),accepted_by_source_role=dict(Counter(map(int,p['source_role'][own[ok]]))),
         accepted_by_feature=dict(c),height_range_m=[float(level[ok].min()),float(level[ok].max())],grid_bbox=[*grid[ok].min(axis=0).tolist(),*(grid[ok].max(axis=0)+1).tolist()])
    save(args.out/'HEADS.json',record)
    receipt=publish(store,'lp-fjord-exposed-thalwegs-v1',{TILE:(fn,file_identity(fn)),INDEX:(args.out/'HEADS.json',file_identity(args.out/'HEADS.json'))},dict(dry_cells=len(ok),wet_terminals=len(terminal),source_features=len(c)),policy,args.work)
    save(args.out/'BUILD.json',dict(status='PASS',manifest=receipt['manifest'],sha256=receipt['sha256'],terrain=TILE,index=INDEX))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for k in ('out','work','root'):ap.add_argument('--'+k,type=Path,required=True)
    a=ap.parse_args();a.out.mkdir(exist_ok=True,parents=True);a.work.mkdir(exist_ok=True,parents=True)
    try:main(a)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
