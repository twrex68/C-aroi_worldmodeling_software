"""Construct the north/south plains in their actual longitude-latitude orientation."""
import hashlib
import numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter,distance_transform_edt
import cearoi_metric_v1 as planet
import l3_plains_stage_v153 as plains
from world_model.district_carver import LEVEL_PLAIN_FORM
from world_model.evidence.dl29.terrain import profile,measured
from world_model.evidence.la33.relief import ShapeLimit,connect_fixed_depressions
from world_model.evidence.nj30.drain import repair


def native_grade(site,edge,frame,*,fit_small_reversal=True,grade_report=None):
    a,b,c,d=site['owner'];sy,sx=site['sub']
    h,w=(c-a)*sy,(d-b)*sx
    north=site['shore']=='N'
    yy,xx=np.mgrid[:h+1,:w]
    # Evaluate signed coast-distance support in north-up order, including the old receiving row.
    ny=.5+(yy+(-.5 if north else .5))/sy
    nx=.5+(xx+.5)/sx
    distances=map_coordinates(np.asarray(site['coast_km']),[ny,nx],order=1,mode='nearest',prefilter=False)
    logical=distances if north else distances[::-1]
    travel=np.arange(h+1)[:,None]*frame['dlat_deg']*planet.KM_PER_DEG
    grade=edge[None,:]+.06*travel*np.linspace(.998,1.002,w)[None,:]
    regional=np.maximum(grade,planet.plains_height_m(logical)*np.minimum(logical/90.,1.))
    weight=-np.expm1(-(travel/100.)**2)
    raw=grade+weight*(regional-grade)
    ground=np.asarray(raw,np.float32)
    if not np.array_equal(ground[0],edge):
        # A prior fitted receiver row can contain a sub-float32 drainage adjustment.
        ground=raw.astype(np.float64);ground[0]=edge
    d=np.diff(ground,axis=0)
    if grade_report is not None:
        grade_report.update(reversed_steps=int(np.count_nonzero(d<=0)),maximum_adjustment_m=0.,adjusted_samples=0)
    if fit_small_reversal and np.any(d<=0):
        # Preserve the fixed front. A 0.020 m/km minimum near the crest leaves
        # room for the subtle real relief while restoring the required outlet.
        drop=.020*travel
        candidate=np.maximum.accumulate(ground.astype(float)-drop,axis=0)+drop
        if np.max(candidate-ground)<=.50:
            if grade_report is not None:
                grade_report.update(maximum_adjustment_m=float(np.max(candidate-ground)),
                                    adjusted_samples=int(np.count_nonzero(candidate-ground>1.e-8)))
            ground=candidate;d=np.diff(ground,axis=0)
    if np.any(d<=0):
        # A registered native grade can turn down between native controls. Retain
        # this whole site for an outlet-fit correction with its exact size and level.
        raise ShapeLimit(str(dict(site=site['id'],reason='coastal grade locally turns down on the fine grid',
                        reversed_steps=int(np.count_nonzero(d<=0)),largest_fall_m=float(max(0.,-d.min())))))
    assert np.array_equal(ground[0],edge)
    return ground


def panel_frame(source,north,start,end):
    dy=source['dlat_deg']
    boundary=source['lat_n']-source['H']*dy if north else source['lat_n']
    top=boundary-(start-1)*dy if north else boundary+end*dy
    f=dict(source,H=end-start+1,lat_n=top)
    lat=top-(.5+np.arange(f['H']))*dy
    pitch=source['dlon_deg']*planet.KM_PER_DEG*1000*np.cos(np.radians(lat))
    if np.any(pitch>50.000001):
        raise ShapeLimit('The inherited longitude grid exceeds 50 m at this latitude')
    return f,lat,pitch


def open_rims(terrain,base,fixed,receiving,dy,pitch,north):
    # This coordinate change is used only to establish a strictly descending path.
    # Actual slopes and all physical receivers are solved on the original registered grid.
    def tological(z):return z.T if north else z[::-1].T
    def fromlogical(z):return z.T if north else z.T[::-1]
    logical=tological(terrain)
    current,details=connect_fixed_depressions(logical,tological(base),tological(fixed),tological(receiving),
            dy,np.full(logical.shape[0],float(np.median(pitch))))
    try:
        z,fix=repair(fromlogical(current),fixed,receiving,dy,pitch,vertical=True)
    except (ValueError,AssertionError) as exc:
        raise ShapeLimit(str(dict(reason='Unresolved fixed meridional drainage margin',paths=details,error=str(exc)))) from exc
    assert np.array_equal(z[fixed],base[fixed])
    return z,dict(paths=details,raw_grade=fix)


def build_surface(site,edge,frame):
    base=native_grade(site,edge,frame)
    n,w=base.shape[0]-1,base.shape[1]
    north=site['shore']=='N'
    pro=profile();typ=pro['typical_values'];limits=pro['referee_ranges']
    dy=frame['dlat_deg']*planet.KM_PER_DEG*1000
    assert 0<dy<=50.000001
    settings=dict(form=LEVEL_PLAIN_FORM,raise_relief_factor=2.,max_lower_m=1.55*typ['relief_1km_mw_m'])
    budget=2*typ['relief_1km_mw_m']
    cap=min(510,245000//w-1)
    cuts=np.rint(np.linspace(0,n,int(np.ceil(n/cap))+1)).astype(int)
    final=np.empty(base.shape,float);panels=[]
    for l,r in zip(cuts[:-1],cuts[1:]):
        l,r=int(l),int(r)
        raw=base[l:r+1] if north else base[l:r+1][::-1]
        raw=raw.copy()
        fr,_,pitch=panel_frame(frame,north,l,r)
        fixed=np.zeros_like(raw,bool);fixed[:,[0,-1]]=True;fixed[[0,1,-2,-1]]=True
        receive=np.zeros_like(fixed);receive[0 if north else -1]=True
        seed=int.from_bytes(hashlib.sha256(f"{site['id']}/{site['owner']}/{l}".encode()).digest()[:4],'little')%2147483647
        def construct(surface):
            return plains.carve_reference_district_network_first_form(surface,np.zeros_like(fixed),fixed,receive,typ,
                  metric_frame=fr,spacing_m=50.,seed=seed,taper_m=1000.,enabled=True,construction=settings)
        mode='regional grade'
        try:
            gen,_,report=construct(raw)
        except ValueError as exc:
            if str(exc)!='Registered limits leave no descending route to a fixed cell':
                raise
            normal=np.arange(len(raw)) if north else np.arange(len(raw)-1,-1,-1)
            intrinsic=(1.+normal[:,None]*dy*.00006*np.linspace(.998,1.002,w)[None,:]).astype(np.float32)
            try:
                local,_,report=construct(intrinsic)
            except ValueError as retry:
                if str(retry)==str(exc):raise ShapeLimit(str(dict(rows=[l,r],reason=str(retry)))) from retry
                raise
            gen=raw.astype(float)+(local.astype(float)-intrinsic)
            mode='graded local relief on regional datum'
        assert np.array_equal(gen[fixed],raw[fixed])
        original,repair1=open_rims(gen.astype(float),raw,fixed,receive,dy,pitch,north)
        success=False
        residual=original-gaussian_filter(original,2.,mode='nearest')
        taper=np.minimum(distance_transform_edt(~fixed)/10.,1.)
        residual*=taper*taper*(3.-2.*taper)
        for scale,detail in ((1.,0.),(1.,.06),(1.,.14),(.90,0.),(.90,.14),(.80,0.),(.70,0.),(1.08,.0),(.60,0.)):
            z=raw+np.maximum((original-raw)*scale+detail*residual,0.)
            if np.max(z-raw)>budget+1.e-5:continue
            z,repair2=open_rims(z,raw,fixed,receive,dy,pitch,north)
            metrics,bad=measured(z,np.zeros_like(z,bool),fr,limits)
            # Also independently measure the new cells after dropping the shared receiving row.
            trimmed=z[1:] if north else z[:-1]
            tf=dict(fr,H=len(trimmed),lat_n=fr['lat_n']-(fr['dlat_deg'] if north else 0.))
            trim_values,trim_bad=measured(trimmed,np.zeros_like(trimmed,bool),tf,limits)
            if not bad and not trim_bad and np.max(z-raw)<=budget+1e-5:
                success=True;break
        if not success:
            raise ShapeLimit(str(dict(panel=[l,r],last_measures=metrics)))
        z=z if north else z[::-1]
        if l:assert np.array_equal(final[l],z[0])
        final[l:r+1]=z
        panels.append(dict(rows=[l,r],seed=seed,scale=scale,detail=detail,mode=mode,measures=metrics,constructor_drainage=bool(report['component_drainage_pass']),
                original_repair=repair1,final_repair=repair2))
    assert np.array_equal(final[0],edge)
    new=final[1:] if north else final[:0:-1]
    fr,lat,pitch=panel_frame(frame,north,1,n)
    span=245000//w
    windows=[(0,n)] if n<=span else [(s,s+span) for s in range(0,n-span+1,max(1,span//2))]
    if windows[-1][1]<n:windows.append((n-span,n))
    measures=[]
    for l,r in windows:
        local=dict(fr,H=r-l,lat_n=fr['lat_n']-l*fr['dlat_deg'])
        values,bad=measured(new[l:r],np.zeros_like(new[l:r],bool),local,limits)
        if bad:raise ShapeLimit(str(dict(whole_rows=[l,r],failed=bad,metrics=values)))
        measures.append(dict(rows=[l,r],measures=values))
    return new,fr,lat,panels,measures,dy,pitch
