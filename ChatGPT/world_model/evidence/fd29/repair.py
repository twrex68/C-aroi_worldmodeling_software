"""Prove exposed thalweg contacts through connected physical water, including overlaps of different cut owners."""
import argparse
from collections import Counter,defaultdict
from pathlib import Path
import os
import traceback

import numpy as np
from scipy import ndimage
from world_model.lp_fjord_terrain import BLOCK,inverse
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from inlet import atlas,HERE,E,SOURCE,TERRAIN,save,NativeTransform
from heads import encode,CODE,sampled,external_waters,TILE as PRIOR

TILE='terrain/fjords/s13/exposed-thalwegs-50m-v2.npz'
INDEX='restart/fjords/s13/exposed-thalwegs-v2.json'

class WetComponents:
    def __init__(self):
        self.parent=[];self.stages=[];self.witness=defaultdict(dict);self.border={};self.joined=0;self.block_records=[]

    def find(self,k):
        while self.parent[k]!=k:
            self.parent[k]=self.parent[self.parent[k]];k=self.parent[k]
        return k

    def join_faces(self,a,b):
        mask=(a>=0)&(b>=0)
        if not np.any(mask):return
        for i,j in np.unique(np.column_stack((a[mask],b[mask])),axis=0):
            i,j=self.find(i),self.find(j)
            if i!=j and self.stages[i]==self.stages[j]:
                self.parent[max(i,j)]=min(i,j);self.joined+=1

    def add(self,by,bx,role,own,stage,root):
        cells=np.flatnonzero(role==1);shape=role.shape
        heights=np.full(shape,np.nan);heights.ravel()[cells]=stage[own]
        colors=np.full(shape,-1,np.int32)
        for level in np.unique(heights.ravel()[cells]):
            label,n=ndimage.label(heights==level)
            active=label>0;start=len(self.parent);colors[active]=start+label[active]-1
            self.parent.extend(range(start,start+n));self.stages.extend([float(level)]*n)
        labels=colors.ravel()[cells]
        # One actual bed sample from every root present in every component.
        combos,first=np.unique(np.column_stack((labels,root[own])),axis=0,return_index=True)
        for (label,r),k in zip(combos,first):
            y,x=np.unravel_index(cells[k],shape);self.witness[label][int(r)]=(int(by*BLOCK+y),int(bx*BLOCK+x),int(own[k]))
        if (by-1,bx) in self.border:self.join_faces(colors[0],self.border[(by-1,bx)][0])
        if (by,bx-1) in self.border:self.join_faces(colors[:,0],self.border[(by,bx-1)][1])
        self.border[(by,bx)]=(colors[-1].copy(),colors[:,-1].copy())
        self.block_records.append((by,bx))
        return colors

    def finalize(self):
        merged=defaultdict(dict)
        for c,table in self.witness.items():
            record=merged[self.find(c)]
            for r,coord in table.items():record.setdefault(r,coord)
        return merged

def describe_grid(coords,seg,water,p):
    # A dry floor can reach true water sideways in the next 50 m cell. Include a one-cell ring in all directions.
    neighbours=[encode(coords)+dy*CODE+dx for dy in (-1,0,1) for dx in (-1,0,1)]
    codes=np.unique(np.concatenate(neighbours));rows=(codes+CODE//2)//CODE;grid=np.column_stack((rows,codes-rows*CODE)).astype(np.int32)
    tiles,ix=np.unique(grid//BLOCK,axis=0,return_inverse=True);w=WetComponents()
    role=np.zeros(len(grid),np.uint8);comp=np.full(len(grid),-1,np.int32);owner=np.full(len(grid),-1,np.int32)
    groups=np.argsort(ix,kind='stable');offset=np.r_[0,np.cumsum(np.bincount(ix))]
    for n,(by,bx) in enumerate(tiles):
        group=groups[offset[n]:offset[n+1]];y,x=(grid[group]%BLOCK).T
        if not len(seg.members(by,bx)):continue
        bed,win,other,alt,_=seg.render(by,bx)
        roles,owners,_,_=water.roles(by,bx,bed,win,other,alt,seg.stage)
        if np.any(roles==1):
            colors=w.add(by,bx,roles,owners,seg.stage,p['root_index']);comp[group]=colors[y,x]
            which=np.full(roles.shape,-1,np.int32);which[roles==1]=owners;owner[group]=which[y,x]
        role[group]=roles[y,x]
    links=w.finalize();nz=comp>=0
    comp[nz]=np.array([w.find(i) for i in range(len(w.parent))],np.int32)[comp[nz]]
    return codes,grid,role,owner,comp,links,w

def protected_dry(store,base,tf,water,grid):
    lat,lon=inverse(grid[:,0]+.5,grid[:,1]+.5);y,x=(lat-water.y0)/water.dy,(lon-water.x0)/water.dx
    index=np.floor(np.array((y,x))+.5).astype(int)
    protected=(water.cls[tuple(index)]<=3)|(water.lake[tuple(index)]>0)
    for b in water.boxes:protected|=(y>=b['y0'])&(y<=b['y1'])&(x>=b['x0'])&(x<=b['x1'])
    for _,_,b,_ in water.r13:protected|=(y>=b[0]-8)&(y<=b[2]+8)&(x>=b[1]-8)&(x<=b[3]+8)
    exclude,_=external_waters(store,base,tf,grid,np.column_stack((y,x)))
    with np.load(store/TERRAIN) as z:d121=np.r_[encode(z['dry_grid_rc']),encode(z['inlet_grid_rc'])]
    return protected|exclude|np.isin(encode(grid),d121)

def path_graph(codes,grid,features,z,valid,root,stage,comp,links):
    destinations=[]
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            if not (dy or dx):continue
            target=codes+dy*CODE+dx;v=np.searchsorted(codes,target).clip(max=len(codes)-1)
            destinations.append(np.where(codes[v]==target,v,-1).astype(np.int32))
    neighbors=np.column_stack(destinations)
    pred=np.full(len(grid),-2,np.int32);term=np.full(len(grid),-1,np.int32)
    for i in np.argsort(z,kind='stable'):
        if not valid[i]:continue
        rr=int(root[features[i]])
        near=neighbors[i];near=near[near>=0]
        wet=[q for q in near if comp[q]>=0 and rr in links[comp[q]]]
        if wet:
            q=min(wet,key=lambda j:np.sum((grid[i]-grid[j])**2))
            pred[i]=-1;term[i]=q;continue
        dry=near[(pred[near]>=-1)&(z[near]<z[i])]
        if len(dry):
            # Same-tree cells can share a real raster confluence. Every downstream path
            # already ends in a water component physically occupied by that exact root.
            dry=dry[root[features[dry]]==rr]
            if len(dry):
                score=(z[i]-z[dry])/np.linalg.norm(grid[dry]-grid[i],axis=1)
                k=dry[np.argmax(score)];pred[i]=k;term[i]=term[k]
    return pred,term,neighbors

def run(args):
    base=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=base)
    store,policy,seg,water,_,ident,key=atlas.get_inputs();tf=NativeTransform.from_json(base/atlas.FRAME)
    with np.load(store/SOURCE) as z:p={k:z[k] for k in ('feature_id','root_index','feature_offsets','native_yx','chainage_m','floor_m','stage_m','wet_role','wet_length_m','source_role','plate','status')}
    root=p['root_index'];slots=np.flatnonzero((p['wet_role']>1)&(root!=np.flatnonzero(p['feature_id']=='LP_trunk_795').item())&(p['status']==0))
    f,rc,levels,arc=sampled(p,tf,slots);points,pointix=np.unique(rc,axis=0,return_inverse=True)
    codes,grid,role,win,comp,witness,watermap=describe_grid(points,seg,water,p)
    loc=np.searchsorted(codes,encode(rc));pointloc=np.searchsorted(codes,encode(points))
    protected=np.zeros(len(grid),bool);protected[pointloc]=protected_dry(store,base,tf,water,points)
    own=np.full(len(grid),-1,np.int32);height=np.full(len(grid),np.inf,np.float32);station=np.full(len(grid),np.nan)
    dry=np.flatnonzero(levels>p['stage_m'][f]);order=dry[np.lexsort((f[dry],levels[dry],loc[dry]))]
    best=order[np.r_[True,np.diff(loc[order])!=0]];own[loc[best]]=f[best];height[loc[best]]=levels[best];station[loc[best]]=arc[best]
    mixed=np.zeros(len(grid),bool);bad=dry[root[f[dry]]!=root[own[loc[dry]]]];mixed[loc[bad]]=True
    valid=(own>=0)&~mixed&~protected&(role==0)
    pred,term,neighbors=path_graph(codes,grid,own,height,valid,root,p['stage_m'],comp,witness)
    ok=np.flatnonzero(pred>=-1);held=np.flatnonzero(valid&(pred==-2));lookup=np.full(len(grid),-1,np.int32);lookup[ok]=np.arange(len(ok))
    # Keep original v1 terminals and beds available even if their new combined-water proof permits a shorter exit.
    with np.load(store/PRIOR) as v1:
        original=np.searchsorted(codes,encode(v1['grid_rc']))
        assert np.all(pred[original]>=-1) and np.array_equal(height[original],v1['height_m'])
    dest=pred[ok].copy();k=dest>=0;dest[k]=lookup[dest[k]]
    # One wet terminal can serve two roots. Store a specific same-tree witness for each pair.
    pair,ix=np.unique(np.column_stack((term[ok],root[own[ok]])),axis=0,return_inverse=True)
    terminal,required_root=pair.T;witnesses=np.array([witness[comp[g]][int(rr)] for g,rr in pair])
    assert np.array_equal(root[witnesses[:,2]],required_root)
    assert np.array_equal(p['stage_m'][witnesses[:,2]],p['stage_m'][win[terminal]])
    direct=dest<0;assert (np.max(abs(grid[ok[direct]]-grid[terminal[ix[direct]]]),axis=1)<=1).all()
    asserted_src=np.unique(root[own[ok]]);witness_slots=win[terminal]
    foreign=root[witness_slots]!=required_root
    reason=Counter();summary_examples={}
    # Locate exits of each even weakly connected dry component and distinguish land gaps,
    # rising/fixed grades and incompatible-water barriers.
    from scipy import sparse
    from scipy.sparse.csgraph import connected_components
    eligible=np.flatnonzero(valid);rid=np.full(len(grid),-1,np.int32);rid[eligible]=np.arange(len(eligible))
    a=np.repeat(eligible,neighbors.shape[1]);b=neighbors[eligible].ravel();take=b>=0;a,b=a[take],b[take]
    take=valid[b]&(root[own[a]]==root[own[b]]);a,b=a[take],b[take]
    graph=sparse.coo_matrix((np.ones(len(a),np.uint8),(rid[a],rid[b])),shape=(len(eligible),len(eligible))).tocsr()
    n,groups=connected_components(graph,directed=False);lands=np.full(len(grid),-1,np.int32);lands[eligible]=groups
    has_exit=set(lands[ok]);categories={}
    for g in set(groups):
        members=eligible[groups==g];remaining=members[pred[members]==-2]
        if not len(remaining):continue
        if g in has_exit:category='signed_height_or_discrete_station_order_blocks_descent'
        else:
            surround=neighbors[members].ravel();surround=surround[surround>=0]
            if (role[surround]==1).any():category='touches_other_submerged_water_without_a_proven_link_to_its_receiver'
            elif protected[surround].any() or mixed[surround].any():category='protected_water_or_different_root_intersection'
            else:category='isolated_centerline_component'
        reason[category]+=len(remaining);categories[g]=category
        if category not in summary_examples:
            j=remaining[len(remaining)//2];summary_examples[category]=dict(source=str(p['feature_id'][own[j]]),grid_rc=grid[j].tolist(),signed_height_m=float(height[j]))
    fn=args.work/'heads-v2.npz'
    np.savez_compressed(fn,grid_rc=grid[ok],height_m=height[ok],feature=own[ok],physical_source_station_m=station[ok],
        dry_receiver_index=dest,terminal_index=ix.astype(np.int32),terminal_water_grid_rc=grid[terminal],terminal_water_owner=witness_slots,
        terminal_water_stage_m=p['stage_m'][witness_slots],terminal_source_root=required_root,terminal_connected_witness_grid_rc=witnesses[:,:2].astype(np.int32),
        terminal_connected_witness_owner=witnesses[:,2].astype(np.int32),source_root=root[own[ok]],source_role=p['source_role'][own[ok]],plate=p['plate'][own[ok]],
        measured_wet_blocks=np.array(watermap.block_records,np.int32),unconnected_grid_rc=grid[held],unconnected_source_feature=own[held])
    summary=dict(schema='lp-fjord-exposed-thalwegs-v2',supersedes=PRIOR,terrain=TILE,source=SOURCE,source_identity=ident,atlas_key=key,
        water_proof='Four-connected installed wet cells at identical physical stage connect the exact final terminal cell to a location whose winning feature belongs to this dry floor’s signed root. Matching labels on all measured block borders were unioned. A group of different bed owners can occupy one physical body.',
        dry_rule='Every retained cell is an unchanged signed station height and has a strictly lower eight-neighbour route through its root tree to the identified water component. Reserve every native lake/saltwater footprint, signed inland channel and competing or blocked atlas cell.',
        prior_admitted=len(original),original_dry_cells_bit_exact=True,total_admitted=len(ok),additional_dry_cells=len(ok)-len(original),
        represented_features=len(set(own[ok])),source_count=len(slots),source_roles=dict(Counter(map(int,p['source_role'][own[ok]]))),
        plates=dict(Counter(map(int,p['plate'][own[ok]]))),terminal_root_water_pairs=len(pair),same_body_different_wet_winner=int(foreign.sum()),
        outgoing_root_count=len(asserted_src),connected_water_blocks=len(watermap.block_records),water_boundary_unions=watermap.joined,
        wet_contacts_by_dry_cells_ending_on_foreign_winner=int(foreign[ix].sum()),previously_unproven_remaining=len(held),physical_reasons=dict(reason),
        diagnostic_samples=summary_examples,protected_or_active_water_dry_cells=int(np.sum((own>=0)&(protected|(role!=0)))),different_root_dry_collisions=int(mixed.sum()))
    save(args.out/'UPPER.json',summary)
    receipt=publish(store,'lp-fjord-exposed-thalwegs-v2',{TILE:(fn,file_identity(fn)),INDEX:(args.out/'UPPER.json',file_identity(args.out/'UPPER.json'))},dict(dry_cells=len(ok),added=len(ok)-len(original),same_body_new_winners=int(foreign.sum())),policy,args.work)
    save(args.out/'BUILD.json',dict(status='PASS',manifest=receipt['manifest'],sha256=receipt['sha256'],terrain=TILE,index=INDEX))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for name in ('out','work','root'):ap.add_argument('--'+name,type=Path,required=True)
    a=ap.parse_args();a.out.mkdir(exist_ok=True,parents=True);a.work.mkdir(exist_ok=True,parents=True)
    try:run(a)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
