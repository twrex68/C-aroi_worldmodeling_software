"""Metadata-only exact custody and packet-span record for human-read shell030-049."""
import collections
import hashlib
import json
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
INDEX=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/shellcapture_r1/out/CEAROI_PHYS_LOG_shell-source-reading-index_v1.json')
INDEX_SHA='f4b065354d37fe45a383058bac51e944fbbdb7d48a261ed19fc2bec06d067a86'
def sha(b): return hashlib.sha256(b).hexdigest()
NOTES={
'wr74':'Continuation records held Westland feasibility and zero proposed landscape area; original baseline is root-read, not new bank admission.',
'ng70':'Original coordinates, all native polygon holes and complete source-works GML counts are receipt requirements; companion-only zero proposed landscape area.',
'eu53':'Round-local closure checks two independent evidence receipts, source snapshots, owner/output/memory caps and zero attempts/layouts; failure count based only on state can miss a nonzero worker exit.',
'vg63':'Original normalized IDs/full geometry, zero eligible conflicts and zero proposed area are asserted receipt statuses, not admission.',
'la33':'Mutex and rehydration coordinate numbered bounded carve slices; existing verified census short-circuits, then completeness is delegated to external verifier. No morphology proof in the shell.',
'va63':'One integrator member can be proposed while admitted members stay zero; proposal and accepted bank are explicitly distinct.',
'lc34':'Resume loop waits on production, then retries held repairs; VERIFIED or any v3 or v2 MORPHOLOGY_HELD can remove an outstanding item. Version/held labels do not prove morphology accepted. Final 586-count verification remains external.',
'a3us56':'Pins native geometry, relative proof, imagery and source-works receipts across three companion rounds; literal retargeting does not independently prove receipt contents.',
'wx76':'Preflight identity/status and exact frame/mask/coarse pins, owner affinity and source limits; world binding false and zero terrain/member credit stay explicit.',
'sm76':'Specializes preflight to primary feasibility hold, root admission false, candidate identity and frame-assessment pins.',
'tk53':'Restricts broad A2 area rule and hashes input bank receipts, but verified and proposed areas remain separate.',
'ab53':'Close checks aggregate/organization/selector receipt states and owners; claimed admitted labels come from inputs. Launcher binds own round, exact worker prefix, fresh immutable copy, positive caps, gate and four-CPU owned child.',
'he56':'Two-region proposal/native-ground full-geometry readbacks are pinned alongside local owner limits; no global admission follows.',
'tw56g':'Pins full geometry and exact lost/corrected area counts with zero misses/conflicts and prior checkpoint. These are source-only qualification assertions.',
'nf70':'Napf physical ceiling and minimum-area hold retain zero proposed area.',
'ar61':'Both original Arctic landscapes remain held, zero qualifiers, paired geometry/native receipts, null qualified area.',
'ar25':'Original owned launcher checks scope, gate, active owners, zero attempts/layouts, output/wall/memory upper limits, one thread per library and four CPUs. It hashes worker but does not copy an immutable worker snapshot in this baseline.',
'mx67':'Same Minnesota landscape original937.8275 held area preserved; companion extension must not be counted as a new independent landscape.',
'sc75':'Evidence close hashes retained files and result receipts with zero attempt/layout fields; those zero fields are literals rather than control assertions. No worker-snapshot/applied-cap verification in this family; checkpoint is additional to preclose inventory.',
'bd82':'Physical path is bd82 but literal roundNames/output is ty77 Upper Reese, illustrating that directory name alone does not establish semantic scope.',
'ml60':'Minimum-area/signature hold, zero qualifiers, original geometry conflicts zero, owner source limits and retained failures including nonzero exit.',
'xr27':'Launcher adds exact locator allowlist and immutable worker Copy-Item to ar25 mechanics.',
'lpbd58':'Metadata-only closure checks430 registry rows, no exact D115 treatment for A4/A5,11bins264islands32plateau selection and34report rows with pinned HEAD/registry; zero acquired regions and bank admission.',
'tw56':'Required receipt statuses pinned over companion/local closes; publication is individual local checkpoints, not an atomic globally admitted set.',
'fo59':'Geometry/numeric event-complete FID/rings receipts and two proposed regions; three-round scope, four CPU affinity and explicit proposed area.',
'bn26':'Only rendering/geometry workers and one layout allowed; layout started is written before rendering child launch.',
'as57':'Three proposed regions and independent wet/works full-geometry receipt status, inherited local close checks.',
'ch54':'Arthur/Pyrenees distinct readback statuses and separate areas; sums are proposal bookkeeping.',
'dl59':'Minimum-area hold, zero source-works conflict and zero proposed area over two companions.',
'fl61':'Minimum-area/signature hold, zero original wet/works conflicts over three rounds; independently reported area is not automatic admission.',
'ls34':'Requires CEAROI_ROOT and resumable plain carve/verify allowlist, limits layouts and disables PROJ network; verifier uses GIS interpreter.',
'nv30':'Requires CEAROI_ROOT and navigation six-worker scope allowlist, retaining zero diagnostic attempts/layouts.',
'fo38':'Restricted LP-F2 o893 build/verify launcher copies both worker and coast_form.py for build.',
'fm39':'Restricted assemble/arcmap scope, differentiated output bounds and ArcGIS interpreter selection.',
'fd41':'Fjord branch/readback only; launcher changes its own affinity to 0xF00 when available, requires CEAROI_ROOT, retains inherited owned-child limits.',
'fd42':'Retargets fd41 branch/readback scope only, plus final blank line; no new terrain algorithm.',
'mr27':'Mega-river allowlist binds check_bindings, verify_network, fit_rift, check_divides and check_meanders; this launcher does not establish their numerical outputs.',
'ec35':'Eastern join build/verify/qualification allowlist and GIS interpreter for verify/edge workers.',
'pr27':'P9 registry export/check with separate readback declaration for check.',
'nf27':'Restricted build/shores/check/joins/joincheck scope.',
'a5mj58':'Closes seven source-only companion rounds, exact required source/optical/cover/historical/parcel receipts, zero world/attempt/layout/bank credit, source snapshots and caps; all failures retained. Inventory excludes subsequently written checkpoints; no global retention publication.',
'ra27':'D115 register/check scope with a separate readback declaration.',
'pc27':'D110 binding/navigation allowlist spans blends/navigation/current_table/entry/raster/steep review.',
'wr35':'Signed central Saral canyon survey/fixtures/build/export/verify/census scope; signature claim is not validated by launcher itself.',
'fp29':'Whole LP fjord network controls probe/build/check/preview/banks allowlist.',
'fv30':'Review scout/build/check/map scope; first map sets layouts_started and every child uses GIS interpreter.',
'ew36':'24/74 authored waterway survey/build/verify/install scope; inherits GIS verifier interpreter.',
'ra34':'Only beginning context of delta read in049; remaining literal delta belongs to packet050. No whole-source credit.'}
CLOSE_FAMILY={'gs79':'Gediz/Shanxi holds','ha63':'Hamersley hold','lk80':'Kenya proposal','db65':'D08/C1 seven admitted input claims','fb61':'D02 front seven input claims','wf62':'Westfjords four rounds','bm78':'Menderes hold','ap67':'Apennine five rounds','ft60':'Taiwan front four rounds','fn59':'older structural six rounds','ry66':'Ruby Valley five rounds','bq81':'Blue Hill D16 four rounds','dr64':'Drakensberg height hold','a5us58':'Big Hole proposal and South Park hold','st68':'Steens/Alvord four rounds','dv75':'Death Valley five rounds'}
def main(a):
 assert declared.record()['declaration']['no_world_region']
 raw=INDEX.read_bytes(); assert sha(raw)==INDEX_SHA
 j=json.loads(raw); assert not j['errors'] and j['identities']==401 and len(j['packets'])==70
 selected=set(range(30,50)); hs={h for n,p in enumerate(j['packets']) if n in selected for h in p['sources']}
 rows=[]; packets=[]; errors=[]
 for n,p in enumerate(j['packets']):
  if n not in selected: continue
  b=Path(p['path']).read_bytes(); assert sha(b)==p['sha256']
  packets.append(dict(index=n,path=p['path'],sha256=sha(b),bytes=len(b),sources=p['sources'],semantic_review='ALL_LITERAL_PACKET_LINES_READ'))
 for r in j['records']:
  h=r['sha256']
  if h not in hs: continue
  b=Path(r['retained_original']).read_bytes(); assert sha(b)==h and len(b)==r['bytes']
  spans=[n for n,p in enumerate(j['packets']) if h in p['sources']]
  norm=r['path'].replace('\\','/'); parts=norm.split('/'); role=parts[-2]
  note=NOTES.get(role)
  if role in CLOSE_FAMILY: note='Complete literal close_evidence delta retargets sc75 mechanics to '+CLOSE_FAMILY[role]+'. Caption/status strings are input claims; no additional numerical operator or automatic admission is established.'
  if h.startswith('375dd62c8ce8'): note='Full legacy M sequential shell driver runs37-tile plans and conditionally reuses archived KG/KE/KT tile NPZ files. No set -e or propagated step failure, unconditional END/ALL DONE markers, existence-only skips and no hash verification make log completion insufficient evidence of successful numerical runs; external run_stageD.sh semantics not expanded.'
  if note is None: note='Complete literal launcher delta read: retargets exact round and worker allowlist, with any shown declaration/interpreter/cap/layout amendments. Inherited owned-child mechanics and target numerical bodies remain separate evidence; literal changes retained in packet custody.'
  fresh=[]
  for key in ('captured_from','path'):
   p=Path(r[key])
   try:
    q=p.read_bytes(); fresh.append(dict(path=str(p),sha256=sha(q),bytes=len(q),matches=sha(q)==h and len(q)==r['bytes']))
   except OSError as e: fresh.append(dict(path=str(p),error=str(e),matches=False))
  rows.append(dict(sha256=h,path=r['path'],bytes=r['bytes'],aliases=r['aliases'],retained_original=r['retained_original'],mode=r['mode'],baseline_sha256=r['baseline_sha256'],all_source_packet_spans=spans,read_packet_spans=[n for n in spans if n in selected],external_packet_spans=[n for n in spans if n not in selected],literal_source_span_complete_within_assignment=all(n in selected for n in spans),semantic_review='PACKET_SPAN_LITERAL_LINES_READ_TEAM_RECONCILIATION_PENDING',semantic_note=note,fresh_alias_checks=fresh))
 assert len(rows)==117
 result=dict(scope='PARENT_ASSIGNED_SHELL_PACKETS030_049_ONLY',index=str(INDEX),index_sha256=INDEX_SHA,packet_count=20,intersecting_source_hashes=len(rows),intersecting_source_bytes=sum(r['bytes'] for r in rows),records=rows,packets=packets,errors=errors,source_promotions=0,target_imports=0,target_executions=0,world_cells_read=0,currentness_or_acceptance_inferred=False,team_baseline_and_boundary_reconciliation_required=True)
 dest=a.out/'CEAROI_PHYS_LOG_shell-data-span-coverage_v1.json';dest.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(dict(packet_count=20,intersecting_sources=len(rows),source_bytes=result['intersecting_source_bytes'],partial=[dict(sha256=r['sha256'],all_spans=r['all_source_packet_spans'],external_spans=r['external_packet_spans']) for r in rows if r['external_packet_spans']],states=dict(collections.Counter(r['mode'] for r in rows)),errors=errors,map_sha256=sha(dest.read_bytes()))),flush=True)
if __name__=='__main__': dispatch(main)
