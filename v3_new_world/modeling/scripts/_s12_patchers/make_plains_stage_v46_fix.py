"""Replace the sufficient height screen with an exact optional loop test.
REUSE CHECK: F45 already retains every source unit and actual target cut. Its
height-half-plane screen rejects large complete branches; use the actual route.
Keep the original optional-off path exact. No height generation or source warp.
"""
import ast,hashlib
from pathlib import Path
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v45.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='daca394a3cbd875a7ef09cd1f15e80f7679327e32e3da06d86b166214e087cec'
body=raw.decode()
body=body.replace('bank_use,feature_use,chosen,placements,unit_count):','bank_use,feature_use,chosen,placements,unit_count,use_paths,routes,path_stamp,destination_offsets):')
body=body.replace('        ay=anchor//w;ax=anchor%w;dy=q//w-ay;dx=q%w-ax',r'''        if use_paths:
            current=q;steps=0;stamp=anchor+1
            while current>=0:
                if steps>len(routes):raise ValueError('Existing target routing cycle')
                path_stamp[current]=stamp;current=routes[current];steps+=1
        ay=anchor//w;ax=anchor%w;dy=q//w-ay;dx=q%w-ax''')
body=body.replace('if not free[p] or owner[p]>0 or reserved[p] or base[p]<=base[q]:ok=False;break','if not free[p] or owner[p]>0 or reserved[p]:ok=False;break\n                if use_paths:\n                    if path_stamp[p]==stamp:ok=False;break\n                elif base[p]<=base[q]:ok=False;break')
body=body.replace('            owner[p]=uid;point_at[p]=j;texture[p]=values[j]+offset','            owner[p]=uid;point_at[p]=j;texture[p]=values[j]+offset\n            if use_paths:routes[p]=(ay+destination_offsets[j,0])*w+ax+destination_offsets[j,1]')
body=body.replace('feature_key,*,seconds_limit=90.,observer=None):','feature_key,*,seconds_limit=90.,observer=None,loop_check="baseline_bound"):')
anchor='    base=np.asarray(base_m);free=np.asarray(allowed);recv=np.asarray(baseline_receivers)';assert body.count(anchor)==1
body=body.replace(anchor,"    if loop_check not in ('baseline_bound','exact_path'):raise ValueError('Unknown target loop check')\n"+anchor)
body=body.replace('templates=[];offsets=[];values=[];gradients=[];starts=[];counts=[];cuts=[];bi_list=[];fi_list=[];total=0;fi=0','templates=[];offsets=[];destination_offsets=[];values=[];gradients=[];starts=[];counts=[];cuts=[];bi_list=[];fi_list=[];total=0;fi=0')
body=body.replace('                delta=(points-outlet)@rot.T;g=[]','                delta=(points-outlet)@rot.T;g=[]\n                ry,rx=np.divmod(r[yy,xx],z.shape[1]);destination_offsets.append((np.column_stack((ry,rx))-outlet)@rot.T)')
body=body.replace('    offsets=np.concatenate(offsets).astype(np.int32);values=', '    destination_offsets=np.concatenate(destination_offsets).astype(np.int32)\n    offsets=np.concatenate(offsets).astype(np.int32);values=')
body=body.replace('    kernel=njit(cache=False)(_earth_target_branch_batch);started=time.perf_counter();count=0;cursor=0','    routes=recv.ravel().copy();path_stamp=np.zeros(base.size,np.int64);use_paths=loop_check=="exact_path"\n    kernel=njit(cache=False)(_earth_target_branch_batch);started=time.perf_counter();count=0;cursor=0')
body=body.replace('bank_use,feature_use,chosen,placements,count);cursor=stop','bank_use,feature_use,chosen,placements,count,use_paths,routes,path_stamp,destination_offsets);cursor=stop')
anchor='    return result,report\n';split=body.rsplit(anchor,1);assert len(split)==2
body=split[0]+r'''    if use_paths:
        result['prescribed_target_receivers']=routes.reshape(base.shape)
        report['loop_check']='exact_current_downstream_path_disjoint_from_complete_new_unit'
        report['selection']=report['selection'].replace('entire unit above receiving baseline','actual downstream path avoids the whole incoming unit')
    return result,report
'''+split[1]
before={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)};after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items() if k not in ('_earth_target_branch_batch','plan_earth_target_branches'))
p=here/'l3_plains_stage_v46.py';data=body.encode()
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
