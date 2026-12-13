"""Check the hill profiles and fine runoff on two differently sized connected shore charts."""
import os
from pathlib import Path
import numpy as np
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch,write
from hills import graded,incise,drainage,hill_relief


def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    runs=[]
    for h,w in ((41,47),(69,79)):
        y,x=np.indices((h,w))
        xx=np.stack((x,x+w))*0.049;yy=np.stack((y,y))*0.05
        vals=hill_relief(yy,xx);assert np.max(abs(vals))<100.
        ns=50.;ew=np.full(2,49.)
        adj=np.full((2,3,3),-1,np.int32)
        adj[:,1,1]=[0,1];adj[0,1,2]=1;adj[1,1,0]=0
        sea=np.array([True,False]);p=xx+vals+100.;lo=np.zeros_like(p)
        from realism import coarse_field,raw_grade,rock
        p=xx+rock(yy,xx)+100.
        g,model=coarse_field(p,lo,sea,adj,np.array([[0,0],[0,1]]),ns,ew)
        assert model['irregular_supports']>=20 and np.isfinite(g).all()
        z=raw_grade(g,lo,sea,adj,ns,ew)
        from hollows import rounded
        g,z,opened=rounded(g,z,lo,sea,adj,np.array([[0,0],[0,1]]),ns,ew)
        codes,area,_=drainage(z,sea,adj,ns,ew,True)
        cut=float(np.abs(p[1]-g[1]).max())
        assert np.all(z[0]==0) and (codes[1]>0).all() and z[1].min()>0 and cut>0.
        assert abs(area[0].sum()-ns*49.*h*w)<ns*49.*h*w*1.e-12
        runs.append(dict(chart_cells=[h,2*w],max_cut_m=float(cut),wet_received_area_m2=float(area[0].sum())))
    write(args.out/'FIXTURES.json',dict(status='PASS',charts=runs))


if __name__=='__main__':
    dispatch(main)
