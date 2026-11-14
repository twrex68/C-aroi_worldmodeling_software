"""Bind requested-path construction to the existing exact execution scope.

REUSE CHECK: v143 owns the accepted algorithm; v141 owns scope validation.
No numerical recipe, default limit or source-bank requirement is changed.
"""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'l3_plains_stage_v143.py').read_text(encoding='utf-8')

def change(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)

change('if (execution_scope is not None or base.size > 262144',
       'if (base.size > district_execution_limits(base.shape,metric_frame,execution_scope)[0]')
change("down_m=initial_budget, up_m=initial_budget, minimum_grade=construction['minimum_grade'])",
       "down_m=initial_budget, up_m=initial_budget, minimum_grade=construction['minimum_grade'],\n            cell_limit=district_execution_limits(base.shape,metric_frame,execution_scope)[0])")
change("down_m=cut_budget, up_m=0., minimum_grade=construction['minimum_grade'])",
       "down_m=cut_budget, up_m=0., minimum_grade=construction['minimum_grade'],\n            cell_limit=district_execution_limits(base.shape,metric_frame,execution_scope)[0])")
out=R/'l3_plains_stage_v144.py'
assert not out.exists()
out.write_bytes(s.encode('utf-8'))
