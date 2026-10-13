"""Measure actual registered geometry without assuming every tile upsamples rows."""
import argparse
import ast
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,save,passed
from launch_carrand_scoped_worker_v5 import validate_policy


def setup():
    text=(ROOT/T/'measure_carrand_fit_region_geometry_v1.py').read_text(encoding='utf-8')
    text=text.replace('import hashlib\n','import hashlib\nimport json\nfrom types import SimpleNamespace\n')
    text=text.replace('original_rows_up_fine_branch=fiso >= 1.25 and shape[0] >= 16', 'original_native_aspect_positive=fiso > 0')
    before='    model_shape = [max(8, int(round(shape[0]*fiso))), shape[1]]'
    after='''    driver_path=bound(cfg['inputs']['driver']);driver_ast=ast.parse(driver_path.read_text(encoding='utf-8'))
    plan_node=next(n for n in driver_ast.body if isinstance(n,ast.FunctionDef) and n.name=='_iso33_plan')
    plan_env=dict(np=np,json=json,E5=SimpleNamespace(geom_from_affine=env['geom_from_affine']),ISO_INV=.8,ISO33_CHUNK_PX=4000000)
    exec(compile(ast.Module(body=[plan_node],type_ignores=[]),str(driver_path),'exec'),plan_env)
    iso_plan=plan_env['_iso33_plan']((0,shape[0],0,shape[1]),(box[0],box[2]),(c0,cy,cx),J,(ns,equator),'fine')
    checks['original_planner_aspect_matches_every_cell_geometry']=iso_plan['fiso']==fiso
    if fiso >= 1.25 and shape[0] >= 16:
        branch='rows_up';model_shape=[max(8,int(round(shape[0]*fiso))),shape[1]]
    elif fiso >= 1.25 and shape[1] >= 16:
        branch='cols_down';model_shape=[shape[0],max(8,int(round(shape[1]/fiso)))]
    elif iso_plan['axis'] is not None:
        branch=iso_plan['axis'];model_shape=iso_plan['model_hw']
    else:
        branch='native';model_shape=list(shape)
    checks['inverse_plan_matches_original_thresholds']=iso_plan['axis']==('cols_up' if fiso<=.8 and shape[1]>=16 else 'rows_down' if fiso<=.8 and shape[0]>=16 else None)
    args=load_json(bound(cfg['inputs']['inherited_args']))['sheets']['lp']['driver']['args']
    checks['original_fine_mode_retained']=args[args.index('--iso-mode')+1]=='fine'
'''
    assert text.count(before)==1;text=text.replace(before,after)
    text=text.replace('model_shape=model_shape, model_cells=',"branch=branch,original_inverse_plan=iso_plan,model_shape=model_shape, model_cells=")
    text=text.replace('CARRAND_FIT_REGION_GEOMETRY_v1','CARRAND_FIT_REGION_GEOMETRY_v2')
    text=text.replace('Fine shape follows the original rows-up rule.', 'Working shape follows the actual original fine-mode branch and original inverse planner.')
    ast.parse(text)
    with (ROOT/T/'measure_carrand_fit_region_geometry_v2.py').open('x',encoding='utf-8') as f:f.write(text)


def prepare():
    r,rr=passed('carrand_remaining_preparation_verified_v2')
    cfg=read(P+'carrand_remaining_preparation_verified_v2.json');cfg['inputs']['preparation_batch']=r['result']['control']
    cfg['execution']['prerequisites'].append(dict(stage='remaining_native_preparation',receipt=rr,control=r['result']['control']))
    base=read(P+'carrand_fit_region_121_geometry_v1.json')
    for key in ('registration','geometry_source','memory_witness'):cfg['inputs'][key]=base['inputs'][key]
    module='measure_carrand_remaining_geometry_v1';cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    sources.update({r['path']:r for r in read(base['inputs']['provenance_dependencies']['path'])['sources']})
    for name in (module+'.py','measure_carrand_fit_region_geometry_v2.py','prepare_carrand_remaining_geometry_v1.py'):sources[T+name]=ref(T+name)
    deps['sources']=[sources[k] for k in sorted(sources)]
    stem='carrand_remaining_geometry_v1';save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['setup','prepare']);a=p.parse_args();setup() if a.stage=='setup' else prepare()
