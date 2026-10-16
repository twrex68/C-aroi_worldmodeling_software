"""Reuse original native return and independently verify added-region ownership."""
import ast
from prepare_carrand_region143_context_v3 import ROOT,T

def output(name,text):
    ast.parse(text)
    with (ROOT/T/name).open('x',encoding='utf-8') as f:f.write(text)

s=(ROOT/T/'return_carrand_completed_regions_v1.py').read_text(encoding='utf-8')
assert "len(commits)==len(growth['checkpoints'])==6" in s
s=s.replace('==300','==600').replace("len(commits)==len(growth['checkpoints'])==6","len(commits)==len(growth['checkpoints'])==12")
s=s.replace('after300 erosion steps','after600 erosion steps').replace('CARRAND_NATIVE_RAW_RETURN_v1','CARRAND_NATIVE_RAW_RETURN_v2').replace('CARRAND_COMPLETED_NATIVE_RETURNS_v1','CARRAND_COMPLETED_NATIVE_RETURNS_v2')
output('return_carrand_completed_regions_v2.py',s)
s=(ROOT/T/'verify_carrand_completed_native_returns_v3.py').read_text(encoding='utf-8')
s=s.replace("==300 and stopped==-1","==600 and stopped==-1")
before="    rows=[];all_owned=[]"
after="""    closed=load_json(bound(cfg['inputs']['closed_contexts']))
    assert closed['passed'] and closed['preparation_inputs_complete']
    original_owners={r['initial_region']:r for r in closed['regions']}
    assert len(original_owners)==59
    rows=[];all_owned=[]"""
assert s.count(before)==1;s=s.replace(before,after)
before="        expected_idx=all_idx[all_region==doc['initial_region']]"
after=before+"""
        owner=original_owners[doc['initial_region']];ob=owner['native_bbox']
        with np.load(bound(owner['payload']),allow_pickle=False) as f:
            assert f['native_bbox'].tolist()==ob
            oy,ox=np.nonzero(f['saved_own'])
        original_owned=(oy+ob[0])*8192+ox+ob[2]
        assert len(original_owned)==owner['owned_cells']
"""
assert s.count(before)==1;s=s.replace(before,after)
s=s.replace("checks=dict(original_full_native_operator_exact=", "checks=dict(every_original_additional_owner_exact=np.array_equal(ids,original_owned),\n            original_full_native_operator_exact=")
s=s.replace("checks=dict(all_returned_regions_independently_verified=", "checks=dict(all59_original_additional_regions_present={r['initial_region'] for r in rows}==set(original_owners),\n        all28670_additional_owned_cells_present=len(ids)==28670,\n        all_returned_regions_independently_verified=")
s=s.replace('CARRAND_NATIVE_RETURNS_VERIFIED_v3','CARRAND_NATIVE_RETURNS_VERIFIED_v4')
output('verify_carrand_completed_native_returns_v4.py',s)
print('Prepared original600-step native-return consumer and independent complete ownership comparison.')
