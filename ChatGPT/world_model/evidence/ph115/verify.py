"""Independent conservation, live routing, and finite-water witnesses."""
import dataclasses,json
import numpy as np
from landlab import HexModelGrid,NodeStatus
from world_model.evidence.ph115.process import EvolvingTerrain
from world_model.evidence.ph115.water import fill_spill
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

def main(a):
    assert declared.record()['declaration']['no_world_region']
    results=[]
    for size in (21,35):
        g=HexModelGrid((size,size),spacing=50.,node_layout='rect')
        x,y=g.x_of_node,g.y_of_node
        edge=g.boundary_nodes[np.argmin(x[g.boundary_nodes]**2+(y[g.boundary_nodes]-y.max()/2)**2)]
        bed=.2*np.hypot(x,y-y.max()/2)+.0001*(y-y.max()/2)**2
        m=EvolvingTerrain((size,size),50,bed,1.,[edge],phi=.3)
        for _ in range(10):
            m.uplift(5.,np.full(len(x),.001));m.weather(5.)
            m.soil_flux(5.);m.banks(5.);m.rock_failure(5.);m.rivers(5.);m.check()
        results.append(dict(size=size,solid_residual_m3=m.check(),ledger=dataclasses.asdict(m.ledger)))
    # Joined bowls with an external port at 8 m. Actual saddle heights are
    # determined by the complete approach, not the height of that port alone.
    # The prescribed fixture values test water storage; these are not LP beds.
    g=HexModelGrid((9,13),spacing=1.,node_layout='rect')
    x,y=g.x_of_node,g.y_of_node
    bed=np.minimum((x-3)**2+(y-3)**2,(x-9)**2+(y-3)**2)
    g.status_at_node[g.boundary_nodes]=NodeStatus.CLOSED
    port=g.boundary_nodes[np.argmin((x[g.boundary_nodes]-6)**2+(y[g.boundary_nodes]-y.max())**2)]
    bed[port]=8.
    m=EvolvingTerrain((9,13),1.,bed,0.,[port],phi=.3)
    z0=m.z.copy();volume=np.zeros_like(m.z)
    left=m.core[np.argmin((x[m.core]-3)**2+(y[m.core]-3)**2)]
    water_results=[]
    for amount in (1.,100.,1000.):
        volume[:]=0;volume[left]=amount
        retained,stage,note=fill_spill(m.g,volume)
        assert np.array_equal(m.z,z0)
        assert abs(retained.sum()+note['exported_m3']-amount)<1e-7
        if amount==1:assert note['exported_m3']==0
        water_results.append(dict(input_m3=amount,**note))
    # A live bend may be perturbed for this mechanism witness only. No saved
    # drainage tree is accepted as the starting geometry of a family build.
    m=EvolvingTerrain((15,19),50.,np.zeros(285),0.,[0])
    x,y=m.g.x_of_node,m.g.y_of_node
    m.b[:]=.05*x+.2*np.abs(y-300)+25*np.exp(-((x-450)/100)**2-((y-250)/70)**2)
    m.z[:]=m.b;m.routing_dirty=True;m.route();before=m.last_receiver.copy()
    m.initial_solid=m.mass()
    # Force enough physical bank undercut to exercise whole-column release.
    events=m.banks(1e7,lateral_k=.01,min_area=1000.)
    m.route();changes=int(np.count_nonzero(before[m.core]!=m.last_receiver[m.core]))
    assert events>0 and changes>0,(events,changes)
    assert abs(m.check())<1e-5
    # Its volume baseline was set before the manufactured bend, so compare
    # the actual paired transfer rather than the unrelated initialization.
    assert m.ledger.bank_solid>0
    (a.out/'VERIFICATION.json').write_text(json.dumps(dict(conservative_coupling=results,
        finite_water=water_results,bed_bit_exact_under_ponding=True,
        live_bank_events=events,changed_receivers_after_bank_failure=changes),indent=2)+'\n')
    print('Two-size coupled solids, finite joined basins, and live bank reorganization passed.')

if __name__=='__main__':dispatch(main)
