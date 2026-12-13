"""Independent geographic and height checks on the saved strip."""
import numpy as np
from scipy.ndimage import label
from scipy.spatial import cKDTree
import rasterio
from rasterio.windows import Window
from world_model.evidence.ra30.shelf import inverse,project

def audit(g):
    D=g['D']
    read,save,digest=g['read'],g['save'],g['digest']
    surface=g['surface']
    index=read(D/'pack_r1/out/INDEX.json')
    assert digest(surface)==index['surface'] and g['files']==index['sources']
    assert digest(g['root']/g['NATIVE'])==index['partition']
    assert digest(g['root']/g['TRANSFORM'])==index['transform']
    with np.load(surface) as f:d=dict(f)
    for tag,src in g['sources'].items():
        for key,v in src.items():np.testing.assert_array_equal(d[tag+'_'+key],v)
    def field(tag):
        return {k[len(tag)+1:]:v for k,v in d.items() if k.startswith(tag+'_')}
    stats={}
    checks={}
    for i in ('1','2'):
        s,m=field(i+'shelf'),field(i+'mouth')
        x,y=s['along_m'],s['across_m']
        ix=np.searchsorted(x,m['along_m'][::5])
        iy=np.searchsorted(y,m['across_m'][::5])
        assert (np.diff(m['along_m'])==50).all() and (np.diff(y)==250).all()
        np.testing.assert_array_equal(x[ix],m['along_m'][::5])
        np.testing.assert_array_equal(y[iy],m['across_m'][::5])
        for name in ('bed_m','stage_m','wet','has_valley_bed','axis'):
            np.testing.assert_array_equal(s[name][np.ix_(iy,ix)],m[name][::5,::5])
        for src in (m,s):
            bed=src['bed_m']
            assert (bed[np.isfinite(bed)]<0).all() and np.all(src['stage_m'][src['wet']]==0)
            assert np.all(~np.isfinite(bed)|src['wet'])
            sill=(src['across_m']==0)[:,None]&(src['along_m']==0)
            assert bed[sill].item()==-170 and src['stage_m'][sill].item()==0
            comp,_=label(np.isfinite(bed))
            reach=comp==comp[sill].item()
            assert np.any(reach&(src['native_class']==1)&(src['along_m']<=-6000))
            assert reach[:,-1].any()
        assert np.all(reach[np.isfinite(s['bed_m']) & (x==x[-1])])
        stats[i]=dict(sill_m=-170,shared_positions=len(ix)*len(iy),shared_bed=int(np.isfinite(m['bed_m'][::5,::5]).sum()),
            fine_bed=int(np.isfinite(m['bed_m']).sum()),outer_km=float(x[-1]/1000))
    checks['mouths']=True
    north=field('fade')
    j=int(np.flatnonzero(north['along_m']==22500)[0])
    prior=field('1shelf')
    valid=np.isfinite(prior['bed_m'][:,-1])
    rows=np.searchsorted(north['across_m'],prior['across_m'][valid])
    np.testing.assert_array_equal(north['bed_m'][rows,j],prior['bed_m'][valid,-1])
    tail=north['new']&(north['station_m']>=33000)
    linked,_=label(np.isfinite(north['bed_m']),np.ones((3,3)))
    checks['fade']=bool(tail.sum()==879 and (north['bed_m'][tail]==north['shelf_reference_m'][tail]).all()
        and (north['stage_m'][north['new']]==0).all() and np.all(linked[north['new']]==linked[rows[0],j]))
    stats['north_zero']=int(tail.sum())
    guide=field('guide')
    axis=guide['axis_projected_xy']
    stations=guide['geodesic_station_m']
    br=float(guide['outer_break_axis_station_m'])
    face=guide['signed_face_across_m']
    np.testing.assert_array_equal(s['bed_m'][np.searchsorted(y,face),-1],guide['signed_face_bed_m'])
    def marine(pts):
        lat,lon=inverse(*pts.reshape(-1,2).T)
        nat=np.linalg.solve(d['ll'].T,np.array([lat,lon])-d['geo'][:,None])+d['face'][:,None]
        yy,xx=np.floor(nat+.5).astype(int)
        assert (yy>=0).all() and (xx>=0).all() and yy.max()<g['sea'].shape[0] and xx.max()<g['sea'].shape[1]
        assert g['sea'][yy,xx].all()
    a,b,k=field('apron'),field('basin'),field('bank')
    with rasterio.open(g['grid']) as ds:
        bed,stage,ref=ds.read()
        np.testing.assert_array_equal(d['outer_transform'],np.array(ds.transform))
        r,c=np.where(bed!=ds.nodata)
        np.testing.assert_array_equal(r,d['outer_rows'])
        np.testing.assert_array_equal(c,d['outer_cols'])
        np.testing.assert_array_equal(np.array([bed[r,c],stage[r,c],ref[r,c]]),d['outer_fields'])
        assert len(r)==832427 and (stage[r,c]==0).all() and (bed[r,c]<0).all()
        marine(np.stack([ds.transform.c+250*(c+.5),ds.transform.f-250*(r+.5)],1))
        def indexes(pts):
            return (np.floor((ds.transform.f-pts[...,1])/250).astype(int),np.floor((pts[...,0]-ds.transform.c)/250).astype(int))
        pts=project(*(np.stack([np.full_like(face,x[-1]),face],1)@np.linalg.inv(d['inner_matrices'][1])@d['ll']+d['geo']).T)
        ids,_=label(bed!=ds.nodata,np.ones((3,3)))
        master=ids[ds.index(*axis[5])]
        assert master>0
        for point in pts:
            i,j=ds.index(*point)
            assert master in ids[i-1:i+2,j-1:j+2]
        assert len(pts)==49 and np.all(ids[indexes(axis[1:])]==master)
        np.testing.assert_array_equal(np.array(list(ds.sample(axis[1:]))).T,d['axis_values'][:,1:])
        assert d['axis_values'][0,0]==s['bed_m'][s['axis'][:,-1],-1].min()
        pick=int(np.argmin(abs(stations-br)))
        stats['break_m']=float(d['axis_values'][0,pick])
        stats['scour_m']=float(d['axis_values'][2,pick]-stats['break_m'])
        checks['break']=stats['scour_m']>100 and abs(stats['break_m']+405.51767)<.001
        checks['faces']=True
        assert np.all(bed[k['row'],k['col']]==ds.nodata)
        assert (k['bed']<0).all() and (k['stage']==0).all()
        np.testing.assert_allclose(k['bed']-k['reference'],k['bank'],atol=1e-10)
        marine(k['xy'])
        extended=bed.copy()
        extended[k['row'],k['col']]=k['bed']
        joined,_=label(extended!=ds.nodata,np.ones((3,3)))
        checks['new_shelf']=bool(np.all(joined[k['row'],k['col']]==joined[ds.index(*axis[5])]))
        ii,jj=indexes(a['xy'])
        inherited=a['inherited']
        np.testing.assert_array_equal(a['bed'][inherited],bed[ii[inherited],jj[inherited]])
        assert (ids[ii[inherited],jj[inherited]]==master).all()
        stats['apron_anchors']=int(inherited.sum())
    for pack,pitch in ((a,250),(b,1000)):
        assert (np.diff(pack['along'])==pitch).all() and (np.diff(pack['across'])==pitch).all()
        assert (pack['stage']==0).all() and (pack['bed']<0).all() and np.isfinite(pack['bed']).all()
        marine(pack['xy'])
        np.testing.assert_allclose(np.linalg.norm(np.diff(pack['xy'],axis=1),axis=2),pitch)
        np.testing.assert_allclose(np.linalg.norm(np.diff(pack['xy'],axis=0),axis=2),pitch)
    for key in ('bed','stage','xy'):
        np.testing.assert_array_equal(a[key][::4,-33::4],b[key][:,:9])
    assert np.array_equal(a['xy'][128,32],axis[-1])
    # Inspect the coarse cell interiors at quarter-kilometre spacing as well.
    for x0 in range(32000,256000,16000):
        q=np.arange(x0,min(x0+16000,256000),250)[None,:,None]
        v=np.arange(-32000,32001,250)[:,None,None]
        marine(axis[-1]+q*b['direction']+v*b['normal'])
    checks['resolution_join']=True
    stats['shared']=int(b['bed'][:,:9].size)
    stats['max_step_apron_m']=float(abs(np.diff(a['bed'],axis=1)).max())
    stats['basin_end_m']=float(b['bed'][32,-1])
    stats['quiet_range_m']=float(np.ptp(b['bed'][:,-33:]))
    stats['seam_gradient_jump_m_km']=float(np.max(abs(4*(a['bed'][:,-1]-a['bed'][:,-2])[::4]-(b['bed'][:,9]-b['bed'][:,8]))))
    checks['deep']=stats['basin_end_m']<-3000 and stats['quiet_range_m']<25 and stats['seam_gradient_jump_m_km']<1
    # Scan the installed 50 m products around new centres for overlaps.
    atlas=read(g['E']/'nc29/present_r5/out/GIS.json')
    targets=np.vstack([k['xy'],a['xy'][~a['inherited']],b['xy'].reshape(-1,2)])
    conflicts=0
    for fn in [atlas['corrected_wet_mosaic']]+[q['file'] for q in atlas['sources']]:
        with rasterio.open(g['store']/fn) as ds:
            l,bt,rt,top=ds.bounds
            use=(targets[:,0]>=l)&(targets[:,0]<rt)&(targets[:,1]>bt)&(targets[:,1]<=top)
            if not use.any():continue
            val=np.array(list(ds.sample(targets[use],indexes=1)))[:,0]
            conflicts+=int((np.isfinite(val)&(val!=ds.nodata)).sum())
    stats['atlas_conflicts']=conflicts
    checks['atlas']=conflicts==0
    save('AUDIT.json',dict(checks=checks,stats=stats))
    folder=D/'plate_r2/out'
    if not (folder/'CLAIMS.json').exists():return
    claim=folder/'CLAIMS.json'
    doc=read(claim)
    checks['plate']=doc['plate_sha256']==digest(folder/'COMPARISON.png') and doc['mouths_sha256']==digest(folder/'MOUTHS.png')
    values=[('new_shelf_samples',0,int(k['bed'].size)),('axis_end_depth_m',float(-d['axis_values'][0,-1]),-stats['basin_end_m'])]
    match=doc['expect_measured']==[dict(measure=q,parent=p,candidate=c) for q,p,c in values]
    summary='Both R13 sills, northern fade, southeast break and common 250 m to 1 km samples pass. Provisional marine bed only.' if all(checks.values()) else str([k for k,v in checks.items() if not v])
    save('VERIFY.json',dict(candidate='C-018',surface_sha256=digest(surface),claims_sha256=digest(claim),checks=checks,
        passed=all(checks.values()),claims_supported=match,summary=summary,measures=stats,tokens=0))


