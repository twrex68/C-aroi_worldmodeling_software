"""Extend existing connectivity repair with a bound latitude-dependent metric.

REUSE CHECK: v136/v17 repair, geometry v3 and metric v1 spherical nearest
distance. The old scalar path remains exact. No new initializer or router.
"""
from pathlib import Path
import ast


def main():
    root = Path(__file__).resolve().parents[1]
    old = (root/'l3_plains_stage_v136.py').read_text(encoding='utf-8')
    begin = old.index('def repair_district_connectivity(')
    end = old.index('\ndef carve_reference_district_feasible(', begin)
    body = old[begin:end]
    def replace(before, after, count=1):
        nonlocal body
        assert body.count(before) == count, before
        body = body.replace(before, after)
    replace('enabled=False, floor_m=None):', 'enabled=False, floor_m=None, metric_frame=None):')
    replace('    if minimum_grade*spacing_m<', '''    metric = geometry = None
    if metric_frame is not None:
        geometry, metric = district_latlon_geometry(metric_frame, src.shape)
        spacing_m = min(float(np.min(np.hypot(metric['gyy'], metric['gxy']))),
                        float(np.min(np.hypot(metric['gyx'], metric['gxx']))))*1000.
    if minimum_grade*spacing_m<''')
    replace('    geo=np.array([1.,0.,0.,1.,s,s,0.,0.,0.,0.,0.])', '''    geo=(np.array([1.,0.,0.,1.,s,s,0.,0.,0.,0.,0.]) if geometry is None
         else geometry.kernel_params(0,0))''')
    replace('''            widened,_,_=dissect(src,src,(cut>0).astype(float),np.full(src.shape,-1,np.int32),
                cut,width,np.zeros(src.shape),.5,1.,1.,keep,np.zeros(src.shape,bool),1.)''', '''            if metric is None:
                widened,_,_=dissect(src,src,(cut>0).astype(float),np.full(src.shape,-1,np.int32),
                    cut,width,np.zeros(src.shape),.5,1.,1.,keep,np.zeros(src.shape,bool),1.)
            else:
                width_m=np.maximum(spacing_m,cut/np.tan(np.radians(valley_slope_deg)))
                widened,_,_=dissect_metric(src,src,(cut>0).astype(float),np.full(src.shape,-1,np.int32),
                    cut,width_m,np.zeros(src.shape),.5,1.,1.,keep,np.zeros(src.shape,bool),1.,
                    geometry=geometry,minimum_width_m=spacing_m)''')
    replace('    vectors=[np.full(src.size,v,np.float32) for v in (s,0.,0.,s)]', '''    vectors=([np.full(src.size,v,np.float32) for v in (s,0.,0.,s)] if metric is None else
             [np.ascontiguousarray(metric[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')])''', 2)
    replace('cut_volume_m3=float(-delta.sum()*spacing_m**2)', "cut_volume_m3=float(-delta.sum()*spacing_m**2) if metric is None else float(-np.sum(delta*metric['area_km2'])*1e6)")
    replace('    return result,stages,report', '''    if metric is not None:
        report.update(metric_kind='registered_latlon',metric_frame=metric_frame,
            channel_width_units='metres',distance_method='nearest spherical channel centre',
            cell_area_weighted_volume=True,component_generation_cap_unchanged=True)
    return result,stages,report''')
    # The same dissection profile, substituting metres for Euclidean pixels.
    dstart = old.index('def dissect('); dend = old.index('\ndef fans(', dstart)
    dissection = old[dstart:dend]
    dissection = dissection.replace('def dissect(', 'def dissect_metric(', 1)
    dissection = dissection.replace('band_mult=None):', 'band_mult=None, *, geometry, minimum_width_m):', 1)
    dissection = dissection.replace('wch = np.maximum(1.0,', 'wch = np.maximum(minimum_width_m,', 1)
    needle = 'dist, (iy, ix) = ndimage.distance_transform_edt(~chan, return_indices=True)'
    assert dissection.count(needle) == 1
    dissection = dissection.replace(needle, 'dist, (iy, ix) = district_nearest_metric(chan, geometry)', 1)
    helpers = '''
def district_latlon_geometry(frame, shape):
    """Validate a fine spherical frame without silently accepting mean spacing."""
    import cearoi_s12_sheet_geom_v3 as geometry
    required={'H','W','lat_n','lon_w','dlat_deg','dlon_deg'}
    if not isinstance(frame,dict) or set(frame)!=required:
        raise ValueError('Explicit six-field latitude/longitude metric required')
    if any(type(frame[k]) is not int or frame[k]<3 for k in ('H','W')) or tuple(shape)!=(frame['H'],frame['W']):
        raise ValueError('Metric frame shape mismatch')
    if any(type(frame[k]) not in (int,float) or not np.isfinite(frame[k]) for k in required-{'H','W'}):
        raise ValueError('Finite metric coordinates required')
    if (frame['dlat_deg']<=0 or frame['dlon_deg']<=0 or
            not -84.375<=frame['lat_n']-frame['H']*frame['dlat_deg']<frame['lat_n']<=84.375 or
            frame['W']*frame['dlon_deg']>=180):
        raise ValueError('Unsupported spherical frame extent')
    g=geometry.sheet_geom('lp',frame=frame)
    rows=g.geom_grid(np.arange(frame['H']),np.array([0.]))
    steps=np.concatenate([np.hypot(rows['gyy'],rows['gxy']).ravel(),
                          np.hypot(rows['gyx'],rows['gxx']).ravel()])*1000.
    if not np.isfinite(steps).all() or steps.min()<=0 or steps.max()>50.000001:
        raise ValueError('Metric cardinal spacing must be positive and at most 50 m')
    metric={k:np.broadcast_to(v,shape) for k,v in rows.items()}
    return g,metric


def district_nearest_metric(source, geometry):
    """Existing unit-sphere nearest-distance method, retaining source indices.

    Chord and arc have the same nearest point. Chunk queries bound workspace;
    distances are to sample centres, not a continuous shoreline interpretation.
    """
    from scipy.spatial import cKDTree
    import cearoi_metric_v1 as metric
    source=np.asarray(source)
    if source.ndim!=2 or source.dtype!=bool or not source.any():
        raise ValueError('Nonempty registered source mask required')
    yy,xx=np.nonzero(source);la,lo=geometry.latlon(yy,xx)
    tree=cKDTree(metric.unit_xyz(la,lo))
    distances=np.empty(source.size,float);nearest=np.empty(source.size,np.int64)
    for offset in range(0,source.size,65536):
        ids=np.arange(offset,min(offset+65536,source.size));y,x=np.divmod(ids,source.shape[1])
        la,lo=geometry.latlon(y,x);chord,index=tree.query(metric.unit_xyz(la,lo),workers=1)
        distances[ids]=2000*metric.RADIUS_KM*np.arcsin(np.clip(chord/2,0,1))
        nearest[ids]=index
    return distances.reshape(source.shape),(yy[nearest].reshape(source.shape),xx[nearest].reshape(source.shape))


'''
    new = old[:begin]+body+old[end:]+helpers+dissection
    before={n.name:ast.dump(n) for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)}
    after={n.name:ast.dump(n) for n in ast.parse(new).body if isinstance(n,ast.FunctionDef)}
    assert all(after[k]==v for k,v in before.items() if k!='repair_district_connectivity')
    target=root/'l3_plains_stage_v137.py'; assert not target.exists()
    target.write_bytes(new.encode('utf-8'))


if __name__=='__main__':
    main()
