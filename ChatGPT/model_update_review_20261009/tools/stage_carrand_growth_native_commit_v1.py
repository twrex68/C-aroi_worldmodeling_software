"""Create exact-boundary native-preparation commit/release helper."""
from pathlib import Path
p=Path(__file__).parent;s=(p/'commit_carrand_growth_geometry_v1.py').read_text(encoding='utf-8')
for a,b in [('growth_geometry','growth_native'),('v136','v137'),('Contract136','Contract137'),('478','485'),('479','486'),('catalogue84','catalogue85')]:s=s.replace(a,b)
s=s.replace("TAG='growth_native_v1'","TAG='growth_preparation_v1'")
s=s.replace('Independent donor geometry, required whole-island maxima and full-sheet stamp-density equivalence verified and retained in catalogue85.','Original native preparation for52 computation contexts verified and retained in catalogue85.')
s=s.replace('Native adapter/source-table equivalence and actual original preparation remain pending','Working grids and context erosion remain pending')
compile(s,'commit','exec')
with (p/'commit_carrand_growth_native_v1.py').open('x',encoding='utf-8',newline='') as f:f.write(s)
print('Commit/release helper created for486.')
