"""Place water-level controls at 50 m intervals along a physical channel receiver edge."""
import numpy as np
import cearoi_metric_v1 as planet


def sample_receiver(start_latlon, end_latlon, start_fraction, end_fraction, *, spacing_m=50.):
    """Interpolate the hydraulic grade on the short great-circle arc, including its receiver."""
    if not (np.isfinite(spacing_m) and spacing_m>0 and 0<=end_fraction<start_fraction<=1):
        raise ValueError('A descending marine-relative grade and positive spacing are required')
    points=np.radians(np.asarray([start_latlon,end_latlon],dtype=float))
    if points.shape!=(2,2) or not np.isfinite(points).all() or np.any(np.abs(points[:,0])>np.pi/2):
        raise ValueError('Two finite geographic control points are required')
    lat,lon=points.T
    unit=np.column_stack((np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)))
    angle=np.arctan2(np.linalg.norm(np.cross(*unit)),unit[0]@unit[1])
    if not (0<angle<np.pi/2):
        raise ValueError('A nonzero local receiver arc is required')
    length=float(angle*planet.RADIUS_KM*1000.)
    chain=np.r_[np.arange(0.,length,spacing_m),length]
    f=chain/length
    weights=np.column_stack((np.sin((1-f)*angle),np.sin(f*angle)))/np.sin(angle)
    p=weights@unit
    latlon=np.column_stack((np.degrees(np.arctan2(p[:,2],np.hypot(p[:,0],p[:,1]))),
                            np.degrees(np.arctan2(p[:,1],p[:,0]))%360.))
    fractions=(1-f)*start_fraction+f*end_fraction
    # Preserve interface values bit for bit for the adjoining reach.
    latlon[0],latlon[-1]=start_latlon,end_latlon
    fractions[0],fractions[-1]=start_fraction,end_fraction
    return np.column_stack((chain, latlon, fractions))
