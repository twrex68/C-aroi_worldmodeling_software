"""Prepare the observed audit/review narrative; close_audit publishes it."""
from pathlib import Path
import json
D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
audit=read(D/'audit_r1/out/VERIFY.json');counts=read(D/'constraints_r1/out/CONSTRAINTS.json')
assert audit['passed'] and counts['passed'] and read(D/'VISUAL_REVIEW.json')['morphology_status']=='HELD'
current=audit['initial_comparison']['current'];previous=audit['initial_comparison']['previous']
initial=counts['phases']['initial'];southeast=initial['directions']['(1, 1)']['edges']/initial['interior_edges']
next_action=('Diagnose interval-flood forest choice on a minimal analytical fixture before another real attempt. '
    'The prepared 60-second/10MB pass fits existing resources and requests no terrain, layout or added allowance. '
    'Separate geometric path-choice imprint from necessary control/budget constraints; preserve authored controls, all physical limits and reference ranges. '
    'Production fixes require a regression and local full-suite plan; new terrain/layout would need their own allowance.')
pointer=('**14 November - retained inland arrays independently verified; morphology still held.** '
    'All 11,864,181 cells and 22 fields pass independent custody, 292,993 fixed controls, both strict drainage forests, raw routing, '
    '5,318 incoming/4,436 outgoing crossings and metric bounds; maximum cut 16.572220 m, no final raises. '
    'Initial mean bias falls from +19.375 to +3.565 m; final 1 km relief 20.298798 m now meets range. '
    'Median slope 1.019372 degrees and Hurst 0.371065 remain below unchanged ranges. One inspected diagnostic R117 layout shows repeated bands already in initialization and long diagonal paths. '
    'Initial witness edges are 78.19 percent near binding and 72.78 percent southeast, an association requiring a discriminating path-choice fixture. '
    'No terrain rerun, orphan promotion or fabricated producer report. The first renderer failed at import in the wrongly selected GIS environment; zero images verified, failed time retained, and the same approved layout ran in the previously successful project environment. '
    'Five owners closed, one retained failure. The 421-test zero-skip pass carries under 10,948 unchanged inputs/file set; no fresh suite or production edit. '
    '{remaining} processing seconds remain. Attempts 20/20; layouts 197/allowance 157 retain historical 40 overrun, none available. '
    'Next 60-second/10MB analytical diagnosis fits existing resources, no added allowance. Full LP and production publication remain held. '
    'Record: ChatGPT/world_model/RETAINED_INLAND_ARRAY_AUDIT_2026-11-14.md.')
table=['| Measure | Prior ft14 | Retained attempt 20 | Unchanged range | Result |','|---|---:|---:|---|---|']
prior=read(D.parent/'ft14/candidate_r1/out/REPORT.json')
for key,label in (('slope_p50_deg','Median slope, degrees'),('slope_p90_deg','90th slope, degrees'),('relief_1km_mw_m','1 km relief, m'),('structure_hurst','Hurst exponent')):
    row=audit['reference_ranges'][key];lo,hi=row['bounds']
    table.append(f"| {label} | {prior['reference_comparisons'][key]['value']:.6f} | {row['value']:.6f} | {lo:.6f} to {hi:.6f} | {'Inside' if row['inside'] else 'Outside'} |")
record='''# Retained inland array audit, 14 November 2026

Serves S1 on the shortest path to the 50 m Lishan/Palantine test plate.
Author: "Proceed." Continue the frozen il14 read-only plan using 90 existing
seconds and 50 MB, with its one unused approved diagnostic layout. No new
terrain attempt, resource credit, source acquisition or production-code change.

## Independent result

All 11,864,181 retained cells and 22 primitive fields pass. Every saved stage
preserves all 292,993 fixed cells, including the 308.0863342285156 m anchor.
Each strict-descent witness forest has 11,859,745 edges and terminates only at
the 4,436 declared ports. Independently recomputed raw receivers yield zero
interior sinks and zero unconnected cells. All 5,318 incoming and 4,436 outgoing
boundary crossings are exact. This proves local continuity through the two-cell
halo, not complete connection to the Palan Sea.

Every local initial-adjustment and cut interval is independently checked.
Maximum initial displacement is 30.131317 m; maximum cut is 16.572220 m; final
conditioning raises are zero. Both physical measurement masks agree cell for
cell. Each measured stage uses 11,280,288 complete slope stencils, 445,663
complete relief windows and 112,476,888 complete segment pairs. No population
is silently reduced. The unchanged referee definitions are evaluated directly
from the arrays, without calling the terrain constructor or producer descriptors.

The two retained names still identify the same payload. No producer REPORT.json
or journal commit exists. Missing selector/runtime metadata is explicitly listed
as unavailable. VERIFY.json is independent audit evidence, not reconstructed
producer state, publication recovery or permission to advance production.

## Improvement and remaining failure

'''+ '\n'.join(table)+f'''

Initial displacement mean falls from +{previous['mean_displacement_m']:.6f} m
to +{current['mean_displacement_m']:.6f} m. Demeaned variance rises from
{previous['demeaned_variance_m2']:.6f} to {current['demeaned_variance_m2']:.6f} m2,
while displacement RMS falls from {previous['rms_displacement_m']:.6f} to
{current['rms_displacement_m']:.6f} m. RMS includes bias and is not fine-detail
retention. Initial median slope rises from {previous['median_slope_deg']:.6f}
to {current['median_slope_deg']:.6f} degrees. Final requested cut volume retained
is {100*audit['realized_fraction_of_requested_cut_volume']:.4f} percent.

The single [diagnostic review](evidence/ia14/render_r2/out/REVIEW.png) is saved
and inspected. Repeated stepped/comb-like bands remain in initial and final
detail B; long parallel diagonal patterns remain in the cut overview and drainage
inset. Relief and slope improvements do not establish natural terrain organization.
Hurst is further below its lower reference bound than in ft14. Morphology remains
held, with two of four scalar comparisons outside the unchanged envelope.

The complete read-only constraint count finds {initial['near_binding_edges']:,}
of {initial['interior_edges']:,} initial interior witness edges ({100*initial['near_binding_fraction']:.4f}%)
within the sum of endpoint float32 ULPs of binding. Of those interior edges,
{initial['directions']['(1, 1)']['edges']:,} ({100*southeast:.4f}%) point southeast.
Among {initial['measurement_cells']:,} measurement cells, {initial['request_below_lower']:,}
requested initial heights lie below their closed forest lower bound and
{initial['request_above_upper']:,} above their upper bound. These are solver
constraint diagnostics, not a new geomorphology threshold or proof of causation.
The initial-stage visible bands and dense active constraints identify path
choice as the next hypothesis to discriminate, before another amplitude change
or real terrain attempt. The incidental selected forest is not authored geography.

## Retained startup failure and software evidence

The first renderer used the GIS interpreter, contrary to the successful ft14
launch record. It failed during locator import with:

`ModuleNotFoundError: No module named 'numba'`

The source, owner and traceback are retained and the 0.716626 seconds charged.
Inspection proves its output directory contains only FAILURE.txt, with no image
or RENDER.json. The unstarted layout claim was reconciled without any new credit;
the same renderer completed the one approved layout in the existing project
environment. No install, second image, replacement layout or terrain retry.

All five owners are closed. The local 421-test zero-skip pass carries only under
all 10,948 unchanged input identities and the complete file set. No fresh suite
or Linux run is claimed. Audit checks and renderer execution are separate saved
evidence. Source-bank, novelty, marine/final shoreline and full LP holds remain.
Implemented software, tested contracts, physical array validation and author
acceptance remain distinct: this pass establishes the physical array checks,
and neither morphology nor completed production is accepted.

## Next action

{next_action}

The [prepared plan](evidence/ia14/NEXT_STEP.json) names its hypothesis, existing
fixtures and pass/fail condition. Its symmetry/path checks differ from the
previous rejected reversed height-selection traversal. It does not authorize
another real constructor, wider cuts or altered authored controls. Any future
publication must budget both temporary logical names while retaining unique
payload accounting. Preserved arrays remain useful for diagnosis; promoting
this uncommitted record would not fix its morphology and is deferred.
'''
content=dict(pointer=pointer,record=record,next=next_action,
    readme_old='The unused review layout and a bounded read-only diagnostic pass can inspect these retained arrays without generating terrain again.',
    readme_new='The [completed retained-array audit](ChatGPT/world_model/RETAINED_INLAND_ARRAY_AUDIT_2026-11-14.md) now independently verifies every cell, control, drainage path and physical bound without regenerating terrain. Its single diagnostic review still shows stepped bands and diagonal paths. Initial bias is reduced and final relief meets range, but median slope and Hurst remain outside; morphology and production publication remain held. A bounded analytical path-choice diagnosis is prepared before another real attempt.',
    attestation_old='Current evidence: [14 November il14 carried local pass](20261114_il14_local.json),421 tests with zero skips under all10948 unchanged identities and the complete input set. No production edit or fresh suite. The approved attempt stopped during hard-link publication; its intact orphan payload is not a checkpoint or verified terrain. Prior ib14/ft14/fu14/fm14 records remain unchanged.',
    attestation_new='Current evidence: [14 November ia14 carried local pass](20261114_ia14_local.json), 421 tests with zero skips under all 10,948 unchanged identities and complete input set. No production edit or fresh suite. Independent readback verifies the retained arrays and one diagnostic review is inspected; morphology and production publication remain held. The import-only renderer failure and zero-image reconciliation are retained. Prior il14/ib14/ft14/fu14/fm14 records remain unchanged.')
out=D/'CLOSE_CONTENT.json';assert not out.exists();out.write_text(json.dumps(content,indent=2)+'\n',encoding='utf-8')
print('Observed audit and visual review narrative prepared.')
