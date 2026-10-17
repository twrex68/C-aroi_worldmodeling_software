"""Correct bounded multi-step journal capacity before first numerical use."""
from prepare_carrand_region143_context_v3 import ROOT,T

def write(name,s):
    compile(s,name,'exec')
    with (ROOT/T/name).open('xb') as f:f.write(s.encode('utf-8'))

s=(ROOT/T/'carrand_segmented_growth_v2.py').read_text(encoding='utf-8')
s=s.replace('output_root,output_limit):','output_root,output_limit,max_entries=2):')
s=s.replace('max_blob_bytes=126*1048576,max_entries=2)','max_blob_bytes=126*1048576,max_entries=max_entries)')
write('carrand_segmented_growth_v3.py',s)
s=(ROOT/T/'grow_carrand_fit_region_segment_v4.py').read_text(encoding='utf-8')
s=s.replace('from carrand_segmented_growth_v2 import','from carrand_segmented_growth_v3 import')
s=s.replace("    preflight=report.parent/", "    reserve=(goal-parent['completed_steps']+3)*(9*z.size+2*1048576)\n    assert reserve < policy['limits']['output_bytes'],reserve\n    preflight=report.parent/")
s=s.replace('dict(passed=True,target_step=goal,','dict(passed=True,output_reservation_bytes=reserve,target_step=goal,')
s=s.replace("policy['limits']['output_bytes']) as", "policy['limits']['output_bytes'],max_entries=1+goal-parent['completed_steps']) as")
s=s.replace('CARRAND_FIT_REGION_GROWTH_SEGMENT_v4','CARRAND_FIT_REGION_GROWTH_SEGMENT_v5')
write('grow_carrand_fit_region_segment_v5.py',s)
s=(ROOT/T/'prepare_carrand_local_segment_v1.py').read_text(encoding='utf-8')
s=s.replace('grow_carrand_fit_region_segment_v4','grow_carrand_fit_region_segment_v5')
s=s.replace("'prepare_carrand_local_segment_v1','stage_carrand_local_segments_v1','carrand_segmented_growth_v2'", "'prepare_carrand_local_segment_v2','stage_carrand_local_segments_v2','carrand_segmented_growth_v3'")
write('prepare_carrand_local_segment_v2.py',s)
print('Fresh bounded segment worker and preparer written; no numerical job launched.')
