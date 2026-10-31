"""Extend the existing inspection for independent sources at one location."""
import hashlib
from pathlib import Path

root = Path(__file__).resolve().parents[1]
parent = root / '_scratch/earth_source_inspection_20261031_v2.py'
assert hashlib.sha256(parent.read_bytes()).hexdigest() == '46d25bd02cf96acfbb42e5b6a99e8c98a293be1f23715f6b6df1fe8d4de9296f'
s = parent.read_text(encoding='utf-8')
changes = {
"sources=[r for r in task['references'] if r['id'] in assets]\n    assert len(sources)==len(assets) and 1<=len(sources)<=12":
"sources=task['references']\n    assert 1<=len(sources)<=12\n    assert all(r.get('imagery_id',r['id']) in assets for r in sources)",
"ir=assets[row['id']];raw=bundle.read(ir['member'])":
"ir=assets[row.get('imagery_id',row['id'])];raw=bundle.read(ir['member'])",
"assert row['member_sha256']==ir['linked_dem_member_sha256']":
"assert row.get('imagery_linked_dem_sha256',row['member_sha256'])==ir['linked_dem_member_sha256']",
"('Copernicus DSM / 31.25 m sampling','Same DSM / 250 m sampling','NASA Landsat WELD / 30 m source')":
"('Named DEM / 31.25 m sampling','Same DEM / 250 m sampling','NASA Landsat WELD / 30 m source')",
"f'{row[\"id\"]} | centre": "f'{row.get(\"display_label\",row[\"id\"])} | centre",
"'qualified_bank':False,'null_render_equal'":
"'qualified_bank':False,'distinct_geographic_examples':len(set(tuple(r['centre_wgs84']) for r in sources)),'null_render_equal'",
}
for old,new in changes.items():
    assert s.count(old)==1, old
    s=s.replace(old,new)
target=root/'_scratch/earth_source_inspection_20261031_v3.py'
assert not target.exists()
target.write_text(s,encoding='utf-8')
print(hashlib.sha256(target.read_bytes()).hexdigest())
