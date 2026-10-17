"""Create exact-boundary commit/release helper without changing hashed predecessors."""
from pathlib import Path
p=Path(__file__).parent;s=(p/'commit_carrand_growth_working_v1.py').read_text(encoding='utf-8-sig')
for a,b in [('growth_working','local_inputs'),("TAG='local_inputs_v1'","TAG='growth_return_comparison_v1'"),('v138','v139'),('Contract138','Contract139'),('489','492'),('490','493'),('catalogue86','catalogue87')]:s=s.replace(a,b)
s=s.replace('Working geometry and failed shore-return evidence preserved in catalogue87.','Localized return and51 original working inputs verified and preserved in catalogue87.')
s=s.replace('Shore-return repair and context erosion remain pending','Native195 and actual erosion/return integration remain pending')
s=s.replace('Preserve verified Carrand native preparation support and source rings','Preserve localized Carrand shore return and verified working inputs')
s=s.rstrip()+'\n';compile(s,'commit','exec')
with (p/'commit_carrand_local_inputs_v1.py').open('xb') as f:f.write(s.encode('utf-8'))
print('Prepared commit/release493.')
