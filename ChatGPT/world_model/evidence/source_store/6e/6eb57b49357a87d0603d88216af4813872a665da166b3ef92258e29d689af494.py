"""Build unchanged original K,D,U,acc fields for the localized candidate starts."""
import datetime,subprocess,sys
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held
from launch_carrand_scoped_worker_v5 import validate_policy
TAG='growth_return_comparison_v1';held(TAG)
proof,pr=passed('carrand_local_return_verified_v1');start,sr=passed('carrand_growth_rows_local_start_v1')
chain=E+'carrand_local_parameters_chain_v1/';(ROOT/chain).mkdir(exist_ok=False)
save(chain+'START.json',dict(serial=True,automatic_retry=False,proof=proof['result']['control'],starts=start['result']['control'],started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
done=[]
for stage in ('k','d','u','acc'):
    held(TAG);cfg=read(P+'carrand_growth_rows_local_start_v1.json')
    cfg['inputs']['fine_start_batch']=start['result']['control'];cfg['inputs']['local_return_verified']=proof['result']['control']
    cfg['execution']['prerequisites'].extend([dict(stage='local_start',receipt=sr,control=start['result']['control']),dict(stage='local_return',receipt=pr,control=proof['result']['control'])])
    module='build_carrand_fit_region_fine_parameters_v1';cfg.update(stage=stage,region_worker_module=module,region_worker=ref(T+module+'.py'))
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    for n in (module,'run_carrand_local_parameters_v1'):sources[T+n+'.py']=ref(T+n+'.py')
    deps['sources']=[sources[k] for k in sorted(sources)];stem='carrand_growth_rows_local_'+stage+'_v1';save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json');validate_policy(cfg);save(P+stem+'.json',cfg)
    save(chain+stage+'_START.json',dict(profile=ref(P+stem+'.json')))
    p=subprocess.run([sys.executable,'-B',str(ROOT/T/'launch_carrand_scoped_worker_v5.py'),'--report',E+stem+'.json'],cwd=ROOT)
    if p.returncode:save(chain+'STOPPED.json',dict(stage=stage,completed=done,returncode=p.returncode));raise SystemExit(p.returncode)
    r,rr=passed(stem);doc=read(r['result']['control']['path']);assert doc['passed'] and len(doc['regions'])==51
    save(chain+stage+'_RESULT.json',dict(receipt=rr,control=r['result']['control']));done.append(stage);print('Completed '+stage,flush=True)
save(chain+'COMPLETE.json',dict(passed=True,completed=done,full_resampling_verified=False,terrain_grown=False,scope='All four parameter fields built. Independent full input AST replay remains required.'))
