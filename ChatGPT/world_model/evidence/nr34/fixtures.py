"""Exercise bend geometry, the shore tie and strictly downhill grades at two actual 50 m chart extents."""
import os
from pathlib import Path
import numpy as np
from channel import Curve,grade
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch,write


def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    length=30000.;s=np.arange(0,length+1,40.)
    p=np.column_stack((1.25*np.sin(s/6200.)+.28*np.sin(s/1400.),s/1000.))
    w=6*(1-s/length);cv=Curve(p,s,w,w-7.-s*.00012,650.+95.*np.sin(s/5210.),np.array([1000.,1000.]))
    runs=[]
    for h,cols in ((77,81),(121,133)):
        y,x=np.indices((h,cols));coords=np.column_stack(((y-h//2).ravel()*.05,(x-cols+1).ravel()*.05+30.))
        land=coords[:,1]<29.6;sea=~land;lake=np.zeros(len(land),bool)
        z,stage,bank,wet,measure,extent,v=cv.fields(coords,np.full(len(coords),42.),land,lake,sea)
        assert np.isfinite(z).any() and bank.any() and wet.any()
        wet=wet.reshape((1,h,cols));stage=stage.reshape((1,h,cols));z=z.reshape((1,h,cols));sea=sea.reshape((1,h,cols))
        adj=np.full((1,3,3),-1,np.int32);adj[0,1,1]=0
        result=grade(stage,sea&wet,adj,1.e-8)
        assert np.isfinite(result[wet]).all() and np.all(result[sea&wet]==0.)
        assert np.all(z[wet]<stage[wet])
        ground=grade(np.where(wet,stage,z),wet,adj,1.e-7)
        assert np.isfinite(ground[np.isfinite(z)]).all()
        runs.append(dict(chart=[h,cols],wet=int(wet.sum()),dry=int(bank.sum()),max_water_lift_m=float((result[wet]-stage[wet]).max())))
    write(args.out/'FIXTURES.json',dict(status='PASS',runs=runs))


if __name__=='__main__':dispatch(main)
