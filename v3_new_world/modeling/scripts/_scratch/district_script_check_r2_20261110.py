"""Parse the final collection and closure scripts without executing producers."""
from pathlib import Path
import ast,json,hashlib
R=Path(__file__).resolve().parents[4];S=R/'v3_new_world/modeling/scripts/_scratch'
O=R/'ChatGPT/world_model/evidence/LP_R04_20261025/district_script_check_r2_20261110/out';O.mkdir();O.with_name('work').mkdir()
paths=set()
for pattern in ['district_*20261110*.py','make_district_*20261110*.py','close_district_collection_20261110.py']:paths.update(S.glob(pattern))
checks=[]
for p in sorted(paths):
    raw=p.read_bytes();ast.parse(raw.decode('utf-8-sig'),filename=str(p))
    checks.append(dict(path=str(p.relative_to(R)),sha256=hashlib.sha256(raw).hexdigest(),parsed=True))
(O/'REPORT.json').write_text(json.dumps(dict(passed=True,checks=checks,layouts=0,terrain_attempts=0),indent=2),encoding='utf-8')
print(f'Parsed {len(checks)} collection scripts without imports.')
