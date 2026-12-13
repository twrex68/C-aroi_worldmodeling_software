"""Independently route the fine elevations with their full native coast and rebuild tributary profiles."""
from pathlib import Path
import os
import numpy as np
from scipy import ndimage
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from world_model.lp_district_window import INPUTS,grid_window
from cearoi_metric_v1 import RADIUS_KM
from census import cli,HERE,EV,save
from shore import reader,MOVES

def resolved(store,delta):
    b=load_json(store/'restart/P9/upper-hills/build.json')
    surface,new,old,wet,code,lat,lon=reader.joined(store,b,store/'restart/P9/upper-hills/hills.npz')
    with np.load(delta) as z:
        np.testing.assert_equal(lat,z['latitude']);np.testing.assert_equal(lon,z['longitude'])
        pos=z['changed_land_flat'];rec=z['changed_receiver_flat'];extra=z['new_sea_flat']
        assert np.isfinite(surface.ravel()[pos]).all() and not np.any(wet.ravel()[pos])
        assert np.all(z['regraded_land_m']!=surface.ravel()[pos]) and not np.isfinite(surface.ravel()[extra]).any()
        surface.ravel()[pos]=z['regraded_land_m'];surface.ravel()[extra]=0
        code.ravel()[rec]=z['changed_receiver_code']
    return b,surface,new,old,wet,code,lat,lon

def run(work,out):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(EV/'rg28/EXTERNAL_RETENTION.json')['destination'])
    record=sorted(HERE.glob('shore_r*/out/SHORE.json'))[-1];summary=load_json(record)
    delta=record.parent/'SHORE.npz';assert file_identity(delta)==summary['overlay']
    b,field,new,old,wet,code,lat,lon=resolved(store,delta)
    a,bx,c,d=b['native_bbox'];declared.require_inside('lp',[a-1,bx-1,c+1,d+1],root=root)
    f=b['frame'];sy,sx=f['sub_y'],f['sub_x'];h,w=field.shape;active=code!=255;sea=code==8
    fresh=wet&~sea;dry=(new|old)&~wet
    with np.load(store/'restart/P9/upper-hills/native-inputs.npz') as inp:
        raw=inp['source'];guide=inp['route'];accepted=inp['valid'];srcwater=inp['water']
        peak=inp['expected_plain_m']+.35*inp['envelope_m']
    cls=grid_window(root/INPUTS['partition'][0],'cls',b['native_bbox'])
    lake=grid_window(root/INPUTS['partition'][0],'lake_id',b['native_bbox'])
    iy=np.arange(h)//sy;ix=np.arange(w)//sx;water_native=(cls==0)&(lake==0)
    assert (water_native[srcwater]).all()
    expected=ndimage.binary_dilation(new|old,np.ones((3,3),bool))&srcwater[np.ix_(iy,ix)]
    assert np.array_equal(expected,sea),'Native shoreline or diagonal marine contact lost'
    assert np.all(field[sea]==0.) and np.all(field[dry]>0.)
    ns=RADIUS_KM*1000*np.radians(-np.diff(lat).mean());ew=RADIUS_KM*1000*np.cos(np.radians(lat))*np.radians(np.diff(lon).mean())
    row_area=RADIUS_KM**2*np.radians(f['dlon_deg'])*(np.sin(np.radians(lat+f['dlat_deg']/2))-np.sin(np.radians(lat-f['dlat_deg']/2)))
    rec=np.full((h,w),-1,np.int32);grade_error=0.;peak_error=-np.inf
    for low in range(0,h,120):
        r,x=np.where(active[low:low+120]);r+=low;k=code[r,x];v,u=MOVES[k].T;yy,xx=r+v,x+u
        assert np.all(active[yy,xx]);rec[r,x]=yy*w+xx
        slope=(field[r,x]-field[yy,xx])/np.maximum(.001,np.hypot(ns*v,ew[r]*u))
        assert (slope[k!=8]>0).all() and np.all(~fresh[r,x]|wet[yy,xx]|sea[yy,xx])
        land=dry[r,x]
        if land.any():
            ry=np.clip((r[land]+.5)/sy-.5,0,peak.shape[0]-1);cx=np.clip((x[land]+.5)/sx-.5,0,peak.shape[1]-1)
            y0=ry.astype(int);x0=cx.astype(int);fy=ry-y0;fx=cx-x0
            y1=np.minimum(y0+1,peak.shape[0]-1);x1=np.minimum(x0+1,peak.shape[1]-1)
            def sample(v):return (1-fy)*((1-fx)*v[y0,x0]+fx*v[y0,x1])+fy*((1-fx)*v[y1,x0]+fx*v[y1,x1])
            limit=sample(peak*accepted)/sample(accepted)
            peak_error=max(peak_error,float(np.max(field[r[land],x[land]]-limit)))
        for vr,vc in MOVES[:8]:
            y1=r+vr;x1=x+vc;ok=(y1>=0)&(y1<h)&(x1>=0)&(x1<w)&(k!=8)
            j=np.flatnonzero(ok);j=j[active[y1[j],x1[j]]]
            alternative=(field[r[j],x[j]]-field[y1[j],x1[j]])/np.hypot(ns*vr,ew[r[j]]*vc)
            grade_error=max(grade_error,float(np.max(alternative-slope[j],initial=0.)))
    assert grade_error<1e-8 and peak_error<=1e-6,(grade_error,peak_error)
    total,outer,processed=reader.contribute(rec,new,row_area)
    assert processed==active.sum()
    terminals=np.arange(code.size,dtype=np.int32);mask=rec.ravel()>=0;terminals[mask]=rec.ravel()[mask]
    for i in range(code.size.bit_length()):terminals=terminals[terminals]
    assert sea.ravel()[terminals[mask]].all()
    tr,tc=np.divmod(terminals,w);signed=(tr//sy+a==guide[-1,0])&(tc//sx+bx==guide[-1,1])
    source=raw[np.ix_(iy,ix)]&dry
    assert signed[source.ravel()].all() and signed[fresh.ravel()].all()
    assert np.count_nonzero(accepted&raw)==274
    # Select physically traced tributaries entering the still-flowing freshwater main stem.
    ir=np.flatnonzero(dry.ravel());entries=ir[fresh.ravel()[rec.ravel()[ir]]]
    ranked=entries[np.argsort(total[entries])[::-1]]
    arms=[];features=[]
    for j in ranked:
        if total[j]<1 or len(arms)>=12:break
        dest=rec.ravel()[j];r,x=divmod(int(dest),w)
        if any(np.hypot((r-v['junction_fine_yx'][0])*ns,(x-v['junction_fine_yx'][1])*ew[r])<2000 for v in arms):continue
        center=[int(dest),int(j)];i=int(j)
        while True:
            y0,x0=divmod(i,w)
            inflow=[(y0+int(v))*w+x0+int(u) for v,u in MOVES[:8] if 0<=y0+v<h and 0<=x0+u<w and rec[y0+v,x0+u]==i]
            if not inflow:break
            i=max(inflow,key=lambda q:total[q]);center.append(i)
        ypath,xpath=np.divmod(np.array(center[::-1]),w)
        dz=np.diff(field[ypath,xpath]);assert np.all(dz<0)
        length=np.hypot(np.diff(ypath)*ns,np.diff(xpath)*.5*(ew[ypath[:-1]]+ew[ypath[1:]])).sum()/1000
        info=dict(name=f'P9-side-{len(arms)+1:02d}',junction_fine_yx=[r,x],drainage_area_km2=float(total[j]),
            outer_hill_contribution_km2=float(outer[j]),head_m=float(field[ypath[0],xpath[0]]),
            junction_water_m=float(field[r,x]),physical_path_km=float(length),downhill_steps=len(dz))
        arms.append(info)
        features.append(dict(properties=info,coordinates=np.column_stack((lon[xpath],lat[ypath],field[ypath,xpath])).tolist()))
    assert len(arms)>=6
    save(out/'TRIBUTARIES.json',dict(schema='cearoi-lp-drainage-lines-v1',crs='Cearoi geographic, 10512070 m sphere',
        columns=['longitude_deg','latitude_deg','surface_m'],feature_type='independent steepest-descent route through the trained hillside',
        features=features))
    add=sum(v['dry_donors'] for v in summary['native_receivers']);assert add==dry.sum()
    assert np.isclose(outer[sea.ravel()].sum(),sum(row_area[r]*new[r].sum() for r in range(h)),rtol=1e-10)
    save(out/'CHECK.json',dict(status='PASS',production_inputs=record.relative_to(HERE).as_posix(),overlay=file_identity(delta),
        distinct_dry_cells=int(dry.sum()),broad_lower_and_upper_dry_area_km2=float(sum(row_area[r]*dry[r].sum() for r in range(h))),
        all_raw_receivers_recomputed=True,true_full_native_shoreline_recipient_cells=int(sea.sum()),
        all_original_basin_dry_starts_to_signed_mouth=int(source.sum()),all_freshwater_starts_to_signed_mouth=int(fresh.sum()),
        original_native_source_hills=int(np.sum(accepted&raw)),dry_donors_to_other_coast=int((~signed[dry.ravel()]).sum()),
        distinct_native_coastal_recipients=len(summary['native_receivers']),source_receiving_native=guide[-1].tolist(),new_dry_samples=0,
        extracted_tributaries=arms,actual_new_hills_area_reaching_water_km2=float(outer[sea.ravel()].sum()),
        largest_receiver_grade_error=grade_error,maximum_actual_dry_height_above_own_R102_peak_m=peak_error))
if __name__=='__main__':cli(run)
