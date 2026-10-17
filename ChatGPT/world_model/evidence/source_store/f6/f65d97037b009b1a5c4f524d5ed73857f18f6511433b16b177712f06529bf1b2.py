"""Require the completed native50-step comparison before the remaining schedule."""
from prepare_carrand_region143_context_v3 import ROOT,T
s=(ROOT/T/'prepare_carrand_native195_segment_v1.py').read_text(encoding='utf-8')
needle="cfg['execution']['prerequisites'].append(dict(stage='native_recovery',receipt=rr,control=r['result']['control']))"
assert needle in s
s=s.replace(needle,needle+"\nr,rr=passed('carrand_native195_prefix_verified_v1');proof=read(r['result']['control']['path'])\nassert proof['exact_native_prefix_equivalence'] and proof['compared_steps']==50 and proof['maximum_float64_difference_m']==0\ncfg['inputs']['native_continuation_proof']=r['result']['control']\ncfg['execution']['prerequisites'].append(dict(stage='native_continuation',receipt=rr,control=r['result']['control']))")
s=s.replace("'prepare_carrand_native195_segment_v1','stage_carrand_native195_segment_v1'", "'prepare_carrand_native195_segment_v2','stage_carrand_native195_continuation_v1','stage_carrand_native195_segment_v1'")
compile(s,'prepare_carrand_native195_segment_v2.py','exec')
with (ROOT/T/'prepare_carrand_native195_segment_v2.py').open('xb') as f:f.write(s.encode('utf-8'))
print('Full native continuation preparer now requires exact50-step comparison.')
