"""Publish the author correction to existing instructions and audit prompt.
REUSE CHECK: existing v2 audit and dated instruction pointers; preserve v2
and historical records while replacing the current generator-bank contract.
"""
from pathlib import Path
R = Path(__file__).resolve().parents[4]
record = 'ChatGPT/world_model/DISTRICT_REFERENCE_GOALS_2026-11-12.md'
pointer = ('**12 November author correction - district carvers, not Earth-terrain mosaics.** '
    'The 7,774 km2 area and single-use coverage gate belong to the fitting/reproduction test for erosion, carving, stitching, smoothing and preservation. '
    'Current collection serves district/subdistrict carvers that generate new terrain types without exact copy/paste mosaics. '
    'EACH bank needs 7-15 distinct regional examples, EACH 1,000-5,000 km2, at least 10,000 km2 total and at least three continents where possible. '
    'Prefer more high-quality examples within the band; do not weaken quality to meet totals. Samples must show complexity and neighboring-terrain transitions. '
    'Record genuine continental feasibility limitations. Source area does not cap generated area. Existing smaller evidence, masks and tests remain preserved, '
    'but their old acceptance does not certify these new sample requirements. Stop treating the A1 rigid-placement deficit as a generator-collection blocker. '
    'This supersedes earlier per-composition-unit bank sizing for generation. Full author wording and implementation: '+record+'. '
    'No new acquisition, footprint, terrain or resource increase is inferred from this policy-record update.')
paths=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md',
    'CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md',
    'ChatGPT/world_model/LP_PRODUCTION_INTEGRATION_PLAN_2026-11-07.md',
    'ChatGPT/world_model/TERRAIN_CATEGORY_SPLITS_2026-11-09.md',
    'ChatGPT/world_model/TERRAIN_REFERENCE_ASSEMBLY_BRIEF_2026-11-09.md',
    'consulting - claude/proposed_prompts/CEAROI_OPERATING_LAW.md']
for rel in paths:
    p=R/rel; raw=p.read_bytes(); assert pointer.encode() not in raw
    bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
    nl=b'\r\n' if b'\r\n' in raw else b'\n'
    p.write_bytes(bom+pointer.encode()+nl*2+raw[len(bom):])
folder=R/'consulting - claude/proposed_prompts'
src=folder/'CEAROI_RECURRING_TERRAIN_AUDIT_PROMPT_v2.md'
text=src.read_text(encoding='utf-8')
text=text.replace('**Version 2, updated 2026-11-12 against README.md and the current author decisions.',
    '**Version 3, updated 2026-11-12 against README.md and the author\'s district-carver clarification.')
text=text.replace('Version 1 remains historical.', 'Versions 1 and 2 remain historical. The 12 November correction supersedes v2\'s use of fitting-test coverage as a generator-bank gate.')
replacements={
 'Earthdata is a requestable source of bounded regional products,': 'Earthdata is a requestable source of bounded regional products, not a claim that a global raster was downloaded. Other providers may be proposed when they meet the 50 m-or-finer effective-detail and qualification requirements. Prioritize collection gaps against the current per-example size, bank count/area, geographic variety, quality and landscape-context targets within authorized scope and resource limits. Do not acquire more merely to fill the historical 7,774 km2 fitting basin with Earth patches. Prefer reuse and bounded requests that supply adequate representative landscapes and transitions. Distinguish GEDI calibration observations from wall-to-wall terrain grids; product coverage and quality must be verified for the particular request.',
 '2. **Immediate demonstrable milestone:**': '2. **Immediate demonstrable milestone:** collect and qualify representative landscapes for district/subdistrict carvers, then demonstrate newly generated **50 m Lishan/Palantine terrain** informed by their complexity, landform organization and transitions. Earth-terrain reproduction and joining remain separate tests of erosion, carving, stitching, smoothing and preservation. The old 7,774 km2 target is a fitting-test planning estimate, not a generator-bank size or source-area consumption requirement. A source-patch arrangement does not itself demonstrate this generator.',
 'The immediate sequence is:': 'The immediate sequence is: qualified representative district/subdistrict banks -> measured morphology, neighboring-terrain relations and process characterization -> demonstrated consumption by district carvers -> new 50 m landforms under authored geography -> reviewable generated test plate -> scientific/visual checks -> hydrology/climate and iterative refinement. Preserve applicable source and terrain review, but do not require an Earth-patch mosaic or sufficient donor area to cover the target basin.',
 'Each applicable **district category': 'Each applicable **district and subdistrict** requires **7-15 distinct, geographically varied, qualified Earth examples**. Each sample is **1,000-5,000 km2** and each set totals **at least 10,000 km2**, with **at least three continents where possible**. Seven minimum-size samples total only 7,000 km2 and fail the bank-area target. Favor more suitable examples within 7-15 without lowering quality. Samples must show complexity and transitions to neighboring terrain. Verify measured qualified support separately from download rectangles, missing cells and ancillary context. Test count, area and identity boundaries. Provider tiles, overlapping crops and repeat processing do not create independent regional examples. A larger download may supply a selected landscape, not arbitrary extra examples. Preserve proposed taxonomy separately from approved banks; raw material in 23 banks is not qualified completion.',
 'Track overlap, repeated donors': 'Track overlap, geographic independence, processing lineage and repeated landforms. Evaluate banks against the sample/count/total-area/continent targets, not the size of a generated unit. Record evidence if three continents are infeasible because of terrain occurrence or suitable data; incomplete searching does not waive the target. District carvers must generate new landforms, with explicit novelty and regional-repetition checks. The historical single-use source-placement budget applies to its fitting test, not to how much terrain a bank may inform. Report quality and provider concentration without treating provider diversity as a substitute for geographic diversity.',
 'At the 12 November checkpoint in': 'The active 12 November correction is in `ChatGPT/world_model/DISTRICT_REFERENCE_GOALS_2026-11-12.md`. Historical A1 fitting masks total 8,133.145625 km2 across eight logical examples, USGS 83.252490 percent. Only four individual masks reach 1,000 km2, all North America. They still need review for the new landscape-complexity and transition contract. Eleven registered groups remain eight examples. The other 22 approved banks contain raw material. Reassess sample area, qualification and continental spread rather than crediting old mask acceptance as new bank completion.',
 'The v129 successor addresses': 'The v129 sampler and its rigid single-use capacity proof remain engineering evidence for Earth-terrain reproduction. They are not a demonstrated district generator and their area shortage is not a collection blocker. Verify the current readiness report, source inventory and selected generation consumer at each audit. The new bank policy does not waive authored geography, scientific fidelity, novelty, process calibration or downstream feedback checks.',
 '**Selected runner/profile ->': '**Selected generation runner/profile -> registered authored controls -> qualified representative district/subdistrict banks -> measured morphology/process/transition information -> district carvers producing new terrain -> reviewed test plate -> saved elevation and independent readback -> hydrology/climate -> versioned refinement -> dependent products recomputed -> morphology and novelty checks -> accepted GIS/globe/build release and later local refinement.**',
 'The immediate critical path is': 'The immediate critical path is **representative district banks and a demonstrated example-informed carver producing new 50 m LP terrain**. Separate Earth-reproduction, fitting and joining tests from the generator milestone. Show the actual consumption of example information, authored geography, natural neighbors, scientific fidelity and novelty. Then demonstrate hydrology/climate feedback on the generated unit and extend toward the wider release. Target-area donor coverage and an Earth-patch mosaic are not prerequisites for this corrected goal.',
 '- Example counts outside 7-15': '- Banks outside 7-15 distinct regional examples, examples outside 1,000-5,000 km2, total qualified support below 10,000 km2, or fewer than three continents without evidence of infeasibility. Renamed frames and crops are not independent examples.',
 '- Repeated physical source area hidden': '- Exact copy/paste Earth mosaics, recognizable copied landforms, geographic duplication disguised by renamed sources, or gaps in generated target coverage. Do not conflate generative coverage with source-area consumption.',
 'For each applicable author requirement, record:': 'For each applicable author requirement, record its source, code and saved evidence, previous/current status, change during the window, PASS / PARTIAL / FAIL / UNTESTED and remaining acceptance condition. Include 50 m/finer resolution, 7-15 examples per district/subdistrict, 1,000-5,000 km2 per sample, at least 10,000 km2 per bank, three continents where possible, quality before count, complexity/transition context, actual carver consumption, novelty, natural adjacency, authored features, feedback/invalidation and GIS/globe outputs. Keep fitting-test results separate from generated-terrain validation.',
 '- Creating new reference banks before': '- Creating speculative reference banks outside the authorized district/subdistrict scope without a defined consumer. The explicitly authorized 7-15-example collection remains on-path even before every carver is implemented.'}
for prefix,replacement in replacements.items():
    matches=[line for line in text.splitlines() if line.startswith(prefix)]
    assert len(matches)==1, (prefix,len(matches))
    text=text.replace(matches[0],replacement)
text=text.replace('Each affected district category requires 7-15 qualified examples before its production use;',
    'Each affected district/subdistrict bank must meet the current count, sample-area, total-area, geographic and quality requirements before production use;')
text=text.replace('Every production-used district category requires its own 7-15 qualified examples;',
    'Every production-used district/subdistrict requires its own bank meeting the current 7-15, 1,000-5,000 km2 per sample, 10,000 km2 total and three-continents-where-possible requirements;')
text=text.replace('partial coverage is not a successful complete run.**','partial coverage is not a successful complete run.')
text=text.replace('| Immediate-proof distance | Is the actual 50 m LP arrangement or saved test terrain closer, with complete support and the right approval gates? |',
    '| Immediate-proof distance | Are representative district banks and newly generated 50 m LP terrain closer, with actual carver consumption, morphology/novelty evidence and applicable review? |')
text=text.replace('**Qualified district examples -> approved source masks and demonstrably usable coverage -> reviewed arrangement -> actual adapted shaping influence -> saved 50 m terrain -> physically matched evaluation -> preserved authored geography/hydrology. Subsequent feedback proof adds parent-bound hydrology/climate -> terrain refinement -> verified recomputation of affected outputs.**',
    '**Qualified representative district examples -> measured landform/process/transition information -> district carver consuming that information -> new saved 50 m terrain -> physically matched morphology and novelty evaluation -> preserved authored geography/hydrology. Subsequent feedback proof adds parent-bound hydrology/climate -> terrain refinement -> verified recomputation of affected outputs.**')
assert '\u2014' not in text
dst=folder/'CEAROI_RECURRING_TERRAIN_AUDIT_PROMPT_v3.md'; assert not dst.exists()
dst.write_text(text,encoding='utf-8')
print('Recorded author correction and audit prompt v3.')
