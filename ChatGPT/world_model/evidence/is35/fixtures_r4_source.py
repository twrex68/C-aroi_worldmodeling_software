"""Check unequal pixel pitches, known shoreline centres, signed island areas and runoff."""
import numpy as np

from topography import build
from world_model.evidence.wa33.common import dispatch, write


def main(args):
    reports=[]
    for seed,sub in [(12,(21,25)),(34,(27,23))]:
        y,x=np.indices((17,22))
        island=((y-8+.7*np.sin(x/3))/5.7)**2+((x-10)/7.5)**2<1
        guide=np.where(island, np.maximum(0,300-3*(x-12)**2-4*(y-9)**2),0)
        contract=dict(body=seed,area_km2=150.,plateau_cover_target=.43,plateau_top_proposed_m=430.,
                      plateau_blocks=1+(seed==34),feature_category='medium')
        z,rc,acc,dry,core,bumps,cliff,peaks=build(island,guide,*sub,49.5,48.9,contract)
        assert np.all(rc[dry]>0) and np.all(z[dry]>0) and np.all(z[~dry]==0)
        assert np.all(rc[~dry]==0)
        assert abs(dry.sum()-island.sum()*np.prod(sub))<=1
        assert abs(core.sum()/dry.sum()-.43)<.001
        np.testing.assert_allclose(acc[~dry].sum(),dry.sum()*49.5*48.9/1e6,rtol=1.e-5)
        reports.append(dict(shape=list(z.shape),dry=int(dry.sum()),top_m=float(z.max()),plateau_centres=peaks))
    write(args.out/'FIXTURES.json',dict(status='PASS',cases=reports))


if __name__=='__main__':dispatch(main)
