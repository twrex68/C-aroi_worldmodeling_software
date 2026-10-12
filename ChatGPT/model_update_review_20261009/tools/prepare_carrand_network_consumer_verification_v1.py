"""Prepare actual source/consumer proofs against every receiving feature."""
import ast
import json
from pathlib import Path
from carrand_bounded_job_v1 import ROOT,PKG,file_identity,write_new_json

T=Path(__file__).parent
text=(T/'verify_carrand_receiving_seals_v3.py').read_text(encoding='utf-8')
text=text.replace('import carrand_receiving_seals_v2 as SEALS',
    'import carrand_receiving_seals_v3 as SEALS\nimport carrand_control_pack_v1 as PACK')
text=text.replace("profiles/carrand_receiving_seal_verify_v3.json", "profiles/carrand_network_consumer_verify_v1.json")
anchor="""    control = load_json(ROOT / seal['control_json']['path'])
    with np.load(ROOT / seal['control_npz']['path'], allow_pickle=False) as f:
        dense = {k: f[k] for k in f.files}"""
replacement="""    control_path = ROOT / seal['control_manifest']['path']
    pack, control, sharded = PACK.open_control(control_path)
    assert sharded and len(control['features']) == 3941
    dense = {k: pack[k] for k in pack.files}
    pack.close()"""
assert text.count(anchor)==1;text=text.replace(anchor,replacement)
text=text.replace("ROOT / seal['control_npz']['path']",'control_path')
text=text.replace('consumer_exact_contract_required=True','consumer_exact_contract_required=False')
anchor="    admission_code = compile(ast.Module(body=[admission], type_ignores=[]), str(new_path), 'exec')"
replacement=anchor+"""
    context_guard = next(n for n in ast.walk(tree) if isinstance(n, ast.If) and
                         ast.unparse(n.test) == 'complete_control_pack')
    context_code = compile(ast.Module(body=[context_guard], type_ignores=[]), str(new_path), 'exec')
    # The actual candidate guard must accept every native full-grid feature,
    # and reject a real complete-pack feature in a small unsupported window.
    for f in control['features']:
        fid=f['id']; cy=dense[fid+'__centre_y']; cx=dense[fid+'__centre_x']
        exec(context_code,dict(CONTROL_PACK=PACK,complete_control_pack=True,cy=cy,cx=cx,H=7572,W=8192,fid=fid))
    full_context_pass=True
    try:
        exec(context_code,dict(CONTROL_PACK=PACK,complete_control_pack=True,cy=cy,cx=cx,H=16,W=16,fid=fid))
    except ValueError:
        incomplete_context_refused=True
    else:
        incomplete_context_refused=False
    assert incomplete_context_refused
"""
assert text.count(anchor)==1;text=text.replace(anchor,replacement)
anchor="            checks['changed_control_refused'] = refused(lambda: SEALS.from_fields(on, np.s_[:, :], cls, prot, lone, (y0, x0), seal_path, new_path))"
replacement=anchor+"\n            checks['consumer_exact_contract_required'] = checks['changed_control_refused'] and checks['changed_source_signature_refused'] and str(on[SEALS.SIGNATURE]) == file_identity(seal_path)['sha256']"
assert text.count(anchor)==1;text=text.replace(anchor,replacement)
text=text.replace("    total = len(all_selected)","    checks['all_full_grid_centres_supported'] = full_context_pass\n    checks['actual_candidate_refuses_incomplete_context'] = incomplete_context_refused\n    total = len(all_selected)")
text=text.replace('CARRAND_RECEIVING_SEAL_OPERATOR_PROBES_v1','CARRAND_FULL_NETWORK_OPERATOR_PROBES_v1')
text=text.replace('CARRAND_RECEIVING_SEAL_VERIFICATION_v1','CARRAND_FULL_NETWORK_OPERATOR_VERIFICATION_v1')
text=text.replace('full bound control pack in each overlap', 'complete 3941-feature control pack in each overlap')
text=text.replace('actual v14 glacial','actual v15 glacial').replace('C28 whole-source','C29 whole-source')
text=text.replace('complete six-feature pack','complete 3941-feature pack')
ast.parse(text)
with (T/'verify_carrand_network_consumer_v1.py').open('x',encoding='utf-8',newline='') as f:f.write(text)
cfg=json.loads((PKG/'profiles/carrand_receiving_seal_verify_v3.json').read_text(encoding='utf-8'))
for key,rel in dict(candidate_source='ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_uplift_field_v29_carrand.py',
 candidate_glacial='ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_glacial_v15_carrand.py',
 seal='ChatGPT/world_model/evidence/carrand_receiving_network_verified_v1.work/CARRAND_RECEIVING_SEALS_v2.json').items():
    cfg['inputs'][key]=dict(path=rel,**file_identity(ROOT/rel))
cfg['scope']='All 3941 controls used in actual profile aggregation over six diagnostic windows; 26 unchanged seal cells and real candidate full-context guard. Not full-stage terrain carving.'
write_new_json(PKG/'profiles/carrand_network_consumer_verify_v1.json',cfg)
print('Prepared complete-pack consumer verification')
