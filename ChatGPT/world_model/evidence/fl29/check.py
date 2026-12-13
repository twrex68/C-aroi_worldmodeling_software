"""Verify every 795 sidewall against measured widths, fixed floors, true raw surface falls and protected heads."""
import argparse
import os
from pathlib import Path
import traceback
import numpy as np
from scipy.spatial import cKDTree
from cearoi_metric_v1 import gc_km
from cearoi_native_geom_v1 import NativeTransform
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from world_model.lp_fjord_terrain import project,inverse
from banks import TILE,INDEX,RELEASE,SOURCE,V1,V2,FRAME,read_field,inlet
from heads import encode

def readback(out):
    base=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=base)
    store=Path('F:/LP-terrain');manifest=load_json(store/'releases'/(RELEASE+'.json'))
    assert file_identity(store/INDEX)==manifest['files'][INDEX]
    index=load_json(store/INDEX)
    bank=read_field(store,RELEASE,TILE);floor=read_field(store,'lp-fjord-revised-795-dry-valley-v1',V1)
    heads=read_field(store,'lp-fjord-exposed-thalwegs-v2',V2)
    assert file_identity(store/SOURCE)==index['source_profiles']
    bc=bank['grid_rc'];fc=floor['dry_grid_rc'];wc=floor['inlet_grid_rc']
    assert not np.isin(encode(bc),encode(heads['grid_rc'])).any()
    upper3=read_field(store,'lp-fjord-exposed-thalwegs-v3','terrain/fjords/s13/exposed-thalwegs-50m-v3.npz')
    ku=encode(upper3['grid_rc']);bcodes=encode(bc)
    expanded=np.concatenate([encode(bc+[j,k]) for j in (-1,0,1) for k in (-1,0,1)])
    v3_cell_hits=int(np.isin(bcodes,ku).sum());v3_neighbours=int(np.isin(ku,expanded).sum())
    assert v3_cell_hits==0 and v3_neighbours==0
    n=len(bc);nf=len(fc)
    grid=np.concatenate((bc,fc,wc));vals=np.r_[bank['height_m'],floor['dry_height_m'],floor['inlet_stage_m']]
    assert n==8808 and len(np.unique(encode(grid)))==len(grid)
    k=encode(grid);order=np.argsort(k);key=k[order]
    def locate(code):
        q=np.searchsorted(key,code);safe=np.minimum(q,len(key)-1)
        return np.where((q<len(key))&(code==key[safe]),order[safe],-1)
    lat,lon=inverse(grid[:,0]+.5,grid[:,1]+.5)
    top=np.zeros(len(grid));best=np.full(len(grid),-1,np.int32)
    saved=locate(encode(bank['raw_receiver_grid_rc']));assert np.all(saved>=0)
    actual=np.zeros(n)
    dirs=[(y,x) for y in (-1,0,1) for x in (-1,0,1) if (y,x)!=(0,0)]
    for dy,dx in dirs:
        new=locate(encode(grid+[dy,dx]));use=new>=0
        if dy and dx:use&=(locate(encode(grid+[dy,0]))>=0)|(locate(encode(grid+[0,dx]))>=0)
        src=np.flatnonzero(use);dst=new[use]
        metres=1000*gc_km(lat[src],lon[src],lat[dst],lon[dst])
        s=(vals[src]-vals[dst])/metres
        cut=src<n;srcb=src[cut];exact=dst[cut]==saved[srcb]
        actual[srcb[exact]]=s[cut][exact]
        upd=s>top[src];best[src[upd]]=dst[upd];top[src[upd]]=s[upd]
    assert np.all(actual>0) and (top[:n]-actual).max()<3.e-7
    assert np.all(best[:n+nf]>=0) and np.all(best[n+nf:]<0)
    assert not np.any(best[n:n+nf]<n),'A retained floor cell drains into a new sidewall'
    # Independently walk the raw globally metric steepest descent, maintaining sink and length.
    sink=np.full(len(grid),-1,np.int32);steps=np.zeros(len(grid),np.int32)
    sink[n+nf:]=np.arange(len(wc))
    for j in np.argsort(vals)[:]:
        if j>=n+nf:continue
        d=best[j];assert vals[d]<vals[j] and sink[d]>=0
        sink[j]=sink[d];steps[j]=1+steps[d]
    first=np.full(len(grid),-1,np.int32)
    first[n:n+nf]=np.arange(nf);first[n+nf:]=-2-np.arange(len(wc))
    for j in np.argsort(vals[:n]):
        first[j]=first[saved[j]]
        assert first[j]!=-1
    np.testing.assert_array_equal(first[:n],bank['first_fixed_index'])
    # Recover all footprint-side distances directly from original profile segments.
    tf=NativeTransform.from_json(base/FRAME)
    with np.load(store/SOURCE) as z:
        root=np.flatnonzero(z['feature_id']=='LP_trunk_795').item();fam=np.flatnonzero(z['root_index']==root)
        off=z['feature_offsets'];pos=z['native_yx'];width=z['width_m'];elev=z['floor_m']
    segidx=np.concatenate([np.arange(off[i],off[i+1]-1) for i in fam])
    segowner=np.concatenate([np.full(off[i+1]-off[i]-1,i) for i in fam])
    sy,sx,scale=project(*tf.latlon(*pos.T))
    ab=np.column_stack((sy,sx));a=ab[segidx];b=ab[segidx+1];v=b-a;L=np.linalg.norm(v,axis=1)
    rad=.5*L+np.maximum(width[segidx]*scale[segidx],width[segidx+1]*scale[segidx+1])/100
    mids=(a+b)*.5;tree=cKDTree(mids)
    groups=tree.query_ball_point(bc+.5,rad.max()+1.)
    ftree=cKDTree(fc);near,nearid=ftree.query(bc,k=12)
    expected=[];inward=[];nearest_anchor_error=0.;tied_stations=0
    for j,buf in enumerate(groups):
        ix=np.array(buf,int);d=v[ix];t=np.clip(np.sum((bc[j]+.5-a[ix])*d,axis=1)/np.maximum(L[ix]**2,1.e-10),0,1)
        si=segidx[ix];met=np.linalg.norm(bc[j]+.5-a[ix]-t[:,None]*d,axis=1)*50/(scale[si]+t*(scale[si+1]-scale[si]))
        depth=(width[si]+t*(width[si+1]-width[si]))*.5-met
        good=depth>=0;assert np.any(good)
        inner=depth[good].max()
        # Multiple signed branches can have identical nearest points. The terrain carries
        # the source feature slot so the independent reader can recover those true ties.
        closest=met[good].min()
        tied=good&(met<=closest+max(.0001,closest*2.e-7))&(segowner[ix]==bank['feature'][j])
        if not tied.any():raise ValueError(('not a closest signed feature',j,bank['feature'][j],closest))
        values=-(elev[si[tied]]+t[tied]*(elev[si[tied]+1]-elev[si[tied]]))
        cand=(1-inner/100)*values
        glacial=values[np.argmin(abs(cand-bank['dry_floor_to_bank_relief_m'][j]))]
        tied_stations+=len(values)>1
        assert -.01<=inner<100.01
        height=(1-inner/100)*glacial
        expected.append(height);inward.append(inner)
        floor_value=bank['target_height_m'][j]-bank['dry_floor_to_bank_relief_m'][j]
        same=near[j]-near[j,0]<1.e-7
        nearest_anchor_error=max(nearest_anchor_error,float(np.min(abs(floor['dry_height_m'][nearid[j,same]]-floor_value))))
    err=np.abs(np.array(expected)-bank['dry_floor_to_bank_relief_m'])
    assert err.max()<.005 and nearest_anchor_error<.0001,(err.max(),nearest_anchor_error)
    rise=bank['height_m']-bank['target_height_m'];assert rise.min()>=-1.e-5
    summary=dict(status='PASS',banks=n,prior_floor=nf,prior_wet=len(wc),full_width_coverage='The complete earlier 8,808-cell eligible flank census is installed.',
        certified_dry_drainage_cells=len(bc)+nf,all_raw_descent_reaches_ruled_inlet=bool(np.all(sink>=0)),upper_head_grid_intersections=0,
        upper_head_v3_cells=int(len(ku)),upper_head_v3_direct_conflicts=v3_cell_hits,upper_head_v3_adjacent_contacts=v3_neighbours,
        maximum_saved_edge_steepest_disagreement_m_per_m=float((top[:n]-actual).max()),original_floor_raw_receiver_changed_to_flank=0,
        observed_inboard_shore_distance_m=[float(np.min(inward)),float(np.max(inward))],independent_r136_relief_error_m=float(err.max()),
        one_feature_tied_nearest_segments=int(tied_stations),
        nearest_fixed_floor_reference_error_m=nearest_anchor_error,raw_downhill_step_count_max=int(steps.max()),distinct_ruled_inlet_receivers=int(len(np.unique(sink[:n]))),
        final_minus_r136_target_m=[float(rise.min()),float(np.median(rise)),float(rise.max())],external_adjacency_cells=int(bank['outer_join'].sum()),release=file_identity(store/'releases'/(RELEASE+'.json')))
    inlet.save(out/'CHECK.json',summary)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',required=True,type=Path);a,_=p.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:readback(a.out)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
