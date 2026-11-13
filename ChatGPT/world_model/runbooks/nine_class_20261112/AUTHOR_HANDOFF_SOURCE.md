Handoff to the Codex integrating session: nine-class rosters and the 12 November LP decisions
From: Claude (advisory), 12 November 2026. Executor chosen by the author: "Codex session". Paste this file, or point Codex at it, at the start of the session.

Task
Run Stages 1 to 3 of consulting - claude/2026-11-12_NINE_CLASS_ROSTER_ACCELERATION.md for the 11 banks that cover the nine LP classes without any Earth bank. Stop at Stage 3: one batch roster package with one review plate per bank, presented to the author for approval. No fine acquisition before that approval.

Stage 4 (acquisition by provider campaign and qualification) follows the author's roster approval.

Read first
AGENTS.md, then the files below. They are not yet in AGENTS.md; integrating them is part of this task.
consulting - claude/2026-11-12_LP_TEST_PLATE_AUTHOR_DECISIONS.md: the author's verbatim answers and their effects. In summary:
D1 bathymetry 250 m on shelves and coast, 1 km in deep basins.
D2 Libera and Kunis seas plus shelf to the shelf break.
D3 "1a 2b 3b".
D4 storage drive F: (20 TB, 9.69 TB free): retain all stages.
D5 production runs may use 60% of system resources.
The full LP plate is held until the nine no-bank classes have qualified banks.
Stage 0 answers T1 to T8.
consulting - claude/2026-11-12_NINE_CLASS_ROSTER_ACCELERATION.md: the process.
consulting - claude/2026-11-12_D3_DISTRICT_COVERAGE_DECISION_TREE.md and its facts at consulting - claude/d3_20261112/runs/facts_r4_out/FACTS.json: per-class LP facts, plates and representative districts.
ChatGPT/world_model/TERRAIN_REFERENCE_ASSEMBLY_BRIEF_2026-11-09.md sections 3 to 5 and LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md (the roster template).
consulting - claude/2026-11-12_LP_TEST_PLATE_SHORTEST_PATH.md: the overall path. Also the updated prompt consulting - claude/proposed_prompts/CEAROI_CODING_MASTER_PROMPT_2026-11-12.md.
The 11 banks
Bank	LP class	Notes
D02-front	collision front	T2: separate bank
D02-hinterland	collision hinterland	T2: separate bank
D05	rounded dissected uplands	Appalachian/eroded family; separate from M-ALP-UP (T5)
D06	fault-block basin and range	Own extensional family (T3)
D07	rift corridor	Shortage likely; T6 applies
D08	plateau/escarpment	C1; canyons (C2) are not in scope
D11	mountain-front piedmont	Brief category D
D13	lake-rich lowland	Brief category H
D16	rocky coastal mosaic	Brief category F1
D17-mouth	river mouth (delta, estuary)	T4: separate bank
D17-lake	lake margin (for example Carrand)	T4: separate bank
Standing answers that govern the work
T6 shortage rule (scoped exception): for these 11 banks only, a bank may proceed with at least 5 qualified examples when open bare-earth data genuinely cannot supply 7 or three continents. Document the shortage per bank with the evidence searched. Record this exception's scope in AGENTS.md; it does not relax the 7-15 law elsewhere.
T7 reuse: retained windows from other banks may be proposed, flagged as cross-category reuse. Seed list in the acceleration proposal section 2, Stage 2(a). Each must pass its bank's signature screen, variety and no-copy checks.
T8 screening download: approved, "a few hundred MB" of coarse 30 m tiles or provider overviews, to rank candidates only. State the exact byte cap before downloading and charge it. Screening data never qualifies a source.
Size and spread law: each example 1,000 to 5,000 km2, bank total at least 10,000 km2, at least three continents where possible. Never lower quality to meet totals.
Stage deliverables
Signature cards (no acquisition). For each bank, write the shared descriptors (existing reference_use.py and compliant district_descriptors.py measures) plus one or two bank-specific descriptors (proposal Stage 1), ranges from literature and LP context, and a core/context rule.

Longlists (catalogue, retained data, screening). 15 to 20 candidates per bank, combining:

retained windows;
brief provider families, with reachable providers first;
global layers (HydroLAKES, HydroBASINS, geomorphon/Geomorpho90m classes, published rift and basin-and-range outlines).
Each candidate needs provider and access status, footprint, continent, core/context sketch and a screen score. Include an explicit gap list.

Batch roster package. One roster file per bank on the LP-E024 template, plus one review plate per bank. Each plate needs a world locator, the signature card, screened thumbnails, access risk, continent tally, gaps and the question (approve / approve with edits / hold). The package goes to the author in one sitting.

Constraints
Owned execution through world_model.owned_process_v3; charge every attempt, failures and pre-owner refusals included.
Runner agents (Sonnet) from written runbooks for mechanical steps; integrator designs (R115-4, R118).
No terrain attempt, no layout beyond the roster plates, no change to holds, guards or pinned versions.
Style law: no em dashes.
Integrator housekeeping from this Claude session
Carry the 12 November decisions into AGENTS.md, the decision queue and, where they bind production, a manifest draft (50 m spacing, storage root on F: by configuration rather than a hardcoded path, the 60% production allowance, the plate hold, the T6 exception scope).
Add Claude's advisory receipts to the ledger: 36.45 owned seconds (eight owners in consulting - claude/d3_20261112/receipts/, three retained failures, plus one 1 s pre-owner refusal), about 29 MB written. Also decide whether the 13 D3 plates count against the exhausted layout allowance.
Review the proposed coding master prompt CEAROI_CODING_MASTER_PROMPT_2026-11-12.md for adoption.
Parallel work the hold does not stop:
1a binding proposals for the 43 unbound D09 districts (A1 to A5), with grouped review plates.
The fill dispatcher and its proof blocks (one D15 fjord block, one unbound D09 block; the author has not yet ruled on the gate).
Raw-bank qualification for A2 to A5, E1 to E3 and alpine.
The unit-1 real carve and the plate tiler.