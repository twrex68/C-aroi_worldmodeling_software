"""Create one immutable profile for a screened type-3 owner's next serial stage.

The template profiles are already verified on tile25. Each new profile binds
the selected tile and the passing receipts from its preceding stages.
"""
import argparse
from pathlib import Path

from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_bounded_job_v1 import ROOT
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy

STAGES={
    'context':('context_v1','carrand_type3_owner25_context_v1'),
    'verified':('verified_v1','carrand_type3_owner25_verified_v1'),
    'growth':('growth_v2','carrand_type3_owner25_growth_v2'),
    'pilot':('pilot_v1','carrand_type3_owner25_pilot_v1'),
    'journal':('pilot_verified_v2','carrand_type3_owner25_pilot_verified_v2'),
    'numeric':('numeric_inputs_v1','carrand_type3_owner25_numeric_inputs_v1'),
}


def name(tile,stage):
    return f'carrand_type3_owner{tile}_{STAGES[stage][0]}'


def proof(tile,stage,label):
    result,receipt=passed(name(tile,stage))
    return result['result']['control'],dict(stage=label,receipt=receipt,
                                         control=result['result']['control'])


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--tile-id',type=int,required=True)
    ap.add_argument('--stage',choices=STAGES,required=True)
    a=ap.parse_args()
    screen,_=passed('carrand_type3_owner_screen_v2')
    rows=read(screen['result']['control']['path'])['candidates']
    selected=next((r for r in rows if r['tile_id']==a.tile_id),None)
    if selected is None or not selected['ready_for_generic_type3_preparation']:
        raise ValueError('Tile is not in the conservative eligible type-3 queue')
    if a.tile_id in (14,25,138):
        raise ValueError('Previously completed tile; do not overwrite or duplicate its evidence')
    stem=name(a.tile_id,a.stage)
    for suffix in ('.json','_dependencies.json'):
        if (ROOT/(P+stem+suffix)).exists():raise FileExistsError(P+stem+suffix)
    template=read(P+STAGES[a.stage][1]+'.json')
    cfg=dict(template)
    cfg['selection']=dict(tile_id=a.tile_id,group_ids=selected['group_ids'])
    cfg['inputs']=dict(template['inputs'])
    cfg['execution']=dict(template['execution'])
    prerequisites=[]
    if a.stage=='context':
        prerequisites=list(template['execution']['prerequisites'])
    elif a.stage=='verified':
        cfg['inputs']['tile_context'],item=proof(a.tile_id,'context','retained_current_tile_context')
        prerequisites=[item]
    elif a.stage=='growth':
        cfg['inputs']['tile_context'],one=proof(a.tile_id,'context','current_tile_context')
        cfg['inputs']['tile_verified'],two=proof(a.tile_id,'verified','independent_source_check')
        prerequisites=[one,two]
    elif a.stage=='pilot':
        cfg['inputs']['pre_growth'],one=proof(a.tile_id,'growth','certified_pre_growth')
        cfg['inputs']['tile_context'],two=proof(a.tile_id,'context','verified_current_source')
        prerequisites=[one,two,*[r for r in template['execution']['prerequisites']
                                 if r['stage']=='source_geometry_preflight']]
    elif a.stage=='journal':
        cfg['inputs']['pilot'],one=proof(a.tile_id,'pilot','numerical_pilot')
        cfg['inputs']['pre_growth'],two=proof(a.tile_id,'growth','certified_pre_growth')
        prerequisites=[one,two]
    elif a.stage=='numeric':
        cfg['inputs']['pre_growth'],one=proof(a.tile_id,'growth','certified_pre_growth')
        cfg['inputs']['tile_context'],two=proof(a.tile_id,'context','verified_current_source')
        cfg['inputs']['pilot'],three=proof(a.tile_id,'pilot','completed_original_driver')
        cfg['inputs']['pilot_verified'],four=proof(a.tile_id,'journal','independent_journal_verification')
        prerequisites=[one,two,three,four]
    cfg['execution']['prerequisites']=prerequisites
    cfg['algorithm_signature']=template['algorithm_signature']+f'|tile{a.tile_id}'
    deps=read(template['inputs']['provenance_dependencies']['path'])
    sources={row['path']:row for row in deps['sources']
             if 'type3_owner25' not in row['path']}
    sources[T+'prepare_carrand_type3_owner_stage_v1.py']=ref(T+'prepare_carrand_type3_owner_stage_v1.py')
    deps['sources']=[sources[key] for key in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg)
    save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json',tile=a.tile_id,stage=a.stage))


if __name__=='__main__':main()
