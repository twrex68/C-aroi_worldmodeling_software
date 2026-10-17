"""Preserve native25-step journal signature across bounded continuation jobs."""
from prepare_carrand_region143_context_v3 import ROOT,T
s=(ROOT/T/'grow_carrand_fit_region_segment_v5.py').read_text(encoding='utf-8')
for a,b in (
    ('from carrand_local_native_return_v1 import local_return\n',''),
    ("1<=goal-parent['completed_steps']<=25", "goal==parent['completed_steps']+25"),
    ("reserve=(goal-parent['completed_steps']+3)*(9*z.size+2*1048576)","reserve=3*(9*z.size+2*1048576)"),
    ("max_entries=1+goal-parent['completed_steps']","max_entries=2"),
    ('chunk_steps=1,pause_after_steps=goal','chunk_steps=25,pause_after_steps=goal'),
    ("len(commits)==1+goal-parent['completed_steps']","len(commits)==2"),
    ("resumed==[True]*(goal-parent['completed_steps'])","resumed==[True]"),
    ("namespace['delegate_calls']==[True]*(goal-parent['completed_steps'])","namespace['delegate_calls']==[True]"),
    ('CARRAND_FIT_REGION_GROWTH_SEGMENT_v5','CARRAND_NATIVE195_GROWTH_SEGMENT_v1'),
    ('completed_steps=done,inherited_total_steps=total_steps','completed_steps=done,chunk_steps=25,inherited_total_steps=total_steps'),
    ('Up to25 actual fine-grid erosion steps recovered from the exact parent under the unchanged one-step journal signature and inherited schedule.','Twenty-five actual native-grid erosion steps recovered from the exact parent under the unchanged25-step journal signature and inherited600-step schedule. No interpolation or Gaussian return.')):
    assert a in s,a;s=s.replace(a,b)
compile(s,'grow_carrand_native195_segment_v1.py','exec')
with (ROOT/T/'grow_carrand_native195_segment_v1.py').open('xb') as f:f.write(s.encode('utf-8'))
print('Native continuation worker prepared; no numerical job launched.')
