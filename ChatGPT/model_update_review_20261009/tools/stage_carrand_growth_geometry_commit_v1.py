"""Create fresh exact-boundary commit/release helper."""
from pathlib import Path
p=Path(__file__).parent;s=(p/'commit_carrand_growth_noise_v1.py').read_text(encoding='utf-8')
for a,b in [('growth_noise','growth_geometry'),('v135','v136'),('Contract135','Contract136'),('472','478'),('473','479'),('catalogue83','catalogue84')]:s=s.replace(a,b)
s=s.replace('All572 original noise operands verified and retained in catalogue84.','Independent donor geometry, required whole-island maxima and full-sheet stamp-density equivalence verified and retained in catalogue84.')
s=s.replace('Global geometry/group statistics and original native preparation remain pending','Native adapter/source-table equivalence and actual original preparation remain pending')
compile(s,'commit','exec')
with (p/'commit_carrand_growth_geometry_v1.py').open('x',encoding='utf-8',newline='') as f:f.write(s)
print('Commit/release helper created for479.')
