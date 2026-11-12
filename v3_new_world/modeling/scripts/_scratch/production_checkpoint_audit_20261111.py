"""Save the existing production-readiness audit; no new gate semantics."""
from pathlib import Path
import argparse, json, sys
from world_model.production_readiness import audit_manifest
ap=argparse.ArgumentParser(); ap.add_argument('--out',required=True); a=ap.parse_args()
R=Path(__file__).resolve().parents[4]; O=Path(a.out); O.with_name('work').mkdir(); O.mkdir()
sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
p=R/'ChatGPT/world_model/profiles/lp_production_manifest_v3.json'
doc=json.loads(p.read_text(encoding='utf-8-sig')); report=audit_manifest(doc,R,verify_local_assets=True)
(O/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
