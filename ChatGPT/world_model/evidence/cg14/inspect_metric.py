"""Retain the existing helper's variable-metric witness failure without bypassing it."""
import argparse,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
try:
    import numpy as np
    from world_model import drainage_contracts as dc
    from world_model.tests.test_request_guided_paths import outlier_fixture
    z,w,f,o,g=outlier_fixture();g['gxx']=np.broadcast_to(np.linspace(.04,.05,33)[:,None],z.shape).copy()
    original=dc._validate_witness;captured=[]
    def observe(base,fixed,ports,receiver,order,drops,**kwargs):
        ids=np.flatnonzero(receiver>=0);fall=base.ravel()[ids].astype(float)-base.ravel()[receiver[ids]]
        bad=ids[fall<drops[ids]]
        if len(bad):
            np.savez_compressed(a.out/'FAILURE_FIELDS.npz',origin=z,request=w,fixed=f,ports=o,height=base,receiver=receiver,order=order,drops=drops,**g)
            captured.append(dict(count=len(bad),examples=[dict(child=int(i),parent=int(receiver[i]),child_height=float(base.ravel()[i]),
                parent_height=float(base.ravel()[receiver[i]]),drop=float(drops[i]),fall=float(base.ravel()[i])-float(base.ravel()[receiver[i]])) for i in bad[:20]]))
        return original(base,fixed,ports,receiver,order,drops,**kwargs)
    dc._validate_witness=observe
    try:
        dc.project_requested(z,w,f,o,g,down_m=4.,up_m=4.,minimum_grade=.005,selection='bounded_tree_l2',path_guidance='request_floor')
    except dc.ContractError as error:
        assert str(error)=='Positive feasible witness drops required' and captured
        result=dict(passed=True,reproduced_existing_failure=True,error=str(error),captured=captured)
    else:raise AssertionError('Expected retained baseline failure did not reproduce')
    finally:dc._validate_witness=original
    (a.out/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
