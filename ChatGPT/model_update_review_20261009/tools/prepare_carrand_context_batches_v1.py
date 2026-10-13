"""Bind the unchanged source tiles to fewer streaming export jobs."""
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,save,passed
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    cfg=read(P+'carrand_remaining_preparation_support_v1.json')
    r,rr=passed('carrand_remaining_preparation_support_v1');cfg['inputs']['support']=r['result']['control']
    cfg['execution']['prerequisites'].append(dict(stage='complete_context_support',receipt=rr,control=r['result']['control']))
    module='rebatch_carrand_remaining_context_v1';cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    for n in (module+'.py','prepare_carrand_context_batches_v1.py'):sources[T+n]=ref(T+n)
    deps['sources']=[sources[k] for k in sorted(sources)];name='carrand_remaining_context_batches_v1'
    save(P+name+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+name+'_dependencies.json');validate_policy(cfg);save(P+name+'.json',cfg)
    text=(ROOT/T/'prepare_carrand_remaining_context_v1.py').read_text(encoding='utf-8')
    old="r,rr=passed('carrand_remaining_preparation_support_v1');cfg['inputs']['plan']=r['result']['control']"
    assert text.count(old)==1
    text=text.replace(old,"r,rr=passed('carrand_remaining_context_batches_v1');cfg['inputs']['plan']=r['result']['control']")
    text=text.replace("'prepare_carrand_remaining_context_v1.py'","'prepare_carrand_remaining_context_v2.py'")
    with (ROOT/T/'prepare_carrand_remaining_context_v2.py').open('x',encoding='utf-8') as f:f.write(text)
    print(E+name+'.json')


if __name__=='__main__':main()
