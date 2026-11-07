"""Repair optional source-contact orientation selection in the F67 line.
REUSE CHECK: F67 complete-tree planner/assembly and full-context qualification.
Match physical slope vectors across contacts rather than unrelated unit datum
offsets. No source amplitudes, eligibility, sampling, geology or quotas change.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1]
s=(p/'l3_plains_stage_v67.py').read_text(encoding='utf-8')
s=s.replace('floor_epochs=None,reference_influence=None):','floor_epochs=None,reference_influence=None,gradient_contacts=False):',1)
s=s.replace('minimum_edge_drop_m=None,reference_influence=None):','minimum_edge_drop_m=None,reference_influence=None,gradient_contacts=False):',1)
s=s.replace('    if type(preserve_source_relief) is not bool',"    if type(gradient_contacts) is not bool:raise ValueError('Gradient contacts must be boolean')\n    if type(preserve_source_relief) is not bool",1)
old='''                        residual=texture[other]-(values[j]+offset)-desired
                        energy+=residual*residual;contacts+=1'''
new='''                        if gradient_contacts:
                            # Compare both components in the same target axes.
                            # Central slopes remove each unit's arbitrary datum.
                            for axis,reverse in ((0,3),(1,2)):
                                a=.5*(gradients[j,axis]-gradients[j,reverse])
                                b=.5*(gradients[parent_point,axis]-gradients[parent_point,reverse])
                                energy+=(a-b)*(a-b)
                            contacts+=2
                        else:
                            residual=texture[other]-(values[j]+offset)-desired
                            energy+=residual*residual;contacts+=1'''
assert s.count(old)==1;s=s.replace(old,new)
assert s.count('floor_epochs,pass_influence);cursor=stop')==1
s=s.replace('floor_epochs,pass_influence);cursor=stop','floor_epochs,pass_influence,gradient_contacts);cursor=stop')
s=s.replace("    if reference_influence is not None:report['support_completion_anchor_count']", "    if gradient_contacts:report['contact_metric']='Squared central-slope vector mismatch in common target axes; independent of donor height datum.'\n    if reference_influence is not None:report['support_completion_anchor_count']",1)
ast.parse(s);dest=p/'l3_plains_stage_v68.py'
if dest.exists():assert dest.read_text(encoding='utf-8')==s
else:dest.write_text(s,encoding='utf-8')
for source,target in (('_scratch/earth_target_branch_placement_20261101_v14.py','_scratch/earth_target_branch_placement_20261101_v15.py'),('_scratch/earth_target_branch_assembly_20261101_r12.py','_scratch/earth_target_branch_assembly_20261101_r13.py')):
 t=(p/source).read_text(encoding='utf-8').replace('l3_plains_stage_v67','l3_plains_stage_v68').replace('target_reference_context_20261101_r2','target_gradient_contacts_20261101')
 t=t.replace('reference_influence=influence,observer=', 'reference_influence=influence,gradient_contacts=True,observer=')
 ast.parse(t);dest=p/target
 if dest.exists():assert dest.read_text(encoding='utf-8')==t
 else:dest.write_text(t,encoding='utf-8')
