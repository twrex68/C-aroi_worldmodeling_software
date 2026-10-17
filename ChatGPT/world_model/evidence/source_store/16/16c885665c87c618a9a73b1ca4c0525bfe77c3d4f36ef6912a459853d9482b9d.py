"""Adapt source ownership and verified multi-provider context; preserve D47 math."""
import ast
from prepare_carrand_region143_context_v3 import ROOT,T,E,ref
from carrand_durable_metadata_v1 import save
changes=[]
def emit(old,new,transform):
    source=(ROOT/T/old).read_text(encoding='utf-8');text=transform(source);ast.parse(text)
    with (ROOT/T/new).open('xb') as f:f.write(text.encode('utf-8'))
    changes.append(dict(original=ref(T+old),adapted=ref(T+new)))
def context(s):
    needle="    assert int(fields['saved_own'].sum())==row['owned_cells']==plan['owned_cells']"
    assert s.count(needle)==1
    s=s.replace(needle,"    assert int(fields['saved_own'].sum())==row['initial_owned_cells']\n    fields['initial_saved_own']=fields['saved_own']\n    fields['saved_own']=fields['candidate_growth_own']\n"+needle)
    start=s.index('def independently_verify_source_context')
    s=s[:start]+'''def independently_verify_source_context(cfg,full):
    """Bind prior independent reconstruction and check every immutable field."""
    row,proof=registration(cfg)
    closed=load_json(bound(cfg['inputs']['closed_contexts']))
    assert proof['independent_saddle_source']==closed['inputs']['saddle_verified']
    prior=load_json(bound(proof['independent_saddle_source']))
    assert prior['passed'] and all(prior['checks'].values())
    candidate=load_json(bound(prior['inputs']['candidate']))
    selected=next(r for r in candidate['regions'] if r['initial_region']==cfg['initial_region'])
    assert selected['payload']==row['payload']
    checks=dict(prior_independent_source_saddle_reconstruction_bound=True)
    with np.load(bound(row['payload']),allow_pickle=False) as p:
        for key in p.files:
            if key=='native_bbox':continue
            actual=full['initial_saved_own'] if key=='saved_own' else full[key]
            expected=p[key]
            checks['retained_independent_source_'+key]=actual.dtype==expected.dtype and np.array_equal(actual,expected,equal_nan=True)
        checks['computation_owner_exact']=np.array_equal(full['saved_own'],p['candidate_growth_own'])
        checks['initial_owner_retained']=int(full['initial_saved_own'].sum())==row['initial_owned_cells']
    return checks
'''
    return s
emit('carrand_texture_preparation_context_v1.py','carrand_growth_preparation_context_v1.py',context)
emit('carrand_fit_region_native_preparation_v5.py','carrand_fit_region_native_preparation_v6.py',lambda s:s.replace('carrand_texture_preparation_context_v1','carrand_growth_preparation_context_v1'))
def build(s):
    s=s.replace('carrand_fit_region_native_preparation_v5','carrand_fit_region_native_preparation_v6').replace('PREPARATION_PART_{part}_v5','PREPARATION_PART_{part}_v6').replace('CARRAND_FIT_REGION_PREPARATION_v5','CARRAND_FIT_REGION_PREPARATION_v6')
    needle="owned=src['saved_own'][core],post_saddle_domain=src['post_saddle_domain'][core]"
    assert s.count(needle)==1
    return s.replace(needle,"owned=src['saved_own'][core],initial_owned=src['initial_saved_own'][core],post_saddle_domain=src['post_saddle_domain'][core]")
emit('build_carrand_fit_region_preparation_v5.py','build_carrand_fit_region_preparation_v6.py',build)
def verify(s):
    s=s.replace('carrand_texture_preparation_context_v1','carrand_growth_preparation_context_v1').replace('CARRAND_FIT_REGION_PREPARATION_VERIFIED_v5','CARRAND_FIT_REGION_PREPARATION_VERIFIED_v6')
    needle="checks.update(ownership_exact=np.array_equal(own, src['saved_own']),"
    assert s.count(needle)==1
    return s.replace(needle,"checks.update(initial_ownership_preserved=np.array_equal(arrays['initial_owned'],src['initial_saved_own']),ownership_exact=np.array_equal(own, src['saved_own']),")
emit('verify_carrand_fit_region_preparation_v5.py','verify_carrand_fit_region_preparation_v6.py',verify)
def batch(s):
    s=s.replace('all59_regions_complete','all52_regions_complete').replace("len(closed['regions'])==59","len(closed['regions'])==52").replace('==28670','==1377734').replace('CARRAND_TEXTURE_PREPARATION_','CARRAND_GROWTH_PREPARATION_').replace('over59 separately','over52 separately')
    return s
emit('run_carrand_texture_preparation_v1.py','run_carrand_growth_preparation_v1.py',batch)
save(E+'carrand_growth_preparation_adapter_v1.json',dict(passed=True,sources=changes,scope='Original native arithmetic unchanged. Context reader aliases actual candidate owner in memory while retaining initial_saved_own; secondary output now retains initial_owned too. Multi-provider fields bind the completed independent source/saddle proof and check every saved field. Batch count52 and computation ownership1377734. Existing fitting targets unchanged. Numerical preparation proof still required.'))
print('Five fresh preparation modules staged; original numerical statements unchanged.')
