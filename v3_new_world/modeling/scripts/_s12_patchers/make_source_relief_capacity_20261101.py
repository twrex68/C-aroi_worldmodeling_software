"""Reserve measured source relief during existing fixed-interface placement.
REUSE CHECK: F61 bounds reserve only positive order; F59 already supports real
edge-drop duties. Extend the same graph admission with source-measured drops.
No fitted source branch may be admitted on mere epsilon height headroom.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'l3_plains_stage_v61.py').read_text(encoding='utf-8')
def change(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
change('bank_quota=2147483647):','bank_quota=2147483647,source_drops=None,required=None,guard_source_shape=False):')
change('fixed_height_order=False,group_priority="legacy_reuse"):', 'fixed_height_order=False,group_priority="legacy_reuse",preserve_source_relief=False,minimum_edge_drop_m=None):')
change("    if group_priority not in ('legacy_reuse','largest_complete','scale_passes'):","    if type(preserve_source_relief) is not bool or (preserve_source_relief and not fixed_height_order):raise ValueError('Source relief needs fixed-height admission')\n    if minimum_edge_drop_m is not None and not preserve_source_relief:raise ValueError('Required drops need source relief admission')\n    if group_priority not in ('legacy_reuse','largest_complete','scale_passes'):")
change('p=(ay+offsets[j,0])*w+ax+offsets[j,1];bound=min(bound,upper[p])', 'p=(ay+offsets[j,0])*w+ax+offsets[j,1];bound=min(bound,upper[p]-(values[j] if guard_source_shape else 0.))')
change('''                terminal=q
                while free[terminal]:terminal=routes[terminal]
                if bound<=base[terminal]:continue''','''                terminal=q;required_tail=0.
                while free[terminal]:
                    if guard_source_shape:required_tail+=required[terminal]
                    terminal=routes[terminal]
                if bound<=base[terminal]+required_tail:continue''')
change('            if guard_height:upper[p]=min(upper[p],best_upper)','''            if guard_height:upper[p]=min(upper[p],best_upper+(values[j] if guard_source_shape else 0.))
            if guard_source_shape:required[p]=source_drops[j]''')
change('''            downstream=q
            while free[downstream]:
                upper[downstream]=min(upper[downstream],best_upper);downstream=routes[downstream]''','''            downstream=q;carried_upper=best_upper
            while free[downstream]:
                upper[downstream]=min(upper[downstream],carried_upper)
                if guard_source_shape:carried_upper=upper[downstream]-required[downstream]
                downstream=routes[downstream]''')
change('bi_list=[];fi_list=[];total=0;fi=0','bi_list=[];fi_list=[];source_drops=[];total=0;fi=0')
change('                offsets.append(delta);values.append(z[yy,xx]-z[tuple(receiving)]);', '                source_drops.append(z[yy,xx]-z[ry,rx])\n                offsets.append(delta);values.append(z[yy,xx]-z[tuple(receiving)]);')
change('    upper=np.full(base.size,np.inf)','''    upper=np.full(base.size,np.inf);source_drops=np.concatenate(source_drops).astype(float)
    if preserve_source_relief and np.any(source_drops<=0):raise ValueError('Non-descending original source branch')
    required=np.zeros(base.size)
    if minimum_edge_drop_m is not None:
        supplied=np.asarray(minimum_edge_drop_m,dtype=float)
        if supplied.shape!=base.shape or not np.isfinite(supplied).all() or np.any(supplied<0):raise ValueError('Initial required drop registration')
        if np.any(supplied[free]!=0):raise ValueError('Initial source planner duties must originate on held interfaces')
        required=supplied.ravel().copy()''')
change('_earth_forest_bounds(base.ravel(),free.ravel(),recv.ravel(),topological,0.)','_earth_forest_bounds(base.ravel(),free.ravel(),recv.ravel(),topological,0.,required if preserve_source_relief else None)')
change('group_priority!="legacy_reuse",lower_size,upper_size,quota);cursor=stop','group_priority!="legacy_reuse",lower_size,upper_size,quota,source_drops,required,preserve_source_relief);cursor=stop')
change("    if group_priority=='scale_passes':report.update", "    if preserve_source_relief:\n        result['required_source_drops_m']=required.reshape(base.shape)\n        report['source_relief_rule']='Every placed source edge retains its original measured height drop as a minimum; upstream fixed caps and downstream accumulated duties must admit the entire group before placement.'\n    if group_priority=='scale_passes':report.update")
ast.parse(s);dest=p/'l3_plains_stage_v62.py'
if dest.exists():assert dest.read_text(encoding='utf-8')==s
else:dest.write_text(s,encoding='utf-8')
t=(p/'_scratch/earth_target_branch_placement_20261101_v8.py').read_text(encoding='utf-8').replace('l3_plains_stage_v61','l3_plains_stage_v62').replace('target_group_scales_20261101','target_source_relief_20261101')
t=t.replace('arrays,plan=F.plan_earth_target_branches(','''required=np.zeros(base.shape)
diagnosis=json.loads((ev/'detail_loss_diagnosis_20261101/READBACK.json').read_text(encoding='utf-8'))
for item in diagnosis['requirements']:required.ravel()[item['p']]=item['required_drop_m']+4e-7
arrays,plan=F.plan_earth_target_branches(''')
t=t.replace('group_priority="scale_passes",observer=', 'group_priority="scale_passes",preserve_source_relief=True,minimum_edge_drop_m=required,observer=')
u=(p/'_scratch/earth_target_branch_assembly_20261101_r6.py').read_text(encoding='utf-8').replace('l3_plains_stage_v61','l3_plains_stage_v62').replace('target_group_scales_20261101','target_source_relief_20261101')
for name,code in [('earth_target_branch_placement_20261101_v9.py',t),('earth_target_branch_assembly_20261101_r7.py',u)]:
 ast.parse(code);dest=p/'_scratch'/name
 if dest.exists():assert dest.read_text(encoding='utf-8')==code
 else:dest.write_text(code,encoding='utf-8')
 print(name)
