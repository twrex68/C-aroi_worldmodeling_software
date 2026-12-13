"""Actual process terrain, beginning with geologic blocks, not drainage seeds."""
import dataclasses,json,time
import numpy as np
from landlab import HexModelGrid
from world_model.evidence.ph115.process import EvolvingTerrain
from world_model.evidence.ph115.water import fill_spill
from world_model.evidence.ph115.state import save,load
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

def geology(g,family):
    x,y=g.x_of_node,g.y_of_node;span=x.max();along=y/max(y)
    # A segmented fold/fault front, with a broad tilt. These are geologic
    # forcing fields, never a synthetic channel tree or height noise field.
    front=span*(.48+.035*np.sin(2.1*along)+.025*np.sin(5.7*along+.6))
    u=x-front
    if family=='canyon_mesa':
        shoulder=.5*(1+np.tanh(u/(span*.065)))
        relief=850.;tilt=.006*x
        fold=80*np.sin(3.2*along+.4)*shoulder
        bed=50+tilt+relief*shoulder+fold
        controls=dict(uplift=.0004,diffusivity=.015,critical=1.6,base_k=5e-5,soil=.5,production=.000025,lateral_k=5e-5)
    elif family=='sharp_alpine':
        shoulder=.5*(1+np.tanh(u/(span*.08)))
        relief=2100.;tilt=.015*x
        # Tectonic culmination in a folded block, not pre-cut valleys.
        fold=350*np.sin(3.5*along+.2)*shoulder
        bed=50+tilt+relief*shoulder+fold
        controls=dict(uplift=.0015,diffusivity=.006,critical=1.45,base_k=4e-5,soil=.2,production=.000012,lateral_k=6e-5)
    else:
        shoulder=.5*(1+np.tanh(u/(span*.14)))
        relief=220.;tilt=.004*x
        fold=35*np.sin(4.1*along+.8)*shoulder
        bed=50+tilt+relief*shoulder+fold
        controls=dict(uplift=.0001,diffusivity=.15,critical=.7,base_k=1.2e-4,soil=1.2,production=.00012,lateral_k=8e-5)
    # Independent, nonperiodic fracture planes modify erodibility, not height.
    fractures=np.ones_like(x)
    for offset,slope,width in ((.22,.21,70),(.39,-.13,90),(.64,.36,55),(.82,-.41,80)):
        distance=np.abs(x-offset*span-slope*(y-y.max()/2))/np.sqrt(1+slope*slope)
        fractures+=.7*np.exp(-(distance/width)**2)
    return bed,shoulder,fractures,controls

def run(a,family,size=129,years=8000.,dt=.625,restart=None,initializer=geology):
    assert declared.record()['declaration']['no_world_region']
    start=time.perf_counter();g=HexModelGrid((size,size+24),spacing=50.,node_layout='rect')
    bed,shoulder,fractures,p=initializer(g,family)
    strata=p.pop('_strata_datum',None)
    ports=g.boundary_nodes[g.x_of_node[g.boundary_nodes]<50.]
    m=EvolvingTerrain((size,size+24),50.,bed,p['soil'],ports,phi=.3,
        kbr=p['base_k']*fractures,ksed=p['base_k']*8,settling=1.,routing='split')
    initial=m.z.copy();rinitial=m.g.at_node['flow__receiver_node'].copy()
    if restart is not None:m=load(restart)
    start_year=m.time_years
    out=a.out/family;out.mkdir();records=[];bankevents=0
    for step in range(round(years/dt)):
        # Three-dimensional stratigraphy changes as rock is exhumed.
        if family=='canyon_mesa':
            contact=(50+.006*m.g.x_of_node+650+80*np.sin(3.2*m.g.y_of_node/m.g.y_of_node.max()+.4)) if strata is None else strata+650.
            material=m.b-m.displacement
            cap=material>contact
            datum=(50+.006*m.g.x_of_node) if strata is None else strata
            weaker=np.mod(material-datum,160)<105
            strength=np.where(cap,.28,np.where(weaker,1.8,.65))
        else:strength=np.ones_like(bed)
        m.kbr[:]=p['base_k']*fractures*strength
        m.uplift(dt,p['uplift']*shoulder)
        m.weather(dt,production=p['production'])
        m.soil_flux(dt,diffusivity=p['diffusivity'])
        bankevents+=m.banks(dt,lateral_k=p['lateral_k']*fractures*strength,
            mechanism=np.broadcast_to(strength>.5,bed.shape))
        m.rock_failure(dt,critical=p['critical'])
        m.rivers_integrated(dt,threshold=0.);m.check()
        m.time_years+=dt
        if step%100==0 or step==round(years/dt)-1:
            note=dict(step=step+1,years=m.time_years,min_m=float(m.z[m.core].min()),max_m=float(m.z[m.core].max()),
                mass_residual_m3=m.check(),**dataclasses.asdict(m.ledger))
            records.append(note)
            print(family,step+1,'years',note['years'],'route changes',note['receiver_changes'],'seconds',round(time.perf_counter()-start,2),flush=True)
            (out/'HISTORY.json').write_text(json.dumps(records,indent=2)+'\n')
        if (step+1)%1000==0 or step==round(years/dt)-1:
            save(out/('RESTART-%09d.npz'%round(m.time_years*1000)),m,(size,size+24))
    m.route()
    # Explicit finite runoff event on final ground, separate from sediment
    # evolution. Spill-through erosion feedback is a separately tested task.
    volume=m.area.copy() # one metre of runoff, not an infinitely full lake
    retained,stage,water=fill_spill(m.g,volume)
    np.savez_compressed(out/'TERRAIN.npz',bedrock=m.b,soil=m.h,elevation=m.z,
        initial=initial,x=m.g.x_of_node,y=m.g.y_of_node,area=m.area,
        receiver=m.last_receiver,initial_receiver=rinitial,drainage_area=m.g.at_node['drainage_area'],
        retained_water_m3=retained,water_stage=stage,sediment_feed_m3=m.feed,rock_displacement_m=m.displacement,
        bank_credit_faces=np.array(list(m.face_credit.keys()),dtype=np.int64).reshape(-1,2),
        bank_credit_geometric_m3=np.array(list(m.face_credit.values())),
        strata_datum=np.array([]) if strata is None else strata)
    report=dict(family=family,shape=[size,size+24],spacing_m=50.,time_years=m.time_years,phase_years=years,started_year=start_year,external_dt_years=dt,
        state='actual_scientific_process_terrain_not_F3_accepted',parameters=p,
        elevation_noise=False,fixed_channel_seed=False,dry_flood_fill=False,
        body='resolved geologic folds and fault displacement; no supplied river tree or height noise',initializer=initializer.__module__,
        bank_events=bankevents,bank_mechanism='material_dependent_UC_or_TB',stream_power_threshold=0.,routing='split',ledger=dataclasses.asdict(m.ledger),water_event=water,
        elapsed_seconds=time.perf_counter()-start,mass_residual_m3=m.check(),
        limitations=['finite-event lake feedback to incision not yet coupled','no glacial phase in the sharp fluvial alpine case','independent F3 visual comparison pending'])
    (out/'PROCESS.json').write_text(json.dumps(report,indent=2)+'\n')
    return report

def main(a):
    assert declared.record()['declaration']['no_world_region']
    reports=[run(a,f) for f in ('canyon_mesa','sharp_alpine','hill_plain')]
    (a.out/'FAMILIES.json').write_text(json.dumps(reports,indent=2)+'\n')

if __name__=='__main__':dispatch(main)
