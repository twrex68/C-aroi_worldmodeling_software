"""Build the actual dry shore, round free interfluves, and select fine-grid drainage to the existing fjord."""
import hashlib,os,tempfile
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from landform import neighbors,eased,gradnoise,rock
from routing import direction,fill
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
def round_shoulders(z,p,regional,raw_slope,net,step,box,h,w,ns,ew):
    gy,gx=np.indices((h,w));yy=(gy+.5)/h-.5;xx=(gx+.5)/w-.5;ids_by_q={tuple(c):k for k,c in enumerate(p)}
    axis=cKDTree((net[0]+net[1])*.5);out=z.copy();halo=72
    for section in np.unique(p//12,axis=0):
        ids=np.flatnonzero(((p//12)==section).all(axis=1)&(raw_slope>.09))
        if len(ids)==0:continue
        lo=p[ids].min(axis=0)*[h,w]-halo;hi=(p[ids].max(axis=0)+1)*[h,w]+halo
        tiles=np.zeros(hi-lo);ok=np.zeros(tiles.shape,bool)
        for y0 in range(lo[0]//h,(hi[0]-1)//h+1):
            for x0 in range(lo[1]//w,(hi[1]-1)//w+1):
                j=ids_by_q.get((y0,x0))
                if j is None:continue
                y,x=p[j]*[h,w]-lo;top,left=max(0,y),max(0,x);bot,rt=min(tiles.shape[0],y+h),min(tiles.shape[1],x+w)
                tiles[top:bot,left:rt]=z[j,top-y:bot-y,left-x:rt-x];ok[top:bot,left:rt]=True
        d=nd.distance_transform_edt(~ok,return_indices=True,return_distances=False)
        tiles=tiles[tuple(d)];sig=(410./ns,410./ew[ids].mean());sm=.76*nd.gaussian_filter(tiles,sig)+.24*nd.gaussian_filter(tiles,np.array(sig)*.44)
        broad=nd.gaussian_filter(tiles,np.array(sig)*1.95)
        for k in ids:
            y=(p[k,0]+yy)*step[0];x=(p[k,1]+xx)*step[1]
            i,j=axis.query(np.column_stack((y.ravel(),x.ravel())))
            wid=net[2][j,3];dist=np.maximum(0.,i-.06)
            free=eased((dist-np.clip(wid*.44,.022,.24))/(.72+wid)).reshape((h,w))*min(1.,raw_slope[k])
            sy,sx=p[k]*[h,w]-lo
            dy=.85*gradnoise(y,x,4.4,.51,162)+.42*gradnoise(y,x,1.64,-.75,473)
            dx=.94*gradnoise(y,x,5.26,-.88,321)+.49*gradnoise(y,x,1.85,.59,236)
            uv=[sy+gy+free*dy*1000/ns,sx+gx+free*dx*1000/ew[k]]
            smooth=nd.map_coordinates(sm,uv,order=1)
            topography=smooth-nd.map_coordinates(broad,uv,order=1)
            grain=(.25*rock(y,x)+3.1*gradnoise(y,x,1.9,.93,578,1.45)+.61*gradnoise(y,x,.31,.73,538))
            out[k]=z[k]+free*(smooth+grain*(.25+.75*eased((topography+8.)/16.))-z[k])
    return out


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY);store=Path(policy['destination']);geo=HERE/'prepare_r1/out/GEOGRAPHY.npz'
    with np.load(geo) as f:
        box=f['bbox'];dry=f['dry'];marine=f['marine'];signed=f['signed'];hill=f['hill_share'];rough=f['rough_share'];ice=f['ice_share']
        bed=f['terminal_prior'];bg=f['background'];step=f['step_km'];h,w=map(int,f['subdivision']);lat,lon,dy,dx=map(float,[f['lat'],f['lon'],f['dy'],f['dx']])
    declared.require_inside('lp',box.tolist(),root=root)
    rows=np.argwhere(dry|marine);p=rows+box[:2];srcidx=tuple(rows.T);ruled=signed[srcidx];sea0=marine[srcidx]
    tid=int(np.flatnonzero(sea0).item());priorwet=np.isfinite(bed[1])
    ns=10512070.*np.radians(dy);ew=10512070.*np.radians(dx)*np.cos(np.radians(lat-p[:,0]*h*dy))
    assert max(ns,ew.max())<=50.001
    parts=sorted((load_json(s) for s in HERE.glob('carve_r*/out/CARVED.json')),key=lambda q:q['index'])
    assert len(parts)==5 and [v['index'] for v in parts]==list(range(5)) and len(set(v['source_key'] for v in parts))==1
    z=np.empty((len(p),h,w));stored=np.zeros(len(p),bool);curves=None
    for part in parts:
        release=store/part['release']['manifest'];assert file_identity(release)['sha256']==part['release']['sha256']
        reg=load_json(release)
        for name,ident in reg['files'].items():
            assert file_identity(store/name)==ident
            if name.endswith('curved-valley-controls.npz'):curves=store/name
        with np.load(store/part['restart']) as f:
            index=f['index'];assert not stored[index].any();stored[index]=True
            np.testing.assert_array_equal(p[index],f['coords']);z[index]=f['height']
    assert stored.all() and curves
    with np.load(curves) as f:series=[f[q] for q in ('start_yx_km','end_yx_km','start_area_age_development_width_depth')]
    field=np.maximum.reduce((hill[srcidx],.79*rough[srcidx],.85*ice[srcidx]))
    z=round_shoulders(z,p,bg,field,series,step,box,h,w,ns,ew)
    # The coast chart identifies which part of the registered throat is water. Extend the dry bank only
    # in the connected approach, tapering away a native square's artificial corners.
    station=load_json(HERE/'choose_r2/out/RECEIVER.json')['selected'];center=np.array(station['fine_rc'])
    gy,gx=np.indices((h,w));yy=(gy+.5)/h-.5;xx=(gx+.5)/w-.5
    a,b=station['direction'];assert a==-1 and b==0
    left=ns*(gy-center[0])/1000.;right=ew[tid]*(gx-center[1])/1000.
    along=np.clip(gy/max(center[0],1),0,1);curv=(1-along)*(.47*w-center[1])+.1*w*np.sin(np.pi*along)
    side=abs((gx-center[1]-curv)*ew[tid]/1000.)
    allowed=(gy<=center[0]+int(np.ceil(300/ns)))&(side<=.39+.65*(1-along)**1.4)&~priorwet
    # Prefer the named shallow terminal margin and leave the far wall to the earlier fjord sector.
    shallow=priorwet&(np.hypot(left,right)<.39)&(bed[0]>-23.)
    deep=priorwet&~shallow
    keep=allowed&(~nd.binary_dilation(deep,structure=np.ones((3,3)))|nd.binary_dilation(shallow))
    labels,_=nd.label(keep)
    connected=np.unique(labels[0]);connected=connected[connected>0];keep=np.isin(labels,connected)
    assert np.any(nd.binary_dilation(keep)&shallow)
    valid=np.ones(z.shape,bool);valid[tid]=keep|priorwet;wet=np.zeros_like(valid);wet[tid]=priorwet
    wp=np.column_stack(np.where(priorwet)).astype(float)
    for k,q in enumerate(p):
        if np.linalg.norm((q-p[tid])*step)>8.:continue
        y=(q[0]-p[tid,0])*h+gy;x=(q[1]-p[tid,1])*w+gx
        real_d=cKDTree(wp*[ns/1000.,ew[tid]/1000.]).query(np.column_stack((y.ravel()*ns/1000.,x.ravel()*ew[tid]/1000.)))[0].reshape((h,w))
        ty=(q[0]+yy)*step[0];tx=(q[1]+xx)*step[1]
        trough_head=np.hypot((y-center[0])*ns/1000.,(x-center[1])*ew[tid]/1000.)
        sway=gradnoise(ty,tx,2.1,.72,493)
        apron=real_d*(.72+4.3*eased(trough_head/1.7))+.69*real_d**1.36
        apron+=eased(real_d/.95)*(.17*rock(ty,tx)+2.5*sway)
        apron=np.maximum(.001+real_d*.15,apron)
        mix=eased((real_d-.6)/4.1)
        z[k]=mix*z[k]+(1-mix)*apron
        if k==tid:z[k]=apron
    localbase=[]
    for k in np.flatnonzero(ruled):
        val=nd.map_coordinates(bg,[rows[k,0]+yy,rows[k,1]+xx],order=1)
        z[k]=np.clip(z[k],val-99.8,val+99.8);localbase.append(val)
    z[wet]=0.
    nb=neighbors(p);final=fill(z,valid,wet,nb,ns,ew);assert np.isfinite(final[valid]).all()
    final[~valid]=np.nan;code=direction(final,valid,wet,nb,ns,ew)
    newdry=valid&~wet;assert np.all(code[newdry]>0) and np.all(code[~newdry]==0) and np.min(final[newdry])>0.
    diff=final[ruled]-np.array(localbase);assert diff.min()>=-100.001 and diff.max()<=100.001
    moved=final[newdry]-z[newdry];change=final[ruled]-z[ruled]
    key=parts[0]['source_key']
    data=dict(coords=p,marine=sea0,ruled=ruled,height=final,codes=code,terminal_index=tid,terminal_valid=valid[tid],terminal_wet=priorwet,
         terminal_bed=bed[0],subdivision=[h,w],lat=lat,lon=lon,dy=dy,dx=dx)
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        tmp=Path(folder);payload=tmp/'terrain-and-drainage.npz';np.savez_compressed(payload,**data)
        name=f'restart/hill-country/22-53-{key}/terrain-and-drainage.npz'
        ident=file_identity(payload);receipt=publish(store,f'hill-country-22-53-northern-terrain-{key}',{name:(payload,ident)},
               dict(inputs=[q['release'] for q in parts],field='final banks and strict D8',receiver=station),policy,tmp)
        assert ident==file_identity(store/name)
    write(args.out/'TERRAIN.json',dict(status='PASS',source_key=key,restart=name,restart_identity=ident,release=receipt,geography=file_identity(geo),geometry=file_identity(HERE/'landform.py'),
        dry=int(newdry.sum()),regular_dry=int(dry.sum()*h*w),new_terminal_dry=int(keep.sum()),existing_terminal_wet=int(priorwet.sum()),signed=int(ruled.sum()*h*w),
        signed_residual_range_m=[float(diff.min()),float(diff.max())],signed_fill_over_1m=int(np.sum(change>1.)),all_fill_over_1m=int(np.sum(moved>1.)),
        signed_fill_p50_p90_p99_m=np.percentile(change,[50,90,99]).tolist(),all_fill_p50_p90_p99_m=np.percentile(moved,[50,90,99]).tolist(),
        source_existing_fjord_stage_m=station['stage'],max_cell_m=max(float(ns),float(ew.max())),controls=curves.relative_to(store).as_posix()))
if __name__=='__main__':dispatch(main)
