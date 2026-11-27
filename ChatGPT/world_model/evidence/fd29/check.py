"""Independent readback of retained dry surfaces, directed drainage, true inlet water and released wet precedence."""
import argparse
from collections import Counter
import os
from pathlib import Path
import traceback
from zipfile import ZipFile

import numpy as np
from scipy import ndimage
from world_model.lp_fjord_terrain import inverse,BLOCK,GROUP
from world_model.lp_fjord_atlas import tile_arrays
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from inlet import HERE,E,atlas,save,NativeTransform,shore,coast,INDEX,TERRAIN
from heads import encode,INDEX as HEAD_INDEX,TILE as HEAD_TILE

def read(store,release,path):
    ident=load_json(store/'releases'/f'{release}.json')['files'][path]
    assert file_identity(store/path)==ident,(release,path)
    return np.load(store/path,allow_pickle=False) if path.endswith('.npz') else load_json(store/path)

def routes(grid,height,down,terminal,tide):
    n=len(grid);id=np.arange(n);edge=down>=0;ends=~edge
    assert ((down<0)==(down==-1)).all()
    assert len(np.unique(encode(grid)))==n
    assert np.linalg.norm(grid[edge]-grid[down[edge]],ord=np.inf,axis=1).max()<=1
    assert np.linalg.norm(grid[ends]-tide[terminal[ends]],ord=np.inf,axis=1).max()<=1
    assert np.all(height[edge]>height[down[edge]])
    assert np.array_equal(terminal[edge],terminal[down[edge]])
    # Pointer doubling proves every start reaches a verified terminal without assuming row or feature order.
    dest=np.where(edge,down,id);hops=0
    while np.any(dest!=dest[dest]):
        dest=dest[dest];hops+=1
        if hops>32:raise ValueError('Dry routes do not converge')
    assert (down[dest]==-1).all() and np.array_equal(terminal[dest],terminal)
    return dict(cells=n,strictly_lower_dry_edges=int(edge.sum()),direct_wet_exits=int(ends.sum()),terminal_wet_cells=len(np.unique(terminal)),every_cell_reaches_wet=True)

def atlas_read(store,key,grid,tide,owner):
    # Use the region payload when installed. Freshly-rendered tiles used during construction are
    # distinguished from complete retained regions here, so more regions can be independently checked later.
    pts=np.vstack((grid,tide));dry=len(grid)
    regions=pts//(BLOCK*GROUP);keys,inv=np.unique(regions,axis=0,return_inverse=True)
    checked=Counter();missing=[]
    for i,(ry,rx) in enumerate(keys):
        name=atlas.region_name(ry,rx);rel=f'terrain/fjords/s13/atlas-{key}/{name}.npz';p=store/rel
        if not p.exists():missing.append(name);continue
        receipt=load_json(store/f'releases/fjord-atlas-{key}-{name}.json')
        if file_identity(p)!=receipt['files'][rel]:raise ValueError('Wet atlas hash mismatch')
        with ZipFile(p) as zz:
            ix=np.flatnonzero(inv==i);blocks=pts[ix]//BLOCK;unique,which=np.unique(blocks,axis=0,return_inverse=True)
            for k,(by,bx) in enumerate(unique):
                ix2=ix[which==k];tag=f'{by%GROUP}_{bx%GROUP}/role.npy';wet=ix2>=dry
                if tag not in zz.namelist():
                    assert not wet.any(),'Wet terminal missing from installed region'
                    checked['dry_on_empty_block']+=len(ix2);continue
                roles,bed,installed=tile_arrays(zz,by%GROUP,bx%GROUP);y,x=(pts[ix2]%BLOCK).T
                assert (roles[y[~wet],x[~wet]]==0).all(),'Installed water conflicts with dry terrain'
                if wet.any():
                    assert np.all(roles[y[wet],x[wet]]==1) and np.all(np.isfinite(bed[y[wet],x[wet]]))
                    assert np.array_equal(installed[y[wet],x[wet]],owner[ix2[wet]-dry])
                checked['dry_no_wet_overlap']+=int((~wet).sum());checked['matched_wet_terminal']+=int(wet.sum())
    return dict(covered_cells=dict(checked),checked_regions=len(keys)-len(missing),pending_region_count=len(missing),pending_regions=missing)

def main(args):
    base=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=base)
    store=Path(load_json(atlas.POLICY)['destination'])
    local=read(store,'lp-fjord-revised-795-dry-valley-v1',INDEX)
    with read(store,'lp-fjord-revised-795-dry-valley-v1',TERRAIN) as z:
        gr,ht,pred,tide=z['dry_grid_rc'],z['dry_height_m'],z['dry_receiver_index'],z['terminal_wet_grid_rc'][None,:]
        wg,wb,ws=z['inlet_grid_rc'],z['inlet_bed_m'],z['inlet_stage_m']
        dry795=encode(gr);all795=np.r_[dry795,encode(wg)]
        fixed=routes(gr,ht,pred,np.zeros(len(gr),int),tide)
        assert (wb<ws).all() and np.all(ws==0.) and np.all(ht>0)
        assert np.isin(encode(tide),encode(wg)).all() and not np.isin(dry795,encode(wg)).any()
        assert set(z['dry_feature'])==set(z['source_family_features'])
        low=wg.min(axis=0);xy=wg-low;mask=np.zeros(tuple(xy.max(axis=0)+1),bool);mask[tuple(xy.T)]=True
        assert ndimage.label(mask)[1]==1
        assert len(wg)==local['inlet_cells']
        fixed.update(inlet_cells=len(wg),all_inlet_cells_4_connected=True,all_76_members_represented=True)
    # Recreate the author's revised raster independently from the exact map and registration.
    graphmeta=load_json(store/'restart/fjords/r13-1/revised-grid.json');reg=load_json(shore.FR/'locate_r1/out/REGISTRATION.json')
    face=np.array(graphmeta['face_native_yx']);y0,x0=np.floor(face-[130,200]).astype(int)
    with np.load(base/shore.NATIVE) as z:raw=z['cls'];lake=z['lake_id']
    im=shore.signed(shore.water_image(shore.FR/'REVISED.png')[0]);source=(y0,x0,shore.signed(raw[y0:y0+261,x0:x0+401]<=1))
    tr=NativeTransform.from_json(base/atlas.FRAME);oy,ox=tr.latlon(0,0);ty,_=tr.latlon(1,0);_,tx=tr.latlon(0,1)
    lat,lon=inverse(np.r_[gr[:,0],wg[:,0]]+.5,np.r_[gr[:,1],wg[:,1]]+.5)
    y=(lat-oy)/(ty-oy);x=(lon-ox)/(tx-ox);b=graphmeta['circled_region_native_yxyx']
    new=shore.coastline(y,x,raw,source,im,reg['revised'],b)
    assert (~new[:len(gr)]).all() and new[len(gr):].all()
    assert not np.any(lake[np.floor(y+.5).astype(int),np.floor(x+.5).astype(int)]>0)
    fixed['exact_revised_shore_preserved']=True
    heads=read(store,'lp-fjord-exposed-thalwegs-v1',HEAD_INDEX)
    with read(store,'lp-fjord-exposed-thalwegs-v1',HEAD_TILE) as z:
        grid,height,down,term,sinks=z['grid_rc'],z['height_m'],z['dry_receiver_index'],z['terminal_index'],z['terminal_water_grid_rc']
        actual=routes(grid,height,down,term,sinks)
        assert np.all(height>z['terminal_water_stage_m'][term]) and not np.isin(encode(grid),all795).any()
        profile=store/heads['source'];assert file_identity(profile)==heads['source_identity']
        with np.load(profile) as pf:
            roots=pf['root_index'];orig=pf['floor_m'];arc=pf['chainage_m'];off=pf['feature_offsets']
            assert np.array_equal(z['source_root'],roots[z['terminal_water_owner'][term]])
            for f in np.unique(z['feature']):
                sel=z['feature']==f;a,b=off[f:f+2]
                expected=np.interp(z['physical_source_station_m'][sel],arc[a:b],orig[a:b]).astype('float32')
                np.testing.assert_array_equal(height[sel],expected)
        stats=atlas_read(store,heads['atlas_key'],grid,sinks,z['terminal_water_owner'])
    from scipy.spatial import cKDTree
    from world_model.lp_fjord_terrain import project
    with np.load(store/'water/24-74/absolute-channel-stations-50m.npz') as coords:
        by,bx,_=project(coords['lat_deg'],coords['lon_deg'])
        closest=cKDTree(np.column_stack((by,bx))).query(np.vstack((grid,gr))+.5)[0].min()
    assert closest>2
    actual['nearest_24_74_channel_projected_km']=float(closest*.05)
    save(args.out/'CHECK.json',dict(status='PASS',local795=fixed,dry_heads=actual,actual_published_wet_atlas=stats,
         common_land_cell_count=0,source_dry_heights_bit_exact=True))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for k in ('out','work','root'):ap.add_argument('--'+k,type=Path,required=True)
    a=ap.parse_args();a.out.mkdir(exist_ok=True,parents=True)
    try:main(a)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
