"""Record the 7-15 global-examples instruction and the roster supersession.
REUSE CHECK: ledger conventions of this session's closes; records only, no
owner run, no charge. Work-record append is binary with LF; CRLF stays 498.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'global_band_record_20261109';out.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
lp=ev/'repair25_approved_cycle_20261101.json';j=read(lp)
assert len(j['owners'])==344 and j['status']=='BANK_EXPANSION_PROPOSAL_PRESENTED_AWAITING_AUTHOR'
shutil.copy2(lp,out/'before_record_ledger.json')
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
roster=root/'ChatGPT/world_model/LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md'
record=dict(
 author_instruction_verbatim='for each terrain type we should learn from a minimum of 7 and up to 15 areas from different examples around the globe on earth to get the best sampling of potential features, slope types, etc.',
 date='2026-11-09',recorded_utc=now,
 effect='Supersedes the 6-12 varied-examples band everywhere: every terrain type/subclass bank needs 7 to 15 distinct, globally distributed Earth areas. No-copy and all qualification gates unchanged. Continental gaps are recorded explicitly.',
 recorded_at=['AGENTS.md head entry (2026-11-09)','ChatGPT/world_model/LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md'],
 supersedes_today='bank_expansion_proposal_20261109_r2 options A and C: A left the bank at six areas, below the new floor; C reached eight but with weak global spread. The r2 plate and both receipts stay retained evidence; the roster replaces the decision.',
 roster_sha256=sha(roster))
save(out/'INSTRUCTION.json',record)
status='GLOBAL_BAND_RECORDED_ROSTER_AWAITING_AUTHOR'
j['status']=status
j['pending_decision']='Approve the LP-E024 global source roster (LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md): six preserved areas (trio widened to +-25 km) plus seven new global candidates (iowa_till, nz_southland_downs, nsw_rolling_slopes, caux_picardy, devon_rolling, poland_till, hokkaido_rolling), releasing discovery and acquisition under the standing envelope; Africa gap recorded explicitly.'
fp=j['production_focused_plan_20261106'];fp['status']=status
ca=fp['connected_adaptation'];rc=ca['receiving_correction'];ca['status']=status;rc['status']=status
rj=rc['receiving_join_20261108'];rj['status']='GLOBAL_BAND_RECORDED_ROSTER_PRESENTED'
rj['global_examples_band_20261109']=record
rj['bank_expansion_proposal_20261109']['superseded_by']='LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md (the 9 Nov 7-15 global-examples instruction); plate and receipts retained'
j['written_utc']=now
save(lp,j)
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md']
pointer=f'**9 November (global band) – NEW LAW: 7-15 GLOBAL EXAMPLES PER TERRAIN TYPE; THE LP-E024 ROSTER AWAITS THE AUTHOR.** The author, verbatim: "for each terrain type we should learn from a minimum of 7 and up to 15 areas from different examples around the globe on earth to get the best sampling of potential features, slope types, etc." Recorded at the head of AGENTS.md; supersedes the 6-12 band everywhere. Same-day options A/C are superseded (A stayed at six areas, below the floor). The replacement roster (LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md, sha {record["roster_sha256"][:16]}...) keeps the six existing areas (trio widened to +-25 km) and adds seven global candidates: iowa_till (US), nz_southland_downs (NZ), nsw_rolling_slopes (AU), caux_picardy (FR), devon_rolling (UK), poland_till (PL), hokkaido_rolling (JP); the Africa bare-earth gap is recorded explicitly. Gross about 14,100 km2 against the 7,774 km2 basin. Approval releases discovery and acquisition only; every per-source gate still runs. No charge this record; attempts 7/14, layouts 93/101.'
for rel in docs:
 path=root/rel;b=path.open('rb').read();term=b'\r\n' if b.split(b'\n',1)[0].endswith(b'\r') else b'\n'
 with path.open('wb') as f:f.write(pointer.encode('utf-8')+term+b);f.flush()
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';before=plan.open('rb').read().count(b'\r\n');assert before==498
entry='''
### 9 November (global band) – the 7-15 global-examples instruction; the LP-E024 roster presented
The author issued a standing amendment, verbatim: "for each terrain type we should learn from a minimum of 7 and up to 15 areas from different examples around the globe on earth to get the best sampling of potential features, slope types, etc." It is recorded at the head of AGENTS.md and supersedes the 6-12 varied-examples band everywhere it appears; the no-copy rule and every qualification, imagery, datum and variety gate stand unchanged. The same-day bank-expansion options A and C are superseded: A widened only the existing trio and left the bank at six areas, below the new floor, and C reached eight areas with weak global spread; the r2 plate and both owner receipts remain retained evidence of that round.

The replacement is LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md: thirteen areas for the rolling-dendritic-plains subclass. The six existing references are preserved, with the qualified US trio widened to +-25 km for coverage; seven new candidates spread the bank across the globe: iowa_till (southern Iowa till plain), nz_southland_downs (LINZ 1 m LiDAR), nsw_rolling_slopes (Geoscience Australia ELVIS), caux_picardy (IGN RGE ALTI 1 m), devon_rolling (Environment Agency 1 m composite), poland_till (GUGiK ISOK 1 m) and hokkaido_rolling (GSI DEM5A bare earth). Africa’s lack of an open bare-earth lineage for this subclass is recorded as an explicit gap, not silently skipped. Gross roster area is about 14,100 km2 against the 7,774 km2 editable basin, giving selection slack under single-use composition. Approval releases discovery and acquisition attempts only, inside the standing resource envelope, with failures retained and candidates replaceable; per-source qualification and the confirm-plate round precede any composition, and the recorded unit-1 order then follows. Records only this entry; nothing launched or charged.
'''
with plan.open('ab') as f:f.write(entry.encode('utf-8')+b'Close checkpoint: '+json.dumps(dict(status=status)).encode()+b'\n')
after=plan.open('rb').read().count(b'\r\n');assert after==498,(before,after)
print(json.dumps(dict(status=status,roster=str(roster))))
