"""Measure north- and south-facing interior charts with exact registered spacings."""
import argparse
from pathlib import Path
import numpy as np
import cearoi_metric_v1 as planet
from world_model.lp_plain_catchment import raw_receivers
from relief import build_surface
from location import write

def main(out):
    cases=[]
    for north in (True,False):
        for cells in (4,10):
            sy,sx=45,36
            n,w=cells*sy,4*sx
            distances=np.tile((15+np.arange(cells+2)*2.)[:,None],(1,6))
            if not north:distances=distances[::-1]
            case=dict(id='synthetic-'+str(north)+'-'+str(cells),shore='N' if north else 'S',
                owner=[10,12,10+cells,16],sub=[sy,sx],coast_km=distances.tolist())
            f=dict(H=135,W=w,lat_n=38.,lon_w=40.,dlat_deg=float(49/(1000*planet.KM_PER_DEG)),
                   dlon_deg=float(48./(1000*planet.KM_PER_DEG*np.cos(np.radians(38.)))))
            edge=1.1*np.linspace(.998,1.002,w)
            edge=edge.astype(np.float32).astype(float)
            z,fr,lat,panels,measures,dy,pitch=build_surface(case,edge,f)
            both=np.vstack([edge,z]) if north else np.vstack([z,edge])
            delta=f['dlat_deg'];west=fr['lon_w']
            edge_lat=lat[0]+delta if north else lat[-1]-delta
            all_lat=np.r_[edge_lat,lat] if north else np.r_[lat,edge_lat]
            dx=fr['dlon_deg']*planet.KM_PER_DEG*1000*np.cos(np.radians(all_lat))
            accept=np.zeros_like(both,bool);accept[0 if north else -1]=True
            rec=raw_receivers(both,~accept,dy,dx)
            assert np.all(rec[~accept]>=0)
            dest=np.where(accept,np.arange(rec.size).reshape(rec.shape),rec).ravel()
            for _ in range(rec.size.bit_length()):dest=dest[dest]
            assert accept.ravel()[dest].all()
            assert np.allclose(np.diff(all_lat),-delta,rtol=0,atol=1.e-12)
            cases.append(dict(shore=case['shore'],shape=list(z.shape),measures=measures,range_m=[float(z.min()),float(z.max())]))
    write(out/'FIXTURES.json',dict(status='PASS',cases=cases))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    a.out.mkdir(exist_ok=True,parents=True)
    try:main(a.out)
    except Exception:
        import traceback
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
