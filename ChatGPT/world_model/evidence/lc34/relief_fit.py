"""Gradually change local depositional relief where the coastal regional incline varies across a long parcel."""
import numpy as np
import cearoi_metric_v1 as planet
from world_model.evidence.la33.relief import regional_base,ShapeLimit
from world_model.evidence.la33.alluvium import fit,measures
from world_model.evidence.ln33.relief import native_grade,panel_frame

def graduated(site,edge,source,lat=None):
    face=site.get('shore','W')
    if face=='W':
        x=source['dlon_deg']*planet.KM_PER_DEG*1000*np.cos(np.radians(lat))
        base=regional_base(edge,x,site['sub'],np.asarray(site['coast_km']))
        frame=dict(source,H=len(edge),W=base.shape[1],lon_w=source['lon_w']+(source['W']-1)*source['dlon_deg'])
        f=dict(frame,W=frame['W']-1,lon_w=frame['lon_w']+frame['dlon_deg'])
        weight=np.linspace(0.,1.,base.shape[1])[None,:];axis=1
    else:
        north=face=='N'
        raw=native_grade(site,edge,source,fit_small_reversal=True);n=len(raw)-1
        base=raw if north else raw[::-1];frame,_,_=panel_frame(source,north,0,n)
        f,lat,x=panel_frame(source,north,1,n)
        weight=(np.linspace(0.,1.,len(raw)) if north else np.linspace(1.,0.,len(raw)))[:,None];axis=0
    # At a low seaward end the threshold for fine relief can be higher; at an
    # inland end more of the registered relief is supplied by the regional grade.
    for low,high in [(1.18,.70),(1.30,.65),(1.08,.58),(1.18,.50),(.92,.55),(.76,.45),(1.32,.84)]:
        scale=low+(high-low)*(weight*weight*(3.-2.*weight))
        surface,record=fit(base,frame,face,site,scale)
        dry=surface[:,1:] if face=='W' else (surface[1:] if face=='N' else surface[:-1])
        checks,bad=measures(dry,f,axis)
        if not bad:
            record['scale']=[low,high]
            forms=[dict(**c,local_relief=record) for c in checks]
            dy=f['dlat_deg']*planet.KM_PER_DEG*1000
            if face=='W':return dry,f,forms,checks,dy,x
            return dry,f,lat,forms,checks,dy,x
    raise ShapeLimit(str(dict(reason='graduated relief did not pass all windows',latest=checks,failed=bad)))
