"""Revise the plan around retained construction and documented failures.

Document only: imports the preserved v1 document builder, never terrain code.
Retains its bibliography and unchanged terrain-ruling sections. No experiment,
installation, component replacement or implementation is performed here.
"""
import argparse
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('plan_v1', HERE / 'CEAROI_PHYS_LOG_full-architecture-document_v1.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
base.STEM = 'CEAROI_LP_TERRAIN_ARCHITECTURE_AND_DELIVERY_PLAN_REVISED_2026-12-02'
PAGES = base.PAGES
SOURCES = base.SOURCES


def replace(title, text='', extra=()):
    index = next(i for i, p in enumerate(PAGES) if p[0] == title)
    PAGES[index] = (title, base.blocks(text) + list(extra))


def insert_before(title, new_title, text='', extra=()):
    index = next(i for i, p in enumerate(PAGES) if p[0] == title)
    PAGES.insert(index, (new_title, base.blocks(text) + list(extra)))


replace('Recommendation and review purpose', """
The LP build should proceed from complete existing construction, with process refinement used where it demonstrates an improvement. Preserve approved F3 and the existing plain routes. Evaluate the inherited-landform constructor and retained native process implementation before proposing replacements. Build connected regional floors, walls, ridges and receiving terrain first; do not expect longer erosion on a poor initial body to supply the missing landform.

The 1 December plan put a new public-component adapter ahead of the documented morphology failure. That order was wrong. It also omitted an already-recorded SPACE substep-flux limitation and underrepresented the failed process-led trials. This revision corrects those omissions, changes the implementation order and makes new adapters conditional. It does not claim that existing experimental construction has attained F3 quality. [P11–P14]

The next terrain deliverable remains the requested three-family comparison: canyon/mesa country, sharp mountain/front range, and hill to plain at native 50 m. All three must show coherent landforms at approved F3 fidelity, with applicable Boulder elevation and retained class references. Internal investigation may start with the failed canyon case; that does not change the author's combined review format or permit another inferior diagnostic as the final deliverable.

LP remains the first full integrated benchmark, followed by other continents and marine work. Authored geography, individual terrain rulings, water stages/beds, cargo dimensions, reference policy and release holds all survive. No new terrain, numerical test, implementation, installation or source acquisition was executed for this revision. The author authorized document correction only.

The recommendation is an evidence-based project inference, not proof that construction always outperforms simulation. Process models remain useful where their actual contribution is established. The immediate choice is how to improve retained construction and apply refinement selectively, not whether to simulate the entire geological past. Existing components must receive sufficient relevant evaluation before being judged unsuitable or rebuilt.
""", [('note', 'Revised by Codex for the project author on 2 December 2026 after Claude\'s advisory review and the author\'s document-only correction instruction. Replaces the 1 December implementation ordering for review; the original remains preserved. No implementation release is granted.')])

# Keep the useful retained-evidence table, but state its missing limits correctly.
title, items = PAGES[next(i for i, p in enumerate(PAGES) if p[0] == 'Project evidence and actual readiness')]
for kind, value in items:
    if kind == 'table':
        for row in value[1]:
            if row[0] == 'History and basin helpers':
                row[:] = ['Retained experimental construction and processes',
                          'terrain_structure, terrain_inherited, NativeLandscape, bank/cap work and finite storage already exist.',
                          'Failed process-led surfaces and unfinished inherited-form qualification are explicit evidence on the next page. No default replacement.']
items[-1] = ('p', 'The first unresolved product question is landform structure and appearance. Fixed-stage lake feedback, selective process benefit and LP scaling also remain open, but they do not justify placing a replacement adapter before the morphology work. Existing construction is to be evaluated, not presumed useless. [P11–P13]')

insert_before('Architecture and information flow', 'What the failed trials establish', """
The ph115 record reports an initial whole-block bank test that retained mesh-oriented combs and failed visual inspection despite a closed solid budget. Later corrections included per-face bank histories, retained released material, moving material contacts and a more stable cover integral. Coupled-step tests at two native sizes and bit-exact restart protected numerical properties; they did not establish realistic terrain. The recorded smaller-step error was below 1.1 cm RMS in those witnesses, not a guarantee for arbitrary histories. [P11]

The nh119 record separates several failures. A terminal-deposition error created one-cell sediment piles above 60 km even while the total solid budget balanced. A separate exposure error bypassed resistant caprock. Repeated full-edge scans caused a basin-path performance stall. A later native crash was associated with an observer timer, but its cause was not established. These are distinct numerical/engineering failures; it would be inaccurate to attribute every failure solely to initialization. [P12]

After corrections, the completed canyon surface still developed parallel grooves from a smooth monocline while much plateau remained blank. The recorded next action was connected inherited construction before transient history, not more iterations on that initial surface. That diagnosis makes starting landform and lateral geometry the immediate product priorities. It does not prove that any particular replacement process law would fix them. [P12]

Crucially, that inherited constructor now exists. terrain_inherited.py builds whole-body forms through principal corridors and material-weighted distances, with different canyon, sharp-mountain and hill laws. nh119/build.py can select it, and inheritedproof.py supplies a two-domain harness. Presence and code comments are not shape acceptance or proof that all relevant tests passed. Assess the retained evidence and exercise the actual existing route before deciding what is missing. [P13]

The prior plan also omitted an integration trap already documented in ph115: the installed public SPACE flux fields describe the final internal substep. Multiplying those fields by an outer duration is not an integrated sediment budget. A separate cover-law adapter was written for this reason. It is a reduced custom implementation with its own approximation and threshold limitations, not an unmodified public SPACE call. A proposed new adapter must first show why this existing work cannot meet the identified need. [P11]

The defensible conclusion is construction first, with appropriate process checks and refinement. It is not that budgets are optional, process models never work, or existing code is already fit for production. The failed surfaces remain historical evidence and must not become accepted terrain seeds. The useful source, tests and recovery machinery remain candidates for reuse.
""")

replace('Architecture and information flow', """
Keep the existing dispatcher, controls, production store, checkpoint journal and owned state. The primary route is authored regional geography and receiving levels, existing complete family construction, actual landform comparison, then selective retained process refinement where justified. Process steps are optional branches of a class recipe, not a mandatory whole-LP engine or a replacement framework. [P01, P09, P13]
""", [
('figure', 'architecture.png'),
('p', 'The regional drainage skeleton precedes or accompanies class construction. It identifies prescribed major routes, lake and closed-basin connections, receiving stages, outlets and neighboring context. It does not freeze every incidental tributary or coarse raster receiver. This supplies the real boundary relationships a class needs before its fine terrain is shaped.'),
('p', 'Preserve the before-refinement construction and compare it with the result. If refinement damages morphology, controls or cost without a necessary gain, diagnose that branch; do not apply it across LP merely because it is implemented. Established plains and the complete F3 route do not pass through a new Landlab adapter by default.'),
('p', 'A replacement or new adapter is a conditional response to a demonstrated residual deficiency after sufficient relevant testing of retained components. The alternative must name the failed requirement, evidence, reusable parts, smaller repair considered and expected benefit. Landlab\'s component framework supports reuse, but its publication does not select a new integration route for this project. [R02]')
])

replace('Regional structure and governing processes', """
Start with the existing authored geography and sheet drainage relationships needed by each comparison family's neighborhood. Reuse the basin and mandatory-river controls, current named lake stages, protected features and receiving outlets. Identify incoming/outgoing relationships and the surrounding uplift/material body before class construction. Unresolved sheet-wide details outside that neighborhood need not trigger a new whole-sheet registry or source campaign.

Separate the prescribed skeleton from generated fine drainage. Major authored corridors and divergent lake connections survive. Incidental tributaries may emerge or reorganize as the current terrain changes. Do not turn a convenient pilot sink forest or a repeated development corridor layout into the final authored drainage. A coarse skeleton supplies context, not 50 m relief.

Use terrain_structure.py and terrain_inherited.py as existing candidates, rather than commissioning a new inherited-body constructor. The latter has developmental principal courses, a material-dependent canyon wall-run construction and cap survivor, strength-dependent sharp walls, and a gentler hill/footslope law. Its curves and constants are construction assumptions, not calibrated world mechanics. Determine what can be configured or narrowly connected to authored controls before concluding that replacement is necessary. [P13]

The constructor requires a connected neighborhood; its own metadata disclaims crop independence of the arrival solve. Its finite set of arrival directions and sampled material costs require orientation/context inspection. A visible crop must not masquerade as the full receiving domain. Use retained two-domain/orientation evidence where applicable, then test only the unresolved risk. F3's local halo is evidence for that recipe, not a universal watershed radius.

Write down the existing wall and cap mechanism and its limits before a new terrain release. The inherited geometric law and retained bank/cap evolution must be considered together. No new wall engine is presumed necessary. Conversely, a helper name or attractive cross section does not prove coherent spurs, divided catchments, cap remnants or complete canyon morphology. Review those actual structures and their material relations.

The author's method correction still forbids a frozen fine dendritic stamp, arbitrary height noise and unsupported dry-ground filling. Reduced inherited construction must state what historical removal it represents, without claiming those ages were simulated. Its recorded initialization removal is separate from subsequent episode exports; do not silently merge the two accounting intervals.

Apply water, ice, wind, weathering and failure only in their demonstrated roles. Keep complete F3 construction for its glacial/fjord role; absence of a new ice solver does not erase that success. Unsupported class mechanisms remain explicit gaps. The methodological basis is the retained terrain-method review and process bibliography, not a new assertion that one law produces every family. [R01, R18]
""")

replace('Physical components and their limits', """
The first process candidate is the retained native implementation already used with Landlab mesh/routing and a separate integrated cover-law adapter. ph115 is negative appearance evidence for that route on its tested starting surfaces, alongside useful numerical evidence and known limitations. It is inaccurate to present public SPACE integration as an entirely untried solution while hiding that history. Evaluate existing construction and process behavior before proposing another adapter. [P11–P13]

SPACE's bedrock/alluvium formulation is relevant to channel sediment evolution, but it does not supply complete lateral width, bank geometry or navigation hydrodynamics. The ph115 record explains why its public flux fields cannot simply be multiplied by a long outer step. Reuse the existing independent cover-law witnesses and clarify the actual integrated quantities before any changed component route is proposed. Do not infer a closed ledger from field names. [R03, P11]

The existing adapter approximates incoming mean flux, discharge and slope within a short step and has a documented threshold qualification gap. Its tests and assumptions must be matched to the proposed use. There is no present authority to transfer its example coefficients, timestep or manufactured model years directly into world facts, or to deem it obsolete merely because it is custom. [P11]

HyLands and its public tutorial remain references for applicable landslide/river interactions. Deep-seated simplified failures do not automatically supply detailed cap retreat or every canyon wall. The retained native bank/cap work must first be examined and tested in that role. A public BedrockLandslider trial becomes a separate justified option only if a documented unmet mechanism remains. [R05, R06]

For soil-mantled ground, nonlinear and depth-dependent transport remain relevant references. They do not justify smoothing exposed rock to repair appearance. Prefer the appropriate retained implementation when its law, units, stock limits and evidence fit. A new diffuser is not a general prerequisite to hill-to-plain construction. [R07, R08]

Both installed SPACE variants reject multiple-receiver arrays. This is a compatibility constraint, not permission to erase authored divergent lake outlets. Protected internal nodes, water stages and material contacts also require explicit treatment. A conditional public-component change must prove those altered interfaces using existing witnesses where possible; it cannot silently reset heights and omit the resulting material exchange. No such adapter change or proof run is authorized by this document. [P08, R04]
""")

# Preserve all stated lake, river and cargo controls verbatim; correct priority.
idx = next(i for i, p in enumerate(PAGES) if p[0] == 'Water storage sediment and fixed controls')
PAGES[idx][1][0] = ('p', 'Hydrological coupling remains a material integration risk before real authored lake dispatch, but it is not the first explanation for the failed dry-land morphology. The retained finite-water and fluvial discharge paths are separate; saved overflow receivers do not prove that downstream incision receives that water/sediment. Reuse those components and tests, then resolve the precise missing exchange when the selected family/contact requires it. A new adapter is not assumed. [P03, P11, P12]')

idx = next(i for i, p in enumerate(PAGES) if p[0] == 'The first terrain families')
PAGES[idx][1][0] = ('p', 'The final first review still presents all three actual families together at comparable physical scales. Internal diagnosis starts with canyon/mesa, using the existing inherited body, cap/wall treatment and process route. Preserve the construction and any refined result separately so improved accounting cannot hide unchanged bad morphology. This is a correction to work order, not a reduction in the requested fidelity or combined review.')
for j, (kind, value) in enumerate(PAGES[idx][1]):
    if kind == 'p' and value.startswith('Canyon and mesa country needs'):
        PAGES[idx][1][j] = ('p', 'Canyon and mesa country needs coherent resistant caps, material contacts, lateral valleys, spurs and irregular remnants. The existing inherited wall-run law and native undercut/cap work are the first mechanisms to assess; they are not absent components. State their assumptions, compare actual construction, and locate any residual failure before a new wall recipe is proposed. Layered erosion and bank slippage provide published comparisons, not proof of the local implementation. [P11–P13, R19]')

replace('Implementation interfaces and data ownership', """
No new code boundary is selected in advance. Reuse the current constructor, NativeLandscape state and episode route, bank/cap helpers, finite-basin custody, controls, dispatcher, store and journals wherever relevant tests support them. The nh119 builder already selects terrain_inherited.construct. Examine that existing switch and its configuration needs before creating another entry point. [P03, P09, P13]

The current constructor's hardcoded development courses stand in for authored major rivers; they are not an LP binding or a universal tributary design. A bounded connection to current authored controls may be needed. First determine what the existing arguments/configuration can carry and what a narrow change would require. A deficiency in binding does not establish that the construction algorithm itself is useless.

Keep one owner per state change. The retained native evolution and a conditional public process must not both erode the same owned fields in the same episode. Protect terrain surface, bed, cover, water stage, storage, sediment custody and source identities through the existing restart. A changed mechanism needs appropriate identity/version changes, not a new parallel registry.

Field and time semantics remain explicit: elevations in the registered world datum, cover thickness versus solid volume with porosity, water volume versus volume rate, and declared time units for forcing/material coefficients. World gravity and year definitions come from their actual contracts. Reuse valid conversions and tests; do not reimplement a unit system merely to document these requirements.

Separate inherited initialization removal from transient erosion/transport. The constructor records a reduced earlier history, not a computed contemporary sediment export. The process pass must reconcile its own interval and account for imposed boundary exchanges. Existing public flux outputs cannot substitute for integrated exports; the known final-substep limitation must be resolved before any different adapter is released. [P11, P13]

Failures on unknown masks, lost controls, stale fields, incompatible units, unexplained balance or restart disagreement remain genuine software/numerical failures. Passing them does not award appearance. The purpose of interface work is to support the selected construction and specific required contact; it is not an independent framework deliverable ahead of usable terrain.
""")

replace('First proof cases and exit conditions', """
The first future evaluation concerns retained construction, not a replacement adapter. This document performs none of the following tests. Before a run, reuse the existing evidence to identify which questions are already answered and which remain unresolved. A narrow execution must name the missing result, use the existing owned launcher and stay within a separately reviewed scope.

For the canyon case, compare the existing inherited body with the documented failed smooth-monocline start under equal physical views. Inspect connected principal valleys, lateral walls, cap remnants, spurs, crests, inherited hollows and receiving context. Use the retained source and configuration, not retired failed terrain as a new seed. A replay can reproduce failure without establishing that every relevant constructor configuration is unsuitable.

Check the existing full-neighborhood and orientation evidence. inheritedproof.py already defines two native domains for each family and records overlap differences; the harness alone is not a passed receipt. Reuse the applicable saved result if it is available and source-matched. Restore only the needed archived witness, or run the missing bounded check under later authority; do not launch another broad audit.

Then compare that construction with an appropriately short retained native process pass where the previous evidence warrants it. The question is whether refinement improves a named landform defect while preserving controls and acceptable cost. The pre-process body must be good enough to test that contribution; do not spend long histories trying to rescue a visibly wrong initial organization. Reuse cover, material-contact, bank-release and restart witnesses for their actual supported laws.

An existing component is unsuitable only for an identified role after sufficient relevant evidence: a representative failure is reproduced or independently inspected, its actual configuration/context is established, narrow reuse or repair is considered, and the remaining unmet requirement is explained. Static inspection alone can establish a missing interface, but not wholesale terrain uselessness. Do not define a universal test-count quota or treat an untested component as failed.

Finite storage, known supply, divergent outlets, internal fixed stages and integrated sediment exchanges remain necessary checks when a selected real neighborhood or changed interface uses them. They follow that dependency. Reuse existing cases; add only the missing witness. They are not a replacement first milestone for dry-land morphology.

Exit with a concrete account of which existing construction is useful, which narrow changes are needed and what actual comparison scope/cost is justified. A component replacement or new adapter requires the diagnosed deficiency and its own later decision. The final terrain deliverable remains the complete three-family comparison; this internal evaluation must not become an indefinite diagnostic campaign.
""")

replace('Implementation increments and critical path', """
Stage A is complete: retained successful construction, useful source/tests, current controls and recovery remain available; approved noncritical history is in verified cold custody. Do not repeat the retention audit. This document corrects the plan only and does not execute Stage B or approve a terrain run.

Stage B establishes the relevant regional skeleton and assesses retained construction first. Reuse authored major routes, lake/basin relationships, current receiving levels and neighboring terrain context. Read the existing constructor, native bank/cap implementation and applicable evidence; state the wall/cap mechanism and limits in writing before release. Use source-matched saved results and the existing proof harnesses to identify exactly what must be exercised. No new constructor, wall engine or public-component adapter is presumed.

Stage C exercises and, where necessary, narrowly improves the retained canyon/mesa body, followed by the sharp mountain/front-range and hill-to-plain bodies. Save the actual construction and any justified refined result. Sufficient testing must determine the role and limits of each existing component before replacement is proposed. If a diagnostic reveals a specific repair, fix that cause within the agreed bound. Do not re-run long failed histories or seek unrelated sources in place of resolving the structure.

The first author terrain review is still the three actual 50 m families together, with approved F3 and appropriate retained references. Canyon may be the first internal work item because its failure is best documented; this does not turn an inferior single-family diagnostic into the promised review or relax any other family's quality requirement.

Stage D joins accepted construction across a representative real contact. The skeleton already supplies its receiving relationships; this stage proves the actual combined terrain, controls and exchanges. Resolve the known finite-water-to-incision gap when required for the chosen contact, using retained components first. A new adapter is a conditional subtask only if that evidence identifies a deficiency that reuse or a narrow repair cannot meet. Integrated substep exports must be demonstrated, not inferred from public last-substep fluxes.

Stage E expands by accepted class/contact readiness through LP-1, remaining districts, fjord branches, islands and the five eastern coastal joins. Existing level/rolling plains and F3 construction remain distinct production routes. Time-stepped refinement is selective and must show benefit/cost; it is not assumed for every LP cell. Stage F completes coverage and the authorized hydrology/climate and marine handoffs, then demonstrates a controlled edit and recovery before wider-world expansion.

Before each executable increment, present exact inputs, artifact, missing checks, resource bound and stopping condition. The 600-second short-test allowance is a ceiling per genuine test job, not a promise that all cases fit in one job or authority to disguise production as tests. If more than one bounded job is needed, declare that scope beforehand and follow the existing gates. Preserve approved working source and output before expanding.
""")

insert_before('Performance storage and resource strategy', 'LP scale and selective refinement', """
A useful scale bound is available from recorded area, without a terrain run. The 28 November log reports 1,174,341.39 km² as 1.282462% of mapped LP dry land. Dividing gives approximately 91.57 million km². At a uniform 50 m by 50 m cell footprint (0.0025 km²), that is approximately 36.63 billion cells. One uncompressed float32 field alone is about 146.5 GB, or 136.5 GiB. [P15]

This is historical area arithmetic, not the current coverage denominator, a cell census, a claim of accepted terrain or a working-memory bound. Masks, variable grid metrics, coasts, islands, water fields, restart, material arrays, compression and context add different costs. Ten full-domain float32 fields would be about 1.47 TB before overhead; not all such fields need coexist. The authorized 1 TB store therefore requires a measured retained-product budget, staged construction and lossless storage decisions, not blind whole-domain state retention.

The architecture assigns production construction across all mapped land classes through their demonstrated routes. Existing level and rolling plains bypass a new public-process adapter. F3 and its qualified descendants use their complete established construction route. Raised LP-1 uses authored overlays on the actual underlying class and water controls, not a universal new generator. Canyon/mesa, sharp mountain/front range, hills and other unresolved classes require accepted construction and contacts before expansion.

Time-stepped process refinement is selective: use it only for a named residual defect or class mechanism where an actual before/after comparison supports a gain. It may be unnecessary in a solved plain or a complete F3 patch, and it must not be compulsory across all LP. Other districts can receive it only after their own need and supported mechanism are identified. This is a proposed work allocation, not permission to omit required ice, wind, water or material behavior from a class that needs it.

The ph115 convergence witnesses reached roughly 0.3 model-year steps under their tested conditions. That does not establish a universal timestep. It does show why extending a long-history process to tens of billions of cells requires measured cost before approval. The scale risk is credible; actual infeasibility or speed is not established by multiplying cell counts alone. [P11]

Measure the existing constructor and any selected refinement separately: useful native area, context overhead, startup, peak RAM, routing/process steps, output bytes and saved-output checks. Estimate remaining work by current class area and accepted recipe cost, with uncertainty and failed-work allowance. Historical plain timings are clues, not a transferable full-LP ETA. No full-LP time or component replacement is authorized by this arithmetic.
""")

idx = next(i for i, p in enumerate(PAGES) if p[0] == 'Performance storage and resource strategy')
for j, (kind, value) in enumerate(PAGES[idx][1]):
    if kind == 'p' and value.startswith('Reuse complete solved construction'):
        PAGES[idx][1][j] = ('p', 'Reuse complete solved construction and existing bindings, state custody and readback. Evaluate retained native process work before a conditional new operator path. Do not execute every physical agent everywhere. The speed objective is accepted terrain with controls and reproducibility; selective refinement must earn its cost against the construction it changes.')

idx = next(i for i, p in enumerate(PAGES) if p[0] == 'Criticisms and failure risks')
PAGES[idx][1][0] = ('p', 'The revised proposal may still repeat the old failure if existing construction is renamed rather than tested, or if a broad reuse assessment displaces actual terrain. The response is sufficient role-specific evidence, one representative deficient case and a bounded correction. No replacement is justified until the retained component has been evaluated enough to establish the relevant shortfall. Conversely, avoiding replacement must not become indefinite defense of a reproducibly unsuitable method.')
PAGES[idx][1][-1] = ('p', 'Finally, construction can encode forms that look coherent without a defensible formation rationale. State the reduced inherited assumptions, material/contact roles and unmodeled history. Process refinement must not be used as a cosmetic scientific endorsement of an arbitrary initial surface. Compare actual controls, morphology and mechanism evidence; no complete geological simulation is proposed as the alternative or required as a new prerequisite.')

idx = next(i for i, p in enumerate(PAGES) if p[0] == 'Alternative approaches and switching criteria')
for j, (kind, value) in enumerate(PAGES[idx][1]):
    if kind == 'p' and value.startswith('Direct extension of F3'):
        PAGES[idx][1][j] = ('p', 'The primary route is retained class construction: complete F3, established plains, the inherited-body constructor and useful native process helpers. Their limitations must be tested in the relevant role, not presumed away or used as a reason to start over. Narrow configuration/binding repair is preferable when it meets the required form. A genuinely unsuitable component remains replaceable on concrete evidence. [P01, P11–P13]')
    elif kind == 'p' and value.startswith('Fastscape is a credible'):
        PAGES[idx][1][j] = ('p', 'A different public SPACE coupling or Fastscape remains a conditional process alternative after the retained implementation is adequately evaluated. Fastscape documents multiple-direction sediment routing and separate rock/sediment behavior, but neither that feature nor a publication establishes a local advantage. Any new route must explain the diagnosed deficiency, preserve controls and finite-lake semantics, and prove integrated transfers and measured benefit before expansion. No parallel engine campaign is proposed. [R03, R04, R11]')

replace('Decision process schedule and scope controls', """
The author has directed this document-only correction around documented failures and existing construction. That instruction preserves every terrain ruling and requires sufficient testing before judging an existing component unhelpful or proposing to rebuild it. This revision does not release implementation, terrain generation, new tests, a new adapter or a larger resource allocation.

The next implementation decision is a concrete scope for evaluating and improving existing construction. It must identify the retained canyon body and source/configuration, applicable saved evidence, regional receiving context, existing wall/cap mechanism, exact unanswered questions and the smallest useful future run. It must also explain how the work leads to the combined three-family product. No generalized audit or missing-component inventory is a substitute.

A separate later decision concerns a new process adapter or replacement component, only if sufficient relevant evaluation establishes an unmet requirement. Present the failure witness, why current configuration or a narrow repair cannot meet it, reusable parts, external method basis, interface limits, expected cost and comparison criterion. Resolve the known SPACE substep-flux limitation first. An installation approval or an accepted direction does not release that change.

Wall/cap specification is part of understanding the retained construction before a new terrain release, not a bundled authorization to invent a mechanism during adapter work. Describe what the existing layered geometric and bank/cap laws represent, where evidence supports them and which actual landforms remain unproved. Escalate a missing scientific/creative assumption with alternatives; do not quietly choose world constants.

For each future job, declare the artifact, exact inputs, meaningful tests and resource bound. One test may fit 600 seconds; a whole set may need separately declared bounded jobs. The per-job allowance is not cumulative production credit. Larger local allocations, tests beyond 30 minutes, GPU use and substantial model/token campaigns retain their author gates. Two failed fixes trigger diagnosis and an author check, not automatic variants.

The scale bound is now explicit, while a defensible LP ETA remains unmeasured. Build the estimate from accepted class construction, selected refinement, contact work and current coverage, not a nominal solver rate or a bank count. Report uncertainty and what can be delivered first. Do not withhold useful scale arithmetic merely because a full schedule cannot yet be guaranteed.

The author need not reapprove F3, fixed terrain/water rulings, cargo dimensions or the combined review format to correct engineering failures. Routine work within a later approved scope can continue without repeated permission requests. Consequential changes, removals, release holds and acceptance remain the author's decisions.
""")

replace('Project evidence and document boundaries', """
Project evidence paths are beneath C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/.claude/worktrees/obligations-registry unless another drive is specified. Historical payloads may require restoration from existing custody manifests. No archived numerical payload was restored or tested for this document revision.

The 1 December source-backed plan and retained bibliography are preserved. This revision adds the already-documented failed trials, existing construction and Claude's advisory review, then changes the proposed work order. The advisory review grants no authority. The author authorized this revision only and did not release its executable stages. Pre-existing unrelated terrain edits are neither incorporated nor validated by document work.
""", [('localrefs', base.LOCAL[:5]), ('p', 'Local evidence establishes what was implemented, failed, tested, accepted or retained. Published methods inform applicability; they cannot fill a missing local execution result. Dates, test scopes and acceptance remain distinct.')])

replace('Project evidence continuation', extra=[
('localrefs', base.LOCAL[5:]),
('p', 'The original 20 annotated external references are retained. The earlier targeted readings and access limitations remain attributed to that work. This revision performs no new literature campaign, alternative-engine run or numerical reproduction; its changed recommendation rests on the cited local failure and construction records.'),
('p', 'No terrain ruling, source-use permission, registered range, resource ceiling, retirement status or release hold is relaxed. The current author instruction requires evaluating existing components enough to establish usefulness before replacement is proposed.')
])

insert_before('References for construction and river evolution', 'Failure construction and review evidence', extra=[
('localrefs', [
('P11', 'Prior process implementation and failure evidence', 'ChatGPT/world_model/evidence/ph115/MODEL_CONTRACT.md',
 'Records poor morphology despite accounting/convergence/restart evidence; public SPACE final-substep flux limitation; custom integrated cover adapter and its assumptions. Read as historical evidence, not a new test pass.'),
('P12', 'Native-history failure and inherited-body diagnosis', 'ChatGPT/world_model/evidence/nh119/DIAGNOSIS.md',
 'Separates deposition, exposure, performance and observer problems from the final poor starting-landform diagnosis. Documents the inherited-construction direction and the outstanding finite-water-to-incision gap.'),
('P13', 'Existing inherited construction and its consumers', 'ChatGPT/world_model/terrain_inherited.py; terrain_structure.py; evidence/nh119/build.py; evidence/nh119/inheritedproof.py',
 'Existing family laws, cap/wall construction, finite-direction/context limits, builder selection and two-domain harness. Static readback establishes their presence and intended roles, not passed execution or accepted forms.'),
('P14', 'Claude advisory review and author correction', 'ChatGPT/physical_model/terrain-audit-2026-11-30/CEAROI_LP_TERRAIN_PLAN_REVIEW_CLAUDE_2026-12-02.odt',
 'Advisory criticism of ordering, omitted failures, missing scale and adapter bookkeeping. The author subsequently required document-only revision, preservation of rulings and sufficient testing of existing components before replacement proposals.'),
('P15', 'Historical LP area basis', 'AGENTS_LOG.md, 28 November entries referring to evidence/rc45 and evidence/rr46',
 'Reports 1,174,341.39 km² as 1.282462% of mapped LP dry land. This revision recomputes an approximate field-size bound only; it does not endorse old terrain acceptance or conduct a current coverage census.'),
])])


def revised_diagram(path):
    import math
    from PIL import Image, ImageDraw, ImageFont
    canvas = Image.new('RGB', (2000, 900), 'white')
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 37)
    small = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 29)
    labels = [
        (50, 60, 'Authored skeleton\nReceiving context'),
        (720, 60, 'Existing complete\nFamily construction'),
        (1390, 60, 'Inspect actual forms\nPreserve before state'),
        (1390, 490, 'Selective retained\nProcess refinement'),
        (720, 490, 'Three family review\nAccepted contacts'),
        (50, 490, 'LP class expansion\nFull benchmark'),
    ]
    for x, y, label in labels:
        draw.rounded_rectangle((x, y, x + 560, y + 200), radius=12, fill='#F2F4F5', outline='#344B57', width=3)
        draw.multiline_text((x + 280, y + 100), label, font=font, fill='black', anchor='mm', align='center', spacing=8)
    def arrow(points):
        draw.line(points, fill='#344B57', width=4)
        a, b = points[-2:]
        angle = math.atan2(b[1] - a[1], b[0] - a[0])
        draw.polygon([b, (b[0] - 20 * math.cos(angle - .45), b[1] - 20 * math.sin(angle - .45)),
                      (b[0] - 20 * math.cos(angle + .45), b[1] - 20 * math.sin(angle + .45))], fill='#344B57')
    arrow([(620, 160), (710, 160)])
    arrow([(1290, 160), (1380, 160)])
    arrow([(1670, 270), (1670, 480)])
    arrow([(1380, 590), (1290, 590)])
    arrow([(710, 590), (620, 590)])
    arrow([(1000, 270), (1000, 480)])
    draw.text((1630, 365), 'Only where justified', font=small, fill='black', anchor='mm')
    draw.text((1000, 800), 'Reuse and test first     New components conditional     All rulings preserved', font=small, fill='black', anchor='mm')
    canvas.save(path, dpi=(300, 300))


base.diagram = revised_diagram
assert len(PAGES) == 28
page_numbers = {title: i + 1 for i, (title, _) in enumerate(PAGES)}
guide = ('Reading guide: failures page 4; architecture and construction 5–8; families 9–10; '
         'reuse and implementation 11–13; LP completion and scale 14–16; review and alternatives 17–21; '
         'project evidence 22–24; annotated external references 25–28.')
PAGES[0][1].append(('note', guide))


def main(out):
    base.make_document(out)
    # Date and subtitle change only; retain the verified original style system.
    from docx import Document
    doc = Document(out / 'architecture_full.docx')
    for paragraph in doc.sections[0].footer.paragraphs:
        for run in paragraph.runs:
            run.text = run.text.replace('1 December 2026', '2 December 2026')
    doc.paragraphs[1].text = 'Revised plan based on documented failures and retained construction'
    doc.save(out / 'architecture_full.docx')
    record = json.loads((out / 'DOCUMENT.json').read_text(encoding='utf-8'))
    record.update(revision='2026-12-02', document_only=True, new_tests=0,
                  replacement_policy='Evaluate existing components sufficiently before proposing replacement',
                  page_guide=page_numbers, architecture_state='REVISED_PROPOSAL_FOR_AUTHOR_REVIEW')
    (out / 'DOCUMENT.json').write_text(json.dumps(record, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    main(parser.parse_args().out)
