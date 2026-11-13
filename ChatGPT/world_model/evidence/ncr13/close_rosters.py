"""One-shot administrative CAS closure using the existing ledger protocol."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
R=Path(__file__).resolve().parents[4];D=Path(__file__).resolve().parent;O=D/'checkpoint'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,raw):
    tmp=p.with_name(p.name+'.ncr13-close.tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
def save(p,v):
    prior=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in prior:raw=raw.replace(b'\n',b'\r\n')
    write(p,(b'\xef\xbb\xbf' if prior.startswith(b'\xef\xbb\xbf') else b'')+raw)

ctl=read(D/'CONTROL.json')
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(lp),sha(rp)]
assert before==[ctl['ledger_before_sha256'],ctl['retention_before_sha256']],'Concurrent ledger change'
j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==903 and cl['owned_seconds_remaining']==1079.02 and cl['new_output_bytes_remaining']==4064770081
assert j['candidate_attempts_used']==15 and cl['comparison_layouts_used_cumulative']==180 and al['comparison_layouts_cumulative_ceiling']==140
tests=read(D/'tests_r2/out/TESTS.json');failed=read(D/'tests_r1/out/TESTS.json');probe=read(D/'supervisor_probe_r1/out/PROBE.json')
assert not tests['passed'] and tests['tests_run']==394 and tests['skipped']==[] and len(tests['failures'])==1
assert tests['failures'][0][0]==failed['failures'][0][0] and tests['errors']==[]
assert not failed['passed'] and len(failed['failures'])==1 and failed['skipped']==[] and probe['passed']
assert read(D/'verify_r1/out/VERIFY.json')['passed']
for item in tests['test_sources']:assert sha(R/'ChatGPT/world_model'/item['path'])==item['sha256']
renders=[read(p) for p in sorted((D/'plates_r1/out').glob('*/RENDER.json'))]
assert len(renders)==11 and len(list(D.rglob('*.png')))==11
for r in renders:assert sha(R/r['image_path'])==r['image_sha256'] and sha(R/r['catalogue_path'])==r['catalogue_sha256']
owners=[]
for p in sorted(D.glob('*_owner.result.json')):
    value=read(p);assert value['accounting']['active_processes']==0
    assert not any(old.get('result')==str(p) for old in j['owners'])
    assert value['exit_code']==(1 if p.name in ('tests_r1_owner.result.json','tests_r2_owner.result.json') else 0)
    owners.append(dict(result=str(p),seconds=value['elapsed_seconds'],state=value['state'],exit_code=value['exit_code'],active_processes=0,
      peak_memory_bytes=value['accounting']['reported_peak_job_memory_bytes'],source='codex_nine_class_rosters'))
assert len(owners)==10
owned=sum(x['seconds'] for x in owners);remaining=round(cl['owned_seconds_remaining']-owned,2);capacity=cl['new_output_bytes_remaining']
assert owned<=900 and remaining>=0
stamp=datetime.now(timezone.utc).isoformat();O.mkdir(exist_ok=False)
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
for job in ctl['jobs']:
    result=read(D/(job['id']+'_owner.result.json'));job['status']=result['state'];job['elapsed_seconds']=result['elapsed_seconds']
ctl.update(status='ROSTER_REVIEW_READY_PUBLICATION_HELD',closed_utc=stamp,owned_seconds_charged=owned,owned_seconds_remaining=remaining,
    layouts_saved=11,layouts_remaining=0,terrain_attempts_used=0,full_suite_passed=False,full_suite_retry_exhausted=True)
save(D/'CONTROL.json',ctl)
record=R/'ChatGPT/world_model/NINE_CLASS_ROSTERS_2026-11-13.md'
pointer=('**13 November - eleven roster pages prepared and inspected; batch decision pending.** '
 'Author: "proceed". Eleven accepted screening signatures feed 165 candidate entries, each bank proposing 7-8 preferred leads across at least three continents. '
 'Independent checks verify 29 retained grids, every complete coarse block and all 165 proposed geodesic study squares (about 2,499.996 km2 gross each). '
 'Eligible areas, exact cores, dated imagery and class measures remain open; no new bank is qualified. Shared-parent/provider concentration and cross-bank regional reuse are explicit. '
 'Maladeta zero-height fill, patchy Napf support, numeric coastal water and the Wide Bay sentinel record remain quality holds. '
 'All eleven scoped pages are saved and inspected, with no replacements: cumulative layouts 191 against the recorded 151 allowance, preserving the prior 40 historical overrun. Attempts stay 15/15. '
 'Only 138,160 bytes of world-locator geometry downloaded; no fine elevation acquisition or terrain generation. '
 'Both complete local runs discover 394 tests, zero skips, with the same controller-start assertion failure; the unchanged isolated test passes. No further retry or publication. '
 f'All ten owners closed and charged; {remaining:.2f} owned seconds remain. '
 'Stop at the batch roster decision before fine acquisition. Review: ChatGPT/world_model/evidence/ncr13/BATCH_REVIEW.md. Record: ChatGPT/world_model/NINE_CLASS_ROSTERS_2026-11-13.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(p,bom+pointer.encode()+nl*2+raw[len(bom):])
base=record.read_bytes()+('\n## Closed roster checkpoint\n\n'+pointer+'\n\n'
 'The three runner agents completed all eleven signature cards, then returned usage-limit errors. The integrator retained their work and completed catalogues/screens/pages without replacement runners. '
 'Provider and global discovery catalogues identify routes; many exact candidate windows remain hypotheses. No imagery, exact geological core mask or bank-specific numerical envelope is certified. '
 'The unavailable live reference register remains unchanged; the dated local snapshot and cited primary sources support this round.\n\n'
 'All 29 retained raster hashes and registration records match. Independent integral-image checks reproduce every complete coarse support mask and height mean within 0.002 m float32 tolerance. '
 'Geodesic radial-square checks and independent triangle-area sums verify all 165 study/context polygons. The 11 PNG hashes, dimensions, candidate counts, text bounds and inspected contents are retained. '
 'The new coarse screen uses the existing descriptor block helpers and house renderer; it does not modify production producers, source heights, masks or manifest v6.\n\n'
 'First full-suite failure, retained verbatim: `AssertionError: False is not true : Controller/child did not start`. The test waits four seconds for its owned controller/child readiness. '
 'All processes were closed; the same test passed alone without changing source or threshold, then the complete unchanged suite failed at the same assertion on the single bounded retry. '
 'A suite-context startup/scheduling or child-exit issue is possible; the root cause is not established because the fixture discarded its child stderr. '
 'The runbook retry stop is now reached. Both full reports contain 394 tests, 393 passing, one failure and zero skips. Local publication is held; no commit, push, PR or CI success is claimed. '
 'The next discriminating diagnostic must capture controller stderr, exit timing and retained fixture state at the unchanged four-second readiness gate before another full rerun is considered.\n\n'
 'Quality holds from visual/array review: Maladeta includes 1,352,229 exact zeros in high-relief context, Napf has 20.8% raw numeric coverage, and San Juan includes 2,111,247 exact zeros that may include water. '
 'No zero is automatically classified as water or missing. Future lineage/shore masks must settle those cases before ground-only measurements. '
 'D06 has no verified positive repeated-range panel; D13 and shore banks need independent water/land/core evidence. Preferred rosters are acquisition priorities, not completed banks.\n\n'
 'The [batch review index](evidence/ncr13/BATCH_REVIEW.md) links all pages and the 7-8 preferred leads per bank. Parent collapse reduces several rosters below seven; this is a diversity sensitivity, not a T6 invocation. '
 'The [regional reuse supplement](evidence/ncr13/CROSS_BANK_REUSE.json) corrects the catalogue summary label: 155 unique IDs are not 155 independently qualified regions. '
 'The existing house renderer contains an older 6-12 comment, preserved with its pinned historical code; no behavior or qualification law is inherited from that comment.\n').encode()
files={R/x for x in docs+['README.md']}|{record}|{p for p in D.rglob('*') if p.is_file()}
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)]
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';charge=size=0
wall=max(0,datetime.now(timezone.utc).timestamp()-(D/'CONTROL.json').stat().st_ctime)
summary=dict(written_utc=stamp,owned_seconds_charged=owned,remaining_seconds=remaining,owners_reconciled=len(owners),retained_failed_owners=2,
 tests=394,tests_passed=393,tests_failed=1,full_suite_passed=False,isolated_supervisor_test_passed=True,publication_held=True,skips=0,candidate_entries=165,unique_candidate_ids_not_qualified_regions=155,retained_grids_checked=29,bank_count=11,qualified_new_banks=0,
 new_layouts=11,cumulative_layouts=191,recorded_layout_ceiling=151,historical_overrun=40,new_terrain_attempts=0,screening_transfer_bytes=138160,
 full_lp_plate_held=True,fine_acquisition_released=False,production_manifest_unchanged=True,
 next='Batch author roster/footprint review; investigate the repeated full-suite controller-start failure with retained child diagnostics before publication. No automatic retry, fine acquisition or terrain.')
for _ in range(16):
    tail=(f'\nResources: **{owned:.9f} owned seconds charged; {remaining:.2f} seconds remain**. **{charge:,} newly inventoried output bytes; {capacity-charge:,} remain**. '
      'All failures are retained. Eleven exact layout permits are consumed, with no replacement or terrain allowance inferred. No additional resources are requested for the completed roster round.\n\n'
      f'Wall-clock authoring interval since the control file was created: {wall:.1f} seconds; earlier reading is not separately timed. '
      f'Files added or changed: {len(entries)+2} inventoried paths; file count is not a cap. '
      'Next pass condition: author selects rosters/footprints, followed by an exact source/use/area/diversity qualification plan within available resources. '
      'Until that decision, no fine-data acquisition or new terrain attempt is released.\n')
    write(record,base+tail.encode());row=next(x for x in entries if x['path']==record.relative_to(R).as_posix());row.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_payload_bytes=charge,remaining_output_bytes=capacity-charge)
    raw=(json.dumps(summary,indent=2)+'\n').encode();total=sum(x['bytes'] for x in entries)+len(raw)+size
    save(ip,dict(written_utc=stamp,files=entries+[dict(path=sp.relative_to(R).as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())],inventory_bytes=size,new_payload_bytes=total,active_owners_uncharged=[]))
    actual=ip.stat().st_size
    if actual==size and total==charge:break
    size=actual;charge=sum(x['bytes'] for x in entries)+len(raw)+actual
else:raise AssertionError('Inventory did not stabilize')
write(sp,raw);assert 0<charge<=500000000 and capacity>charge
j['owners'].extend(owners);j['new_owned_seconds']+=owned;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=owned;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+owned,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+owned,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-owned,2)
cl['comparison_layouts_used_cumulative']=191;cl['comparison_layouts_remaining']=0;al['comparison_layouts_cumulative_ceiling']=151
cl['layout_note']+=' | 13 Nov roster scope: eleven requested pages, eleven saved and inspected, no replacements. Cumulative191; allowance151; prior historical overrun40 remains unwaived.'
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['nine_class_rosters_20261113']=dict(record=str(record),checkpoint=str(sp),inventory=str(ip),review=str(D/'BATCH_REVIEW.md'),next=summary['next'])
j['qualification_round_20261110']['next']=summary['next'];j['status']='ROSTERS_REVIEW_READY_PUBLICATION_HELD_SUPERVISOR_START_FAILURE';fp['status']=j['status'];j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'];assert ret['new_payload_bytes_since_audit']+charge<50000000000
assert [sha(lp),sha(rp)]==before,'Concurrent shared-ledger change'
save(lp,j);ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp));save(rp,ret)
print(json.dumps(summary,indent=2))
