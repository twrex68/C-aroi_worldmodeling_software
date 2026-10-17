"""Create the exact497 preservation commit/release helper."""
from pathlib import Path
p=Path(__file__).parent;s=(p/'commit_carrand_local_inputs_v1.py').read_text(encoding='utf-8')
for a,b in [('local_inputs','native_growth'),("TAG='growth_return_comparison_v1'","TAG='growth_native195_v1'"),('v139','v140'),('Contract139','Contract140'),('492','496'),('493','497'),('catalogue87','catalogue88')]:s=s.replace(a,b)
s=s.replace('Localized return and51 original working inputs verified and preserved in catalogue88.','Native195 inputs and localized real-step/recovery proofs preserved in catalogue88.')
s=s.replace('Native195 and actual erosion/return integration remain pending','Remaining schedules, native195 growth and terminal return integration remain pending')
s=s.replace('Preserve localized Carrand shore return and verified working inputs','Preserve Carrand native inputs and localized erosion recovery')
compile(s,'native_growth_commit','exec')
with (p/'commit_carrand_native_growth_v1.py').open('xb') as f:f.write(s.encode('utf-8'))
print('Commit/release497 staged.')
