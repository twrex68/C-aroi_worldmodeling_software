"""Bind retained complete geometry plus saddle-state records for original fitting."""
import json
from prepare_carrand_region143_context_v3 import ROOT,E,P,T,read,ref,passed
from carrand_durable_metadata_v1 import save

sources=[];all_labels=set();held_ref=None
for region,gv,av in ((121,2,3),(143,1,1)):
    gs=f'carrand_fit_region_{region}_saddle_geometry_v{gv}'
    aps=f'carrand_fit_region_{region}_saddles_applied_v{av}'
    vs=f'carrand_fit_region_{region}_saddles_verified_v{av}'
    g,gr=passed(gs);a,ar=passed(aps);v,vr=passed(vs)
    geo=read(g['result']['control']['path']);app=read(a['result']['control']['path']);proof=read(v['result']['control']['path'])
    assert proof['inputs']['held_geometry']==g['result']['control'] and proof['inputs']['saddle_application']==a['result']['control']
    assert all(geo['checks'].values()) and proof['saddle_application_verified']
    assert app['inputs']['held_geometry']==g['result']['control']
    if held_ref is None:held_ref=geo['inputs']['held_passes']
    else:assert held_ref==geo['inputs']['held_passes']
    labels=[r['global_label'] for r in geo['records']]
    assert labels==sorted(labels) and not all_labels.intersection(labels)
    all_labels.update(labels)
    shaped=[r['global_label'] for r in geo['records'] if r['metadata']['skip'] is None]
    assert shaped==[r['global_label'] for r in app['shaped_records']]
    sources.append(dict(region=region,geometry=g['result']['control'],application=a['result']['control'],verification=v['result']['control'],
        geometry_receipt=gr,application_receipt=ar,verification_receipt=vr,
        original_application_profile=ref(P+aps+'.json'),geometry_payload=geo['payload'],application_payload=app['payload'],
        native_bbox=geo['native_bbox'],labels=labels,shaped_labels=shaped))
held=read(held_ref['path']);assert held['passed']
records={r['label']:r for r in held['components']}
assert all_labels<=set(records)
inventory,ir=passed('carrand_postfit_context_v6');verification,vr=passed('carrand_postfit_context_verified_v6')
assert read(verification['result']['control']['path'])['inputs']['candidate']==inventory['result']['control']
plan=dict(passed=True,metadata_only=True,native_shape=[7572,8192],
    inputs=dict(held_passes=held_ref,component_inventory=inventory['result']['control'],component_verification=verification['result']['control'],
                driver=ref('ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v48_saral.py')),
    sources=sources,available_global_labels=sorted(all_labels),available_shaped_labels=sorted(x for r in sources for x in r['shaped_labels']),
    unbound_global_labels=sorted(set(records)-all_labels),
    semantics='Restore every original geometry scalar/array plus exact saved z0,rel,rim_held_px. Keep global bbox and internal near indices unchanged. Reconstruct bs for an explicitly supplied containing frame; canonical runtime id is original global held-component label. Preserve source-local id separately. Restore integer pocket_classes dictionary keys lost in JSON encoding. Global order remains label order.',
    pass_dependency_coverage_verified=False,pass_fitting_complete=False,whole_fits_complete=False,
    scope='Record binding only. Numerical export/replay and current component/texture support coverage still required. Final lone influence neighborhoods and complete raw/fitted terrain remain pending.')
dest=E+'carrand_postfit_pass_plan_v1.json';save(dest,plan)
print(json.dumps(dict(plan=dest,available=plan['available_global_labels'],shaped=plan['available_shaped_labels'],unbound=plan['unbound_global_labels'])))
