"""Record the district-category clarification of the 9 Nov examples law.
REUSE CHECK: record_global_band_20261109 conventions; records only, no owner
run, no charge. Work-record append is binary with LF; CRLF stays 498.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'district_modules_record_20261109';out.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
lp=ev/'repair25_approved_cycle_20261101.json';j=read(lp)
assert len(j['owners'])==344 and j['status']=='GLOBAL_BAND_RECORDED_ROSTER_AWAITING_AUTHOR'
shutil.copy2(lp,out/'before_record_ledger.json')
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
roster=root/'ChatGPT/world_model/LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md'
record=dict(
 author_clarification_verbatim='each terrain type, like plains, should subdivide into several district categories (like dry highland plains, lowland plains, wet coastal plains, mountain plains, etc) and each of THOSE gets 7-15 varied examples. those districts generation modules will then be called during the terrain generation as appropriate so instead of every plains, river valley, or mountain type pulling from one generator pattern, there is an informed set of district modules that will be rolled out.',
 date='2026-11-09',recorded_utc=now,
 effect='The 7-15 band applies PER DISTRICT CATEGORY, not per type: every terrain type subdivides into district categories, each with its own 7-15 globally distributed example bank and its own generation module invoked where that district occurs. Refines the 31 October subclass contract; supersedes any one-generator-per-type reading. The coverage matrix’s 104 blocked instances queue the future category rosters.',
 recorded_at=['AGENTS.md head entry (replaced with the combined verbatim law)','ChatGPT/world_model/LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md (reframed as the bank for one plains category)'],
 architecture_note='The module shape exists on the first category: the typed slice profile route (l3_plains_stage_v127 through runner v62) is the generation module consuming the LP-E024 category bank; later categories follow the same pattern with their own profiles, banks and gates.',
 roster_sha256=sha(roster))
save(out/'CLARIFICATION.json',record)
rj=j['production_focused_plan_20261106']['connected_adaptation']['receiving_correction']['receiving_join_20261108']
rj['global_examples_band_20261109']['clarification_20261109']=record
j['pending_decision']='Approve the LP-E024 category roster (LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md, reframed under the district-category law): six preserved areas plus seven global candidates, releasing discovery and acquisition; other categories get their own 7-15 rosters as selected.'
j['written_utc']=now
save(lp,j)
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md']
pointer=f'**9 November (district modules) – THE LAW CLARIFIED: 7-15 EXAMPLES PER DISTRICT CATEGORY, ONE MODULE PER CATEGORY.** The author, verbatim: "each terrain type, like plains, should subdivide into several district categories (like dry highland plains, lowland plains, wet coastal plains, mountain plains, etc) and each of THOSE gets 7-15 varied examples. those districts generation modules will then be called during the terrain generation as appropriate..." AGENTS.md head entry replaced with the combined law; the LP-E024 roster is reframed as the bank for ONE plains category (rolling dendritic dissected plains), with the typed slice route as its module; the 104 blocked coverage instances queue future category rosters. The roster decision stands open (sha {record["roster_sha256"][:16]}...). Records only; attempts 7/14, layouts 93/101.'
for rel in docs:
 path=root/rel;b=path.open('rb').read();term=b'\r\n' if b.split(b'\n',1)[0].endswith(b'\r') else b'\n'
 with path.open('wb') as f:f.write(pointer.encode('utf-8')+term+b);f.flush()
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';before=plan.open('rb').read().count(b'\r\n');assert before==498
entry='''
### 9 November (district modules) – the examples law clarified: per-category banks and modules
The author clarified the same-day instruction, verbatim: "each terrain type, like plains, should subdivide into several district categories (like dry highland plains, lowland plains, wet coastal plains, mountain plains, etc) and each of THOSE gets 7-15 varied examples. those districts generation modules will then be called during the terrain generation as appropriate so instead of every plains, river valley, or mountain type pulling from one generator pattern, there is an informed set of district modules that will be rolled out." The AGENTS.md head entry now carries both statements verbatim as one law: every terrain type subdivides into district categories; each category needs its own bank of 7 to 15 distinct, globally distributed Earth areas; and each category is generated by its own module invoked where that district occurs. This refines the 31 October subclass contract (which already required meaningful subclasses with their own banks) by fixing the band at 7-15, making the global distribution explicit, and binding the module-per-category architecture. The LP-E024 roster is reframed accordingly: it is the bank for ONE plains category, rolling dendritically dissected plains without caprock, whose generation module already exists as the typed slice route (l3_plains_stage_v127 through runner v62); the other plains categories and all other types receive their own rosters and modules as their districts are selected, with the coverage matrix’s 104 blocked instances as the queue. The roster approval remains the open decision; records only, nothing launched or charged.
'''
with plan.open('ab') as f:f.write(entry.encode('utf-8')+b'Close checkpoint: '+json.dumps(dict(status=j['status'])).encode()+b'\n')
after=plan.open('rb').read().count(b'\r\n');assert after==498,(before,after)
print(json.dumps(dict(recorded=str(out/'CLARIFICATION.json'))))
