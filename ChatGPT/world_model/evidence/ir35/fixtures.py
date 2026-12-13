"""Exercise rolled and dissected plateau edges, signed cap height and strict coastal drainage."""
import numpy as np
from construct import surface
from world_model.evidence.wa33.common import dispatch,write

def main(args):
    stats=[]
    for count,portion,span in ((1,.50,19),(4,.35,31)):
        y,x=np.indices((span,span+6))
        native=((y-span*.5)/(.37*span))**2+((x-span*.58)/(.45*span))**2<1
        guide=np.where(native,100-y+.1*x,0)
        contract=dict(body=58+count,area_km2=195.,plateau_cover_target=portion,plateau_class_m=1200.,
                plateau_top_proposed_m=1198.,plateau_blocks=count,feature_category='busy')
        z,rc,acc,dry,core,bump,_,_=surface(native,guide,24,23,49.8,49.2,contract)
        assert np.all(rc[dry]>0) and np.all(z[dry]>0.)
        assert np.max((z-bump)[dry])<=1200.01
        assert abs(np.sum(core)/np.sum(dry)-portion)<.001
        np.testing.assert_allclose(acc[~dry].sum(),dry.sum()*49.8*49.2/1.e6,rtol=2.e-5)
        stats.append(dict(samples=int(dry.sum()),blocks=count,maximum_base_m=float((z-bump)[dry].max())))
    write(args.out/'TESTS.json',dict(status='PASS',fixtures=stats))
if __name__=='__main__':dispatch(main)
