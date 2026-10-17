"""Retain original input AST replay while binding the localized return proof."""
from prepare_carrand_region143_context_v3 import ROOT,T
s=(ROOT/T/'verify_carrand_fit_region_fine_grid_v5.py').read_text(encoding='utf-8')
old="""    assert rounding['original_dtype_return_verified'] and rounding['inputs']['fine_start'] == cfg['inputs']['fine_start']"""
new="""    assert rounding['localized_dtype_return_verified']
    rr=next(r for r in rounding['regions'] if r['initial_region']==prep['initial_region'])
    assert rr['passed'] and all(rr['checks'].values()) and rr['start']==cfg['inputs']['fine_start']
    rounding=dict(rounding,native_floor_cells=rr['native_floor_cells'],model_floor_cells=start['model_floor_cells'],
                  minimum_actual_native_margin_m=next(r['minimum_margin_m'] for r in rr['tests'] if r['case']=='limiting'))"""
assert old in s;s=s.replace(old,new)
s=s.replace('CARRAND_FIT_REGION_FINE_GRID_VERIFIED_v5','CARRAND_FIT_REGION_FINE_GRID_VERIFIED_v6')
s=s.replace('The original dtype-return proof binds every native constraint.','The independently checked localized dtype-return proof binds every native constraint and retains original output outside infeasible shore sites.')
s=s.replace('full_resampling_verified=all(checks.values()), terrain_grown=False,','full_resampling_verified=all(checks.values()), terrain_grown=False, production_admitted=False, localized_return_required=start["localized_return_required"],')
compile(s,'local_input_verifier','exec')
with (ROOT/T/'verify_carrand_fit_region_fine_grid_v6.py').open('xb') as f:f.write(s.encode('utf-8'))
print('Original input AST replay retained; localized proof bound.')
