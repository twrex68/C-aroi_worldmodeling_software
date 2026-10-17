"""Run seven original resampling/check phases serially; stop without retry."""
import datetime,runpy,subprocess,sys
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held
held('growth_working_v1')
r,rr=passed('carrand_growth_working_geometry_v1');g=read(r['result']['control']['path'])
assert g['passed'] and g['branches']=={'rows_up':52}
print(dict(regions=len(g['regions']),model_cells=g['model_cells'],branches=g['branches'],max_model_cells=max(x['model_cells'] for x in g['regions']),max_inherited_memory_lower_bound=max(x['inherited_pre_sediment_memory_lower_bound_bytes'] for x in g['regions'])),flush=True)
chain=E+'carrand_growth_fine_chain_v1/';(ROOT/chain).mkdir(exist_ok=False)
stages=('start','k','d','u','acc','rounding','verify')
save(chain+'START.json',dict(started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),geometry=r['result']['control'],geometry_receipt=rr,stages=stages,serial=True,automatic_retry=False,stop_on_failure=True))
completed=[]
for stage in stages:
    held('growth_working_v1');stem='carrand_growth_fine_'+stage+'_v1'
    old_args=sys.argv
    try:
        sys.argv=['prepare_carrand_growth_fine_v1.py',stage]
        runpy.run_path(str(ROOT/T/'prepare_carrand_growth_fine_v1.py'),run_name='__main__')
    finally:sys.argv=old_args
    save(chain+stage+'_START.json',dict(profile=ref(P+stem+'.json'),started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
    proc=subprocess.run([sys.executable,'-X','faulthandler','-B',str(ROOT/T/'launch_carrand_scoped_worker_v5.py'),'--report',E+stem+'.json'],cwd=ROOT)
    if proc.returncode:
        save(chain+'STOPPED.json',dict(stage=stage,completed=completed,returncode=proc.returncode,automatic_retry=False));raise SystemExit(proc.returncode)
    result,receipt=passed(stem);d=read(result['result']['control']['path']);assert d['passed'] and len(d['regions'])==52
    save(chain+stage+'_RESULT.json',dict(receipt=receipt,control=result['result']['control'],seconds=result['seconds']))
    completed.append(stage);print('Completed '+stage,flush=True)
save(chain+'COMPLETE.json',dict(passed=True,completed=completed,finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),full_resampling_verified=d['full_resampling_verified'],terrain_grown=False))
