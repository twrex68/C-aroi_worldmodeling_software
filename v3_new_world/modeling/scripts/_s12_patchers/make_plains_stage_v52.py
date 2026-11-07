"""Preserve fixed height order, without freezing coarse internal port basins.
REUSE CHECK: F51 optional port test, F50 fixed forest cap propagation, F47
exact cycle test. Conservative upstream bounds only tighten on branch grafts.
"""
import ast,hashlib
from pathlib import Path
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v51.py').read_text(encoding='utf-8');s=old
s=s.replace('ports,guard_ports):','ports,guard_ports,upper,guard_height):')
s=s.replace('best_q=-1;best_offset=0.','best_q=-1;best_offset=0.;best_upper=np.inf')
s=s.replace('            energy=0.;contacts=0.', '''            bound=np.inf
            if guard_height:
                for j in range(start,start+size):
                    p=(ay+offsets[j,0])*w+ax+offsets[j,1];bound=min(bound,upper[p])
                terminal=q
                while free[terminal]:terminal=routes[terminal]
                if bound<=base[terminal]:continue
            energy=0.;contacts=0.''')
s=s.replace('best_cost=cost;best_q=q;best_offset=offset','best_cost=cost;best_q=q;best_offset=offset;best_upper=bound')
s=s.replace('owner[p]=uid;point_at[p]=j;texture[p]=values[j]+offset','owner[p]=uid;point_at[p]=j;texture[p]=values[j]+offset\n            if guard_height:upper[p]=min(upper[p],best_upper)')
s=s.replace('        chosen[unit_count]=best;', '''        if guard_height:
            downstream=q
            while free[downstream]:
                upper[downstream]=min(upper[downstream],best_upper);downstream=routes[downstream]
        chosen[unit_count]=best;''')
s=s.replace('preserve_fixed_ports=False):','preserve_fixed_ports=False,fixed_height_order=False):')
s=s.replace('    ports=np.arange(base.size,dtype=np.int64)', '''    if fixed_height_order and loop_check!='exact_path':raise ValueError('Fixed height order requires exact paths')
    upper=np.full(base.size,np.inf)
    if fixed_height_order:
        import cearoi_route_v3 as route
        valid=np.isfinite(base).ravel();topological,acyclic=njit(cache=False)(route.kahn_order.py_func)(recv.ravel(),valid)
        if not acyclic:raise ValueError('Baseline fixed graph cycle')
        upper,headroom,_,_=_earth_forest_bounds(base.ravel(),free.ravel(),recv.ravel(),topological,0.)
        if headroom<=0:raise ValueError('Baseline fixed height order invalid')
    ports=np.arange(base.size,dtype=np.int64)''')
s=s.replace('ports,preserve_fixed_ports);cursor=stop','ports,preserve_fixed_ports,upper,fixed_height_order);cursor=stop')
start=s.index('def plan_earth_target_branches(');end=s.index('def assemble_earth_target_branches',start);part=s[start:end]
part=part.replace('    return result,report', '''    if fixed_height_order:
        report['fixed_height_order_rule']='Propagate conservative minimum upstream fixed height through each complete graft and its current downstream free path; refuse any new path reaching an equal/higher immutable sample. No held height changes.'
    return result,report''');s=s[:start]+part+s[end:]
a={n.name:ast.dump(n) for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)};b={n.name:ast.dump(n) for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
assert {k for k in a if a[k]!=b[k]}=={'_earth_target_branch_batch','plan_earth_target_branches'}
dest=p/'l3_plains_stage_v52.py'
if dest.exists():assert dest.read_text(encoding='utf-8')==s
else:dest.write_text(s,encoding='utf-8')
print(dest.name,hashlib.sha256(dest.read_bytes()).hexdigest())
