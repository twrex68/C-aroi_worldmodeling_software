"""Keep the legacy fast check order when source-relief admission is off.
REUSE CHECK: F64 moves capacity before cycle checks for source-aware rejection;
the old mode needs its original cycle-first order. Same optional criteria.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'l3_plains_stage_v64.py').read_text(encoding='utf-8');old=(p/'l3_plains_stage_v59.py').read_text(encoding='utf-8')
a=s.index('            bound=np.inf',s.index('def _earth_target_branch_batch'));b=s.index('            energy=0.',a);new=s[a:b]
c=old.index('            if use_paths:\n',old.index('def _earth_target_branch_batch'));d=old.index('            energy=0.',c);legacy=old[c:d]
indent=lambda block:''.join('    '+line if line.strip() else line for line in block.splitlines(True))
s=s[:a]+'            if guard_source_shape:\n'+indent(new)+'            else:\n'+indent(legacy)+s[b:]
ast.parse(s);dest=p/'l3_plains_stage_v65.py'
if dest.exists():assert dest.read_text(encoding='utf-8')==s
else:dest.write_text(s,encoding='utf-8')
for source,dest in [('earth_target_branch_placement_20261101_v11.py','earth_target_branch_placement_20261101_v12.py'),('earth_target_branch_assembly_20261101_r9.py','earth_target_branch_assembly_20261101_r10.py')]:
 code=(p/'_scratch'/source).read_text(encoding='utf-8').replace('l3_plains_stage_v64','l3_plains_stage_v65').replace('target_source_relief_20261101_r3','target_source_relief_20261101_r4').replace('seconds_limit=25.','seconds_limit=95.')
 ast.parse(code);target=p/'_scratch'/dest
 if target.exists():assert target.read_text(encoding='utf-8')==code
 else:target.write_text(code,encoding='utf-8')
 print(dest)
