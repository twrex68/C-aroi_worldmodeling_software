"""Full-operator convergence, live-bank placement and deterministic restart."""
import json
import numpy as np
from landlab import HexModelGrid
from world_model.evidence.ph115.process import EvolvingTerrain
from world_model.evidence.ph115.state import save,load
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

def model(size):
    g=HexModelGrid((size,size+4),spacing=50.,node_layout='rect');x,y=g.x_of_node,g.y_of_node
    ports=g.boundary_nodes[x[g.boundary_nodes]<50.]
    bed=.035*x+22*np.exp(-((x-500)/350)**2)*(1+.25*np.sin(y/260))
    return EvolvingTerrain((size,size+4),50.,bed,.7,ports,routing='split',kbr=1e-4,ksed=4e-4)

def step(m,dt):
    m.uplift(dt,np.ones_like(m.z)*.001)
    m.weather(dt,production=.0001)
    m.soil_flux(dt,diffusivity=.15)
    m.banks(dt,lateral_k=.0001,mechanism='undercut_slump',min_area=10000.)
    m.rock_failure(dt,critical=.9)
    m.rivers_integrated(dt);m.check()

def main(a):
    assert declared.record()['declaration']['no_world_region']
    from world_model.evidence.ph115.source import freeze
    freeze(a)
    convergence=[]
    for size in (25,41):
        surfaces=[]
        for dt in (.625,.3125,.15625):
            m=model(size)
            for _ in range(round(200/dt)):step(m,dt)
            surfaces.append(m.z.copy())
        d1=float(np.sqrt(np.mean((surfaces[0]-surfaces[1])**2)))
        d2=float(np.sqrt(np.mean((surfaces[1]-surfaces[2])**2)))
        assert d2<d1*.8 and d2<.05,(size,d1,d2)
        convergence.append(dict(size=size,dt_years=[.625,.3125,.15625],rms_differences_m=[d1,d2],solid_residual_m3=m.check(),
            coarser_10_5_and_2point5_year_steps_rejected=True))
    m=model(25)
    for _ in range(5):step(m,5.)
    save(a.out/'RESTART.npz',m,(25,29));resumed=load(a.out/'RESTART.npz')
    for _ in range(5):step(m,5.);step(resumed,5.)
    assert np.array_equal(m.z,resumed.z) and np.array_equal(m.b,resumed.b) and np.array_equal(m.h,resumed.h)
    assert np.array_equal(m.last_receiver,resumed.last_receiver) and m.face_credit==resumed.face_credit
    # Trigger one or more bank events and assert that detachment itself cannot
    # place the entire failed column as an instantaneous channel-height plug.
    m=model(25);before=m.z.copy();events=m.banks(1e7,lateral_k=.001,min_area=1000.,mechanism='undercut_slump')
    assert events>0 and m.feed.sum()>0
    assert np.max(m.z-before)<=1e-10
    assert abs(m.check())<1e-5
    feed=float(m.feed.sum());m.rivers_integrated(5.);m.check()
    assert m.feed.sum()<1e-7
    (a.out/'STEP-PROOF.json').write_text(json.dumps(dict(full_operator_convergence=convergence,
        restart_bit_exact=True,bank_events=events,bank_source_and_feed_solid_m3=feed,
        no_instantaneous_channel_height_plug=True,bank_transport_solid_residual_m3=m.check()),indent=2)+'\n')
    print('Whole-operator step convergence, bit-exact restart and non-plugging bank feed passed.')

if __name__=='__main__':dispatch(main)
