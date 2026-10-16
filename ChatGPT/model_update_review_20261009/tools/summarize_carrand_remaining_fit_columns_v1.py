"""Bind all three independently verified remaining owned fitting column packs."""
import datetime
import json
from prepare_carrand_region143_context_v3 import ROOT,E,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN

identity=held('remaining_fit_columns_v1')
assert identity['next_task']['region']==121 and identity['next_task']['step']==282
plan_ref=ref(E+'carrand_remaining_fit_columns_plan_v1.json');plan=read(plan_ref['path'])
rows=[]
for pack in ('secondary','upland_source','stamp_source'):
    stem='carrand_fit_columns_'+pack+'_v1'
    c,cr=passed(stem);v,vr=passed(stem+'_verified')
    candidate=read(c['result']['control']['path']);proof=read(v['result']['control']['path'])
    assert candidate['passed'] and candidate['owned_columns_exported'] and all(candidate['checks'].values())
    assert proof['passed'] and proof['owned_columns_verified'] and all(proof['checks'].values())
    assert proof['inputs']['candidate']==c['result']['control'] and proof['payload']==candidate['payload']
    assert candidate['inputs']['plan']==proof['inputs']['plan']==plan_ref
    assert candidate['owned_cells']==proof['owned_cells']==7098556
    assert candidate['column_pack']==proof['column_pack']==pack
    assert len(proof['regions'])==126 and all(r['passed'] for r in proof['regions'])
    assert c['accounting']['active_processes']==v['accounting']['active_processes']==0
    rows.append(dict(column_pack=pack,candidate=c['result']['control'],verification=v['result']['control'],
        candidate_receipt=cr,verification_receipt=vr,payload=candidate['payload'],
        fields=plan['packs'][pack],regions=126,owned_cells=7098556,
        independent_checks=len(proof['checks']),prior_operand_bridges=proof['prior_operand_bridges'],
        export_seconds=c['seconds'],verification_seconds=v['seconds']))
out=dict(passed=True,written_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    schema='carrand-remaining-fit-columns-summary-v1',plan=plan_ref,height_columns_verified=plan['inputs']['height_columns_verified'],
    packs=rows,regions=126,owned_cells=7098556,new_columns=16,prepared_and_source_height_columns_in_previous_pack=3,
    aggregate_checks=sum(r['independent_checks'] for r in rows),regional_full_comparisons=378,
    new_payload_bytes=sum(r['payload']['bytes'] for r in rows),secondary_field_presence=plan['secondary_field_presence'],
    controller=identity,boundary_ack=ref(CHAIN+'ACK_remaining_fit_columns_v1.json'),
    all_current_owned_fitting_columns_verified=True,complete_fitting_state=False,whole_fits_complete=False,
    scope='All19 required owned prepared/source columns now bound across four exact shared-index containers. This does not assemble unowned context, full spatial component/pass records or actual fitting state; no additional raw growth or terrain completion is claimed.')
save(E+'carrand_remaining_fit_columns_summary_v1.json',out)
print(json.dumps({k:out[k] for k in ('regions','owned_cells','new_columns','aggregate_checks','regional_full_comparisons','new_payload_bytes')}))
