"""Record the P1 sequencing finding: constraints follow composition, and the
basin-wide composition needs the source bank expanded first.
REUSE CHECK: ledger conventions of close_unit1_preconditions_20261109; records
only, no owner run, no charge. Work-record append is binary with LF; the plan
file's CRLF count stays 498.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'unit1_sequencing_20261109';out.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
lp=ev/'repair25_approved_cycle_20261101.json';j=read(lp)
assert len(j['owners'])==341 and j['status']=='UNIT1_PLAN_APPROVED_PRECONDITIONS_P2_P5_GREEN_P1_NEXT'
shutil.copy2(lp,out/'before_sequencing_ledger.json')
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
finding=dict(
 what='P1 (unit-scale course constraints) is downstream of seed preparation, not before it',
 evidence='The window order was arrangement (COMPOSITION with source_nodes/junctions/terminal_index), then receiving-aware sampling, then constraints from the composed observed courses, then the fit. The constraint source is the composed source-course graph; no within-basin fine course exists before composition, and constraining a densified native trunk would impose a numerical fine path, which R25-4 and the stopped temporary-course work forbid.',
 blocking='Basin-wide composition first needs the source bank expanded: the approved LP-E024 bank is six sources, 3,061 km2 of masks, against a 7,774 km2 editable basin; the window arrangement owned 83 percent of its cells, and single-use-per-source with the no-repetition contract cannot compose the basin from six sources. Bank expansion for the selected unit is the audit-sanctioned path (TA-011) and follows the 5 November pattern: candidate footprints proposed, the author approves masks, acquisition runs with failures retained, qualification before use.',
 corrected_order=['bank expansion proposal (author mask approval)','acquisition and qualification','basin-wide arrangement (composition)','receiving-aware sampling','P1 course constraints from the composed courses','gated candidate fit (attempt 1 of 7 remaining)'],
 plan_amendment='LP_UNIT1_COMPLETE_SUPPORT_PLAN_2026-11-09.md section 2 listed P1 before seed preparation; this record corrects the order without changing the support selection, the gates or the forecast method. The acquisition step adds author decisions and network cost the plan did not price; its proposal is the next deliverable.',
 written_utc=now)
save(out/'SEQUENCING.json',finding)
status='UNIT1_AWAITING_BANK_EXPANSION_DECISION'
j['status']=status
j['pending_decision']='Unit-1 seed preparation needs the LP-E024 source bank expanded to basin scale before composition; prepare the expansion proposal (candidate footprints, acquisition scope, one proposal plate) for the author mask approval? Also open: confirm the Kunis Sea naming at the outlet (unit1_preconditions_20261109 P2).'
fp=j['production_focused_plan_20261106'];fp['status']=status
ca=fp['connected_adaptation'];rc=ca['receiving_correction'];ca['status']=status;rc['status']=status
rj=rc['receiving_join_20261108'];rj['status']='UNIT1_SEQUENCING_RECORDED_BANK_EXPANSION_DECISION_OPEN'
rj['unit1_sequencing_20261109']=dict(record=str(out/'SEQUENCING.json'),sha256=sha(out/'SEQUENCING.json'),summary=finding['what'],blocking=finding['blocking'])
j['written_utc']=now
save(lp,j)
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md']
pointer='**9 November (sequencing) – P1 FOLLOWS COMPOSITION; BANK EXPANSION IS THE GATE.** Working P1 surfaced the honest order: unit-scale course constraints derive from the COMPOSED source courses (the window order was arrangement, sampling, constraints, fit), and a densified native trunk would impose a numerical fine course, which R25-4 and the stopped temporary-course work forbid. Basin-wide composition itself first needs the LP-E024 bank expanded: six approved sources (3,061 km2 of masks) cannot compose the 7,774 km2 editable basin under single-use/no-repetition. Corrected order: expansion proposal (author masks) -> acquisition/qualification -> arrangement -> sampling -> P1 constraints -> gated candidate. Record: LP_R04_20261025/unit1_sequencing_20261109/SEQUENCING.json. DECISIONS OPEN: (1) prepare the bank-expansion proposal; (2) confirm the Kunis Sea naming at the outlet. Nothing launched or charged; the plan approval, support selection and gates stand.'
for rel in docs:
 path=root/rel;b=path.open('rb').read();term=b'\r\n' if b.split(b'\n',1)[0].endswith(b'\r') else b'\n'
 with path.open('wb') as f:f.write(pointer.encode('utf-8')+term+b);f.flush()
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';before=plan.open('rb').read().count(b'\r\n');assert before==498
entry='''
### 9 November (sequencing) – P1 follows composition; the bank expansion is the gate
Working precondition P1 surfaced the honest sequencing: the unit-scale course constraints derive from the COMPOSED observed source courses, exactly as the window cycle built them (arrangement with its source-node/junction graph, then receiving-aware sampling, then constraints, then the fit). No within-basin fine course exists before composition, and constraining a densified native trunk would impose a numerical fine path, which R25-4 (drawn channels are general direction; real paths meander) and the stopped temporary-course work forbid. Upstream of that, basin-wide composition has its own gate: the approved LP-E024 bank is six sources with 3,061 km2 of approved masks against a 7,774 km2 editable basin, and the single-use/no-repetition contract cannot compose the basin from six sources (the window arrangement owned 83 percent of a 160 km2 window with all six). Bank expansion for the explicitly selected unit is the audit-sanctioned path (TA-011) and follows the 5 November pattern: candidate footprints proposed, author mask approval, acquisition with failures retained, per-source qualification. The corrected order is recorded (expansion proposal, acquisition, arrangement, sampling, constraints, gated candidate); the complete-support selection, gates and forecast method stand, and the acquisition step adds author decisions and network cost the plan had not priced. Decisions now open with the author: preparing the bank-expansion proposal, and confirming the Kunis Sea naming at the outlet. Nothing launched, charged or changed.
'''
with plan.open('ab') as f:f.write(entry.encode('utf-8')+b'Close checkpoint: '+json.dumps(dict(status=status,owners=len(j['owners']))).encode()+b'\n')
after=plan.open('rb').read().count(b'\r\n');assert after==498,(before,after)
print(json.dumps(dict(status=status,recorded=str(out/'SEQUENCING.json'))))
