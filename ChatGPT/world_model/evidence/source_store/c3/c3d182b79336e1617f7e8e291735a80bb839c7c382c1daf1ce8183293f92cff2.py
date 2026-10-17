"""Stage the measured51-region rows branch without changing numerical workers."""
import ast
from prepare_carrand_region143_context_v3 import ROOT,T,E,ref
from carrand_durable_metadata_v1 import save
s=(ROOT/T/'run_carrand_texture_fine_v1.py').read_text(encoding='utf-8')
for a,b in [('the59','the51'),('all59','all51'),("{'rows_up':59}","{'rows_up':51}"),('len(rows)==59','len(rows)==51'),('CARRAND_TEXTURE_FINE_','CARRAND_GROWTH_ROWS_FINE_')]:assert a in s,a;s=s.replace(a,b)
ast.parse(s)
with (ROOT/T/'run_carrand_growth_rows_fine_v1.py').open('xb') as f:f.write(s.encode('utf-8'))
save(E+'carrand_growth_rows_adaptation_v1.json',dict(passed=True,original=ref(T+'run_carrand_texture_fine_v1.py'),adapted=ref(T+'run_carrand_growth_rows_fine_v1.py'),branch_guard=ref(T+'run_carrand_growth_fine_chain_v1.py'),finding='Actual geometry contains51 rows_up and1 native region. The52-row-only guard correctly stopped before chain START, profiles or resampling. Preserve native branch; use exact branch view for51 supported regions. No numerical recipe changed and no native interpolation is allowed.'))
s=(ROOT/T/'run_carrand_growth_fine_chain_v1.py').read_text(encoding='utf-8')
start=s.index("r,rr=passed('carrand_growth_working_geometry_v1')");end=s.index("chain=",start)
s=s[:start]+"r,rr=passed('carrand_growth_working_branches_v1');branches=read(r['result']['control']['path']);g=read(branches['views']['rows_up']['path'])\nassert g['passed'] and g['branches']=={'rows_up':51}\nprint(dict(rows_regions=51,native_pending=branches['native_regions'],model_cells=g['model_cells']),flush=True)\n"+s[end:]
s=s.replace('carrand_growth_fine_chain_v1/','carrand_growth_rows_fine_chain_v1/').replace("stem='carrand_growth_fine_'","stem='carrand_growth_rows_fine_'").replace('prepare_carrand_growth_fine_v1.py','prepare_carrand_growth_rows_fine_v1.py').replace("len(d['regions'])==52","len(d['regions'])==51")
ast.parse(s)
with (ROOT/T/'run_carrand_growth_rows_fine_chain_v1.py').open('xb') as f:f.write(s.encode('utf-8'))
print('51-row branch staged; native branch explicitly retained.')
