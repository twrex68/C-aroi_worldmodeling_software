"""Record the approved channel, local join proposal and preservation receipts."""
import json
import hashlib
import re
from pathlib import Path
R=Path(__file__).resolve().parents[3];W=R/'ChatGPT/world_model';P=W/'profiles';E=W/'evidence'


def read(p):return json.loads(p.read_bytes().decode('utf-8'))
def ref(p):return dict(path=p.relative_to(R).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size)
def append(p,s):p.write_bytes(p.read_bytes()+s.encode('utf-8'))


v=read(P/'carrand_system_contract_v53.json')
v['supersedes']=ref(P/'carrand_system_contract_v53.json')
review=read(E/'carrand_estuary_transition_v4.work/CARRAND_ESTUARY_TRANSITION_v4.json')
verification=read(E/'carrand_estuary_transition_verified_v1.work/worker.json')
assert review['passed'] and verification['passed']
v['status']='Estuary channel v3 is approved. Local Falls-to-estuary bed connection v4 passes independent preservation/locality checks and awaits author review. All retained assets reverified; full terrain and hydrology remain unfinished.'
v['data_retention']['previous_audit']=v['data_retention']['audit']
v['data_retention']['audit']=ref(E/'carrand_data_preservation_v2.json')
v['estuary_bed_design']['local_transition_proposal']=dict(control=ref(E/'carrand_estuary_transition_v4.work/CARRAND_ESTUARY_TRANSITION_v4.json'),verification=ref(E/'carrand_estuary_transition_verified_v1.json'),approved=False,measurements=review['measurements'],scope=review['scope'])
v['pending_visual_decision']=dict(id='carrand_estuary_transition_v1',status='awaiting_author_review',control=v['estuary_bed_design']['local_transition_proposal']['control'],plate=review['plate'],question=review['question'],reason='New local joining-bed treatment changes 282 estuary samples and fills 93 previously unsupplied estuary samples. The main channel design remains approved; this is its local physical join.')
v['blockers'][8]='Main estuary channel concept approved; local graded connection v4 awaits author review. Five higher-water edge samples remain unsupported and must be fitted from their own 250/400 m upstream references. Fine interfaces, tidal tailwater and hydraulics remain.'
v['next_work']=[
    'Pause for the local joining-bed plate v4. Bind the reply without reopening the already approved estuary channel, Falls, islands or Saral grading.',
    'After acceptance, consume the joined bed with exact fine Falls/island precedence and native coast classification; prove subcell joins. Fit the five upstream edge samples from their own upstream datum, never from mean sea.',
    'Before another long growth run, install and verify an opt-in immutable checkpoint successor. D46 historical rolling latest states remain preserved at their existing paths.',
    'Compare all retained asset bytes against preservation catalogue v2 before the next delivery. Keep failures and prior generations.',
    *v['next_work'][2:]
]
with (P/'carrand_system_contract_v54.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
url='C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/'
para=f'**Current Saral integration:** The estuary channel design v3 is author approved. [Contract v54](<{url}profiles/carrand_system_contract_v54.json>) presents the [local joining-bed plate v4](<{url}evidence/carrand_estuary_transition_v4.work/CARRAND_ESTUARY_TRANSITION_REVIEW_v4.png>) for review: 93 estuary samples filled, 282 locally graded, all 5,572 sampled accepted Falls beds fixed. Seventeen independent checks pass. The [new preservation catalogue](<{url}evidence/carrand_data_preservation_v2.json>) verifies all 401 saved array/checkpoint/image assets, including unchanged prior generations and retained failed attempts. Five higher-water edge samples remain separate. Pause at this local bed-design decision; fine joins, full terrain stages and hydrology remain unfinished.'
retention=f'**Data preservation:** Keep all original inputs and versioned generated arrays, checkpoints, failed/superseded attempts and source/configuration provenance. [Retention policy v1](<{url}profiles/carrand_data_retention_v1.json>) and [integrity catalogue v2](<{url}evidence/carrand_data_preservation_v2.json>) govern continuation. Verify prior saved bytes before each delivery. Arrays are managed local assets outside Git; this is preservation and integrity verification, not a verified independent backup.'
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    path=W/name;text=path.read_bytes().decode('utf-8')
    text,k=re.subn(r'\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:para,text,count=1);assert k==1
    if name in ('README.md','HANDOFF_CARRAND_PILOT.md'):
        text,k=re.subn(r'\*\*Data preservation:\*\*[^\r\n]*',lambda _:retention,text,count=1);assert k==1
    path.write_bytes(text.encode('utf-8'))
append(W/'SARAL_INTEGRATION_AUDIT_2026-10-11.md','''

## SI-73: measured estuary interface and missing-support classification

The first join diagnostic finds nineteen adjacent 1 km fixed-Falls/new-estuary sample pairs, with bed changes ranging from -1.424 to +9.395 m. Their fixed water surfaces are 0–0.0212 m. It also finds 98 water samples without supplied bed values. The initial description of those 98 as one terminal gap was too broad: later connected-component inspection separates four groups. Four southern samples adjoin 399.57–399.92 m water; one adjoins 250.16–250.34 m water; a 73-sample eastern strip adjoins 0.00387–0.22540 m terminal water and the approved estuary; a twenty-sample northern shore fragment adjoins the estuary only. The first five require their own upstream treatment, not sea-level bed inference.

## SI-74: retained transition failures and corrections

Transition v1 incorrectly included every unsupplied wet fragment in the terminal join. Its below-sea gate failed, exposing the 250/400 m upstream references. Its arrays, failed receipt and diagnostic plate are retained and were not presented as accepted geography. V2 restricted missing components to fixed surfaces within 0.05 m of sea, which was too strict for the actual 0.2254 m flowing reference. Its statistics then attempted a minimum on an empty selection and stopped with a normal Python error after writing its partial array. That evidence is retained. V3 handles the empty selection and passes the preservation checks, but leaves all 98 unsupplied cells separate; it is superseded as an incomplete joining treatment.

V4 uses a one-metre classification band to distinguish the measured terminal reference from 250/400 m water and admits the estuary-only northern fragment. This is an implementation classifier, not a new hydraulic ruling or tailwater limit. It fills 93 samples and leaves the five upstream ones unsupported. The gap is interpolated with surrounding bed values held, then a five-kilometre cardinal water-path band grades into the fixed Falls beds. Donor paths cannot cross dry land or islands. The 1 km lattice and cardinal metric are coarse design support; no fine physical bank or smooth subcell interface is claimed. No automated retry, native fault, resource escalation, deletion or source-array overwrite occurred. Read-only filename misses were corrected through file inventory.

## SI-75: local transition candidate and independent saved-payload checks

The v4 joining candidate changes 282 approved-estuary samples locally; 24,468 remain exact. Local bed changes range from -12.7058 to +1.2759 m, with median -3.3412 m. All 5,572 sampled accepted Falls beds and their water values remain exact, all sampled island land stays dry, and the wet/coast mask is unchanged. The largest of the original nineteen adjacent join steps falls from 9.3952 to 0.9771 m. Ninety-three formerly unsupplied estuary cells receive a bed; five upstream samples stay unsupported. These are sample counts on the 1 km concept grid, not a precisely integrated area.

Seventeen independent checks reopen the saved float64 payload and verify exact held values, the unchanged exterior channel, original wet/coast mask, excluded island/dry cells, submerged candidate beds, correct support counts, every donor's contiguous water path, bounded changes and no blend overshoot. The final v4 plate was visually inspected. The earlier v3 plate's footer overlap was corrected in the fresh v4 render. A coarser design join is now reviewable; direct fine-reader composition, native coastline queries, exact subcell continuity and tidal hydrology are still required.

## SI-76: preservation recheck and local design pause

Preservation catalogue v2 compares against v1 and confirms that every one of the earlier 393 assets still exists with identical bytes. It now inventories 401 assets: 272 NPY/NPZ containers, 63 checkpoint blobs and 66 plates, totaling 176,691,939 bytes. All 400 assets with an existing hash binding match; the partial v2 transition array receives its first catalogue hash. Both original inputs are unchanged. All superseded/failed attempts remain in their generation directories. This proves local file integrity in the stated scope, not an independent backup or a fresh verification of older world archives.

Contract v54 retains the main channel approval and queues only the new short joining-bed treatment under the author's standing plate-review instruction. After the reply, bind that decision and carry the accepted bed through the actual consumer with fine island/shore priority; then address the five upstream support gaps, local seal migration, remaining source/component fits, full terrain stages, tailwater/catchments/forcing and hydraulic ledgers. Before further long growth, replace D46's rolling checkpoint writer with an independently verified immutable-history successor; the saved historical runs remain untouched.
''')
append(R/'AUTHOR_DECISIONS_2026-10-10_WORLD_MODEL.md',f'\n\n## Estuary local bed connection queued, 11 October 2026\n\nThe main channel approval remains in force. [Contract v54](<{url}profiles/carrand_system_contract_v54.json>) queues [the local joining-bed plate v4](<{url}evidence/carrand_estuary_transition_v4.work/CARRAND_ESTUARY_TRANSITION_REVIEW_v4.png>): fill the terminal estuary support gap and grade the short bed connection while holding accepted Falls/island geometry. No approval of this new local treatment is inferred. Audit SI-73–76 records the datum-scope finding, retained failures, correction and independent checks. The second preservation catalogue confirms all earlier saved assets unchanged. Pause at the new plate; full terrain and hydrology remain unfinished.\n')
print('Contract v54 and audit SI-73–76 saved; main channel approved, local joining-bed review pending.')
