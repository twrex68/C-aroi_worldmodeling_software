"""Independent regressions for defects found in the first process prototypes."""
import dataclasses,json
from types import SimpleNamespace
import numpy as np
from scipy.integrate import solve_ivp
from landlab import HexModelGrid
from world_model.evidence.ph115.integrated_column import cover,evolve_split
from world_model.evidence.ph115.process import EvolvingTerrain
from world_model.evidence.ph115.water import fill_spill
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

def hanging(swap):
    z=np.array([0.,0.,10.,10.,0.,5.]);r=np.array([0,1,1,4,4,4]);area=np.array([0.,1,1,1,1,1])
    order=np.array([0,1,4,2,3,5]);tail=np.array([1,2,3,4,5]);head=np.array([2,3,4,5,0]);v=np.array([0.,40,0,0,40,0])
    perm=np.array([0,4,3,2,1,5]) if swap else np.arange(6)
    inv=np.argsort(perm)
    g=SimpleNamespace(at_node={'topographic__elevation':z[perm],
        'flow__receiver_node':inv[r[perm]],'flow__upstream_node_order':inv[order]},
        cell_area_at_node=area[perm],core_nodes=inv[np.arange(1,6)],
        status_at_node=np.array([1,0,0,0,0,0])[perm],
        node_at_link_tail=inv[tail],node_at_link_head=inv[head])
    retained,stage,note=fill_spill(g,v[perm]);physical=stage[inv]
    assert abs(physical[1]-10)<1e-12 and abs(physical[4]-5)<1e-12,(swap,physical,note)
    assert abs(retained.sum()-15)<1e-10 and abs(note['exported_m3']-65)<1e-10
    return dict(swapped=swap,stages_m=[physical[1],physical[4]],**note)

def main(a):
    assert declared.record()['declaration']['no_world_region']
    rows=[]
    for h0 in (0.,.3,50.,500.):
        for feed in (0.,1.,1000.):
            for dt in (.001,100.):
                nh,cut=cover(h0,.05,.02,feed,100.,100.,.3,.2,.5,dt)
                def ode(t,y):
                    c=np.exp(-y[1]/.5);er=.02*c;es=.05*(1-c)
                    flux=(feed/dt+100*(er+es))/1.2
                    return [-er,(.2*flux/100-es)/.7,flux]
                ref=solve_ivp(ode,(0,dt),[10.,h0,0.],rtol=1e-11,atol=1e-12)
                out=feed+100*(cut-.7*(nh-h0))
                error=float(np.max(np.abs(np.array([10.-cut,nh,out])-ref.y[:,-1])))
                assert cut>=0 and cut<=.02*dt*(1+1e-9)
                assert error<max(1e-6,feed*1e-9),(h0,feed,dt,error)
                rows.append(dict(h0=h0,feed=feed,dt=dt,cut_m=cut,max_ODE_error=error))
    waters=[hanging(False),hanging(True)]
    # Split-flow analytical diamond: only supply, no rock/regolith source.
    r=np.array([[1,2],[3,-1],[3,-1],[3,-1]])
    p=np.array([[.25,.75],[1,0],[1,0],[1,0.]])
    result=evolve_split(np.array([3,1,2,0]),r,p,np.array([1.,1.,1.,0.]),np.ones(4),np.zeros(4),
        np.zeros(4),np.zeros(4),np.zeros(4),np.zeros(4),.3,0.,.5,1.,0.,np.array([80.,0,0,0.]))
    assert result[4]==80 and result[2][1]==20 and result[2][2]==60
    # Explicit MFD coupling carries a real distributed sediment feed without
    # placing the entire failed column in one cell at the instant of failure.
    network=[]
    for routing in ('single','split'):
        g=HexModelGrid((17,21),spacing=50.,node_layout='rect');x,y=g.x_of_node,g.y_of_node
        ports=g.boundary_nodes[x[g.boundary_nodes]<50]
        bed=.08*x+.02*y+12*np.exp(-((x-450)/160)**2-((y-300)/120)**2)
        m=EvolvingTerrain((17,21),50.,bed,.3,ports,routing=routing)
        material=m.b-m.displacement
        m.uplift(100.,np.ones_like(x)*.001)
        assert np.max(np.abs((m.b-m.displacement)-material))<1e-12
        m.feed[m.core[len(m.core)//2]]=1000.
        m.initial_solid+=1000.
        m.rivers_integrated(10.);m.check()
        assert m.feed.sum()<1e-8
        network.append(dict(routing=routing,solid_residual_m3=m.check(),ledger=dataclasses.asdict(m.ledger)))
    (a.out/'REGRESSIONS.json').write_text(json.dumps(dict(local_ODE=rows,numbering_independent_hanging_basins=waters,
        split_flux_diamond_passed=True,geologic_uplift_material_invariant=True,coupled_feed=network),indent=2)+'\n')
    print('24 cover/inflow ODE cases, relabeled hanging basins, split flux, uplift and coupled feed passed.')

if __name__=='__main__':dispatch(main)
