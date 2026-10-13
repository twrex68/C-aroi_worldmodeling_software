"""Reuse the independent source equations across complete separately owned regions."""
import argparse
import ast
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,save,passed
from launch_carrand_scoped_worker_v5 import validate_policy


def setup():
    text=(ROOT/T/'verify_carrand_fit_region_source_v4.py').read_text(encoding='utf-8')
    text=text.replace('from carrand_registered_datum_v1 import RegionalDatum','from carrand_registered_datum_v1 import RegionalDatum\nfrom carrand_native_land_priority_v2 import NativeLandPriority')
    text=text.replace('def worker(report, profile):',"_prior_cache={}\n\ndef prior_fields(control):\n    key=control['inputs']['movable_source']['sha256']\n    if key not in _prior_cache:_prior_cache[key]=assemble(control)\n    return _prior_cache[key]\n\ndef worker(report, profile):")
    text=text.replace('previous_fields = assemble(previous)', 'previous_fields = prior_fields(previous)')
    a=text.index("    inventory=load_json(bound(cfg['inputs']['land_inventory']))")
    b=text.index('    land_by_id=',a)
    text=text[:a]+"""    native={}
    for name in ('bank','valley'):
        c=load_json(bound(cfg['inputs']['native_'+name+'_control']));assert c['passed'] and c['approved']
        with np.load(bound(c['payload']),allow_pickle=False) as f:native[name]={k:f[k] for k in f.files}
    native_target,native_bank,native_valley,native_core=NativeLandPriority(native['bank'],native['valley']).rectangle(b)
    all_plan=load_json(bound(cfg['inputs']['all_plans']));assert all_plan['passed']
"""+text[b:]
    text=text.replace("        expected = next(p for p in plan['parts'] if p['part'] == doc['part'])", "        assert doc['inputs']['plan']==cfg['inputs']['all_plans']\n        expected = next(p for p in all_plan['parts'] if p['part'] == doc['part'])")
    text=text.replace("        for row in doc['tiles']:\n", "        for row in doc['tiles']:\n            if row['initial_region']!=plan['initial_region']:continue\n")
    text=text.replace('shared_source_overlap_present=overlap_cells>0', 'shared_source_overlap_fully_checked=overlap_cells==max(0,min(b[1],pb[1])-max(b[0],pb[0]))*max(0,min(b[3],pb[3])-max(b[2],pb[2]))')
    text=text.replace('CARRAND_FIT_REGION_COMPLETE_SOURCE_v4','CARRAND_FIT_REGION_COMPLETE_SOURCE_v5')
    text=text.replace("land_inventory=cfg['inputs']['land_inventory'],land_carry_proof=cfg['inputs']['land_carry_proof'],", "native_bank_control=cfg['inputs']['native_bank_control'],native_valley_control=cfg['inputs']['native_valley_control'],")
    text=text.replace('All twenty shared prior source fields match throughout the full overlap.', 'All twenty prior source fields match throughout any actual overlap; disjoint buffers are allowed.')
    ast.parse(text)
    with (ROOT/T/'verify_carrand_fit_region_source_v5.py').open('x',encoding='utf-8') as f:f.write(text)


def prepare():
    cfg=read(P+'carrand_remaining_source_plans_verified_v1.json')
    r,rr=passed('carrand_remaining_source_plans_verified_v1');cfg['inputs']['plan_verification']=r['result']['control']
    cfg['execution']['prerequisites'].append(dict(stage='all_source_plans_verified',receipt=rr,control=r['result']['control']))
    cfg['inputs']['all_plans']=cfg['inputs']['plan'];cfg['inputs']['background_profile']=ref(P+'carrand_northern_background_part_1_v1.json')
    cfg['parts']=[]
    for part in read(cfg['inputs']['all_plans']['path'])['parts']:
        r,rr=passed('carrand_remaining_source_part_%02d_v1'%part['part']);cfg['parts'].append(dict(receipt=rr,control=r['result']['control']))
    module='verify_carrand_remaining_numeric_sources_v1';cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    cfg['region_worker']=ref(T+'verify_carrand_fit_region_source_v5.py')
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    for n in (module+'.py','verify_carrand_fit_region_source_v5.py','prepare_carrand_remaining_verification_v1.py','carrand_native_land_priority_v2.py','carrand_native_land_priority_v1.py'):
        sources[T+n]=ref(T+n)
    deps['sources']=[sources[k] for k in sorted(sources)]
    name='carrand_remaining_numeric_sources_verified_v1';save(P+name+'_dependencies.json',deps)
    cfg['inputs']['provenance_dependencies']=ref(P+name+'_dependencies.json');validate_policy(cfg);save(P+name+'.json',cfg);print(E+name+'.json')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['setup','prepare']);a=p.parse_args();setup() if a.stage=='setup' else prepare()
