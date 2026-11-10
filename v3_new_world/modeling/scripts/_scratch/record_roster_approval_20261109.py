"""Record the roster approval and the natural-adjacency law; release the round.
REUSE CHECK: this session's record conventions; records only, no owner run,
no charge. Work-record append is binary with LF; CRLF stays 498.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'roster_approval_record_20261109';out.mkdir()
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
 roster_approval=dict(author_reply_verbatim='approved',date='2026-11-09',recorded_utc=now,
  roster='ChatGPT/world_model/LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md',roster_sha256=sha(roster),
  scope='Releases discovery and acquisition for the 13-area LP-E024 category bank (trio widened to +-25 km; anchors expansion attempts; seven global candidates) under the standing resource envelope. Per-source qualification, exclusion-cut masks and the confirm-plate round still precede any composition; failures retained; candidates replaceable keeping at least 7 areas.'),
 adjacency_law=dict(author_instruction_verbatim='when building modules it should be noted what kind of other terrains these districts naturally border, that way when net new terrain is being generated the generation will call modules from terrain classes and districts that naturally occur. the overall software should accept as a parameter how much, if any, deviation from natural terrain relations should occur. EG you should be able to dictate that 10% of the time it is acceptable to border terrain classes and districts that dont have an earth corollary.',
  date='2026-11-09',recorded_at='AGENTS.md head entry',
  implementation_requirements=[
   'Each district-category module records its natural-border set: the terrain classes and district categories its Earth example areas adjoin, captured during per-example qualification from the wider acquired context and imagery.',
   'Net-new terrain generation selects neighboring modules from the natural-border sets of the modules already placed.',
   'The generation configuration carries an explicit natural-adjacency deviation fraction (default 0.0; e.g. 0.10 permits one border in ten without an Earth corollary), a typed world/profile parameter, never a hardcoded constant.',
   'Authored geography remains fixed and overrides adjacency selection; the law governs net-new generated fill.',
   'The LP-E024 qualification round starts capturing border context now so the first module carries its natural-border set from the outset.']))
save(out/'APPROVAL_AND_LAW.json',record)
status='ROSTER_APPROVED_ACQUISITION_ROUND_RELEASED'
j['status']=status
j['pending_decision']=None
fp=j['production_focused_plan_20261106'];fp['status']=status
ca=fp['connected_adaptation'];rc=ca['receiving_correction'];ca['status']=status;rc['status']=status
rj=rc['receiving_join_20261108'];rj['status']='ROSTER_APPROVED_ACQUISITION_RELEASED'
rj['roster_approval_20261109']=record['roster_approval']
rj['natural_adjacency_law_20261109']=record['adjacency_law']
rj['released_order']=['1. US trio widened acquisition (+-25 km) on the locked USGS endpoints (c1_etopo_windows_v6 raw-GIS line)','2. Discovery/metadata rounds for the seven global candidates (LINZ, ELVIS, RGE ALTI, EA, ISOK, GSI, 3DEP iowa), failures retained, candidates replaceable','3. Anchor expansion attempts (Uruguay, the two Spanish campinas)','4. Per-source qualification with border-context capture (the natural-border sets) and exclusion-cut masks; confirm plates to the author','5. Basin arrangement, receiving-aware sampling, course constraints, the gated candidate fit']
j['written_utc']=now
save(lp,j)
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md']
pointer=f'**9 November (approved + adjacency) – THE LP-E024 ROSTER IS APPROVED; THE NATURAL-ADJACENCY LAW IS RECORDED.** The author approved the 13-area category roster (sha {record["roster_approval"]["roster_sha256"][:16]}...), releasing discovery and acquisition under the standing envelope. New law (AGENTS.md head, verbatim): district modules record what terrains they naturally border; net-new generation calls naturally co-occurring modules; the software takes an explicit deviation fraction (e.g. 10%) for borders without an Earth corollary; authored geography overrides. Implementation: natural-border sets are captured during per-example qualification starting with this LP-E024 round; the deviation fraction becomes a typed profile parameter. Released order: trio widened acquisition, global candidate discovery, anchor attempts, qualification with border capture and confirm plates, then arrangement/sampling/constraints/the gated candidate. Records only; attempts 7/14, layouts 93/101.'
for rel in docs:
 path=root/rel;b=path.open('rb').read();term=b'\r\n' if b.split(b'\n',1)[0].endswith(b'\r') else b'\n'
 with path.open('wb') as f:f.write(pointer.encode('utf-8')+term+b);f.flush()
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';before=plan.open('rb').read().count(b'\r\n');assert before==498
entry='''
### 9 November (approved + adjacency) – the roster approved; the natural-adjacency law recorded
The author approved the LP-E024 category roster ("approved"), releasing discovery and acquisition for the 13-area bank under the standing resource envelope: the qualified US trio widened to +-25 km on the locked USGS endpoints, expansion attempts for the Uruguayan and Spanish anchors, and the seven global candidates (iowa_till, nz_southland_downs, nsw_rolling_slopes, caux_picardy, devon_rolling, poland_till, hokkaido_rolling), with failures retained and candidates replaceable while keeping at least seven areas. Per-source qualification, exclusion-cut masks and the confirm-plate round still precede any composition.

In the same message the author issued the natural-adjacency law, recorded verbatim at the head of AGENTS.md: module construction notes what other terrains each district naturally borders, so net-new generation calls modules from terrain classes and districts that naturally co-occur; and the software accepts an explicit parameter for how much deviation from natural terrain relations is allowed, for example permitting 10 percent of borders to lack an Earth corollary. Implementation requirements recorded in the ledger: every district-category module carries a natural-border set captured during per-example qualification from the wider acquired context and imagery (starting with this LP-E024 round, so the first module has its border set from the outset); net-new generation selects neighbors from those sets; the deviation fraction is a typed world/profile parameter defaulting to zero; authored geography remains fixed and overrides adjacency selection. Records only; nothing launched or charged in this entry; the acquisition round is the next owned work.
'''
with plan.open('ab') as f:f.write(entry.encode('utf-8')+b'Close checkpoint: '+json.dumps(dict(status=status)).encode()+b'\n')
after=plan.open('rb').read().count(b'\r\n');assert after==498,(before,after)
print(json.dumps(dict(status=status)))
