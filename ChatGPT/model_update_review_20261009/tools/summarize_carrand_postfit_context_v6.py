"""Record changes in complete-component support after adding59 verified owners."""
import json
from prepare_carrand_region143_context_v3 import ROOT,E,read,ref,passed
from carrand_durable_metadata_v1 import save

candidate,cr=passed('carrand_postfit_context_v6')
verification,vr=passed('carrand_postfit_context_verified_v6')
doc=read(candidate['result']['control']['path']);proof=read(verification['result']['control']['path'])
assert doc['passed'] and proof['passed'] and proof['inputs']['candidate']==candidate['result']['control']
assert all(proof['checks'].values()) and doc['owned_cells']==7098556
old=read(doc['inputs']['previous_inventory']['path'])
components={}
for kind,entry in doc['components'].items():
    prior=old['components'][kind];before={r['component'] for r in prior['records']}
    after={r['component'] for r in entry['records']}
    components[kind]=dict(before=len(before),after=len(after),added=sorted(after-before),
        total_component_cells=sum(r['cells'] for r in entry['records']),
        unresolved_unowned_cells=sum(r['unresolved_unowned_cells'] for r in entry['records']),
        complete_source_coverage=all(r['all_stamp_cells_source_covered'] for r in entry['records']))
texture={k:v for k,v in doc['texture'].items() if k!='original_operator_ast'}
result=dict(passed=True,candidate=candidate['result']['control'],verification=verification['result']['control'],
    candidate_receipt=cr,verification_receipt=vr,payload=doc['payload'],regions=len(doc['regions']),owned_cells=doc['owned_cells'],
    components=components,texture=texture,previous_texture={k:v for k,v in old['texture'].items() if k!='original_operator_ast'},
    additional_upland_cells=doc['additional_owned_upland_cells'],additional_groups=doc['additional_required_fitting_groups'],
    additional_followers=doc['additional_follower_cells'],margin_cells=doc['components']['range']['margin_cells'],
    previous_margin_cells=old['components']['range']['margin_cells'],
    checks=len(proof['checks']),build_seconds=candidate['seconds'],verify_seconds=verification['seconds'],
    complete_numerical_context=False,whole_fits_complete=False,
    remaining='Use already retained supplemental texture source tiles for cells outside prepared crops; retain genuine prepared/held context and complete pass/lone neighborhoods. Final numerical state, terminal raw surfaces and scope-adapter qualification remain required.',
    note='The initial held-status probe occurred before ACK creation and failed closed; no numerical worker started until the later ACK and process-quiescence check passed. No numerical failure or terrain change in this batch.')
save(E+'carrand_all_owner_postfit_summary_v1.json',result)
print(json.dumps(result,indent=2))
