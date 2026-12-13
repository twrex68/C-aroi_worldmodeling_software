"""Two domain sizes with a manufactured shoreline, exact physical contact, routing and class measures."""
import argparse
from pathlib import Path
import numpy as np
import cearoi_metric_v1 as planet
from world_model.evidence.cj30.drain import fixtures,repair
from world_model.lp_plain_catchment import raw_receivers
from relief import build_surface, connect_fixed_depressions
from survey import write


def main(out):
    import unittest
    from world_model.tests.test_network_first import NetworkFirstTests
    tests=unittest.defaultTestLoader.loadTestsFromTestCase(NetworkFirstTests)
    results=unittest.TextTestRunner(verbosity=0).run(tests)
    assert results.wasSuccessful() and not results.skipped
    fixtures()
    for h,w in [(81,97),(151,173)]:
        yy,xx=np.mgrid[:h,:w]
        base=.001*xx+.00002*(yy-h//2)**2
        z=base.copy()
        z[h//2-5:h//2+6,-7:-2]+=.040
        fixed=np.zeros_like(z,bool);fixed[[0,-1]]=True;fixed[:,[0,1,-2,-1]]=True
        receiving=np.zeros_like(fixed);receiving[:,0]=True
        repaired,r=connect_fixed_depressions(z,base,fixed,receiving,49.,np.full(h,49.))
        links=raw_receivers(repaired,~receiving,49.,np.full(h,49.))
        assert r['stranded_anchors']>0 and r['cut_cells']>0
        assert np.all(links[fixed & ~receiving]>=0) and np.array_equal(z[fixed],repaired[fixed])
        # A fixed rim donor can have an immediate downhill neighbour in an isolated
        # bowl, despite having no route to the outside of that bowl.
        bowl=z.copy()
        bowl[h//2,-3]=base[h//2,-3]
        raw=raw_receivers(bowl,~receiving,49.,np.full(h,49.))
        assert raw[h//2,-2]>=0 and raw[h//2,-3]==-1
        opened,diagnostic=connect_fixed_depressions(bowl,base,fixed,receiving,49.,np.full(h,49.))
        drained,_=repair(opened,fixed,receiving,49.,np.full(h,49.))
        rec=raw_receivers(drained,~receiving,49.,np.full(h,49.))
        terminal=np.where(receiving,np.arange(rec.size).reshape(rec.shape),rec).ravel()
        assert np.all(terminal>=0)
        for _ in range(rec.size.bit_length()):terminal=terminal[terminal]
        assert (terminal%w==0).all() and np.array_equal(bowl[fixed],drained[fixed])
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
    write(out/'FIXTURES.json',dict(status='PASS',network_first_tests=results.testsRun,cases=rows))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True)
    args,_=p.parse_known_args();args.out.mkdir(exist_ok=True,parents=True)
    try:main(args.out)
    except Exception:
        import traceback
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
