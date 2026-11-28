"""Local shelf and glacial incision downstream of the northern R13 sea valley."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree

PITCH=250.
FACE=22500.
CENTER=5250.
WIDTH=11300.
FADE_START=11000.
FADE_END=33000.

def smooth(t):
    t=np.clip(t,0.,1.)
    return t*t*(3.-2.*t)

def integrated_ease(x,scale):
    """Integral of the unit cubic ramp, zero slope at both joins."""
    t=np.clip(x/scale,0.,1.)
    return scale*(t**3-.5*t**4)+np.maximum(x-scale,0.)

def curve(guide):
    # The ice rounds the headland within the selected poleward wet corridor.
    # Two tangency controls protect the existing straight floor at its handoff.
    controls=np.vstack((guide[0], [22750.,5250.],[23200.,5520.],[23850.,6800.],
                        [24600.,8750.],[25350.,11150.],[26600.,13320.],
                        [28400.,14650.],[31000.,15000.],guide[6:-1],
                        [45000.,15000.],[48750.,15100.],[53000.,15350.],[55000.,15500.]))
    # Skip any source guide points that would make the curve double back.
    keep=np.maximum.accumulate(controls[:,0])
    controls=controls[np.r_[True,np.diff(keep)>0]]
    t=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(controls,axis=0),axis=1))]
    it=PchipInterpolator(t,controls,axis=0)
    rough=it(np.arange(0.,t[-1],10.))
    arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(rough,axis=0),axis=1))]
    s=np.arange(0.,arc[-1],20.)
    return s,np.column_stack([np.interp(s,arc,rough[:,j]) for j in range(2)])

def u_curve(ratio):
    return 1.-smooth((np.abs(ratio)-.4)/.6)

def calculate(along,across,water,free,shore,legacy,guide):
    x,y=np.meshgrid(along,across); dx=x-FACE
    stations,pts=curve(guide)
    dist,idx=cKDTree(pts).query(np.stack((x,y),axis=-1))
    st=stations[idx]; bend=smooth((dx-250.)/1100.)
    shoulder_weight=smooth((dx-250.)/4250.)
    axis_y=pts[idx,1];axis_x=pts[idx,0]
    # Broad shelf roll and a low cross-shelf dip are introduced beyond the join.
    # Shelf depth and trough relief have independent profiles.
    base=-172.5-.001*dx-.00165*integrated_ease(dx-250.,6000.)
    bedforms=1.95*np.sin((y-9000.)/5000.+(x-35000.)/14500.)+.85*np.cos(y/2050.-x/8400.)
    base+=shoulder_weight*(bedforms-.00014*(y-CENTER))
    radius=WIDTH/2.*(1.+.045*np.sin(st/4330.)*smooth(st/6000.))
    original=20.*u_curve((y-CENTER)/(WIDTH/2.))
    amp=20.*(1.-smooth((st-FADE_START)/(FADE_END-FADE_START)))
    scour=(1.-bend)*original+bend*amp*u_curve(dist/radius)
    # The predecessor used a 100 m submerged shore-wall control. Do not flatten
    # dry headlands or consume protection at the ordinary fjord margins.
    wall=np.clip(shore/100.,0.,1.)
    base*=wall;scour*=wall
    candidates=(x>=FACE)&(dx<=30000)&(dist<=9500.)&water&free
    fixed=np.isfinite(legacy)
    new=candidates & (dx>0.)
    domain=new | fixed
    bed=np.where(domain,base-scour,np.nan).astype('float32')
    substrate=np.where(domain,base,np.nan).astype('float32')
    bed[fixed]=legacy[fixed]
    j=int(np.flatnonzero(along==FACE).item()); shared=np.isfinite(legacy[:,j]); prev=np.isfinite(legacy[:,j-1])
    following=shared&prev&new[:,j+1]
    bed[following,j+1]=2*legacy[following,j]-legacy[following,j-1]
    # Retained rim includes source-specific transverse rounding. Under inherited
    # samples the shelf datum is the original shoulder at the same longitude.
    residual=np.where(domain,substrate-bed,np.nan).astype('float32')
    return dict(along_m=along,across_m=across,bed_m=bed,shelf_reference_m=substrate,scour_m=residual,
                stage_m=np.where(domain,0.,np.nan).astype('float32'),new=new,inherited=fixed,
                route_xy_m=pts,route_station_m=stations,station_m=np.where(domain,st,np.nan).astype('float32'),
                straight_join_rows=following,face_col=j)
