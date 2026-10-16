"""Generalize the existing full-schedule wrapper to inherited300/600 steps."""
import ast
from prepare_carrand_region143_context_v3 import ROOT,T

s=(ROOT/T/'grow_carrand_small_region_full_v1.py').read_text(encoding='utf-8')
pairs=[("    assert v['total_steps']==300 and cfg['chunk_steps'] in (50,300)","    total_steps=v['total_steps'];assert total_steps in (300,600) and cfg['chunk_steps'] in (50,total_steps)"),
       ("chunks=300//cfg['chunk_steps']","chunks=total_steps//cfg['chunk_steps']"),
       ('        steps=300,chunk_steps=','        steps=total_steps,chunk_steps='),
       ("cfg['algorithm_signature'],300,100000.,True","cfg['algorithm_signature'],total_steps,100000.,True"),
       ("range(cfg['chunk_steps'],301,cfg['chunk_steps'])","range(cfg['chunk_steps'],total_steps+1,cfg['chunk_steps'])"),
       ("state_report['lem']['steps_run']==300","state_report['lem']['steps_run']==total_steps"),
       ('completed_steps=300,inherited_total_steps=300','completed_steps=total_steps,inherited_total_steps=total_steps'),
       ('CARRAND_SMALL_GROWTH_PREFLIGHT_v1','CARRAND_SMALL_GROWTH_PREFLIGHT_v2'),
       ('CARRAND_SMALL_REGION_FULL_GROWTH_v1','CARRAND_SMALL_REGION_FULL_GROWTH_v2'),
       ('Complete original300-step small-region schedule','Complete inherited300/600-step small-region schedule')]
for before,after in pairs:
    assert s.count(before)==1,(before,s.count(before));s=s.replace(before,after)
ast.parse(s)
with (ROOT/T/'grow_carrand_small_region_full_v2.py').open('x',encoding='utf-8') as f:f.write(s)
print('Generalized only schedule limits and output versions; original engine, state and ledger arithmetic unchanged.')
