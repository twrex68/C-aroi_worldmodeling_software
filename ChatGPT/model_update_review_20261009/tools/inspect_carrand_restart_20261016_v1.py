"""Compact, read-only inventory of the interrupted continuation boundary."""
import json
from prepare_carrand_region143_context_v3 import ROOT,P,E,read

plan=read(P+'carrand_continuation_plan_v2.json')
print('PLAN',json.dumps({k:v for k,v in plan.items() if k!='sources'}))
print('SOURCES',len(plan['sources']))
for name in ('carrand_reboot_recovery_v1','carrand_texture_dependencies_metadata_v1'):
    cfg=read(P+name+'.json');print('PROFILE',name,json.dumps(cfg))
for name in ('carrand_system_contract_v114.json',):print('EXISTS',name,(ROOT/P/name).exists())
for name in ('carrand_data_preservation_v62.json','carrand_completion_estimate_20261013_v7.json'):
    print('EXISTS',name,(ROOT/E/name).exists())
for name in ('carrand_fit_region_121_segment_144_v1','carrand_fit_region_143_segment_057_v2','carrand_northern_segment_031_v2','carrand_fit_region_012_segment_002_v1'):
    r=read(E+name+'.json');c=read(r['result']['control']['path'])
    print('STATE',name,json.dumps({k:c.get(k) for k in ('completed_steps','inherited_total_steps','checkpoint','commit','journal_signature','passed')}))
chain=ROOT/E/'carrand_continuation_chain_v2'
print('CHAIN',json.dumps(dict(results=len(list(chain.glob('JOB_*_RESULT.json'))),starts=len(list(chain.glob('JOB_*_START.json'))),ack=read(E+'carrand_continuation_chain_v2/ACK_texture_dependencies_v1.json'))))
