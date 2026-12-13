"""Compare two bounded dry-bank charts and a separately reconstructed spill on an oblique bend."""
import os
from pathlib import Path
import numpy as np
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch,write
from banks import form


def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    results=[]
    centres=[]
    for size in (171,241):
        yy,xx=np.indices((size,size))
        y=(yy-size//2)*50.;x=(xx-size//2)*50.
        edge=x+230.*np.sin(y/1100.)+.12*y
        stage=np.where(edge<0,90.-y*.00015,np.nan)
        z=form(stage,105.+y*.00006,np.ones(stage.shape,bool),np.cos(y/180.)*.37,50.,50.)
        valid=np.isfinite(z)
        assert not np.any(valid&np.isfinite(stage)) and valid.any()
        r=size//2;centre=z[r,r:r+28];wet=np.flatnonzero(np.isfinite(centre))
        assert np.all(np.diff(centre[wet])>0) and centre[wet[0]]>stage[r,r-1] and centre[wet[-1]]<105.
        centres.append(z[r-30:r+31,r-30:r+31])
        results.append(dict(chart_width=size,valid_dry=int(valid.sum()),centre_wet_bank_samples=len(wet)))
    np.testing.assert_equal(*centres)
    write(args.out/'FIXTURES.json',dict(status='PASS',charts=results,comparison='same 61 by 61 interior on the oblique sinuous bank'))


if __name__=='__main__':
    dispatch(main)
