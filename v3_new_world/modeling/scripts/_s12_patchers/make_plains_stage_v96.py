"""Optional installed Clarabel factorization backend; retain F95 equations.
REUSE CHECK: F95 explicit QDLDL path and qualified Clarabel0.11.1binary.
Faer is an optional internal backend, not a new dependency or terrain method.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v95.py').read_text(encoding='utf-8');new=old
def change(a,b,count=1):
 global new
 assert new.count(a)==count,(a,new.count(a));new=new.replace(a,b)
change("gradient_observer=None, fixed_bank_guards=False):","gradient_observer=None, fixed_bank_guards=False, constraint_direct_solver='qdldl'):")
change('constraint_all_rows,fixed_bank_guards)','constraint_all_rows,fixed_bank_guards,constraint_direct_solver)')
change('all_rows=False, fixed_bank_guards=False):',"all_rows=False, fixed_bank_guards=False, direct_solver='qdldl'):")
change("    if quadratic_solver not in ('admm','clarabel'):raise ValueError('Unknown quadratic solver')",
"    if direct_solver not in ('qdldl','faer') or (quadratic_solver!='clarabel' and direct_solver!='qdldl'):raise ValueError('Unqualified direct solver selection')\n    if quadratic_solver not in ('admm','clarabel'):raise ValueError('Unknown quadratic solver')")
change("settings.max_threads=4;settings.direct_solve_method='qdldl'","settings.max_threads=4;settings.direct_solve_method=direct_solver")
change('            problem_hash=digest.hexdigest()',"            if direct_solver!='qdldl':digest.update(('clarabel_0.11.1_'+direct_solver).encode())\n            problem_hash=digest.hexdigest()")
change("quadratic_solver='clarabel_0.11.1_qdldl'","quadratic_solver='clarabel_0.11.1_'+direct_solver",2)
new='''# F96: optional installed Clarabel Faer backend, same constrained equations.
# ALL terrain families still require 6-12 varied fine GIS/imagery references
# before and after shaping; a faster numerical fit never certifies morphology.
'''+new
ast.parse(new);target=p/'l3_plains_stage_v96.py';assert not target.exists();target.write_text(new,encoding='utf-8');print(target)
