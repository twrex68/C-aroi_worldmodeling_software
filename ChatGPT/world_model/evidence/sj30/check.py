"""Recover the new flank profiles, shore, geodesic areas and offshore planning limits independently."""
import os
from pathlib import Path

import numpy as np
from scipy import ndimage
from cearoi_native_geom_v1 import NativeTransform
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from world_model.lp_production_store import publish
from survey import HERE,POLICY,FRAME,dispatch,save,inputs,source_grid


def area_from_corners(tf,d,along,across):
    inv=np.linalg.inv(d['native_to_along_across_m'])
    corners=[]
    for dd,da in ((-.5,-.5),(-.5,.5),(.5,.5),(.5,-.5)):
        native=np.column_stack([along+dd*250.,across+da*250.])@inv+np.asarray(d['face_native_yx'])
        lat,lon=tf.latlon(*native.T)
        corners.append((np.radians(lat),np.radians(lon)))
    area=np.zeros_like(along,dtype=float)
    for i,(a,x) in enumerate(corners):
        b,y=corners[(i+1)%4]
        area+=(y-x)*np.sin((a+b)/2)*np.sinc((a-b)/(2*np.pi))
    return abs(area)*10512070.**2


def beyond(d,s,tf,cls,lakes):
    """A straight-ahead geographic probe offers no assumed ice path or proposed new height."""
    along,across=s['along_m'],s['across_m']
    axis=np.column_stack(np.where(s['axis']))
    tail=axis[along[axis[:,1]]>=along[-1]-4000]
    stations=np.unique(tail[:,1])
    assert len(stations)>8
    yx=np.array([[along[j],np.median(across[tail[tail[:,1]==j,0]])] for j in stations])
    slope=np.polyfit(yx[:,0]-yx[-1,0],yx[:,1]-yx[-1,1],1)[0]
    tangent=np.array([1.,slope])/np.hypot(1.,slope)
    distance=np.arange(0,100001,250.)
    pos=(yx[-1]+distance[:,None]*tangent)@np.linalg.inv(d['native_to_along_across_m'])+np.asarray(d['face_native_yx'])
    iy,ix=np.floor(pos+.5).astype(int).T
    inside=(iy>=0)&(iy<cls.shape[0])&(ix>=0)&(ix<cls.shape[1])
    mask=np.zeros(len(distance),bool)
    mask[inside]=(cls[iy[inside],ix[inside]]<=1)&(lakes[iy[inside],ix[inside]]==0)
    # Apply the exact previously published corrected native water mask at both sites.
    store=Path(load_json(POLICY)['destination'])
    for b in (1,2):
        meta=load_json(store/f'restart/fjords/r13-{b}/revised-grid.json')
        with np.load(store/meta['products']['native']) as patch:
            y0,x0=patch['origin_yx'];w=patch['wet']
            take=(iy>=y0)&(ix>=x0)&(iy<y0+w.shape[0])&(ix<x0+w.shape[1])
            mask[take]=w[iy[take]-y0,ix[take]-x0]
    assert mask[0]
    stopped=np.flatnonzero(~mask)
    k=int(stopped[0]) if len(stopped) else len(mask)-1
    lat,lon=tf.latlon(*pos[k])
    return dict(route='Straight geographic tangent fitted to the last 4 km. Native land/water only. No ice route, shelf break or bed inferred.',
                examined_km=100.,first_or_last_station_km=float(distance[k])/1000,
                geographic_limit='first mapped dry centre' if len(stopped) and inside[k] else 'chart edge or end of probe',
                coordinate_latlon_deg=[float(lat),float(lon)],water_stations_before_limit=k,
                examined_shore=d['circled_region_native_yxyx'])


def main(args):
    store,cls,lakes,image,reg=inputs()
    data=Path(os.environ['CEAROI_ROOT'])
    tf=NativeTransform.from_json(data/FRAME)
    build=load_json(HERE/'build_r1/out/BUILD.json')
    receipt=store/build['release']['manifest']
    assert file_identity(receipt)['sha256']==build['release']['sha256']
    for f,idn in load_json(receipt)['files'].items():
        assert file_identity(store/f)==idn
    doc=load_json(store/build['index'])
    results=[]
    for b in (1,2):
        m=doc['mouths'][str(b)]
        grid,mouth,d,wet,shore,protected=source_grid(store,cls,lakes,image,reg,b)
        gp=HERE/f'guards_r1/out/guard{b}.npz'
        with np.load(gp) as g:
            free=g['free']; fine_across=g['across'];fine_along=g['along']
        with np.load(store/m['product']) as z:
            rows,cols=np.where(np.isfinite(z['bed_m']))
            field=z['bed_m'];stage=z['stage_m']
            old=grid['bed_m'];old_has=np.isfinite(old)
            np.testing.assert_array_equal(z['along_m'],grid['along_m'])
            np.testing.assert_array_equal(z['across_m'],grid['across_m'])
            assert np.isfinite(stage).sum()==len(rows)==m['new_250m_samples']
            assert (stage[rows,cols]==0.).all() and (field[rows,cols]<0.).all()
            assert grid['wet'][rows,cols].all() and free[rows*5,cols*5].all()
            assert not old_has[rows,cols].any()
            composed=np.where(old_has,old,field)
            np.testing.assert_array_equal(composed[old_has],old[old_has])
            a0=np.where(grid['along_m']==0)[0].item();c0=np.where(grid['across_m']==0)[0].item()
            assert composed[c0,a0]==-170. and grid['stage_m'][c0,a0]==0.
            connected,_=ndimage.label(np.isfinite(composed))
            assert np.all(connected[rows,cols]==connected[c0,a0])
            near=np.zeros_like(field,bool)
            n_shared=0; bank_contacts=0; width=[]; height_errors=[]
            for v in m['joins']:
                j=v['column'];sg=v['sign'];start=v['first_50m_cross_section_offset'];end=start+v['cross_section_samples']
                rr=z['cross_section_row_50m'][start:end];zz=z['cross_section_bed_m'][start:end]
                assert (z['cross_section_column'][start:end]==j).all() and (np.diff(rr)==sg).all()
                final=int(rr[-1]+sg)
                assert final==v['first_dry_row_50m'] and wet[rr,j*5].all() and not wet[final,j*5]
                assert free[rr,j*5].all() and free[final,j*5]
                assert shore[rr[-1],j*5]==25. and np.all(shore[rr,j*5]>0)
                source=z['inherited_cross_section'][start:end]
                last=int(np.flatnonzero(source)[-1])
                assert source[:last+1].all() and not source[last+1:].any()
                n_shared+=int(source.sum())
                assert abs(zz[0]-old[v['rim_row'],j])<.00002
                raw=zz[last]/min(1.,shore[rr[last],j*5]/100.)
                u=(np.arange(len(rr)-last)*50)/((len(rr)-last-.5)*50)
                target=-150.-grid['along_m'][j]*(.001 if grid['along_m'][j]>=0 else .0005)
                guide=target+(raw-target)*(1.-u)**2*(1.+2.*u)
                check=guide*np.minimum(shore[rr[last:],j*5]*.01,1.)
                error=float(np.max(abs(check-zz[last:])))
                assert error<.00006
                height_errors.append(error)
                bank_contacts+=1
                width.append((len(rr)-.5)*50.)
                for r,height in zip(rr,zz):
                    if r%5==0 and not old_has[r//5,j]:
                        assert field[r//5,j]==height
                        near[r//5,j]=True
                # The registered 50 m mouth drives every existing overlap.
                if mouth['along_m'][0]<=fine_along[j*5]<=mouth['along_m'][-1]:
                    jj=np.searchsorted(mouth['along_m'],fine_along[j*5])
                    use=(fine_across[rr]>=mouth['across_m'][0])&(fine_across[rr]<=mouth['across_m'][-1])
                    ii=np.searchsorted(mouth['across_m'],fine_across[rr[use]])
                    saved=mouth['bed_m'][ii,jj]
                    np.testing.assert_array_equal(saved[np.isfinite(saved)],zz[use][np.isfinite(saved)])
            np.testing.assert_array_equal(near,np.isfinite(field))
            area=area_from_corners(tf,d,grid['along_m'][cols],grid['across_m'][rows])
            assert abs(area.sum()/1e6-m['physical_area_km2'])<1e-6
            results.append(dict(body=b,new_connected_250m_cells=len(rows),geographic_area_km2=float(area.sum()/1e6),
                continuous_shore_profiles=bank_contacts,protected_shared_50m_controls=n_shared,
                minimum_and_maximum_rim_to_shore_m=[min(width),max(width)],
                maximum_cross_section_error_m=max(height_errors),sill_m=float(composed[c0,a0]),
                old_beds_preserved=int(old_has.sum()),fresh_net_bed_min_max_m=[float(field[rows,cols].min()),float(field[rows,cols].max())],
                trough_extent=m['present_trough_end'],outer_geography=beyond(d,grid,tf,cls,lakes)))
    info=dict(status='PASS',source_index=build['index'],source_identity=file_identity(store/build['index']),
              checker=file_identity(Path(__file__)),mouths=results,registry_sha256=declared.record()['registry_sha256'],
              outside_scope='No regional outer-shelf bed elevation, ice path or trough-mouth fan assigned.')
    dest='restart/fjords/r13-b19-shore-flanks-check-v1.json'
    p=args.work/'check.json';save(p,info)
    summary=dict(index=build['index'],verification=dest,distinct_shelf_cells=sum(r['new_connected_250m_cells'] for r in results),
                 shelf_area_km2=sum(r['geographic_area_km2'] for r in results))
    release=publish(store,'r13-b19-shore-flanks-verified-v1',{dest:(p,file_identity(p))},summary,load_json(POLICY),args.work)
    save(args.out/'CHECK.json',dict(**info,release=release))


if __name__=='__main__':
    dispatch(main)
