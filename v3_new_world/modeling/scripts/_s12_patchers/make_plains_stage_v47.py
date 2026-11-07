"""Allow fine receiving directions while preserving exact external transfer.
REUSE CHECK: F46 exact loop checker/current graph. A coarse D8 direction is not
an authored fine river bearing; binding it excludes entire source branch shapes.
Keep the historical direction-locked option exactly available.
"""
import ast,hashlib
from pathlib import Path
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v46.py').read_bytes();body=raw.decode()
assert 'exact_current_downstream_path_disjoint_from_complete_new_unit' in body
body=body.replace('unit_count,use_paths,routes,path_stamp,destination_offsets):','unit_count,use_paths,routes,path_stamp,destination_offsets,free_direction):')
old='''        if q<0 or not free[q]:continue
        if use_paths:
            current=q;steps=0;stamp=anchor+1
            while current>=0:
                if steps>len(routes):raise ValueError('Existing target routing cycle')
                path_stamp[current]=stamp;current=routes[current];steps+=1
        ay=anchor//w;ax=anchor%w;dy=q//w-ay;dx=q%w-ax'''
new='''        if not free_direction and (q<0 or not free[q]):continue
        ay=anchor//w;ax=anchor%w;dy=q//w-ay;dx=q%w-ax
        cached=np.zeros(8,np.bool_);stamp=anchor+1'''
assert body.count(old)==1;body=body.replace(old,new)
body=body.replace('        offset=texture[q] if owner[q]>0 else 0.','        best_q=-1;best_offset=0.')
body=body.replace('            if cuts[t,0]!=dy or cuts[t,1]!=dx:continue',r'''            if not free_direction and (cuts[t,0]!=dy or cuts[t,1]!=dx):continue
            q=(ay+cuts[t,0])*w+ax+cuts[t,1]
            if ay+cuts[t,0]<0 or ax+cuts[t,1]<0 or ay+cuts[t,0]>=h or ax+cuts[t,1]>=w or not free[q]:continue
            offset=texture[q] if owner[q]>0 else 0.
            direction=(cuts[t,0]+1)*3+cuts[t,1]+1
            if direction>4:direction-=1''')
body=body.replace('''                if use_paths:
                    if path_stamp[p]==stamp:ok=False;break
                elif base[p]<=base[q]:ok=False;break''','''                if not use_paths and base[p]<=base[q]:ok=False;break''')
body=body.replace('''            if not ok:continue
            energy=0.;contacts=0''',r'''            if not ok:continue
            if use_paths:
                if not cached[direction]:
                    current=q;steps=0
                    while current>=0:
                        if steps>len(routes):raise ValueError('Existing target routing cycle')
                        path_stamp[current,direction]=stamp;current=routes[current];steps+=1
                    cached[direction]=True
                for j in range(start,start+size):
                    p=(ay+offsets[j,0])*w+ax+offsets[j,1]
                    if path_stamp[p,direction]==stamp:ok=False;break
                if not ok:continue
            energy=0.;contacts=0''')
body=body.replace('best_size=size;best_cost=cost','best_size=size;best_cost=cost;best_q=q;best_offset=offset')
body=body.replace('        uid=unit_count+1;start=starts[best];size=counts[best]','        q=best_q;offset=best_offset\n        uid=unit_count+1;start=starts[best];size=counts[best]')
body=body.replace('loop_check="baseline_bound"):','loop_check="baseline_bound",cut_correspondence="baseline_direction"):')
anchor="    if loop_check not in ('baseline_bound','exact_path'):raise ValueError('Unknown target loop check')"
body=body.replace(anchor,anchor+"\n    if cut_correspondence not in ('baseline_direction','receiving_neighbour') or (cut_correspondence=='receiving_neighbour' and loop_check!='exact_path'):raise ValueError('Fine cut correspondence requires exact loop checking')")
body=body.replace('path_stamp=np.zeros(base.size,np.int64);use_paths=','path_stamp=np.zeros((base.size,8),np.int32);use_paths=')
body=body.replace('use_paths,routes,path_stamp,destination_offsets);cursor=stop','use_paths,routes,path_stamp,destination_offsets,cut_correspondence=="receiving_neighbour");cursor=stop')
anchor="    return result,report\n";parts=body.rsplit(anchor,1);assert len(parts)==2
body=parts[0]+"    if cut_correspondence=='receiving_neighbour':\n        report['cut_correspondence']='D8 receiving neighbour with exact terminal preservation; coarse direction is a lead, not a prescribed fine bearing'\n        report['selection']=report['selection'].replace('Actual baseline receiving direction','Admissible target receiving neighbour')\n"+anchor+parts[1]
before={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)};after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items() if k not in ('_earth_target_branch_batch','plan_earth_target_branches'))
p=here/'l3_plains_stage_v47.py';data=body.encode()
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
