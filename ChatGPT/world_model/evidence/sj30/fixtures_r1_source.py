"""Join signed R13 trough rims laterally to their first mapped banks at shelf resolution."""
import os
from pathlib import Path

import numpy as np
from cearoi_native_geom_v1 import NativeTransform
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from world_model.lp_production_store import publish
from survey import HERE,POLICY,FRAME,dispatch,save,inputs,source_grid,find_sections


def section(rim_z,rim_shore,distance,shore,bank_distance,shoulder_z):
    # At the known rim remove only its original wall factor. Carry its slight
    # residual transverse relief to the source's mature outer shoulder.
    full_depth=rim_z/min(1.,rim_shore/100.)
    u=np.clip(distance/bank_distance,0.,1.)
    h=full_depth+(shoulder_z-full_depth)*u*u*(3.-2.*u)
    return h*np.clip(shore/100.,0.,1.)


def fixtures(args):
    saved=[]
    for n in (8,41):
        wide=n*50.
        distances=np.arange(n+1)*50.
        shore=wide-distances
        shoulder=-153.25
        old=-153.48
        h=section(old,shore[0],distances,shore,wide,shoulder)
        assert h[0]==old and h[-1]==0 and (h[:-1]<0).all()
        assert (np.diff(h)>=0).all()
        near=section(old,shore[0],distances[-2:],shore[-2:],wide,shoulder)
        np.testing.assert_array_equal(near,h[-2:])
        saved.append(dict(samples=len(h),span_m=wide,rim=float(h[0]),shore=float(h[-1])))
    save(args.out/'FIXTURES.json',dict(status='PASS',fixture=saved))


def physical_area(transform,d,along,across):
    m=np.linalg.inv(d['native_to_along_across_m'])
    f=np.array(d['face_native_yx'])
    pos=np.stack((along,across),axis=-1)@m+f
    lat,lon=transform.latlon(*pos.T)
    lat0,lon0=transform.latlon(*f)
    a,b=transform.latlon(*(f+m[0]))
    c,e=transform.latlon(*(f+m[1]))
    jac=np.radians([[a-lat0,b-lon0],[c-lat0,e-lon0]])
    factor=10512070.**2*abs(np.linalg.det(jac))*250.**2
    angle=np.cos(np.radians(lat))*np.sinc(jac[0,0]*125/np.pi)*np.sinc(jac[1,0]*125/np.pi)
    return factor*angle,lat,lon


def main(args):
    if args.work.parent.name.startswith('fixtures_'):
        fixtures(args)
        return
    store,cls,lakes,img,reg=inputs()
    tf=NativeTransform.from_json(Path(os.environ['CEAROI_ROOT'])/FRAME)
    refs=load_json(HERE/'guards_r1/out/GUARDS.json')
    policy=load_json(POLICY)
    by={}
    files={}
    for body in (1,2):
        s,m,d,wet,shore,protected=source_grid(store,cls,lakes,img,reg,body)
        with np.load(HERE/f'guards_r1/out/guard{body}.npz') as gg:
            free=gg['free']
            along,across=gg['along'],gg['across']
        assert free.shape==wet.shape
        spans,census=find_sections(s,d,wet,free,minimum_along=-6000)
        bed=np.full(s['bed_m'].shape,np.nan,np.float32)
        stage=np.full_like(bed,np.nan)
        full_column=[];full_row=[];full_z=[];is_inherited=[]
        joints=[];declined=[]
        rim_residuals=[]
        for v in spans:
            j=v['column'];sign=v['sign'];dry=v['first_dry_row_50m'];rim=v['rim_row']
            line=np.arange(rim*5,dry,sign)
            known=np.full(len(line),np.nan)
            known[0]=s['bed_m'][rim,j]
            # Where a published 50 m mouth reaches past the 250 m rim, the
            # last of its actual bed heights is the interpolation anchor.
            sj=int(along[j*5])
            if m['along_m'][0]<=sj<=m['along_m'][-1]:
                jj=np.searchsorted(m['along_m'],sj)
                fine_across=across[line]
                use=(fine_across>=m['across_m'][0])&(fine_across<=m['across_m'][-1])
                ii=np.searchsorted(m['across_m'],fine_across[use])
                vals=m['bed_m'][ii,jj]
                known[np.where(use)[0][np.isfinite(vals)]]=vals[np.isfinite(vals)]
            idx=int(np.flatnonzero(np.isfinite(known))[-1])
            if (np.isnan(known[:idx]).any() or idx==len(line)-1):
                declined.append(dict(column=j,sign=sign,reason='Skipped incomplete or already constructed join'))
                continue
            a=line[idx];span=(abs(dry-a)-.5)*50.
            baseline=-170.-sj*(.001 if sj>=0 else .0005)+20.
            z0=known[idx]
            wall_anchor=shore[a,j*5]
            factor=min(1.,wall_anchor/100.)
            residual=abs(z0/factor-baseline)
            # Upper envelope for 20 m smoothstep relief in the final 250 m
            # before its source radius, using the installed 60%-halfwidth taper.
            bound=60.*(250./(.3*d['engineering']['valley_reference_width_m']))**2+.001
            if residual>bound:
                declined.append(dict(column=j,sign=sign,reason='Rim not on original mature shoulder',residual_m=float(residual),limit_m=bound))
                continue
            tt=np.arange(len(line)-idx)*50.
            zz=section(z0,wall_anchor,tt,shore[line[idx:],j*5],span,baseline)
            assert abs(zz[0]-z0)<1e-6
            known[idx:]=zz
            assert np.isfinite(known).all() and (known<0).all()
            assert wet[line,j*5].all() and not wet[dry,j*5]
            new=~np.isfinite(s['bed_m'][line//5,j])&(line%5==0)
            if not new.any():
                continue
            old=np.isfinite(s['bed_m'][line//5,j])&(line%5==0)
            np.testing.assert_allclose(known[old],s['bed_m'][line[old]//5,j],atol=1e-6,rtol=0)
            assert np.isnan(bed[line[new]//5,j]).all()
            bed[line[new]//5,j]=known[new]
            stage[line[new]//5,j]=0.
            full_column.extend([j]*len(line))
            full_row.extend(line)
            full_z.extend(known)
            is_inherited.extend(np.arange(len(line))<=idx)
            joints.append(dict(**v,anchor_50m_row=int(a),rim_m=float(z0),rim_distance_to_shore_m=float(wall_anchor),
                               measured_mature_shoulder_m=float(baseline),source_rim_residual_m=float(residual),
                               first_50m_cross_section_offset=len(full_z)-len(line),cross_section_samples=len(line),new_250m_cells=int(new.sum())))
            rim_residuals.append(residual)
        rows,cols=np.nonzero(np.isfinite(bed))
        assert len(rows) and not (np.isfinite(bed)&s['has_valley_bed']).any()
        area,lat,lon=physical_area(tf,d,s['along_m'][cols],s['across_m'][rows])
        sea=(s['along_m'][cols]>=0)
        mouth_axis=s['axis'][:,-1]&np.isfinite(s['bed_m'][:,-1])
        axis_i=int(np.flatnonzero(mouth_axis)[len(np.flatnonzero(mouth_axis))//2])
        _,axis_lat,axis_lon=physical_area(tf,d,s['along_m'][[-1]],s['across_m'][[axis_i]])
        dest=f'terrain/fjords/r13-{body}/b19-shore-flanks-250m-v1.npz'
        p=args.work/f'r{body}.npz'
        np.savez_compressed(p,along_m=s['along_m'],across_m=s['across_m'],bed_m=bed,stage_m=stage,
                            cross_section_column=np.asarray(full_column,np.int32),cross_section_row_50m=np.asarray(full_row,np.int32),
                            cross_section_bed_m=np.asarray(full_z,np.float32),inherited_cross_section=np.asarray(is_inherited,bool))
        files[dest]=(p,file_identity(p))
        meta=dict(body=body,product=dest,source=d['products'],new_250m_samples=len(rows),physical_area_km2=float(area.sum()/1e6),
                  inland_of_sill_samples=int((~sea).sum()),at_or_seaward_of_sill=int(sea.sum()),
                  across_profiles=len(joints),subcell_profile_positions=len(full_row),
                  rejected=declined,census=census,maximum_rim_residual_m=float(max(rim_residuals)),joins=joints,
                  new_bed_range_m=[float(bed[rows,cols].min()),float(bed[rows,cols].max())],
                  new_latitude_range=[float(lat.min()),float(lat.max())],new_longitude_range=[float(lon.min()),float(lon.max())],
                  present_trough_end=dict(length_along_km=float(s['along_m'][-1])/1000,centre_latitude=float(axis_lat[0]),
                                    centre_longitude=float(axis_lon[0]),bed_m=float(s['bed_m'][axis_i,-1])))
        by[str(body)]=meta
    index='restart/fjords/r13-b19-shore-flanks-v1.json'
    doc=dict(schema='lp-r13-b19-shore-flanks-v1',province='B19, existing ice-cut trough shoulders at the two R13 mouths',
             eligibility='Transverse, water-connected shoulder bracketed by an installed bed and first mapped dry bank. Farthest feasible gap is one original 60%-halfwidth shoulder transition. The ordinary fjord atlas and every distinct dry terrain supplement are excluded within the full cell footprint.',
             datum='Bed and marine surface in metres relative to mean sea level. Only new wet cells are finite.',
             construction='Continue the measured final fraction of the 20 m shoulder to its original mature shoulder depth with a smoothstep. Preserve the 100 m U-shaped near-shore wall, the full 50 m rim control, and exact 0 m water at the original shore.',
             bounds='Seaward extent stops at the original 22.5 and 24 km end sections. Adjacent ordinary shelf and outer glacier-flow pathways are separate.',
             province_source='ChatGPT/bathymetry_creation_instructions_20260925/REFERENCE_AND_FEATURE_ATLAS.md',
             existing_terrain_exclusion=refs,registry_sha256=declared.record()['registry_sha256'],mouths=by,
             implementation={p.name:file_identity(p) for p in (HERE/'build.py',HERE/'survey.py',HERE/'guards.py')})
    p=args.work/'index.json';save(p,doc);files[index]=(p,file_identity(p))
    release=publish(store,'r13-b19-shore-flanks-v1',files,
          dict(index=index,terrain=[v['product'] for v in by.values()],new_shelf_samples=sum(v['new_250m_samples'] for v in by.values()),
               shelf_area_km2=sum(v['physical_area_km2'] for v in by.values()),marine_stage_m=0.,sill_elevation_m=-170.),policy,args.work)
    save(args.out/'BUILD.json',dict(status='PASS',index=index,release=release,
              mouths=[{k:v for k,v in m.items() if k not in ('joins','rejected','source')} for m in by.values()]))


if __name__=='__main__':
    dispatch(main)
