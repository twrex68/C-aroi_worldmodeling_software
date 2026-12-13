"""Two domain sizes with a manufactured shoreline, exact physical contact, routing and class measures."""
import argparse
from pathlib import Path
import numpy as np
import cearoi_metric_v1 as planet
from world_model.evidence.cj30.drain import fixtures
from world_model.lp_plain_catchment import raw_receivers
from relief import build_surface
from survey import write


def main(out):
    fixtures()
    rows=[]
    for n in (4,8,68):
        sub=[45,30]
        h=135
        water_distance=np.tile(12+1.5*np.arange(n+2),(5,1))
        case=dict(owner=[0,0,3,n],sub=sub,coast_km=water_distance.tolist(),id='manufactured-'+str(n))
        edge=np.full(h,1.0)
        lat=15-np.arange(h)*48.5/(planet.KM_PER_DEG*1000)
        frame=dict(H=h,W=4,lat_n=15+.5*48.5/(planet.KM_PER_DEG*1000),lon_w=35,
                   dlat_deg=48.5/(planet.KM_PER_DEG*1000),
                   dlon_deg=float(48/(planet.KM_PER_DEG*1000*np.cos(np.radians(15)))))
        z,fr,panels,checks,dy,dx=build_surface(case,edge,lat,frame)
        both=np.column_stack([edge,z])
        active=np.ones_like(both,bool)
        active[:,0]=False
        rec=raw_receivers(both,active,dy,dx)
        assert (rec[active]>=0).all()
        dest=np.where(active,rec,np.arange(rec.size).reshape(rec.shape)).ravel()
        for _ in range(rec.size.bit_length()):
            dest=dest[dest]
        assert (dest%rec.shape[1]==0).all()
        rows.append(dict(shape=list(z.shape),metrics=checks,joined=int(np.sum((rec>=0)&(rec%rec.shape[1]==0)))))
    write(out/'FIXTURES.json',dict(status='PASS',cases=rows))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True)
    args,_=p.parse_known_args();args.out.mkdir(exist_ok=True,parents=True)
    try:main(args.out)
    except Exception:
        import traceback
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
