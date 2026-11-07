"""REUSE CHECK: opt-in fine preparation in the existing source-support line.
Source support v16 owns masks/floors and is retained unchanged. Stage I geometry
v3 owns inverse/forward registration and LatLonSheet; use it without another
projection or routing implementation. Anchors v4 must keep rejecting interpolated
coarse terrain as fine fidelity. This addition prepares constraints, not detail.
All terrain families require 6-12 qualified varied references per subclass before
shaping and after saved terrain; this interface cannot issue that admission.
"""
from pathlib import Path
import ast, hashlib

ROOT=Path(__file__).resolve().parents[1]
PARENT='509478a6a1e5266c3b6c3be72d5adc90b7f647853816a8b6e9843de13225e98a'
EXTRA=r'''


def plan_fine_frame(native_geometry, bounds_yxyx, max_step_km, max_cells):
    """Cover native cell footprints with the existing metric LatLonSheet frame.

    Maximum physical cardinal spacing is bounded across the full latitude range.
    This grid plan is not a claim of acquired or synthesized fine detail.
    """
    import cearoi_metric_v1 as M
    if not np.isfinite(max_step_km) or max_step_km<=0 or int(max_cells)!=max_cells or max_cells<1:
        raise ValueError('Invalid physical spacing/cell budget')
    y0,y1,x0,x1=map(int,bounds_yxyx)
    if not (0<=y0<y1<=native_geometry.frame_shape[0] and 0<=x0<x1<=native_geometry.frame_shape[1]):
        raise ValueError('Native source bounds outside frame')
    if native_geometry.kind!='affine':
        raise ValueError('Polar fine-source preparation requires separate qualification')
    lat,lon=native_geometry.latlon(np.array([y0-.5,y0-.5,y1-.5,y1-.5]),np.array([x0-.5,x1-.5,x0-.5,x1-.5]))
    centre=float(lon[0]);lon=centre+(lon-centre+180)%360-180
    if np.ptp(lon)>=180 or max(abs(lat))>=89:
        raise ValueError('Ambiguous wrap or near-polar frame')
    dlat=float(max_step_km/M.KM_PER_DEG)
    h=int(np.ceil(np.ptp(lat)/dlat));north=float(lat.max());south=north-h*dlat
    nearest=0. if south<=0<=north else min(abs(south),abs(north))
    dlon=float(max_step_km/(M.KM_PER_DEG*np.cos(np.radians(nearest))))
    w=int(np.ceil(np.ptp(lon)/dlon))
    if h*w>max_cells:raise ValueError('Complete fine support exceeds approved cell budget')
    return dict(H=h,W=w,lat_n=north,lon_w=float(lon.min()),dlat_deg=dlat,dlon_deg=dlon,
                max_cardinal_step_km=float(max_step_km),cell_budget=int(max_cells),
                source_bounds_yxyx=[y0,y1,x0,x1],role='PREPARED_SOURCE_SUPPORT_NOT_FINE_TERRAIN')


def prepare_fine_support(native, native_geometry, frame, expected_class, expected_district, chunk_rows=96):
    """Prepare a baseline and conservative immutable masks; never shape terrain.

    ALL families/subclasses require 6-12 qualified varied fine Earth references
    and actual pre/post comparisons before terrain admission. Interpolation is
    explicitly not their seed, not fine detail, and not a solver-support proof.
    Fine cell ownership conservatively includes every native cell intersected by
    its native-axis bounding box. Unknown exterior is held, never extrapolated.
    """
    from scipy import ndimage
    import cearoi_s12_sheet_geom_v3 as SG
    height=np.asarray(native['height']);ph,pw=height.shape
    required=('basin','held','water','source_cls','district','minimum')
    if any(np.asarray(native[k]).shape!=height.shape for k in required) or not np.isfinite(height).all():
        raise ValueError('Native source registration/nonfinite height')
    if any(native[k].dtype.kind!='b' for k in ('basin','held','water')):
        raise ValueError('Native masks must be boolean')
    if not 1<=chunk_rows<=512:raise ValueError('Bounded row chunk required')
    h,w=int(frame['H']),int(frame['W'])
    if h*w>frame['cell_budget']:raise ValueError('Fine allocation exceeds contract')
    fine=SG.sheet_geom(native_geometry.slug,frame=frame)
    oy,ox=map(int,native['origin_yx']);cols=np.arange(w)[None,:]
    result={'baseline_m':np.full((h,w),np.nan,np.float32),
            'minimum_m':np.full((h,w),-np.inf,np.float32)}
    result.update({k:np.zeros((h,w),bool) for k in ('valid','basin_touch','editable','source_protected','water')})
    represented=np.zeros(height.shape,bool);roundtrip=0.;step_min=np.inf;step_max=0.
    for row0 in range(0,h,chunk_rows):
        rows=np.arange(row0,min(h,row0+chunk_rows))[:,None];sl=np.s_[row0:row0+len(rows),:]
        lat,lon=fine.latlon(rows,cols);y,x=native_geometry.inverse(lat,lon)
        backlat,backlon=native_geometry.latlon(y,x)
        roundtrip=max(roundtrip,float(np.max(abs(backlat-lat))),float(np.max(abs((backlon-lon+180)%360-180))))
        y=y-oy;x=x-ox;yl=np.full(y.shape,np.inf);yh=-yl;xl=yl.copy();xh=yh.copy()
        for dy,dx in ((-.5,-.5),(-.5,.5),(.5,-.5),(.5,.5)):
            la,lo=fine.latlon(rows+dy,cols+dx);ny,nx=native_geometry.inverse(la,lo)
            yl=np.minimum(yl,ny-oy);yh=np.maximum(yh,ny-oy)
            xl=np.minimum(xl,nx-ox);xh=np.maximum(xh,nx-ox)
        valid=(yl>=0)&(yh<=ph-1)&(xl>=0)&(xh<=pw-1)
        iy0=np.floor(yl+.5).astype(int);iy1=np.floor(yh+.5).astype(int)
        ix0=np.floor(xl+.5).astype(int);ix1=np.floor(xh+.5).astype(int)
        if np.any((iy1-iy0>1)|(ix1-ix0>1)):
            raise ValueError('Fine footprint spans too many native cells for this adapter')
        touch=np.zeros(y.shape,bool);eligible=valid.copy();protected=~valid;water=np.zeros(y.shape,bool)
        minimum=np.full(y.shape,-np.inf)
        for iy,ix in ((iy0,ix0),(iy0,ix1),(iy1,ix0),(iy1,ix1)):
            yy=np.clip(iy,0,ph-1);xx=np.clip(ix,0,pw-1)
            touched=valid&native['basin'][yy,xx];touch|=touched
            protected|=valid&native['held'][yy,xx];water|=valid&native['water'][yy,xx]
            eligible&=(native['basin'][yy,xx] & ~native['held'][yy,xx] & ~native['water'][yy,xx]
                       & (native['source_cls'][yy,xx]==expected_class)&(native['district'][yy,xx]==expected_district))
            minimum=np.maximum(minimum,native['minimum'][yy,xx])
            represented[yy[touched],xx[touched]]=True
        # Outside samples are never used; constant NaN flags missing context.
        baseline=ndimage.map_coordinates(height.astype(np.float64),[y,x],order=1,mode='constant',cval=np.nan)
        baseline[~valid]=np.nan;minimum[~valid]=-np.inf
        for key,value in (('baseline_m',baseline),('minimum_m',minimum),('valid',valid),('basin_touch',touch),
                          ('editable',eligible),('source_protected',protected),('water',water)):
            result[key][sl]=value
        dy,dx=fine.nt.step_km(lat)
        step_min=min(step_min,float(np.min(dy)),float(np.min(dx)))
        step_max=max(step_max,float(np.max(dy)),float(np.max(dx)))
    if not np.array_equal(represented&native['basin'],native['basin']):
        raise ValueError('Fine coverage omitted native upstream cells')
    if step_max>frame['max_cardinal_step_km']*(1+1e-9) or roundtrip>1e-8:
        raise ValueError('Fine metric or registration qualification failed')
    result['held']=~result['editable']
    edge=bool(result['basin_touch'][[0,-1],:].any() or result['basin_touch'][:,[0,-1]].any())
    if edge:raise ValueError('Complete basin reaches fine frame edge')
    report=dict(status='PREPARED_SOURCE_SUPPORT_NOT_SHAPING_ADMISSION',frame=frame,
                complete_native_basin_cells=int(native['basin'].sum()),represented_native_basin_cells=int(represented.sum()),
                fine_counts={k:int(result[k].sum()) for k in ('valid','basin_touch','editable','held','source_protected','water')},
                cardinal_step_km_min_max=[step_min,step_max],roundtrip_error_degrees=roundtrip,
                baseline_below_floor_cells=int(np.sum(result['valid']&(result['baseline_m']<result['minimum_m']))),
                source_basin_touches_frame=edge,retained_array_bytes=sum(v.nbytes for v in result.values()),
                limitations=['interpolated coarse baseline has no new physical detail','fine routing and receiving interface unproven',
                             'conservative ownership at native-cell boundaries','comparison collar is not a solver-support proof'])
    return result,report
'''

raw=(ROOT/'l3_source_support_v16.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()==PARENT
body=raw.decode('utf-8')+EXTRA
ast.parse(body)
old={n.name:ast.dump(n) for n in ast.parse(raw.decode('utf-8')).body if isinstance(n,ast.FunctionDef)}
new={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(new[k]==v for k,v in old.items())
target=ROOT/'l3_source_support_v17.py';encoded=body.encode('utf-8')
if target.exists():assert target.read_bytes()==encoded
else:target.write_bytes(encoded)
print(hashlib.sha256(encoded).hexdigest())
