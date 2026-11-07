"""Production coverage regressions; no terrain run or new process calibration.
Reuse integrity11 physical fixtures and actual source23/E7 drainage kernels.
"""
import ast
from pathlib import Path
import numpy as np
import cearoi_erosion_v7 as E
import l3_drainage_integrity_v12 as I
import test_drainage_integrity_v11 as previous

def run():
    inherited=previous.run()
    b=np.full((7,9),50.);b[3,1:8]=[12.,10.,8.,6.,4.,2.,0.]
    a=np.zeros(b.shape,bool);a[3,1]=True;dest=np.full(b.shape,34,np.int32)
    all_=np.ones(b.shape,bool);none=np.zeros(b.shape,bool)
    geom=E.geom_from_rows(np.full(7,.025),.025,None,7,9)
    def check(profile=all_,bank=all_,rejected=none,targets=dest,bed=b,mask=a):
        return I.receiving_reference_coverage(bed,bed,mask,targets,profile,bank,rejected,geom)
    report,masks=check();assert report['passed'],report
    assert masks['dependencies'][3,1:8].all()
    partial=all_.copy();partial[3,4]=False
    report,_=check(profile=partial);assert 'missing_profile_evidence' in report['reasons']
    bank=all_.copy();bank[2,4]=False
    report,_=check(bank=bank);assert 'missing_bank_evidence' in report['reasons']
    rejected=none.copy();rejected[3,4]=True
    report,_=check(rejected=rejected);assert 'known_unqualified_profile' in report['reasons']
    wrong=dest.copy();wrong[a]=0
    report,_=check(targets=wrong);assert 'reference_destination' in report['reasons']
    edge=np.full(b.shape,50.);edge[-1,1:8]=b[3,1:8];mask=none.copy();mask[-1,1]=True
    report,_=check(bed=edge,mask=mask,targets=np.full(b.shape,61,np.int32))
    assert 'receiving_path_on_unqualified_frame_edge' in report['reasons']
    assert report['nonterminal_boundary_cells']==6
    path=Path(__file__).parent
    functions=lambda name:{n.name:ast.dump(n) for n in ast.parse((path/name).read_text()).body if isinstance(n,ast.FunctionDef)}
    old,new=functions('l3_drainage_integrity_v11.py'),functions('l3_drainage_integrity_v12.py')
    assert all(new[k]==v for k,v in old.items())
    return dict(status='PASS',inherited=inherited,tests=['complete actual receiving closure',
      'partial profile refusal','missing bank stencil refusal','known rejected profile refusal',
      'wrong destination refusal','nonterminal frame-edge refusal despite full coverage flags'],
      inherited_functions_exact=len(old),physical_steps=0,terrain_attempts=0)

if __name__=='__main__':
    import json
    print(json.dumps(run(),indent=2))
