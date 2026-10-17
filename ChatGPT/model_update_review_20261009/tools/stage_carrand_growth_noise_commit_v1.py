"""Fresh exact-boundary commit/release helper based on proven local workflow."""
from pathlib import Path
p=Path(__file__).parent
s=(p/'commit_carrand_region110_context_v1.py').read_text(encoding='utf-8')
for a,b in [('region110_context','growth_noise'),('v134','v135'),('Contract134','Contract135'),('467','472'),('468','473'),('catalogue82','catalogue83')]:s=s.replace(a,b)
s=s.replace('Real region110 surrounding terrain verified; all measured local spatial gates pass and are retained in catalogue83.','All572 original noise operands verified and retained in catalogue83.')
s=s.replace('Full native values, nonlocal operands and original native preparation remain pending','Global geometry/group statistics and original native preparation remain pending')
compile(s,'commit','exec')
with (p/'commit_carrand_growth_noise_v1.py').open('x',encoding='utf-8',newline='') as f:f.write(s)
print('Commit/release helper created for step473.')
