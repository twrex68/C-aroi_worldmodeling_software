"""Parameterize inspector28 support categories for interior-lock review.
REUSE CHECK: same saved-mask renderer and physical view; no new scalar,
geometry or comparison implementation. Other functions AST-identical.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'_scratch';s=(p/'earth_source_inspection_20261031_v28.py').read_text(encoding='utf-8');t=s
t=t.replace("extra=d['approved_edge_extension'];core=d['core_owner']>0;base=d['baseline_m']", "extra=d['approved_edge_extension'];core=d['core_owner']>0;base=d['baseline_m'];interior=d['interior_released'] if 'interior_released' in d.files else np.zeros_like(free)")
t=t.replace("assert np.array_equal(extra,free&~old)","assert np.array_equal(extra|interior,free&~old)")
t=t.replace("('Accepted cores: fixed',(35,170,60))]", "('Accepted cores: fixed',(35,170,60)),('Interior locks released',(240,150,20))]")
t=t.replace('x=25+i*690','x=25+i*545')
t=t.replace("(core[sl],colours[2][1]))", "(core[sl],colours[2][1]),(interior[sl],colours[3][1]))")
t=t.replace("'8,760 additional connected cells; 372,670 editable cells total.'", "f'{int(extra.sum()):,} approved edge cells; {int(free.sum()):,} editable cells total.'")
t=t.replace("'232 isolated new-only slivers remain held; no previous editable cells removed.'", "f'{int(interior.sum()):,} numerical interior locks released inside the approved tributaries.'")
t=t.replace("'Two connected components preserve their separate receiving directions.'", "'Receiving directions remain checked against the saved baseline.'")
t=t.replace("'Magenta cells repair disconnected support; they do not alone solve outlet heights.'", "'This releases fitting space; receiving-height/detail repair remains to be demonstrated.'")
t=t.replace("fixed_core_cells=int(core.sum()),placement_sha256", "fixed_core_cells=int(core.sum()),released_interior_cells=int(interior.sum()),placement_sha256")
funcs=lambda x:{n.name:ast.dump(n) for n in ast.parse(x).body if isinstance(n,ast.FunctionDef)}
a,b=funcs(s),funcs(t);assert all(b[k]==v for k,v in a.items() if k!='inspect_support_constraints')
assert t!=s
(p/'earth_source_inspection_20261031_v29.py').write_text(t,encoding='utf-8',newline='\n')
