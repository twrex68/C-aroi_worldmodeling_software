"""Compare both original and current D8 routes from all dry 795 cells to the registered marine head."""
import tempfile
from fjord_site import *
from chart import inverse
from cearoi_metric_v1 import gc_km
from world_model.evidence.fs34.view import render

def all_receivers(coords,z,wet,origins,exterior=None):
    """Determine each cell's truly steepest supported neighbour on the physical sphere."""
    if exterior is None:exterior=np.zeros_like(wet)
    absorbing=wet|exterior
    lo=coords.min(0)-2;span=int(np.ptp(coords[:,1]))+5
    linear=(coords[:,0]-lo[0])*span+coords[:,1]-lo[1]
    order=np.argsort(linear);key=linear[order];assert not np.any(np.diff(key)==0)
    def loc(k):
        pos=np.searchsorted(key,k);safe=np.minimum(pos,len(key)-1)
        return np.where((pos<len(key))&(key[safe]==k),order[safe],-1)
    lat,lon=inverse(coords[:,0]+.5,coords[:,1]+.5);best=np.full(len(z),-1,np.int32);slope=np.zeros(len(z))
    for dy,dx in [(y,x) for y in (-1,0,1) for x in (-1,0,1) if x or y]:
        target=loc(linear+dy*span+dx);ok=(target>=0)&~absorbing
        if dy and dx:ok&=(loc(linear+dy*span)>=0)|(loc(linear+dx)>=0)
        s=np.flatnonzero(ok);t=target[s]
        dist=1000.*gc_km(lat[s],lon[s],lat[t],lon[t])
        grade=(z[s].astype(float)-z[t].astype(float))/dist;choice=grade>slope[s]
        si=s[choice];slope[si]=grade[choice];best[si]=t[choice]
    # A strict downhill graph sorts topologically by native elevation.
    endpoints=np.full(len(z),-1,np.int32);steps=np.zeros(len(z),np.int32)
    for j in np.argsort(z):
        pred=best[j]
        if pred<0:endpoints[j]=j
        else:
            assert z[pred]<z[j] and endpoints[pred]>=0
            endpoints[j]=endpoints[pred];steps[j]=steps[pred]+1
    named=np.flatnonzero(origins&~wet);end=endpoints[named];other,qty=np.unique(end[~wet[end]],return_counts=True)
    sorted_by=other[np.argsort(qty)[::-1]];bad=[]
    for tid in sorted_by[:25]:
        bad.append(dict(rc=coords[tid].tolist(),ending_starts=int(np.sum(end==tid)),end=float(z[tid])))
    unique=np.unique(end[wet[end]])
    return dict(signed_dry_origins=len(named),signed_dry_reaching_inlet=int(wet[end].sum()),whole_joint_ground=len(z)-int(wet.sum()),
        all_ground_reaching_inlet=int(wet[endpoints[~absorbing]].sum()),new_ground_leaving_to_proven_upland=int(exterior[endpoints[~absorbing]].sum()),
        new_ground_without_an_outlet=int((~absorbing[endpoints[~absorbing]]).sum()),signed_795_diverted_to_upland=int(exterior[end].sum()),distinct_reached_marine_samples=int(len(unique)),
        longest_route_cells=int(steps[named].max()),unintended_sinks=int(len(other)),failed_receivers=bad,
        signed_connected=bool(wet[end].all())),(best,endpoints,linear,loc)


def main(a):
    recs,raw,canon,cid,tf,region,current=sources();rec=recs['795'];rc=np.array(rec['tile'])
    doc=max(HERE.glob('valley_r*/out/VALLEY.json'),key=lambda p:int(p.parents[1].name[8:]))
    prod=load_json(doc);release=load_json(STORE/prod['release'])
    for k in ('terrain','ownership','candidate_restart'):assert file_identity(STORE/prod[k])==release['files'][prod[k]]
    floor=check.signed_valley('lp-fjord-revised-795-dry-valley-v1','revised-795-dry-valley-50m.npz')
    wall=check.signed_valley('lp-fjord-revised-795-dry-flanks-v1','revised-795-dry-flanks-50m.npz')
    coords=np.concatenate([floor['dry_grid_rc'],wall['grid_rc'],floor['inlet_grid_rc']]);dryn=len(floor['dry_height_m'])+len(wall['height_m'])
    heights=np.r_[floor['dry_height_m'],wall['height_m'],floor['inlet_stage_m']].astype('float32');wet=np.arange(len(heights))>=dryn
    before,_=all_receivers(coords,heights,wet,~wet)
    assert before['signed_connected'] and dryn==129897 and int(wet.sum())==472
    d,aff,crs,base,ref,land,detailed,old=slice_chart(rec,region)
    origin=np.asarray(prod.get('global_origin',rc*SIZE));size=np.asarray(prod.get('shape',[SIZE,SIZE]))
    from rasterio.transform import from_origin
    original_aff=aff;offset=(rc*SIZE-origin).astype(int);aff=from_origin(origin[1]*50.,-origin[0]*50.,50.,50.)
    with rasterio.open(STORE/MASTER) as master,rasterio.open(load_json(APPROVED)['terrain']) as approved:
        base=previous(master,aff,tuple(size));ref=previous(approved,aff,tuple(size))
    land,detailed=region.window(aff,tuple(size))
    d=np.full((2,*size),NO,np.float32);d[:,base[0]!=NO]=base[:,base[0]!=NO]
    for k in ('drawn_pins','shelf'):
        arr=np.zeros(tuple(size),bool);arr[offset[0]:offset[0]+SIZE,offset[1]:offset[1]+SIZE]=old[k];old[k]=arr
    off=coords-origin;inside=((off>=0)&(off<size)).all(1);assert not wet[inside].any()
    changed=np.zeros(tuple(size),bool);changed[tuple(off[inside].T)]=True
    with np.load(STORE/prod['ownership']) as m:
        np.testing.assert_array_equal(m['derivative'],changed)
        protected=m['protected'];assert not m['exit_seeds'][~changed].any()
        ext=m['outside_rc'].copy() if 'outside_rc' in m else np.empty((0,2),int)
        outward=m['outside_target_m'].copy() if 'outside_target_m' in m else np.array([])
        external_donors=np.argwhere(m['upland_edge']) if 'upland_edge' in m else np.empty((0,2),int)
    # Independently compare the independent fixed surfaces and author constraints.
    remaining=(base[0]!=NO)&~changed;protected_inputs=remaining|(ref[0]!=NO)|(land&~detailed)|old['drawn_pins']|old['shelf']
    np.testing.assert_array_equal(protected_inputs,protected)
    with rasterio.open(STORE/prod['terrain']) as src:
        assert src.shape==tuple(size) and src.transform==aff and src.crs==crs
        new=src.read();np.testing.assert_array_equal(new[:,protected],d[:,protected])
        assert np.all(new[1]==NO) and np.all(new[0]>0.) and np.isfinite(new[0]).all()
        from types import SimpleNamespace
        core=np.s_[offset[0]:offset[0]+SIZE,offset[1]:offset[1]+SIZE]
        raw_routes=check.routes(rec,SimpleNamespace(transform=original_aff),new[:,core[0],core[1]],base[:,core[0],core[1]],raw,tf)
    # Merge the actual raster into the 76-member signed catchment. All external
    # banks, floor cells, inlet beds and fixed sea surface retain the source values.
    iy,ix=np.where(~changed);full=np.concatenate([coords,np.column_stack([iy,ix])+origin])
    z=heights.copy();z[inside]=new[0][tuple(off[inside].T)]
    z=np.r_[z,new[0,iy,ix]];wet=np.r_[wet,np.zeros(len(iy),bool)]
    origins=np.arange(len(z))<dryn
    if len(ext):
        assert len(ext)==len(external_donors) and np.all(np.abs(ext-external_donors).sum(axis=1)==1)
        slopes=(new[0][tuple(external_donors.T)]-outward)/50.
        assert np.all(slopes>0) and np.all(~((ext>=0)&(ext<size)).all(axis=1))
        ext,indices=np.unique(ext,axis=0,return_index=True)
        n0=len(z);z=np.r_[z,outward[indices]];full=np.vstack([full,ext+origin])
        wet=np.r_[wet,np.zeros(len(ext),bool)];origins=np.r_[origins,np.zeros(len(ext),bool)]
        exterior=np.arange(len(z))>=n0
    else:exterior=np.zeros_like(wet)
    after,(targets,endpoints,lookup,loc)=all_receivers(full,z,wet,origins,exterior)
    bad=full[np.flatnonzero(origins&~wet[endpoints])]
    routes_file=a.out/'ROUTES.npz'
    np.savez_compressed(routes_file,grid_rc=full.astype('int32'),height_m=z,receiver_index=targets,terminal_index=endpoints,
        enrolled_795_dry=origins,marine_inlet=wet,ordinary_external_receiver=exterior)
    with np.load(routes_file) as exact:
        src=np.flatnonzero(exact['receiver_index']>=0)
        target=exact['receiver_index'][src]
        assert np.all(exact['height_m'][src]>exact['height_m'][target])
        assert np.all(np.max(np.abs(exact['grid_rc'][src]-exact['grid_rc'][target]),axis=1)==1)
        np.testing.assert_array_equal(exact['terminal_index'][src],exact['terminal_index'][target])
    route_id=file_identity(routes_file)
    native=render(a.out,dict(terrain=prod['terrain'],release=prod['release']),'795-native.png')
    from PIL import Image
    with Image.open(a.out/'795-native.png') as im:
        im.crop((int(offset[1]),int(offset[0]),int(offset[1]+SIZE),int(offset[0]+SIZE))).save(a.out/'795-original-square.png')
        im.crop((140,int(offset[0]-32),300,int(offset[0]+100))).resize((320,264),Image.Resampling.NEAREST).save(a.out/'795-north-bank.png')
    wetcoords=floor['inlet_grid_rc'];minmax=[]
    with rasterio.open(STORE/MASTER) as src:
        # Exact whole original inlet lookup from the actual native reference, using
        # its registered global 50 m chart rather than a cartographic render.
        flatx=(wetcoords[:,1]+.5)*50.;flaty=-(wetcoords[:,0]+.5)*50.
        measured=np.array(list(src.sample(np.column_stack([flatx,flaty]))))
        np.testing.assert_array_equal(measured[:,0],floor['inlet_bed_m']);np.testing.assert_array_equal(measured[:,1],floor['inlet_stage_m'])
        minmax=[float(measured[:,0].min()),float(measured[:,0].max())]
    steps=[];default=[]
    for dim in (0,1):
        left=[slice(None),slice(None)];right=left.copy();left[dim]=slice(None,-1);right[dim]=slice(1,None);left,right=tuple(left),tuple(right)
        both=changed[left]&changed[right]
        steps.extend(abs(new[0][left][both]-new[0][right][both]));default.extend(abs(base[0][left][both]-base[0][right][both]))
    save(a.out/'PROOF.json',dict(terrain=prod['terrain'],release=prod['release'],identity=prod['identity'],registry=prod['registry'],built=str(doc.relative_to(HERE)),
        protected_independent_here=int(protected.sum()),drainage_identity=route_id,original_global_795_floor_and_flank=before,current_total_795_routes=after,
        wet_head_exact_native_samples=len(wetcoords),inlet_bed_range_m=minmax,native_routes=raw_routes,old_generated_changed=int((new[0][changed]!=base[0][changed]).sum()),
        original_step_p50_p95_p99_max_m=np.percentile(default,[50,95,99,100]).tolist(),new_step_p50_p95_p99_max_m=np.percentile(steps,[50,95,99,100]).tolist(),
        unreached_signed_samples_on_local_square=int(((bad>=rc*SIZE)&(bad<(rc+1)*SIZE)).all(axis=1).sum()),native_relief=native,
        verified_source_ruling='D-121 fixes water in the short inlet, the revised bank and a dry glacial valley draining back to that inlet. Its earlier land heights were computed in fd29 and fl29.'))
if __name__=='__main__':dispatch(main)
