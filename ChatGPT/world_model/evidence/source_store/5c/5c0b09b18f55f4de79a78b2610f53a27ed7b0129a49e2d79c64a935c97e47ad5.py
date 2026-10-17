"""Complete staging after a redundant replacement assertion; no numeric job ran."""
import ast,datetime
from prepare_carrand_region143_context_v3 import ROOT,T,E,ref
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import current,CHAIN
replacements=[('to59','to52'),('texture_working_growth_v1','growth_working_v1'),('carrand_texture_preparation_verified_v2','carrand_growth_native_verified_v1'),('measure_carrand_texture_geometry_v1','measure_carrand_growth_working_geometry_v1'),('carrand_texture_geometry_v1','carrand_growth_working_geometry_v1'),('run_carrand_texture_fine_v1','run_carrand_growth_fine_v1'),('carrand_texture_fine_','carrand_growth_fine_'),('prepare_carrand_growth_fine_sources_v1','stage_carrand_growth_fine_v2')]
s=(ROOT/T/'prepare_carrand_texture_fine_v1.py').read_text(encoding='utf-8')
for a,b in replacements:assert a in s,a;s=s.replace(a,b)
ast.parse(s)
with (ROOT/T/'prepare_carrand_growth_fine_v1.py').open('xb') as f:f.write(s.encode('utf-8'))
rows=[]
for old,new in [('measure_carrand_texture_geometry_v1.py','measure_carrand_growth_working_geometry_v1.py'),('run_carrand_texture_fine_v1.py','run_carrand_growth_fine_v1.py'),('prepare_carrand_texture_fine_v1.py','prepare_carrand_growth_fine_v1.py')]:rows.append(dict(original=ref(T+old),adapted=ref(T+new)))
save(E+'carrand_growth_fine_adaptation_v1.json',dict(passed=True,sources=rows,setup_failure=dict(source=ref(T+'stage_carrand_growth_fine_v1.py'),reason='The broad carrand_texture_fine_ substitution had already renamed the setup module before a redundant final replacement assertion. Two valid orchestration modules were staged; no profile, hold or numerical job existed. Retained v1 and completed the remaining metadata in v2.'),correction_source=ref(T+'stage_carrand_growth_fine_v2.py'),replacements=replacements,scope='Batch count52, native input binding, hold/output names only. Original numerical geometry/resampling workers unchanged. Require measured rows_up for all52 before resampling.'))
state=current();save(CHAIN+'HOLD_growth_working_v1.json',dict(controller_pid=state['pid'],creation_filetime=state['creation_filetime'],requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reason='Measure and verify original fine working grids for52 prepared contexts; serial bounded jobs after active erosion.'))
print(state)
