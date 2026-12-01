"""Isolate the failed full-operator timestep witness before another build."""
import json
import numpy as np
from world_model.evidence.ph115.step_proof import model
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

def main(a):
    assert declared.record()['declaration']['no_world_region']
    reports=[]
    for operators in ('rivers','creep_rivers','gravity_rivers','all'):
        surfaces=[];notes=[]
        for dt in (10.,5.,2.5,1.25,.625):
            m=model(25);events=0
            for _ in range(round(200/dt)):
                if operators=='all':
                    m.uplift(dt,np.ones_like(m.z)*.001);m.weather(dt,production=.0001)
                if operators in ('creep_rivers','all'):m.soil_flux(dt,diffusivity=.15)
                if operators=='all':events+=m.banks(dt,lateral_k=.0001,mechanism='undercut_slump',min_area=10000.)
                if operators in ('gravity_rivers','all'):m.rock_failure(dt,critical=.9)
                m.rivers_integrated(dt);m.check()
            surfaces.append(m.z.copy());notes.append(dict(dt=dt,bank_events=events,feed=m.ledger.bank_solid,
                rock_failure=m.ledger.collapse_solid,mass_residual=m.check(),substeps=m.ledger.substeps))
        diffs=[]
        for left,right in zip(surfaces[:-1],surfaces[1:]):
            delta=left-right;index=int(np.argmax(abs(delta)))
            diffs.append(dict(rms=float(np.sqrt(np.mean(delta**2))),maximum=float(np.max(abs(delta))),
                worst_node=index,xy=[float(m.g.x_of_node[index]),float(m.g.y_of_node[index])]))
        reports.append(dict(operators=operators,runs=notes,adjacent_differences=diffs))
    (a.out/'TIMESTEP-DIAGNOSIS.json').write_text(json.dumps(reports,indent=2)+'\n')
    print('Failed full-operator witness separated by process and five step sizes.')

if __name__=='__main__':dispatch(main)
