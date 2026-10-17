"""Close native195 optional-trunk semantics against actual prefix operands."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
def prepare():
    from carrand_durable_metadata_v1 import save
    from carrand_controller_identity_v2 import held
    from launch_carrand_scoped_worker_v5 import validate_policy
    held('growth_native195_v1');cfg=read(P+'carrand_native195_inputs_verified_v1.json');r,rr=passed('carrand_native195_inputs_verified_v1')
    cfg['inputs']['native_verified']=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='native_input_proof',receipt=rr,control=r['result']['control']))
    module='verify_carrand_native_trunk_v1';stem='carrand_native195_trunk_verified_v1';deps=read(cfg['inputs']['provenance_dependencies']['path']);deps['sources'].append(ref(T+module+'.py'));save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    cfg.update(worker_module=module,worker_source=ref(T+module+'.py'));validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')

def worker(report,profile):
    import numpy as np
    import saral_driver_controls_v2 as SARAL
    from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
    from launch_carrand_scoped_worker_v5 import bound
    from carrand_fit_region_native_source_v2 import source_fields
    from carrand_source_prefix_reader_v2 import BOOL_FIELDS,PASS_FIELDS
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    def canonical(r):
        got=file_identity(ROOT/r['path']);assert got['sha256']==r['sha256'];return dict(path=r['path'],**got)
    binding=load_json(bound(cfg['inputs']['source_binding']));argsref=canonical(binding['inputs']['args']);args=load_json(bound(argsref))['sheets']['lp']['stageC']['args'];assert '--canyons' not in args
    checks=dict(prefix_initializes_false='canyon_trunk' in BOOL_FIELDS,prefix_passes_do_not_copy_trunk='canyon_trunk' not in PASS_FIELDS,lp_canyon_recipe_disabled=True);layers=[]
    for layer in binding['layers']:
        cr=canonical(layer['control']);control=load_json(bound(cr));payload=control['ranges'][layer['range_position']]['payload'] if 'range_position' in layer else control['payload'];payload=canonical(payload)
        assert 'canyon_trunk' not in control.get('constants',{}) and 'canyon_trunk' not in control.get('aliases',{})
        with np.load(bound(payload),allow_pickle=False) as f:
            count=int(f['canyon_trunk'].sum()) if 'canyon_trunk' in f.files else 0
        checks['layer_%d_zero_trunk'%len(layers)]=count==0;layers.append(dict(control=cr,payload=payload,true_trunk_cells=count))
    native=load_json(bound(cfg['inputs']['native_verified']));prep=load_json(bound(cfg['inputs']['preparation']))
    with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:own=f['owned'];out=f['driver_outlets'];inner=f['saral_native_inner_bank']
    src=source_fields(cfg,prep,('cls','wet','island'));out=out.copy();out[0,:]=out[-1,:]=out[:,0]=out[:,-1]=True;out&=~own|np.isin(src['cls'],(0,1,2))
    if not out.any():out[0,0]=True
    dry=dict(fixed=src['wet']|src['island']|inner,wet=src['wet']);out=SARAL.keep_dry_outlets(out,dry)
    with np.load(bound(native['payload']),allow_pickle=False) as f:saved=np.unpackbits(f['packed_outlets'],axis=1,count=own.shape[1],bitorder='little').astype(bool)
    checks['saved_outlets_exact_without_trunk']=np.array_equal(saved,out);checks['wet_trunk_addition_was_redundant']=not bool((src['wet']&~own&~out).any())
    dest=report.parent/'CARRAND_NATIVE195_TRUNK_VERIFIED_v1.json';checks={k:bool(v) for k,v in checks.items()}
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],args=argsref,layers=layers,native_payload=native['payload'],scope='The source-prefix canyon trunk initializes false; all actual layer operands/constants/aliases leave it false and the LP canyon recipe is disabled. Native195 outlets replay exactly with no optional trunk. The builder wet-mask trunk alias was redundant; its saved array remains unchanged. These are inlet/outlet semantics, not new physical river geometry or a hydrology solve.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))

if __name__=='__main__':prepare()
