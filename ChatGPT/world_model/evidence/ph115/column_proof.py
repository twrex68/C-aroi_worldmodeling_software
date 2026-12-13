"""Compare the integrated local cover law to an independent ODE solver."""
import json
import numpy as np
from scipy.integrate import solve_ivp
from world_model.evidence.ph115.integrated_column import evolve
from world_model.evidence.ph115.process import EvolvingTerrain
from landlab import HexModelGrid
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

def main(a):
    assert declared.record()['declaration']['no_world_region']
    rows=[]
    for h0 in (0.,.3,5.):
        for dt in (.001,10.,1000.):
            area=np.array([0.,100.,0.]);q=np.ones(3)*100
            b=np.array([0.,10.,0.]);h=np.array([0.,h0,0.]);s=np.array([0.,.1,0.])
            kb=np.ones(3)*.02;ks=np.ones(3)*.05;phi=.3;vs=.2
            result=evolve(np.array([0,1,2]),np.array([0,0,2]),area,q,s,b,h,kb,ks,phi,vs,.5,dt)
            def ode(t,y):
                cover=np.exp(-y[1]/.5);er=.02*10*.1*cover;es=.05*10*.1*(1-cover)
                out=100*(er+es)/(1+vs*100/100)
                depo=vs*out/100
                return [-er,(depo-es)/.7,out]
            ref=solve_ivp(ode,(0,dt),[10.,h0,0.],rtol=1e-11,atol=1e-12)
            actual=np.array([result[0][1],result[1][1],result[4]])
            error=float(np.abs(actual-ref.y[:,-1]).max())
            assert error<1e-7,(dt,h0,error,actual,ref.y[:,-1])
            mass=100*(10.+.7*h0-result[0][1]-.7*result[1][1])-result[4]
            assert abs(mass)<1e-8
            rows.append(dict(h0=h0,dt=dt,max_ODE_error=error,solid_residual_m3=mass))
    # External time convergence and exact integrated volume on a network.
    comparisons=[]
    for size in (17,25):
        grids=[]
        for dt in (1.,.5):
            g=HexModelGrid((size,size),spacing=50.,node_layout='rect');x,y=g.x_of_node,g.y_of_node
            port=g.boundary_nodes[np.argmin(x[g.boundary_nodes]**2+(y[g.boundary_nodes]-y.max()/2)**2)]
            bed=.2*np.hypot(x,y-y.max()/2)
            m=EvolvingTerrain((size,size),50.,bed,.5,[port],phi=.3)
            for _ in range(round(20/dt)):m.rivers_integrated(dt)
            assert abs(m.check())<1e-5
            grids.append(m.z.copy())
        difference=float(np.max(np.abs(grids[0]-grids[1])))
        assert difference<.02,difference
        comparisons.append(dict(size=size,dt_pair=[1.,.5],max_height_difference_m=difference,solid_residual_m3=m.check()))
    (a.out/'COLUMN-PROOF.json').write_text(json.dumps(dict(analytical=rows,network_convergence=comparisons),indent=2)+'\n')
    print('Exact local cover ODE and two-size network time-convergence witnesses passed.')

if __name__=='__main__':dispatch(main)
