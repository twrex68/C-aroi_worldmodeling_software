"""Add an anchored single-grid plan; preserve every source24 function.
REUSE CHECK: source24/23 fine frame planning and geometry3 forward/inverse.
The approved holistic production decision removes exact old-cell embedding,
but retains the physical outlet. No terrain sampler or router is replaced.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1]
old=(p/'l3_source_support_v24.py').read_text(encoding='utf-8')
fn=r'''

def plan_anchored_fine_frame(native_geometry, bounds_yxyx, max_step_km,
                             max_cells, anchor_latlon):
    """One affine fine grid covering the bounds with a physical anchor centre.

    ALL terrain subclasses retain the 6-12 varied fine GIS/imagery pre/post
    contract. This is coordinate planning, not bank coverage or fine terrain.
    Keep the pilot immutable as evidence; no old terrain resampling occurs.
    An anchor is a geographic point, not an invented lake or forced river sink.
    """
    import cearoi_metric_v1 as M
    import cearoi_s12_sheet_geom_v3 as G
    frame=plan_fine_frame(native_geometry,bounds_yxyx,max_step_km,max_cells)
    lat,lon=map(float,anchor_latlon)
    if not np.isfinite([lat,lon]).all():raise ValueError('Finite physical anchor required')
    y0,y1,x0,x1=map(int,bounds_yxyx)
    yy=np.array([y0-.5,y0-.5,y1-.5,y1-.5])
    xx=np.array([x0-.5,x1-.5,x0-.5,x1-.5])
    la,lo=native_geometry.latlon(yy,xx)
    west=float(frame['lon_w']);lo=west+(lo-west+180)%360-180
    lon=west+(lon-west+180)%360-180
    north,south,east=float(la.max()),float(la.min()),float(lo.max())
    if not (south<=lat<=north and west<=lon<=east):
        raise ValueError('Physical anchor outside requested footprint')
    dy=frame['dlat_deg']
    # Origin alignment can add less than one row at either end. Bound the
    # complete resulting footprint, not only the old frame's centre latitude.
    lower,upper=south-dy,north+dy
    if max(abs(lower),abs(upper))>=89:raise ValueError('Near-polar anchored frame')
    closest=0. if lower<=0<=upper else min(abs(lower),abs(upper))
    dx=float(max_step_km/(M.KM_PER_DEG*np.cos(np.radians(closest))))
    iy=int(np.ceil((north-lat)/dy-.5))
    ix=int(np.ceil((lon-west)/dx-.5))
    top=lat+(iy+.5)*dy;left=lon-(ix+.5)*dx
    h=int(np.ceil((top-south)/dy));w=int(np.ceil((east-left)/dx))
    if min(h,w)<=0 or h*w>max_cells:raise ValueError('Anchored frame exceeds total cell allowance')
    frame.update(H=h,W=w,lat_n=top,lon_w=left,dlon_deg=dx,
                 anchor_latlon=[lat,lon],anchor_yx=[iy,ix],
                 role='ANCHORED_SINGLE_GRID_PLAN_NOT_TERRAIN_ADMISSION')
    g=G.sheet_geom(native_geometry.slug,frame=frame)
    ay,ax=g.inverse(lat,lon);backlat,backlon=g.latlon(iy,ix)
    fy,fx=g.inverse(la,lo)
    if max(abs(float(ay)-iy),abs(float(ax)-ix))>1e-7:
        raise ValueError('Anchor not at retained cell centre')
    if np.min(fy)<-.5-1e-7 or np.max(fy)>h-.5+1e-7 or np.min(fx)<-.5-1e-7 or np.max(fx)>w-.5+1e-7:
        raise ValueError('Anchored grid lost native footprint coverage')
    m=g.geom_grid(np.array([0,h-1]),np.array([0,w-1]))
    maximum=float(max(np.hypot(m['gyy'],m['gxy']).max(),np.hypot(m['gyx'],m['gxx']).max()))
    if maximum>max_step_km*(1+1e-9):raise ValueError('Anchored grid exceeds physical spacing')
    return frame,dict(status='ANCHORED_GRID_GEOMETRY_PASS',maximum_cardinal_step_m=maximum*1000,
        anchor_error_degrees=max(abs(float(backlat)-lat),abs((float(backlon)-lon+180)%360-180)),
        total_frame_cells=h*w,original_pilot_arrays_sampled=False,
        limitations=['Footprint coverage is not complete geomorphic bank support.',
                     'Actual editable extent, reference fidelity, receiving continuation and fit remain gated.'])
'''
new=old+fn
ast.parse(new)
target=p/'l3_source_support_v25.py'
assert not target.exists()
target.write_text(new,encoding='utf-8')
print(target)
