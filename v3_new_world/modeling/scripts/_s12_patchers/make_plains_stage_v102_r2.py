"""Function-scoped correction to the refused ambiguous observer patch.
The first patcher and failed owner remain preserved; no F102 was installed.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];new=(p/'l3_plains_stage_v101.py').read_text(encoding='utf-8')
a='refresh_mutable_source_gradients=False, bounded_cover=False):';assert new.count(a)==1
new=new.replace(a,'refresh_mutable_source_gradients=False, bounded_cover=False, placement_observer=None):')
a='context_observer=None, bounded_allocation=False):';assert new.count(a)==1
new=new.replace(a,'context_observer=None, bounded_allocation=False, placement_observer=None):')
a='feature_key,bounded_cover=bounded_allocation)';assert new.count(a)==1
new=new.replace(a,'feature_key,bounded_cover=bounded_allocation,placement_observer=placement_observer)')
a="    if type(bounded_cover) is not bool:raise ValueError('Bounded cover must be boolean')";assert new.count(a)==1
new=new.replace(a,"    if placement_observer is not None and not callable(placement_observer):raise ValueError('Placement observer must be callable')\n"+a)
a="        uses[bi]+=int(take.sum());record.update(bank_index=bi,reference_id=bank['id'],quarter_turn=quarter,sampling=sampling,physical_slope_mismatch=cost)"
start=new.index('def prepare_distinct_earth_target_neighbourhoods(');end=new.index('\ndef prepare_holistic_earth_seed(',start)
part=new[start:end];assert part.count(a)==1
part=part.replace(a,a+'''
        if placement_observer is not None:
            # Retain completed sampling, without changing placement or allowing
            # a callback to mutate the evolving source field. ALL subclasses
            # retain their 6-12 GIS/imagery and final fidelity/no-copy gates.
            import copy
            observed=copy.deepcopy(record)
            observed['rng_state_after_selection']=copy.deepcopy(rng.bit_generator.state)
            placement_observer(observed,sampled.copy())''')
new=new[:start]+part+new[end:]
ast.parse(new);target=p/'l3_plains_stage_v102.py';assert not target.exists();target.write_text(new,encoding='utf-8');print(target)
