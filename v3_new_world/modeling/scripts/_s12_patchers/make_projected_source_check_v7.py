from pathlib import Path
import ast,hashlib
p=Path('v3_new_world/modeling/scripts/_scratch/projected_source_check_20261031_v6.py');raw=p.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='73e78617cf812d2eb22a9a02961dd8012395032be67757afc749089749acda3e'
s=p.read_text(encoding='utf-8').replace('\n\n','\n').replace('import c1_dem_anchors_v7 as A','import c1_dem_anchors_v8 as A',1)
needle="arrays={};views=[];groups=[];cache={}"
insert="""# A real <=40-member source must remain bit-exact after the count-bound repair.
prior=Path(a.sources).parent/'projected_sources_20261031_v3'
receipt=json.loads((prior/'READBACK.json').read_text());assert sha(prior/'views.npz')==receipt['payload_sha256']
row=next(v for v in receipt['views'] if v['key']=='national_dtm_0.075')['source']
check,_=A.source_grid(row,18.,.075,{})
with np.load(prior/'views.npz') as saved:assert np.array_equal(check.astype('float32'),saved['national_dtm_0.075'])
arrays={};views=[];groups=[];cache={}"""
assert s.count(needle)==1;s=s.replace(needle,insert,1);ast.parse(s)
p=Path('v3_new_world/modeling/scripts/_scratch/projected_source_check_20261031_v7.py');assert not p.exists();p.write_bytes(s.encode('utf-8'));print(hashlib.sha256(p.read_bytes()).hexdigest())