"""Independent array readback. No candidate or replay implementation imports."""
import numpy as np
from scipy.ndimage import distance_transform_edt,label,maximum_filter
from collections import deque

def audit(data,a,points,route,chain,grade,start,mx,my,blocks,size,read,D,save):
    ids=data['ids']
    H,W=map(int,data['shape'])
    yy,xx=data['native_rows'],data['native_cols']
    Y,X=np.divmod(ids,W)
    native=np.column_stack([yy[Y],xx[X]])
    j,k=(native-start).T
    sea=(native==route[-1]).all(axis=1)
    native_owner=blocks[tuple((native//size).T)].copy()
    native_owner[sea]=0
    np.testing.assert_array_equal(native_owner,data['owner'])
    np.testing.assert_array_equal(data['strip'],np.isfinite(a['drainage_elevation_m'][j,k]))
    np.testing.assert_array_equal(np.unique(native[data['strip']],axis=0),points)
    assert np.all(a['admissible_plain'][j,k]|sea)
    assert np.all(np.diff(ids)>0)
    valid=np.zeros((H,W),bool)
    valid.flat[ids]=True
    y0,x0=-data['lo']
    crop=valid[y0-320:y0+321,x0-320:x0+321]
    regions,n=label(crop)
    largest=int(np.bincount(regions.ravel())[1:].max())
    maxsquare=not maximum_filter(~crop,size=601,mode='constant',cval=True).all()
    axis=data['axis']
    n=len(axis)
    ya,xa=axis.T
    idx=np.searchsorted(ids,ya*W+xa)
    np.testing.assert_array_equal(ids[idx],ya*W+xa)
    assert np.all(abs(np.diff(axis,axis=0)).max(axis=1)==1)
    assert np.array_equal(native[idx[[0,-1]]],route[[0,-1]])
    assert np.all(data['strip'][idx])
    groups=native_owner[idx]
    seam=np.flatnonzero(np.diff(groups)!=0)
    faces=np.stack([native[idx[seam]],native[idx[seam+1]]],axis=1)
    stations=data['station']
    np.testing.assert_array_equal(stations[idx],np.arange(n))
    along=data['along']
    stage=np.interp(along,chain,grade)
    mask=along>chain[-2]
    stage[mask]=grade[-2]*(along[-1]-along[mask])/(along[-1]-chain[-2])
    np.testing.assert_array_equal(stage,data['stage'])
    assert stage[0]==grade[0] and stage[-1]==0 and np.all(np.diff(stage)<0)
    distances=np.hypot(Y-ya[stations],X-xa[stations])*50
    d=np.ones_like(valid)
    d[ya,xa]=False
    nearest=distance_transform_edt(d).ravel()[ids]*50
    np.testing.assert_allclose(distances[~sea],nearest[~sea])
    checks={}
    finish={}
    for name,ground,water,flux,sed in [('initial','initial','initial_stage','flow_in','sediment_in'),
                                        ('final','ground','water','flow_out','sediment_out')]:
        bed,s=data[ground],data[water]
        wet=np.isfinite(s)
        width=data['radius'] if name=='final' else np.full(n,60.)
        expected=sea|(distances<(data['section_radius'] if name=='final' else width[stations]))
        np.testing.assert_array_equal(expected,wet)
        np.testing.assert_array_equal(s[wet],stage[stations[wet]])
        assert np.isfinite(bed).all() and (bed[wet]<s[wet]).all() and (np.diff(bed[idx])<0).all()
        assert np.all(s[sea]==0)
        # Independent steepest receiver scan. Trace origins by pointer jumping.
        grid=np.full(H*W,np.nan)
        grid[ids]=np.where(wet,s,bed)
        rec=np.arange(len(ids),dtype='i4')
        best=np.zeros(len(ids))
        lookup=np.full(H*W,-1,'i4')
        lookup[ids]=rec
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                if not (dy or dx):continue
                loc=ids+dy*W+dx
                slope=(grid[ids]-grid[loc])/(50*np.hypot(dx,dy))
                use=(~wet)&(slope>best)
                rec[use]=lookup[loc[use]]
                best[use]=slope[use]
        assert (best[~wet]>0).all()
        end=rec.copy()
        for _ in range(len(ids).bit_length()):end=end[end]
        assert wet[end].all()
        branch=stations[end]
        f=np.bincount(branch,minlength=n)
        load=np.bincount(branch,weights=np.minimum(5,best/.005),minlength=n)
        np.testing.assert_array_equal(f,data[flux])
        np.testing.assert_allclose(load,data[sed],rtol=1e-10,atol=1e-10)
        # Flood wet pixels back from the surveyed sea through nondecreasing
        # levels. Do not assume a station label proves lateral connectivity.
        seen=sea.copy()
        q=deque(np.flatnonzero(sea).tolist())
        while q:
            i=q.popleft()
            for off in (-W-1,-W,-W+1,-1,1,W-1,W,W+1):
                m=lookup[ids[i]+off]
                if m>=0 and not seen[m] and s[m]>=s[i]:
                    seen[m]=True
                    q.append(int(m))
        check=dict(wet=int(wet.sum()),dry=int((~wet).sum()),disconnected_wet=int((wet&~seen).sum()),
               unserved=int((~seen[end]).sum()),backward_dry=int(((native_owner==23)&(native_owner[rec]==2)).sum()),
               dry_district_donors=int(((native_owner==2)&(native_owner[rec]==23)).sum()),
               zero_outside_sea=int(((s==0)&~sea).sum()),sediment_proxy=float(load.sum()),
               runoff_area_km2=float(f.sum()*.0025),axis_depth_max=float((s[idx]-bed[idx]).max()))
        bad=np.flatnonzero((~wet)&(native_owner!=native_owner[rec])&(native_owner[rec]!=0))
        check['dry_contact_examples']=[dict(donor=native[i].tolist(),receiver=native[rec[i]].tolist(),
            grid_yx=[int(Y[i]),int(X[i])],drop_m=float(grid[ids[i]]-grid[ids[rec[i]]])) for i in bad[:8]]
        checks[name]=check
        A=f.cumsum()*.0025
        S=load.cumsum()*.0025
        radius=52+93*(A/(A+750))**.55+16*S/(S+350)
        depth=1.2+2.1*(A/(A+900))**.5
        if name=='initial':
            np.testing.assert_allclose(data['radius'],radius,rtol=1e-10)
            np.testing.assert_allclose(data['depth'],depth,rtol=1e-10)
        else:
            finish=dict(next_width_p95_m=float(np.percentile(abs(radius-data['radius'])*2,95)),
                        next_depth_max_m=float(abs(depth-data['depth']).max()))
    report=dict(axis_faces=faces.tolist(),cells=len(ids),axis=n,coverage=int(crop.sum()),connected=largest,
        full_30km_square=maxsquare,chain_m=float(along[-1]),stage_m=float(stage[0]),axis_start=axis[0].tolist(),
        changed=int((data['initial']!=data['ground']).sum()),**checks,**finish)
    save('READBACK.json',report)
    return report
