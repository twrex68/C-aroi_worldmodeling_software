"""Trace every cumulative dry cell into physically installed matching-stage water."""
import argparse
from collections import Counter,defaultdict
import os
from pathlib import Path
import traceback
from zipfile import ZipFile
import numpy as np
from scipy import ndimage,sparse
from scipy.sparse.csgraph import connected_components
from world_model.obligations import declared
from world_model.lp_fjord_atlas import tile_arrays
from world_model.lp_fjord_terrain import BLOCK,GROUP
from world_model.safe_io import load_json,file_identity
from inlet import atlas,save
from importlib.util import spec_from_file_location,module_from_spec
sp=spec_from_file_location("ordinary_dry_readback",Path(__file__).resolve().with_name("check.py"));validator=module_from_spec(sp);sp.loader.exec_module(validator)
routes,read=validator.routes,validator.read

from heads import encode
from higher import bodies
from finish import canonical,RANGE,NativeTransform
from improve import INDEX,TILE

def verify(args):
    base=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=base)
    store,_,seg,water,_,ident,key=atlas.get_inputs()
    tf=NativeTransform.from_json(base/atlas.FRAME);canonical_profile,seg,authority=canonical(store,tf)
    named,named_stages=bodies(base,water)
    result=read(store,'lp-fjord-exposed-thalwegs-v8',INDEX)
    assert result['source_identity']==ident and result['atlas_key']==key
    with read(store,'lp-fjord-exposed-thalwegs-v8',TILE) as z:fields={k:z[k] for k in z.files}
    g,h,down,term,tide=(fields[k] for k in ('grid_rc','height_m','dry_receiver_index','terminal_index','terminal_water_grid_rc'))
    proof=routes(g,h,down,term,tide)
    active=np.zeros(len(g),bool);active[fields['active_generated_axis_index']]=True
    assert len(fields['unconnected_grid_rc'])==0 and len(fields['superseded_procedural_grid_rc'])==257
    assert set(np.unique(fields['superseded_procedural_source_feature']))=={row['feature'] for row in result['active_generated_arms']}

    assert file_identity(base/result['norway_source'])==result['norway_identity']
    empirical=load_json(base/result['norway_source'])['tertiary_length_km'];assert empirical==result['norway_tertiary_length_km']
    for locus,row in enumerate(result['active_generated_arms']):
        assert empirical['min']<=row['active_length_km']<=empirical['max']
        indices=np.flatnonzero(active&(fields['feature']==row['feature']));first=indices[0];anchor=down[first]
        a,b=fields['active_generated_full_offsets'][locus:locus+2];whole=fields['active_generated_full_index'][a:b];fork=whole[0]
        assert np.array_equal(g[fork],row['parent_fork_grid_rc']) and fields['feature'][fork]==row['parent']
        assert np.array_equal(g[anchor],row['first_new_bed_receives_at']) and np.array_equal(whole[-len(indices):],indices)
        assert float(h[fork])==row['parent_fork_height_m'] and np.array_equal(down[whole[1:]],whole[:-1])
        pts=g[whole];heights=h[whole].astype(float)
        from world_model.lp_fjord_terrain import project,inverse
        la,ln=inverse(pts[:,0]+.5,pts[:,1]+.5);sc=project(la,ln)[2]
        dist=np.linalg.norm(np.diff(pts,axis=0),axis=1)*50/(.5*(sc[1:]+sc[:-1]))
        assert abs(np.sum(dist)/1000-row['active_length_km'])<1.e-7
        rate=np.diff(heights)*1000/dist;assert (rate>=RANGE[0]-1e-5).all() and (rate<=RANGE[1]+1e-5).all()
        active_local=np.flatnonzero(fields['feature'][fields['active_generated_axis_index']]==row['feature'])
        np.testing.assert_allclose(fields['active_generated_axis_chainage_m'][active_local],np.cumsum(dist[-len(indices):]),rtol=1.e-12,atol=1.e-9)
        assert np.isfinite(fields['active_generated_axis_width_m'][active_local]).all()
    pf=canonical_profile
    if pf:
        roots,stages=pf['root_index'],pf['stage_m'];offset=pf['feature_offsets'];height=pf['floor_m'];km=pf['chainage_m']
        for f in np.unique(fields['feature']):
            pick=fields['feature']==f;lo,hi=offset[f:f+2]
            exact=np.interp(fields['physical_source_station_m'][pick],km[lo:hi],height[lo:hi])
            np.testing.assert_allclose(exact.astype('float32'),fields['source_reference_floor_m'][pick],atol=2e-5,rtol=1e-7)
            width=np.interp(fields['physical_source_station_m'][pick],km[lo:hi],pf['width_m'][lo:hi])
            assert (active[pick]|(fields['lateral_distance_from_center_m'][pick]<=width/2-100+.05)).all()
        assert np.array_equal(roots[fields['feature']],fields['terminal_source_root'][term])
        start=height[offset[roots[fields['feature']]]];rat=pf['grade_m_per_km'][roots[fields['feature']]]
        chain=(fields['source_reference_floor_m'].astype(float)-start)/rat
        bound_min=start+chain*RANGE[0];bound_max=start+chain*RANGE[1]
        assert ((h>=bound_min-1e-4)|active).all() and ((h<=bound_max+1e-4)|active).all()
    witness=fields['terminal_connected_witness_grid_rc'];points=np.vstack((tide,witness));n=len(tide)
    expected=np.r_[fields['terminal_water_owner'],fields['terminal_connected_witness_owner']]
    assert np.array_equal(roots[expected[n:]],fields['terminal_source_root'])
    # All overlay region manifests must exist before physical readback of a corrected reach.
    regional={}
    for path in (store/'releases').glob('fjord-canonical-f4-f5-v1-*.json'):
        receipt=load_json(path);files=[f for f in receipt['files'] if '/canonical-f4-f5-v1/' in f and f.endswith('.npz')]
        if files:
            with np.load(store/files[0]) as opened:region=tuple(opened['grid_region_yx'])
            regional[region]=files[0]
    assert set(regional)=={(-2,8),(-1,8),(0,8)}
    if (store/result['corrected_wet_index']).exists():
        listed=load_json(store/result['corrected_wet_index']);assert set(regional)=={tuple(row['region']) for row in listed['regions']}
    observed=np.full(len(points),-1,np.int32)
    groups=defaultdict(list);dry=defaultdict(list)
    for j,b in enumerate(points//BLOCK):groups[tuple(b)].append(j)
    for j,b in enumerate(g//BLOCK):dry[tuple(b)].append(j)
    archives={};ids=defaultdict(set);read_counts=Counter();memo=set();pending=set()
    edges=[];borders={};levels=[]
    allblocks=map(tuple,fields['measured_wet_blocks'])
    # Also verify dry-only blocks absent from the original wet component census.
    toread=sorted(set(allblocks)|set(dry))
    dry_keys=encode(g);protected_counts={}
    for file,columns in [('revised-795-dry-valley-50m.npz',['dry_grid_rc','inlet_grid_rc']),('revised-795-dry-flanks-50m.npz',['grid_rc'])]:
        with np.load(store/'terrain/fjords/s13'/file) as protected:
            for column in columns:
                rows=protected[column];assert not np.isin(dry_keys,encode(rows)).any();protected_counts[column]=len(rows)
    for by,bx in toread:
        ry,rx=by//GROUP,bx//GROUP;name=atlas.region_name(ry,rx)
        override=(ry,rx) in regional
        rel=regional.get((ry,rx),f'terrain/fjords/s13/atlas-{key}/{name}.npz');tile=store/rel
        if tile.exists():
            if name not in archives:
                receipt_name=f'fjord-canonical-f4-f5-v1-{name}' if override else f'fjord-atlas-{key}-{name}'
                receipt=load_json(store/f'releases/{receipt_name}.json')
                assert file_identity(tile)==receipt['files'][rel]
                archives[name]=ZipFile(tile)
            zz=archives[name];tag=f'{by%GROUP}_{bx%GROUP}/role.npy'
            if tag in zz.namelist():role,bed,owner=tile_arrays(zz,by%GROUP,bx%GROUP)
            else:role=np.zeros((BLOCK,BLOCK),np.uint8);owner=np.full(role.shape,-1,np.int32)
            read_counts['installed_blocks']+=1
        else:
            pending.add(name)
            bed,win,other,alt,_=seg.render(by,bx)
            role,ownership,bedflat,_=water.roles(by,bx,bed,win,other,alt,seg.stage)
            owner=np.full_like(win,-1);owner[role==1]=ownership
            read_counts['reproduced_blocks']+=1
        jj=np.array(dry[(by,bx)],int)
        if len(jj):
            yy,xx=(g[jj]%BLOCK).T;assert (role[yy,xx]==0).all()
        physical=role==1;ms=np.full(role.shape,np.nan);ms[physical]=stages[owner[physical]]
        labels=np.full(role.shape,-1,np.int32)
        from world_model.lp_fjord_terrain import inverse
        iy,ix=np.indices(role.shape);lt,ln=inverse(BLOCK*by+iy+.5,BLOCK*bx+ix+.5)
        y=(lt-water.y0)/water.dy;x=(ln-water.x0)/water.dx;ny=np.floor(y+.5).astype(int);nx=np.floor(x+.5).astype(int)
        revised=np.zeros(role.shape,bool)
        for face,matrix,bbox,charts in water.r13:
            revised|=(y>=bbox[0]-8)&(y<=bbox[2]+8)&(x>=bbox[1]-8)&(x<=bbox[3]+8)
        ms[(role==0)&~revised&(water.cls[ny,nx]<=1)]=0.
        for code,level in named_stages.items():
            ms[np.isin(role,[0,2])&~revised&(named[ny,nx]==code)]=level
        if len(jj):
            yyd,xxd=(g[jj]%BLOCK).T;assert np.isnan(ms[yyd,xxd]).all()
        for msw in np.unique(ms[np.isfinite(ms)]):
            lc,count=ndimage.label(ms==msw,structure=np.array([[0,1,0],[1,1,1],[0,1,0]],int))
            on=lc>0;labels[on]=len(levels)+lc[on]-1;levels.extend([float(msw)]*count)
        hit=np.asarray(groups[(by,bx)],int)
        if len(hit):
            iy,ix=(points[hit]%BLOCK).T
            assert np.isfinite(ms[iy,ix]).all()
            assert np.all(ms[iy,ix]==fields['terminal_water_stage_m'][hit%n])
            np.testing.assert_array_equal(owner[iy,ix],expected[hit]);observed[hit]=labels[iy,ix]
        for neighbour,myrow,n_side in [((by-1,bx),labels[0],0),((by,bx-1),labels[:,0],1)]:
            if neighbour not in borders:continue
            other=borders[neighbour][n_side]
            valid=(myrow>=0)&(other>=0)
            if valid.any():edges.extend(np.unique(np.column_stack((myrow[valid],other[valid])),axis=0).tolist())
        borders[(by,bx)]=(labels[-1].copy(),labels[:,-1].copy())
    for obj in archives.values():obj.close()
    assert np.all(observed>=0)
    labs=np.array(levels);links=np.asarray(edges,int).reshape(-1,2);a,b=links.T;keep=labs[a]==labs[b]
    graph=sparse.coo_matrix((np.ones(keep.sum(),bool),(a[keep],b[keep])),shape=(len(labs),len(labs))).tocsr()
    _,region=connected_components(graph,directed=False)
    np.testing.assert_array_equal(region[observed[:n]],region[observed[n:]])
    assert (h>fields['terminal_water_stage_m'][term]).all()
    with np.load(store/result['supersedes']) as prev:
        k=encode(g);old=encode(prev['grid_rc']);pr=np.argsort(k);ix=pr[np.searchsorted(k[pr],old).clip(max=len(k)-1)]
        same=k[ix]==old
        assert int(same.sum())==result['previous_cells_at_same_locations']
        assert int(np.sum(same&(h[ix]==prev['height_m'])))==result['previous_cells_at_same_height']
    gr=fields['regraded_downstream_step_m_per_km'];adjust=np.isfinite(gr);i=np.flatnonzero(adjust);j=down[i]
    assert (j>=0).all()
    from world_model.lp_fjord_terrain import project,inverse
    lat,lon=inverse(g[:,0]+.5,g[:,1]+.5);scale=project(lat,lon)[2]
    steps=np.linalg.norm(g[i]-g[j],axis=1)*50/(.5*(scale[i]+scale[j]))*.001
    measured=(h[i].astype(float)-h[j].astype(float))/steps
    np.testing.assert_allclose(measured,gr[i],rtol=1.e-5,atol=1.e-6)
    assert np.all((measured>=RANGE[0]-1.e-5)&(measured<=RANGE[1]+1.e-5))
    assert (h[~adjust]==fields['source_reference_floor_m'][~adjust]).all()
    assert np.isin(fields['feature'],authority['omit_slots']).sum()==0
    proof.update(source_reference_heights_verified=True,earlier_absolute_envelope_retested=True,three_active_generated_routes_from_actual_parent_beds=True,unresolved_dry_source_guides=0,all_generated_length_within_measured_Norway_range_km=[empirical['min'],empirical['max']],no_d121_overlap_with=protected_counts,certified_fitted_steps=len(i),corrected_regions_read=sum((ry,rx) in regional for ry,rx in {tuple(v) for v in g//(BLOCK*GROUP)}),
           all_terminal_water_pairs_four_connected_at_matching_stage=True,certified_pairs=n,
           cells_without_current_wet_overlap=len(g),blocks=dict(read_counts),installed_regions=len(archives),
           pending_regions=sorted(pending),pending_region_count=len(pending),local_water_components=len(levels))
    save(args.out/'VERIFY.json',proof)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for k in ('out','work','root'):ap.add_argument('--'+k,type=Path,required=True)
    a=ap.parse_args();a.out.mkdir(exist_ok=True,parents=True)
    try:verify(a)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
