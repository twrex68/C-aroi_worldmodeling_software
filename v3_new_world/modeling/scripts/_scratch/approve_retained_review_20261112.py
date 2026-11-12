"""Record the author's two-layout and 300-second test-cap instruction."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,shutil
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
lp=B/'repair25_approved_cycle_20261101.json';j=read(lp)
al=j['production_focused_plan_20261106']['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==759 and cl['comparison_layouts_remaining']==0
assert cl['owned_seconds_remaining']==3590.31 and cl['new_output_bytes_remaining']==5410983087
O=B/'retained_review_approval_20261112';O.mkdir();shutil.copy2(lp,O/'before_ledger.json')
stamp=datetime.now(timezone.utc).isoformat()
record=dict(written_utc=stamp,author_verbatim='Bump test cap to 300 seconds. Layouts approved. Proceed',
 proposal='ChatGPT/world_model/REFERENCE_ROLE_QUALIFICATION_2026-11-12.md',
 proposal_sha256=hashlib.sha256((R/'ChatGPT/world_model/REFERENCE_ROLE_QUALIFICATION_2026-11-12.md').read_bytes()).hexdigest(),
 layouts_added=2,layout_ceiling=122,test_allocation_seconds=300,
 stage_caps_seconds=dict(retained_source_checks=300,independent_verification=100,layouts=60,tests=300),
 round_seconds_cap=760,round_output_bytes_cap=200000000,additional_compute_seconds=0,additional_output_bytes=0,
 starting_seconds=3590.31,starting_output_bytes=5410983087,source_admission=False,terrain_execution=False)
(O/'APPROVAL.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
cl['comparison_layouts_remaining']=2;al['comparison_layouts_cumulative_ceiling']=122
cl['layout_note']+=' | 12 Nov author approves two retained-source layouts, ceiling 122, and 300-second local test allocation within existing time/storage.'
j['retained_review_approval_20261112']=record;j['written_utc']=stamp
lp.write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
pointer='**12 November author approval - retained-source reviews and test cap.** Author: "Bump test cap to 300 seconds. Layouts approved. Proceed". Two layouts released, ceiling 122, two remain. The local test cap/allocation is 300 seconds. Round caps: 300 seconds source checks, 100 verification, 60 rendering and 300 tests, total 760, with 200 MB, all within the existing 3,590.31 seconds and 5,410,983,087 bytes. No additional compute/storage allowance or source admission. Approval: ChatGPT/world_model/evidence/LP_R04_20261025/retained_review_approval_20261112/APPROVAL.json. Live record: ChatGPT/world_model/RETAINED_SOURCE_REVIEW_2026-11-12.md.'
for rel in ('AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md'):
 p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
 p.write_bytes(bom+pointer.encode()+nl*2+raw[len(bom):])
print('Approval recorded: two layouts, 300-second tests; total time/storage unchanged.')
