"""Prepare measured pocket completion and its opt-in physical reader."""
import argparse
from prepare_carrand_region143_context_v3 import read,ref,save,passed,P,E,T
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['bed','manifest','verify']);args=ap.parse_args()
    survey,sr=passed('carrand_pocket_support_v1')
    if args.stage=='manifest':
        bed,br=passed('carrand_pocket_bed_v1')
        manifest=read(P+'carrand_saral_terrain_v16.json')
        manifest['inputs']['carrand_pocket_bed']=bed['result']['control']
        manifest['reader']=ref(T+'carrand_saral_terrain_reader_v14.py')
        manifest['prior_physical_manifest']=ref(P+'carrand_saral_terrain_v16.json')
        manifest['pocket_completion']='Only the six earlier Carrand bay-cut cells receive finite level and locally extended bed. Existing reader fields and original arrays retain priority. Source-level integration repair; not new geography.'
        save(P+'carrand_saral_terrain_v17.json',manifest);print('Prepared physical reader v17');return
    module='build_carrand_pocket_bed_v1' if args.stage=='bed' else 'verify_carrand_pocket_bed_v1'
    name='carrand_pocket_bed_v1' if args.stage=='bed' else 'carrand_pocket_bed_verified_v1'
    cfg=read(P+'carrand_pocket_support_v1.json')
    cfg['inputs']['pocket_support']=survey['result']['control']
    cfg['execution']['prerequisites'].append(dict(stage='pocket_support',receipt=sr,control=survey['result']['control']))
    if args.stage=='verify':
        bed,br=passed('carrand_pocket_bed_v1')
        cfg['inputs'].update(pocket_bed=bed['result']['control'],new_terrain=ref(P+'carrand_saral_terrain_v17.json'))
        cfg['execution']['prerequisites'].append(dict(stage='pocket_bed',receipt=br,control=bed['result']['control']))
    cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    for n in (module+'.py','carrand_saral_terrain_reader_v14.py'):
        sources[T+n]=ref(T+n)
    deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+name+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+name+'_dependencies.json')
    validate_policy(cfg);save(P+name+'.json',cfg);print(E+name+'.json')


if __name__=='__main__':main()
