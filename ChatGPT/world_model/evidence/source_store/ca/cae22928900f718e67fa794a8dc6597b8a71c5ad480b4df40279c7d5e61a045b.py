"""Export only the two measured missing strips, then assemble and verify them."""
import argparse
from prepare_carrand_texture_dependencies_v1 import base,finish
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save


def main():
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=('export','assemble','verify'));a=ap.parse_args()
    modules=dict(export='export_carrand_preparation_context_v4',assemble='extend_carrand_texture_contexts_v1',verify='verify_carrand_texture_extensions_v1')
    stems=dict(export='carrand_texture_extension_sources_v2',assemble='carrand_texture_extended_contexts_v2',verify='carrand_texture_extended_contexts_verified_v2')
    stem=stems[a.stage];cfg,deps,sources=base(stem,modules[a.stage])
    r,rr=passed('carrand_texture_driver_requirements_v2');requirements=read(r['result']['control']['path'])
    cfg['inputs']['requirements']=r['result']['control']
    cfg['execution']['prerequisites'].append(dict(stage='measured_context_extensions',receipt=rr,control=r['result']['control']))
    plan=E+'carrand_texture_extension_plan_v1.json'
    if a.stage=='export':
        cfg['inputs']['diagnosed_export_attempt']=ref(E+'carrand_texture_extension_sources_v1.json')
        terrain=read(cfg['inputs']['terrain']['path'])
        for key in ('native_bank_control','native_valley_control'):
            assert ref(terrain['inputs'][key]['path'])==cfg['inputs'][key]
            cfg['inputs'][key]=terrain['inputs'][key]
        regions=[];tiles=[]
        for row in requirements['regions']:
            if not row['context_extension_required']:continue
            b=row['native_bbox'];p=row['proposed_context_bbox']
            assert p[:3]==b[:3] and p[3]>b[3] and row['initial_region'] in (67,89)
            strip=[b[0],b[1],b[3],p[3]]
            tiles.append(dict(id='texture_%03d_east_extension'%row['initial_region'],initial_region=row['initial_region'],bbox=strip,cells=(strip[1]-strip[0])*(strip[3]-strip[2])))
            regions.append(row)
        assert len(regions)==2 and sum(t['cells'] for t in tiles)==6551
        saved=read(plan)
        assert saved['passed'] and saved['regions']==regions and saved['tiles']==tiles and saved['parts']==[dict(part=1,tiles=tiles)]
        cfg['part']=1
    cfg['inputs']['plan']=ref(plan)
    if a.stage!='export':
        r,rr=passed(stems['export']);cfg['inputs']['extension_sources']=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='extension_sources',receipt=rr,control=r['result']['control']))
    if a.stage=='verify':
        r,rr=passed(stems['assemble']);cfg['inputs']['extended_candidate']=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='extended_contexts',receipt=rr,control=r['result']['control']))
        r,rr=passed('carrand_texture_water_verified_v1');cfg['inputs']['water_verified']=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='water_verified',receipt=rr,control=r['result']['control']))
    sources[T+'prepare_carrand_texture_extensions_v2.py']=ref(T+'prepare_carrand_texture_extensions_v2.py')
    sources[T+'repair_carrand_texture_extension_profile_v1.py']=ref(T+'repair_carrand_texture_extension_profile_v1.py')
    finish(stem,cfg,deps,sources)


if __name__=='__main__':main()
