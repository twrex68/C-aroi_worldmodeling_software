"""Adapt original native preparation to all fully certified small regions."""
import argparse
import ast
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,save,passed
from launch_carrand_scoped_worker_v5 import validate_policy


def output(name,text):
    ast.parse(text)
    path=ROOT/T/name
    if path.exists():assert path.read_text(encoding='utf-8')==text
    else:
        with path.open('x',encoding='utf-8') as f:f.write(text)


def setup():
    source=(ROOT/T/'carrand_fit_region_native_preparation_v3.py').read_text(encoding='utf-8')
    source=source.replace('from carrand_fit_region_context_reader_v3 import context','from carrand_small_preparation_context_v1 import context')
    begin=source.index("    repaired = (");end=source.index("    h,w = f['cls'].shape",begin)
    source=source[:begin]+'''    completed=load_json(bound(cfg['inputs']['closed_contexts']))
    row=next(r for r in completed['regions'] if r['initial_region']==cfg['initial_region'])
    checks['complete_context_manifest_passed']=completed['passed'] and row['ready_for_native_preparation']
    checks['same_original_context_binding']=row['local_context_proof']==cfg['inputs']['context_attempt'] and row['source']==cfg['inputs']['regional_source'] and row['plan']==cfg['inputs']['plan']
    checks['same_complete_noise_operands']=row['noises']==cfg['noises']
    water=prior
    if row['water_completion'] is not None:
        checks.update({k:v for k,v in prior['checks'].items() if k!='all_needed_fjord_water_donors_inside_complete_context'})
        water=load_json(bound(cfg['inputs']['donors']));independent=load_json(bound(cfg['inputs']['donors_verified']))
        checks['expanded_water_proof_passed']=water['passed'] and water['unproven_cells']==0 and independent['passed'] and all(independent['checks'].values())
        checks['independent_water_proof_bound']=row['water_completion']==cfg['inputs']['donors'] and row['water_verification']==cfg['inputs']['donors_verified'] and independent['inputs']['donors']==cfg['inputs']['donors']
        checks['water_repair_bound_to_original_context']=water['inputs']['context_attempt']==cfg['inputs']['context_attempt']
    else:
        checks.update(prior['checks'])
    checks['same_context_in_all_proofs']=prior['native_bbox']==box==water['native_bbox']
''' +source[end:]
    begin=source.index("    saddle_check = load_json");end=source.index('    needed = ',begin)
    source=source[:begin]+'''    checks['verified_neutral_saddle_context']=not any(f[k].any() for k in ('ps_rel','ps_crest','ps_spur','ps_uzone')) and bool((f['ps_wapp']==1).all())
    checks['actual_local_transient_upland_present']=bool(um.any())
''' +source[end:]
    output('carrand_fit_region_native_preparation_v4.py',source)
    source=(ROOT/T/'build_carrand_fit_region_preparation_v3.py').read_text(encoding='utf-8')
    source=source.replace('from carrand_fit_region_native_preparation_v3 import','from carrand_fit_region_native_preparation_v4 import')
    source=source.replace('CARRAND_FIT_REGION_PREPARATION_PART_{part}_v3','CARRAND_FIT_REGION_PREPARATION_PART_{part}_v4')
    source=source.replace('CARRAND_FIT_REGION_PREPARATION_v3','CARRAND_FIT_REGION_PREPARATION_v4')
    output('build_carrand_fit_region_preparation_v4.py',source)
    source=(ROOT/T/'verify_carrand_fit_region_preparation_v3.py').read_text(encoding='utf-8')
    source=source.replace('from carrand_fit_region_context_reader_v3 import context',
        'from carrand_small_preparation_context_v1 import context, CASTS\nfrom carrand_small_region_context_v1 import context as source_context')
    source=source.replace("        assert receipt['result']['control'] == cfg['inputs'][key.removesuffix('_receipt')]",'''        manifest=load_json(bound(receipt['result']['control']));assert manifest['passed']
        record=next(r for r in manifest['regions'] if r['initial_region']==cfg['initial_region'])
        assert record['control']==cfg['inputs'][key.removesuffix('_receipt')]''')
    source=source.replace("    own = arrays['owned'];",'''    raw,raw_box,raw_core,_=source_context(cfg)
    checks['global_saddle_casts_exact']=all(np.array_equal(full[k],raw[k].astype(dtype),equal_nan=True) and full[k].dtype==np.dtype(dtype) for k,dtype in CASTS.items())
    checks['all_other_original_context_fields_exact']=all(np.array_equal(full[k],v,equal_nan=True) and full[k].dtype==v.dtype for k,v in raw.items() if k not in CASTS)
    checks['neutral_saddle_fields_exact']=all(full[k].dtype==np.bool_ and not full[k].any() for k in ('ps_rel','ps_crest','ps_spur','ps_uzone')) and full['ps_wapp'].dtype==np.float64 and bool((full['ps_wapp']==1).all())
    own = arrays['owned'];''')
    source=source.replace('CARRAND_FIT_REGION_PREPARATION_VERIFIED_v3','CARRAND_FIT_REGION_PREPARATION_VERIFIED_v4')
    output('verify_carrand_fit_region_preparation_v4.py',source)


def prepare(stage):
    closed,receipt=passed('carrand_remaining_context_closed_v1')
    cfg=read(P+'carrand_remaining_context_closed_v1.json')
    cfg['inputs']['closed_contexts']=closed['result']['control']
    base=read(P+'carrand_fit_region_121_preparation_part_1_v1.json')
    for name in ('inherited_args','region_bindings','global_groups','held_passes'):cfg['inputs'][name]=base['inputs'][name]
    cfg['execution']['prerequisites'].append(dict(stage='complete_small_contexts',receipt=receipt,control=closed['result']['control']))
    module='run_carrand_remaining_preparation_v2';cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    cfg['stage']=stage
    cfg['region_worker_module']='verify_carrand_fit_region_preparation_v4' if stage=='verify' else 'build_carrand_fit_region_preparation_v4'
    cfg['region_worker']=ref(T+cfg['region_worker_module']+'.py')
    if stage in ('2','verify'):
        r,rr=passed('carrand_remaining_preparation_part_1_v2')
        cfg['inputs']['primary_batch']=r['result']['control'];cfg['inputs']['primary_receipt']=rr
        cfg['execution']['prerequisites'].append(dict(stage='primary_preparation',receipt=rr,control=r['result']['control']))
    if stage=='verify':
        r,rr=passed('carrand_remaining_preparation_part_2_v2')
        cfg['inputs']['secondary_batch']=r['result']['control'];cfg['inputs']['secondary_receipt']=rr
        cfg['execution']['prerequisites'].append(dict(stage='secondary_preparation',receipt=rr,control=r['result']['control']))
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    sources.update({r['path']:r for r in read(base['inputs']['provenance_dependencies']['path'])['sources']})
    for name in ('prepare_carrand_remaining_preparation_v2.py',module+'.py','carrand_small_preparation_context_v1.py',
        'carrand_fit_region_native_preparation_v4.py','build_carrand_fit_region_preparation_v4.py','verify_carrand_fit_region_preparation_v4.py','repair_carrand_remaining_preparation_profile_v1.py'):
        sources[T+name]=ref(T+name)
    deps['sources']=[sources[k] for k in sorted(sources)]
    key='verified' if stage=='verify' else 'part_'+stage
    stem='carrand_remaining_preparation_'+key+'_v2'
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['setup','1','2','verify']);a=p.parse_args()
    setup() if a.stage=='setup' else prepare(a.stage)
