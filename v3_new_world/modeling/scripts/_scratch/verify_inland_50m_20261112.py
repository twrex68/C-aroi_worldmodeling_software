"""Independent saved-array, full-neighbor, window and segment verification.

Reuse published contracts, metric constants and compiled graph accumulation.
Never invoke the terrain producer or its descriptor implementation.
"""
from pathlib import Path
import argparse,hashlib,json,math,time,traceback
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from numba import njit
from scipy.spatial import cKDTree
import cearoi_metric_v1 as M
import cearoi_route_v3 as route
import cearoi_erosion_v4 as E
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';D=B/'lp5012'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();a.out.mkdir(exist_ok=False)

@njit(cache=False)
def physical_relief(z,mask,dy,dx):
    """Rectangle extrema: interior knots, four interpolated edges and corners."""
    values=[]
    for y in range(0,z.shape[0],max(1,int(round(250./dy)))):
        ya=y-500/dy;yb=y+500/dy
        if ya<0 or yb>z.shape[0]-1:continue
        yl=int(np.floor(ya));yh=int(np.ceil(yb))
        for x in range(0,z.shape[1],max(1,int(round(250./dx[y])))):
            xa=x-500/dx[y];xb=x+500/dx[y]
            if xa<0 or xb>z.shape[1]-1:continue
            xl=int(np.floor(xa));xh=int(np.ceil(xb));valid=True
            for yy in range(yl,yh+1):
                for xx in range(xl,xh+1):
                    if not mask[yy,xx]:valid=False
            if not valid:continue
            low=np.inf;high=-np.inf
            for yy in range(int(np.ceil(ya)),int(np.floor(yb))+1):
                for xx in range(int(np.ceil(xa)),int(np.floor(xb))+1):
                    low=min(low,z[yy,xx]);high=max(high,z[yy,xx])
            for yy in (ya,yb):
                iy=int(np.floor(yy));fy=yy-iy;ky=min(iy+1,z.shape[0]-1)
                for xx in range(int(np.ceil(xa)),int(np.floor(xb))+1):
                    v=(1-fy)*z[iy,xx]+fy*z[ky,xx];low=min(low,v);high=max(high,v)
            for xx in (xa,xb):
                ix=int(np.floor(xx));fx=xx-ix;kx=min(ix+1,z.shape[1]-1)
                for yy in range(int(np.ceil(ya)),int(np.floor(yb))+1):
                    v=(1-fx)*z[yy,ix]+fx*z[yy,kx];low=min(low,v);high=max(high,v)
                for yy in (ya,yb):
                    iy=int(np.floor(yy));fy=yy-iy;ky=min(iy+1,z.shape[0]-1)
                    v=(1-fy)*((1-fx)*z[iy,ix]+fx*z[iy,kx])+fy*((1-fx)*z[ky,ix]+fx*z[ky,kx])
                    low=min(low,v);high=max(high,v)
            values.append(high-low)
    return np.asarray(values)

try:
    started=time.perf_counter();candidate=D/'candidate_r1/out';entry=read(candidate/'journal/commit-000001.json');state=read(candidate/'REPORT.json')
    assert entry['state']==state;blob=candidate/'journal'/entry['blob']['path'];assert sha(blob)==entry['blob']['sha256']
    assert blob.stat().st_size==entry['blob']['bytes'];p=read(D/'prepare_r1/out/PROFILE.json');assert state['profile']==p
    for rel,digest in p['code'].items():assert sha(R/rel)==digest,rel
    for item in p['inputs'].values():assert sha(R/item['path'])==item['sha256']
    with np.load(blob,allow_pickle=False) as f:arr={key:f[key] for key in f.files}
    assert len(arr)==16
    with np.load(R/p['inputs']['terrain']['path'],allow_pickle=False) as f:
        for key in f.files:assert np.array_equal(arr['baseline_m' if key=='height_m' else key],f[key])
    request=read(R/p['authority']['request']['path']);interface=read(R/request['profile']['path'])
    with np.load(R/request['controls']['path'],allow_pickle=False) as f:control={key:f[key] for key in f.files}
    z=arr['height_m'];h,w=z.shape;n=z.size;frame=p['metric_frame'];fixed=arr['authored_fixed']|arr['context_fixed'];ports=arr['outlets'];mask=arr['measurement_mask']
    assert z.dtype==np.float32 and (h,w)==(4179,2839) and np.isfinite(z).all()
    for key in ('height_m','initial_m','carved_m'):assert np.array_equal(arr[key][fixed],arr['baseline_m'][fixed])
    assert float(z[tuple(interface['anchor_yx'])])==interface['anchor_height_m']
    delta=z.astype(float)-arr['carved_m'];assert np.array_equal(delta,arr['conditioning_delta_m'])
    assert np.all(delta<=0) and float(-delta.min())<=p['connectivity']['max_cut_m']
    for key in ('height_m','initial_m','carved_m'):assert np.all(arr[key]>=arr['feasibility_floor_m'])
    desired=arr['requested_initial_delta_m'];adjustment=arr['initial_bound_adjustment_m']
    assert np.all(adjustment>=0) and np.all(adjustment[desired>=0]==0) and np.all(adjustment[desired<0]<=-desired[desired<0])
    assert np.array_equal((arr['baseline_m'].astype(float)+desired+adjustment).astype(np.float32),arr['initial_m'])
    # Independent 8-neighbor arithmetic on the saved field and retained halo.
    halo=np.empty((h+4,w+4),np.float32);halo[2:-2,2:-2]=z
    fy,fx=control['halo_yx'].T;halo[fy+2,fx+2]=control['halo_height_m']
    north_km=float(np.float32(frame['dlat_deg']*M.KM_PER_DEG))
    latitude=frame['lat_n']-(np.arange(h)+.5)*frame['dlat_deg'];dx=((frame['dlon_deg']*M.KM_PER_DEG*np.cos(np.radians(latitude))).astype(np.float32).astype(float))*1000;dy=north_km*1000
    dirs=[(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
    def choose(yy,xx):
        yy,xx=np.broadcast_arrays(yy,xx);here=halo[yy+2,xx+2].astype(float)
        best=np.full(yy.shape,-1.);ry=np.full(yy.shape,-999,np.int32);rx=ry.copy()
        lat=frame['lat_n']-(yy+.5)*frame['dlat_deg'];east=(frame['dlon_deg']*M.KM_PER_DEG*np.cos(np.radians(lat))).astype(np.float32).astype(float)
        for sy,sx in dirs:
            yt,xt=yy+sy,xx+sx;neighbor=halo[yt+2,xt+2];length=np.hypot(sy*north_km,sx*east)*1000
            slope=(here-neighbor)/length;take=(neighbor<here)&(slope>best)
            best[take]=slope[take];ry[take]=yt[take];rx[take]=xt[take]
        return ry,rx
    actual=arr['receiver'];exits=[]
    for start in range(0,h,64):
        yy=np.arange(start,min(start+64,h))[:,None];xx=np.arange(w)[None,:];ry,rx=choose(yy,xx)
        out=(ry>=-1)&((ry==-1)|(ry==h)|(rx==-1)|(rx==w));iy,ix=np.nonzero(out)
        exits.extend(zip((iy+start).tolist(),ix.tolist(),ry[out].tolist(),rx[out].tolist()))
        expected=np.where((ry>=0)&(ry<h)&(rx>=0)&(rx<w),ry*w+rx,-1)
        assert np.array_equal(expected,actual[start:start+len(yy)])
    assert sorted(exits)==sorted(map(tuple,control['outgoing_yxyx']))
    first=(fy>=-1)&(fy<=h)&(fx>=-1)&(fx<=w);gy,gx=fy[first],fx[first];ry,rx=choose(gy,gx)
    inward=(ry>=0)&(ry<h)&(rx>=0)&(rx<w)
    assert sorted(zip(gy[inward],gx[inward],ry[inward],rx[inward]))==sorted(map(tuple,control['incoming_yxyx']))
    outgoing=control['outgoing_yxyx'];oy,ox,ty,tx=outgoing.T
    assert np.array_equal(z[oy,ox].astype(float)-halo[ty+2,tx+2],control['outgoing_drop_m'])
    lengths=np.hypot((ty-oy)*north_km,(tx-ox)*dx[oy]/1000)*1000
    np.testing.assert_allclose(lengths,control['outgoing_length_m'],rtol=2e-7,atol=1e-6)
    r=actual.ravel();linked=r>=0;assert np.all(z.ravel()[linked]>z.ravel()[r[linked]])
    roots=np.arange(n,dtype=np.int32);roots[linked]=r[linked]
    for _ in range(n.bit_length()+1):
        nxt=roots[roots]
        if np.array_equal(nxt,roots):break
        roots=nxt
    else:raise AssertionError('Cycle in saved receivers')
    reached=ports.ravel()[roots];pits=np.flatnonzero((r<0)&~ports.ravel())
    assert len(pits)==state['generation']['raw_interior_terminals']
    # Independent measurement-domain oracle uses the actual full fixed-point tree.
    yy,xx=np.nonzero(fixed);la=frame['lat_n']-(yy+.5)*frame['dlat_deg'];lo=frame['lon_w']+(xx+.5)*frame['dlon_deg']
    tree=cKDTree(M.unit_xyz(la,lo))
    print('Saved arrays, raw receivers and all boundary crossings verified.',flush=True)
    # Eligibility only asks whether the nearest fixed centre is within the
    # 1000 m taper. Bound search at 1001 m: an absent neighbor certifies the
    # cell is outside; a returned neighbor still gets the exact sphere metric.
    search_bound=2*np.sin((p['context_taper_m']+1)/(2000*M.RADIUS_KM))
    for start in range(0,n,65536):
        ids=np.arange(start,min(start+65536,n));yy,xx=np.divmod(ids,w)
        la=frame['lat_n']-(yy+.5)*frame['dlat_deg'];lo=frame['lon_w']+(xx+.5)*frame['dlon_deg']
        chord,_=tree.query(M.unit_xyz(la,lo),workers=1,distance_upper_bound=search_bound);distance=2000*M.RADIUS_KM*np.arcsin(np.clip(chord/2,0,1))
        assert np.array_equal(mask.ravel()[ids],distance>=p['context_taper_m'])
    del tree,halo
    print('Every measurement-mask cell independently verified.',flush=True)
    # Reconstruct physical detrend coordinates directly from the definition.
    phi=np.radians(latitude)[:,None];phi0=np.radians(frame['lat_n']-h*frame['dlat_deg']/2)
    lon=frame['lon_w']+(np.arange(w)+.5)*frame['dlon_deg'];dl=np.radians(lon-(frame['lon_w']+w*frame['dlon_deg']/2))[None,:]
    radius=M.KM_PER_DEG*180/np.pi*1000;east=radius*np.cos(phi)*np.sin(dl)
    north=radius*(np.cos(phi0)*np.sin(phi)-np.sin(phi0)*np.cos(phi)*np.cos(dl))
    # The descriptor multiplies its float32 row-vector length by 1000 before
    # promotion, whereas routing promotes the vector first. Preserve that
    # published arithmetic explicitly, rather than comparing two metrics.
    measure_dx=((dx/1000).astype(np.float32)*np.float32(1000)).astype(float)
    inner=sliding_window_view(mask,(3,3)).all(axis=(-1,-2));design=np.column_stack((np.ones(int(mask.sum())),east[mask],north[mask]))
    phase_checks={}
    for phase,key in (('initial','initial_m'),('carved','carved_m'),('final','height_m')):
        field=arr[key].astype(float);published=state['measurements'][phase]
        gy=(field[2:,1:-1]-field[:-2,1:-1])/(2*dy);gx=(field[1:-1,2:]-field[1:-1,:-2])/(2*measure_dx[1:-1,None])
        slopes=np.degrees(np.arctan(np.hypot(gy,gx)))[inner]
        np.testing.assert_allclose(np.percentile(slopes,[50,90]),[published['slope_p50_deg'],published['slope_p90_deg']],rtol=1e-10,atol=1e-9)
        relief=physical_relief(field,mask,dy,measure_dx);assert len(relief)==published['relief_1km_mw_m_centres']
        np.testing.assert_allclose(np.median(relief),published['relief_1km_mw_m'],rtol=1e-10,atol=1e-7)
        coef=np.linalg.lstsq(design,field[mask],rcond=None)[0];detrend=field-(coef[0]+coef[1]*east+coef[2]*north);rms=[];pair_total=0
        for lag in (100.,200.,400.,800.,1600.):
            total=0.;count=0
            for y in range(h):
                length=lag/measure_dx[y];low=int(math.floor(length));high=int(math.ceil(length));f=length-low;limit=w-high
                eligible=sliding_window_view(mask[y],high+1).all(axis=-1)
                inc=(1-f)*detrend[y,low:low+limit]+f*detrend[y,high:]-detrend[y,:limit]
                total+=float(np.sum(inc[eligible]**2));count+=int(eligible.sum())
            length=lag/dy;low=int(math.floor(length));high=int(math.ceil(length));f=length-low;limit=h-high
            eligible=sliding_window_view(mask,high+1,axis=0).all(axis=-1)
            inc=(1-f)*detrend[low:low+limit]+f*detrend[high:]-detrend[:limit]
            total+=float(np.sum(inc[eligible]**2));count+=int(eligible.sum());published_lag=published['structure_increments'][str(lag)]
            assert count==published_lag['pairs'];np.testing.assert_allclose(total/count,published_lag['mean_square_m2'],rtol=1e-9,atol=1e-8)
            rms.append(np.sqrt(total/count));pair_total+=count
        hurst=float(np.polyfit(np.log([100,200,400,800,1600]),np.log(rms),1)[0])
        np.testing.assert_allclose(hurst,published['structure_hurst'],atol=1e-9)
        phase_checks[phase]=dict(slope_cells=len(slopes),complete_windows=len(relief),complete_segment_pairs=pair_total)
        print('Independent descriptors verified: '+phase,flush=True)
    del design,field,detrend,east,north,gy,gx,inc
    order,acyclic=route.kahn_order(r,np.ones(n,bool));assert acyclic
    # Existing area kernel expects downstream-first order; Kahn is upstream-first.
    area_row=frame['dlat_deg']*frame['dlon_deg']*M.KM_PER_DEG**2*np.cos(np.radians(latitude))
    area=np.broadcast_to(area_row[:,None],z.shape).copy();acc=np.zeros(n,float)
    E.accumulate_area(order[::-1],r,area.ravel(),acc);channels=acc.reshape(z.shape)>=.1
    np.savez_compressed(a.out/'DRAINAGE.npz',channels=channels,major_channels=acc.reshape(z.shape)>=1.,pits=((actual<0)&~ports))
    cy,cx=np.nonzero(channels&(actual>=0));targets=actual[cy,cx];ty,tx=np.divmod(targets,w)
    bins={str(direction):int(np.sum((ty-cy==direction[0])&(tx-cx==direction[1]))) for direction in dirs}
    g=state['generation'];volume=float(np.sum(delta*area))*1e6
    # Direct angular metric versus the installed synthetic affine registration.
    # Bound registration roundoff separately from float32 routing-vector length.
    np.testing.assert_allclose(volume,g['conditioning_volume_m3'],rtol=1e-8,atol=1e-5)
    report=dict(verification_passed=True,candidate_drainage_pass=bool(reached.all()),cells=n,fixed_cells=int(fixed.sum()),
        all_cells_reach_declared_receiving_boundary=bool(reached.all()),unconnected_cells=int((~reached).sum()),raw_interior_pits=len(pits),
        every_raw_receiver_recomputed=True,all_boundary_interfaces_exact=True,incoming_edges=len(control['incoming_yxyx']),outgoing_edges=len(outgoing),
        all_saved_stages_fixed_exact=True,anchor_height_m=float(z[tuple(interface['anchor_yx'])]),maximum_cut_m=float(-delta.min()),
        maximum_raise_m=float(max(0,delta.max())),conditioning_cells=int(np.count_nonzero(delta)),phases=phase_checks,
        direct_angular_cut_volume_m3=-volume,volume_difference_m3=volume-g['conditioning_volume_m3'],
        measurement_mask_independently_checked=True,initial_adjustment_reconstructed=True,channel_cells=int(channels.sum()),channel_direction_counts=bins,
        candidate_report_sha256=sha(candidate/'REPORT.json'),checkpoint_blob_sha256=sha(blob),profile_sha256=sha(D/'prepare_r1/out/PROFILE.json'),
        drainage_sha256=sha(a.out/'DRAINAGE.npz'),reference_ranges=state['reference_comparisons'],scientific_acceptance=False,novelty_qualified=False,
        complete_sea_connection=False,worker_seconds=time.perf_counter()-started)
    (a.out/'VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,indent=2))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
