"""Plan exact retained-grid overlap ownership; no resampling or terrain.
REUSE CHECK: source23 plan_fine_frame, geometry3/v2 affine cell convention.
Existing source sampling changes grids; this opt-in planner instead preserves
the retained grid and reports the unresolved cross-grid hydraulic interface.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_source_support_v23.py').read_text(encoding='utf-8')
fn=r'''

def plan_retained_grid_ownership(retained_frame, outside_frame, max_total_cells):
    """Geometry-only ownership of two registered lat/lon rasters.

    ALL terrain subclasses still start/finish with 6-12 varied qualified fine
    GIS/imagery examples. This is neither source fidelity nor bank coverage.
    Keep retained cell coordinates/data exact; fractional outside cells own
    only area beyond the retained footprint. Do not use ownership fractions
    as routing weights: hydraulic coupling requires a separate proof.
    """
    import cearoi_metric_v1 as metric
    def frame(f):
        h,w=f['H'],f['W']
        if type(h) is not int or type(w) is not int or min(h,w)<1:raise ValueError('Invalid frame dimensions')
        north,west,dy,dx=[float(f[k]) for k in ('lat_n','lon_w','dlat_deg','dlon_deg')]
        south,east=north-h*dy,west+w*dx
        if not np.isfinite([north,west,dy,dx,south,east]).all() or min(dy,dx)<=0:raise ValueError('Invalid registered frame')
        if south<=-89 or north>=89 or east-west>=180:raise ValueError('Polar/wrap mosaic requires another registered representation')
        return h,w,north,south,west,east,dy,dx
    rh,rw,rn,rs,rx0,rx1,rdy,rdx=frame(retained_frame)
    h,w,n,s,x0,x1,dy,dx=frame(outside_frame)
    if type(max_total_cells) is not int or max_total_cells<1 or rh*rw+h*w>max_total_cells:
        raise ValueError('Total registered frame cells exceed approved budget')
    top=n-np.arange(h)*dy;bottom=top-dy;left=x0+np.arange(w)*dx;right=left+dx
    strip=np.sin(np.radians(top))-np.sin(np.radians(bottom))
    lo=np.maximum(bottom,rs);hi=np.minimum(top,rn)
    covered_strip=np.where(hi>lo,np.sin(np.radians(hi))-np.sin(np.radians(lo)),0.)
    covered_lon=np.maximum(0.,np.minimum(right,rx1)-np.maximum(left,rx0))
    row=np.clip(covered_strip/strip,0.,1.);col=np.clip(covered_lon/dx,0.,1.)
    radius=metric.KM_PER_DEG*180./np.pi
    outside_area=radius**2*(np.sin(np.radians(n))-np.sin(np.radians(s)))*np.radians(x1-x0)
    retained_area=radius**2*(np.sin(np.radians(rn))-np.sin(np.radians(rs)))*np.radians(rx1-rx0)
    overlap_separable=radius**2*float(covered_strip.sum())*np.radians(float(covered_lon.sum()))
    ilat=max(0.,np.sin(np.radians(min(n,rn)))-np.sin(np.radians(max(s,rs))))
    ilon=max(0.,min(x1,rx1)-max(x0,rx0))
    overlap_box=radius**2*ilat*np.radians(ilon)
    if not np.isclose(overlap_separable,overlap_box,rtol=2e-10,atol=1e-8):raise ValueError('Registered overlap area mismatch')
    full=int(np.sum(row>=1.-1e-10))*int(np.sum(col>=1.-1e-10))
    partial=int(np.sum(row>1e-10))*int(np.sum(col>1e-10))-full
    metadata=dict(status='REGISTERED_GEOMETRY_ONLY_NOT_HYDRAULIC_ADMISSION',retained_frame=dict(retained_frame),outside_frame=dict(outside_frame),
        total_allocated_frame_cells=rh*rw+h*w,retained_cells=rh*rw,outside_cells=h*w,fully_covered_outside_cells=full,partly_owned_interface_cells=partial,
        retained_area_km2=retained_area,outside_frame_area_km2=outside_area,overlap_area_km2=overlap_separable,
        outside_owned_area_km2=outside_area-overlap_separable,union_area_km2=retained_area+outside_area-overlap_box,
        ownership_rule='retained cell footprints own their full area; outside ownership = 1 - row_overlap[:,None]*col_overlap[None,:]',
        retained_coordinates_changed=False,retained_values_resampled=False,hydraulic_coupling_qualified=False,fitting_coupling_qualified=False,
        limitations=['Cell overlap ownership is not a river bank boundary or routing fraction.',
        'Partial-cell geometry, bidirectional dependencies, positive-flow conservation and joint fitting must be qualified before terrain.',
        'No new extent, subclass, field or production release is inferred.'])
    return dict(outside_row_retained_fraction=row,outside_col_retained_fraction=col),metadata
'''
new=old+fn;ast.parse(new);target=p/'l3_source_support_v24.py';assert not target.exists();target.write_text(new,encoding='utf-8');print(target)
