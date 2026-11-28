"""Find routes on viable neighbouring land ending at genuine sea, including every marine approach available to 35/65."""
import os
from pathlib import Path
import numpy as np
from scipy import ndimage
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from world_model.lp_mega_rivers import native_window,REFERENCE
from world_model.lp_terrain_bindings import LPGeologyMap
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from world_model.evidence.wa33.common import dispatch,write
HERE=Path(__file__).resolve().parent
EIGHT=((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1))


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    results=[]
    earlier=HERE/'survey_r1/out'
    geology=LPGeologyMap.load()
    for record in load_json(earlier/'SITES.json')['rows']:
        key=record['block'].replace('/','-');packet=earlier/(key+'.npz')
        assert file_identity(packet)==record['sources']
        with np.load(packet) as f:
            B=f['bbox'];patch=f['patch'];real_sea=f['marine'];land=f['land'];cls=f['classes'];old=f['previous']
            basins=f['protected_basin'];rough=f['rough'];rangeid=f['range_id'];bg=f['base'];step=f['step_km'];coast=f['coast_km']
        box=list(map(int,B));declared.require_inside('lp',box,root=root)
        yy,xx=np.indices(patch.shape)
        bits=geology.sample(yy+B[0],xx+B[1])
        mega=native_window(HERE.parents[3],REFERENCE,box)[0]['mega_river_guide']!=0
        viable=(cls==12)&land&~old&~basins&(rangeid==0)&(bits==0)&(rough==0)&~mega
        acceptable=(viable|patch)&~old&~basins&~mega
        supported=patch&acceptable
        # The rectangular ownership boundary is transparent during routing. Search on
        # eligible neighbouring terrain and keep tracks that really arrive at sea.
        domain=acceptable|real_sea
        labs,n=ndimage.label(domain)
        active=acceptable&np.isin(labs,np.unique(labs[real_sea])) if real_sea.any() else np.zeros_like(acceptable)
        valid=active&patch
        rec=dict(block=record['block'],owned=int(patch.sum()),actual_sea_in_frame=int(real_sea.sum()),
                 connected_via_plain=int(valid.sum()),specific_mega_river_native=int((mega&patch).sum()),
                 unowned_river_cells=int(np.sum((cls==3)&~patch)),source=record['sources'])
        if valid.any():
            i=np.full(patch.shape,-1,np.int32)
            # Seed all sea-facing land via its nearest actual marine face.
            marine=ndimage.binary_dilation(active)&real_sea
            use=active|marine;i[use]=np.arange(use.sum());y,x=np.where(use);terminal=len(y)
            fr=[np.full(marine.sum(),terminal,np.int32)];to=[i[marine]];cost=[np.zeros(marine.sum())]
            for a,b in EIGHT:
                ny=y+a;nx=x+b;ok=(ny>=0)&(ny<use.shape[0])&(nx>=0)&(nx<use.shape[1])
                h=np.where(ok)[0];h=h[active[ny[h],nx[h]]]
                if a and b:h=h[use[ny[h],x[h]]&use[y[h],nx[h]]]
                if not len(h):continue
                elev=np.maximum(0,bg[y[h],x[h]]-bg[ny[h],nx[h]])
                # Find plausible paths down the independently rebuilt plain. Backtracking
                # uphill carries a length-equivalent penalty. No drawn pass is breached.
                length=np.hypot(a*step[0],b*step[1])
                fr.append(i[y[h],x[h]]);to.append(i[ny[h],nx[h]]);cost.append(length+elev*.16)
            g=csr_matrix((np.concatenate(cost),(np.concatenate(fr),np.concatenate(to))),shape=(terminal+1,terminal+1))
            dist,parent=dijkstra(g,directed=True,indices=terminal,return_predecessors=True)
            assert np.isfinite(dist[i[valid]]).all()
            # Keep every coastward source path, not a single imposed basin for the block.
            include=np.zeros(terminal+1,bool);include[i[valid]]=True
            for u in np.argsort(dist)[::-1]:
                if include[u] and u!=terminal:include[parent[u]]=True
            corridor=np.zeros_like(use);corridor[y[include[:-1]],x[include[:-1]]]=True
            dry=(ndimage.binary_dilation(corridor,structure=np.ones((3,3)))&active)|valid
            terminals=ndimage.binary_dilation(dry)&real_sea
            assert not (dry&~(viable|patch)).any()
            file=args.out/(key+'-route.npz')
            np.savez_compressed(file,bbox=B,dry=dry,authored=valid,marine=terminals,
                                native_receiver_paths=corridor,previous=old,reserved=basins|mega)
            rec.update(corridor_dry=int((dry&~patch).sum()),coastal_native_receivers=int(terminals.sum()),
                       actual_outlet_positions=(np.argwhere(terminals)+B[:2]).tolist(),route=file_identity(file))
        results.append(rec)
    write(args.out/'ROUTES.json',dict(status='PASS',sites=results,method='coarse recipient handoff on actual mapped dry ground from the D-111 mask to the native sea',
          registry=declared.record()['registry_sha256']))


if __name__=='__main__':
    dispatch(main)
