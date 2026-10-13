"""Adapt proven context assembly/closure checks to separate, pass-free regions."""
import argparse
import ast
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,save,passed
from launch_carrand_scoped_worker_v5 import validate_policy


def setup():
    text=(ROOT/T/'carrand_fit_region_land_context_v1.py').read_text(encoding='utf-8')
    text=text.replace("cfg['inputs']['extended_source_verified']", "cfg['inputs']['complete_sources']")
    text=text.replace("    assert verified['inputs']['regional_source'] == cfg['inputs']['regional_source']", "    assert any(r['control']==cfg['inputs']['regional_source'] for r in verified['regions'])")
    text=text.replace("assert doc['inputs']['plan'] == cfg['inputs']['plan']", "assert doc['inputs']['plan'] == cfg['inputs']['context_schedule']")
    text=text.replace("        for row in doc['tiles']:\n", "        for row in doc['tiles']:\n            if row['initial_region']!=source['initial_region']:continue\n")
    text=text.replace('    return fields, cb, core, records', "    assert not plan['held_pass_overlaps']\n    fields['post_saddle_domain']=~fields['driver_protect']&(fields['u_shape']>0)&(np.isin(fields['cls'],(4,5,6,11))|fields['lem_extra'])\n    return fields, cb, core, records")
    ast.parse(text)
    with (ROOT/T/'carrand_small_region_context_v1.py').open('x',encoding='utf-8') as f:f.write(text)
    text=(ROOT/T/'verify_carrand_fit_region_context_v4.py').read_text(encoding='utf-8')
    text=text.replace('from carrand_fit_region_context_reader_v3 import context','from carrand_small_region_context_v1 import context')
    text=text.replace("plan=load_json(bound(cfg['inputs']['plan']));applied=load_json(bound(cfg['inputs']['saddle_application']))", "plan=load_json(bound(cfg['inputs']['plan']))")
    begin=text.index("    pb=applied['native_bbox'];");end=text.index('    land_checks,land_counts=',begin)
    text=text[:begin]+"    checks['whole_context_clear_of_held_pass_effects']=not plan['held_pass_overlaps']\n"+text[end:]
    text=text.replace("    checks['released_passes_retained_in_domain']=bool(dom[a['ps_rel']].all())\n",'')
    text=text.replace("    checks['held_crests_and_spurs_excluded']=not bool((dom&(a['ps_crest']|a['ps_spur'])).any())\n",'')
    begin=text.index("    binding=load_json(bound(cfg['inputs']['source_binding']))");end=text.index('    distance_keys=',begin)
    text=text[:begin]+"    original_stamps,local_density,maximum=global_density(cfg,b,step)\n    checks['current_water_island_edits_do_not_change_stamp_mask']=np.array_equal(original_stamps,stamps)\n"+text[end:]
    cache="""_density_cache={}

def global_density(cfg,box,step):
    key=(cfg['inputs']['source_binding']['sha256'],step)
    if key not in _density_cache:
        binding=load_json(bound(cfg['inputs']['source_binding']));r=binding['inputs']['partition']
        assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
        with np.load(ROOT/r['path'],allow_pickle=False) as f:stamps=np.isin(f['cls'],(5,6))
        density=ndi.gaussian_filter(stamps.astype(np.float32),max(1.,15/step));maximum=float(density.max())
        _density_cache[key]=(stamps,density,maximum)
    stamps,density,maximum=_density_cache[key];sl=(slice(box[0],box[1]),slice(box[2],box[3]))
    return stamps[sl],(density[sl]/max(maximum,1e-6)).copy(),maximum

"""
    text=text.replace('def worker(report,profile):',cache+'def worker(report,profile):')
    text=text.replace('CARRAND_FIT_REGION_CONTEXT_GEOMETRY_v4','CARRAND_FIT_REGION_CONTEXT_GEOMETRY_v5').replace('CARRAND_FIT_REGION_CONTEXT_VERIFIED_v4','CARRAND_FIT_REGION_CONTEXT_VERIFIED_v5')
    text=text.replace('Saved surrounding source assembled with exact verified saddle fields/dtypes and post-saddle domain.', 'Complete separately owned source and ring assembled; verified whole context contains no held-saddle effects.')
    ast.parse(text)
    with (ROOT/T/'verify_carrand_fit_region_context_v5.py').open('x',encoding='utf-8') as f:f.write(text)


def prepare():
    cfg=read(P+'carrand_remaining_context_part_01_v1.json')
    # Top-level survey binding uses fully checked sizes; original export profiles stay immutable.
    for k,r in cfg['inputs'].items():
        if 'bytes' not in r:cfg['inputs'][k]=ref(r['path'])
    cfg['inputs']['context_schedule']=cfg['inputs']['plan']
    cfg['parts']=[]
    for part in read(cfg['inputs']['context_schedule']['path'])['parts']:
        r,rr=passed('carrand_remaining_context_part_%02d_v1'%part['part']);cfg['parts'].append(dict(receipt=rr,control=r['result']['control']))
    module='survey_carrand_remaining_context_v1';cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    cfg['region_worker']=ref(T+'verify_carrand_fit_region_context_v5.py')
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    for n in (module+'.py','prepare_carrand_remaining_context_survey_v1.py','carrand_small_region_context_v1.py',
        'verify_carrand_fit_region_context_v5.py','verify_carrand_context_land_v2.py','carrand_fit_region_land_context_v1.py'):
        sources[T+n]=ref(T+n)
    deps['sources']=[sources[k] for k in sorted(sources)]
    name='carrand_remaining_context_survey_v1';save(P+name+'_dependencies.json',deps)
    cfg['inputs']['provenance_dependencies']=ref(P+name+'_dependencies.json');validate_policy(cfg);save(P+name+'.json',cfg);print(E+name+'.json')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['setup','prepare']);a=p.parse_args();setup() if a.stage=='setup' else prepare()
