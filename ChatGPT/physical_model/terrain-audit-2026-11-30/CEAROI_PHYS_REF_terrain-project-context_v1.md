# Terrain project context

Physical Model, L0-L8. Recorded 30 November 2026.
Status: the [inventory/bibliography checkpoint](CEAROI_PHYS_LOG_audit-checkpoint_v1.md)
is prepared for author review with explicit coverage/access gaps. The latest
[author direction](CEAROI_PHYS_REF_audit-checkpoint-direction_v1.txt) stops
source-bookkeeping expansion and requires externally supported assessments
of engineering, planning, reuse, readiness claims and the audit itself.
It supersedes the older progress entries below as the current review boundary.
No exhaustive-completion claim, terrain readiness or replacement architecture
is adopted. This is a context reference, not the revised generation plan.

## Current task and phase gates

The initial [full audit request](CEAROI_PHYS_REF_terrain-audit-request_v1.txt)
pauses the three-family rebuild and full LP generation. Evidence and
literature precede the gap analysis. The author reviews A+B before C, reviews
C before architecture candidates, and chooses among D candidates before the
plan is finalized. Do not infer permission to resume terrain from old
proceed messages. No generation or DEM procurement is authorized during this
audit. Literature retrieval is part of the audit.

The latest direction narrows this checkpoint's execution, not the world-building
goal: use existing evidence and limited targeted external checks; deliver gaps
rather than expanding source accounting. The checkpoint assesses documented
failures across model-assisted work without claiming a complete model ranking.
Suggestions require sources, explicit reasoning and author review. Expensive
new investigations require justification and approval. Completed source maps,
historical counters and preservation records below remain historical evidence,
not a mandate to finish every archive before this review.

The goal remains full-world GIS terrain at **50 m effective resolution**, with
finer local work where required, differentiated landforms and every authored
feature preserved. A 50 m transform alone is not effective detail. Terrain,
water, geology and L5-L8 must agree so location and route queries give
consistent seasonal answers. The product includes an offline globe, persistent
feature identities, GIS delivery, land/boat/airship route solving and sixteen model
phases. Route solving is a later product stage; launch includes point queries,
pins, great-circle/polyline tools, profiles and a seasonal slider. ArcGIS precedes QGIS; launch hazard work covers tropical cyclone,
convection and monsoon likelihood/frequency. These are existing product
choices, not fresh decisions. Primary-message citations are in the
[conversation evidence](CEAROI_PHYS_LOG_conversation-evidence_v1.md).

Canon is locked. No `canon_final/` edit is authorized. Material assumptions
involving physics and illirium require the author's checkpoint. Preserve exact
source wording and distinguish a direct ruling from an assistant's
interpretation. A specific ruling survives a later general one unless
clarified. Quantitative criteria precede execution. Deferred obligations are
tracked explicitly. Engineering tests, scientific validity, visual acceptance
and production completeness are different claims.

## Working locations and preservation

Project root:
`C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding`.

Active checkout:
`C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/.claude/worktrees/obligations-registry`.

Branch: `codex/lp-ruling-validation`.
Baseline audit intake HEAD:
`3778ef310ea612213f28b0d6b1d66e497e4e17bc`.
Earlier approved-construction preservation commit:
`1d0b2de5c2e73b2f4dc6657a2e45a07b0e51dae4`.

Local audit evidence checkpoint:
`fe1648e2a5c0f30998050dcd7d6171d9a86099a3`, preserving 121 files while
Phase A remains open. Three credential-bearing raw conversation exports are
retained locally and excluded from Git. No remote publication or terrain
generation accompanies this checkpoint. Subsequent source-review ledgers can
have newer working-tree identities than this commit. Subsequent audit-only
preservation commits include `62aa8e64dc03fba34d3c1ad65bf748a79fecda8c`
and `36403eba8824b646ddb05ae4f303511665c8b6ad`. These do not publish or
approve terrain. Later checkpoint notes identify their own exact scope.
Further audit-only preservation commits are
`1338954f9cecccfd73e66be6e7d6fb7858d85641` and
`2d95092c3da20a102ddde4a4e0036cb443c680c5`. The latter preserves 36 completed
source-role, historical and literature contributions, leaving then-active
reviews and all production changes outside its staging scope.
The later local audit commit
`5760b9d83d957e67d1b2b33b14bea6f1461deda7` preserves91 completed source,
documentary and literature artifacts. Repository guard and whitespace checks
passed; syntax/style had passed across341 then-present audit artifacts.
Six trailing-blank-line corrections are formatting only; immutable executed
worker snapshots remain on F. The commit excludes active scratch reviews,
private raw conversation exports and production changes. No push accompanied it.

Production/restart/reference storage is `F:/LP-terrain`, authorized up to
1 TB. Retain final terrain and water, controls and restart data. Existing
unrelated dirty work and failed/interrupted evidence remain intact. No broad
staging, deletion or archive move is part of this reference.

The registry has **444 rows** at audit intake, SHA-256
`7b3fa9cc94631e41cf5cc9ec7cc41b13f4d22f2bd9eb2898e43618233e8b3219`.
`OBL-20261130-FULL-TERRAIN-AUDIT` records the whole audit request verbatim.
Its append preserves all prior 443 rows. Registry meta counts describe rows,
not the number of geographic features, verified controls or accepted tiles.
Use `ChatGPT/world_model/obligations/lookup_place.py` before place work and
search original ruling/decision sources if the lookup is thin.

The complete accessible-file catalog is pointed to by
`F:/LP-terrain/ChatGPT/world_model/evidence/au120/INVENTORY_CURRENT.json`.
Its combined inventory records 540,716 paths, including 42,735 code paths,
57,878 dataset-format paths and 352,010 record-format paths. Code hashes
reduce to 12,496 identities. There are 166 explicit traversal errors, 198
exclusions and three header errors. These are catalog counts, not a claim
that every byte has been semantically reviewed. Inventory reads headers,
not terrain cells. The sequential scan is not an atomic filesystem snapshot.

## Data-generation authority

The [data evidence](CEAROI_PHYS_LOG_terrain-data-evidence_v1.md) gives exact
paths, lineage status and remaining gaps. Do not choose a source by newest
mtime, highest suffix, a CURRENT basename, or its mere presence in an old
manifest.

| Subject | Established authority | Remaining qualification |
|---|---|---|
| Audit's `g9_land_v2`, `g9_masks_v2`, `g9_elev_v2` labels | Explicit current-base wording in the audit request | Exact mapping to surviving generations needs reconciliation with later geography-only rulings |
| 1 October sheet candidates | Author, 23 November: geography only, including coasts, ranges, lakes, channels, passes and classes | Rebuild heights and relief; incidental numerical heights and receivers are not authored controls |
| Late-October LP rebuild | Entire rebuild rejected by the author, 23 November | Retained failure evidence does not become reusable terrain |
| Authored numerical heights | Named lake stages, summits, profiles, interior floors, cliffs, falls and sills remain controls | Apply actual scope, units and supersession chain |
| Initial L6/L7 v2 | Real September generations are documented | Later tuning exists, so literal v2 is not sufficient currentness evidence |
| Climate baseline | U8, 23 November, adopts tuned pass two | Pin its exact coherent chain and identities; do not select an earlier manifest row called selected |
| Production drainage | Author's basin routing and outlet rulings; coarse-surface sinks are pilot-only | Audit's removed-river wording must be reconciled with later mandatory drawn systems |
| Marine terrain | R117-3 discards old sea-floor geometry while retaining specified functions/controls | No ETOPO input, comparator or acceptance role; final shoreline precedes final sea polygons |

The standing LP marine resolution ruling is 250 m shelves/coastal water and
1 km deep basins (12 November D1/D2), whereas the audit goal says full-world
50 m terrain. Preserve and surface the specific marine scope before any plan
changes it; neither an automatic marine downgrade nor an unreviewed expansion
to 50 m seabed follows from shorthand goal wording.

For LP, historical geography sources include
`v3_new_world/modeling/intermediates/rf1/partition_20260924_v17d_lp/lp_partition.npz`,
districts `rf1/districts_20260920_v9/` and the historical contact ledger.
These are located sources, not blanket approval of every contained value.
The old `drainage_integrity_20261001_c2_lp/lp_elev_integrity.npy` remains
historical height evidence, not the new 50 m relief.

The located tuned-baseline candidate is concrete: LP lever D provenance
pins the lever C `f7` climate freeze and its L5 v7_p2c, L6 v10_p2c and L7
v3_p2c inputs. That freeze traces through an older world stitch and September
v14/v15 heights; lever D uses LP v16 heights and a v16 partition. It therefore
has known old-geography ancestry. This supports its role as a recomputation
starting baseline, not as a current 1 October or 50 m terrain certificate.
Exact identities and the unresolved freeze authority are in the data evidence.

Direct source review also finds a concrete defect in its pinned wind v7:
the coast-distance continentality variable is overwritten by an ocean-only
subtropical mask before the land thermal-pressure terms use it. Those land
annual and seasonal contributions become zero; the lapse term remains.
Wind v8 explicitly repairs that overwrite, but its existence does not prove
adoption or authorize replacing the author's tuned baseline. See
[climate source evidence](CEAROI_PHYS_LOG_climate-feedback-code-evidence_v1.md).
The audit has not numerically measured the defect's effect on saved climate.

## Authored geography and controls

The machine registry and original sources remain the row-level list. The
older `ChatGPT/terrain_progress_audit_20261123/full_history/MERGED.json` contains
1,162 extracted records with different scope and historical states. It is not
1,162 current independent obligations. Its former audit did not verify every
row against its source. Never transplant its old lake levels or reference
quotas into current work.

Fresh ID reconciliation finds all 314 history rows labelled geography have
exact source-ID matches in the current registry. This is counterevidence to
calling the difference between 1,162 history rows and 444 obligations lost
geography. ID coverage does not certify accurate wording, spatial carriers,
implementation or currentness. Fresh quote checks also identify normalized,
joined and misattributed history quotations; use their original source contexts.

The following control groups must be carried together, with per-place lookup
and exact current controls before generation:

| Group | Required authored content and documentary pointers |
|---|---|
| Geography and stamps | Authored coasts, islands, water masks, named ranges and mapped class/instance boundaries. Dense tight mountain stamps mean large high ranges; spaced stamps mean foothills/highlands and scattered peaks. Stamps are not a uniform mathematical height field. See R12, R31 and original extraction/ruling records. |
| Mountains and interiors | Raised cores/ridges, appropriate family-specific fronts, summit controls and only the planetary cap as hard general summit ceiling. Ordinary interior floors about 1,000-1,500 m and highest-range floors about 2,500-3,500 m retain their exact crest-rule scope. R121-R124, R129, R135 and R151. |
| Passes | Preserve mapped winding saddle routes and strategic airship viability where ruled. Kal Ushar's original north/south pair and existing `KU-P01..08` require an identity crosswalk, not invented new passes. |
| Southern and polar geography | Southern chain and exchange intent; three northern shields remain separated by open water. Sea walls are submerged controlled exchange features, never new watertight land barriers. Exact old sill dimensions are not silently frozen. |
| Ridgeline | Early separate-Ridgeline wording conflicts with the canon's B6 identification; later R126 explicitly leaves the B6 geological reading open. Preserve that open status and confirmed continental split without choosing a tectonic identity. |
| Basins | Named continental basin routes, corrected Lishan/Palantine routes, designated endorheic exceptions and rift exemptions. R127, R128, R130, R142 and later controls. Artificial crop edges and incidental coarse-grid sinks are not new drainage rights. |
| Fjords | Detailed authored district outlines and trunk/branch controls, revised open passages, named sills/stages, upland profiles and inland tapers. Retain LP-F4's short inlet ending at the revised bank and continuing as a dry glacial valley. Northern offshore valley blends into shelf; southeastern remains deep to shelf edge. |
| Raised LP terrain | Yellow fill is uplifted seabed; orange belt surrounding high plain, yellow diagonal trapped depressed rift seabed, red diagonal fjord country with slight northern overlap. Keep detailed rift/fjord outlines. Orange near Saral is about **4,800 metres**, fading to adjoining terrain classes southward. |
| Inland lake levels | D-109 carries Osul, northernmost, about 2,800 ft (853.44 m); Wuran, second, about 2,870 ft (874.776 m); Carrand 3,000 ft (914.4 m); Saral 4,200 ft (1,280.16 m). Source: `ChatGPT/world_model/evidence/hv27/RULING.md:5`, `OBL-D109-SHORELINES` and per-lake rows. Historical 550/605/645/1,045 m values are superseded. Preserve the ruled plain-to-lake relationship in its actual scope. |
| Cargo waterways | Wuran-Osul-Carrand-Saral powered round trip. Loaded ships up to 80 ft long and 30 ft wide pass each other easily. Saral-Carrand is the narrowest connector and exceeds 1 km at its narrowest; the northern system is wider/deeper. Only the sea falls require changing to airships. Reference-cruiser power-to-weight equivalence is an authored capability, not a solved current profile. |
| River systems | Later yellow drawn main systems must exist along general authored courses with fine organic bends and tributaries. Divergent large-lake outlets are permitted with descending grades and separating raised ground. Their authority versus audit law 9 is pending clarification; neither is silently removed. |
| Shores and seas | No sea cliff over 1,100 m, including ruled fjord/lake shore scope. Preserve falls, islands, estuary, lake beds and approved connector profiles. Libera, Kunis, Minith, Palan receiving-sea identity, shelves and authored deeps retain their controls. |
| Reviewed blocks/plains | Preserve individual block rulings and accepted proposals. Five purple-block residuals blend to adjoining plains. Eight formerly unresolved sites were individually assigned. Seven-site level-plain limits and half weighting of three tree-screened surveys remain; later bank-policy revision does not move registered ranges. |

The eight direct site assignments are: `16/25` lone mountain; `19/58` and
`19/59` lone mountain/hill country; `19/63`, `22/53` and `35/65` hill country;
`35/55` southern riftlands edge turning to plains; `43/32` lone mountain/hill
country. These are not permission to flatten mapped adjacent features.

The [authored-geography evidence](CEAROI_PHYS_LOG_authored-geography-evidence_v1.md)
provides source lines, IDs and the exact unresolved southern-chain, sill,
pass, polar, Ridgeline and ceiling cases. The literal sill-with-three-gates
referent has not been established; do not assume it is part of the southern
chain merely because both appear in the same audit list. The numerical audit ceiling is explicitly
27,641 ft; older documents disagree about its gravity derivation. No new
material coefficient or bulk-planet correction follows from this reference.

## Taxonomy and geographic units

Existing district classes, mapped instances, numeric raster codes, broad
families and modifiers are different vocabularies. For example semantic D09
has historical raster code 6, while D06 has code 16. Do not treat the numbers
as interchangeable or make every point belong to one universal flat list.
The LP instance ledger inventories 105 instances and 111 contacts; this is
neither a count of operators nor a whole-world taxonomy.

Existing definitions and confirmed splits are located in the September
feature/district catalogue, R31 and addenda, November terrain category splits
and later author approvals. No single inspected author-approved document
defines a complete universal hierarchy for the exact words type, class and
district. The source crosswalk must be completed and confirmed before D uses
one. Do not discard existing IDs or invent a replacement hierarchy in advance.

## What is actually accepted and preserved

The exact approved F3 v5 sample is
`F:/LP-terrain/terrain/fjord-review/LP-F3-531-v5-14a4da0f00/candidate.tif`,
SHA-256 `14a4da0f00781d08a03dc7971e70aba73b7f3358ba2dc44663f14784854b7d34`.
It is a 26 by 22 km, native 50 m sample. The author's exact approval follows
the v5 image in turn `01a22024-8685-77a2-a54a-c74c94609321`.
The complete construction is catalogued at
`ChatGPT/world_model/approved_constructions/lp_f3_v5.json` and its sources
are preserved in commits. A fresh pre-audit replay records byte-exact output,
all stage/terrain values exact, maximum difference zero. This audit reads that
receipt; it has not rerun terrain.

F3 is a hybrid empirical/procedural construction with incision and local
hollow repair. It is accepted appearance and reproducible construction for
one geometry, not a validated complete mechanical history. Approval does not
automatically pass to descendants, other districts, the fjord primitive alone,
or the unfinished three-family reconstruction. The later canyon/mountain/hill
prototypes remain unaccepted. `hill_r1` was cancelled by the audit pause;
cancellation is not an algorithmic failure.

The 29 November reference policy makes bank counts and geographic breadth
long-term library goals. Usually 2-4 strong examples plus an independent
comparison are development guidance, not quotas. Preserve effective source
resolution, source-use restrictions, registered ranges, authored controls,
natural joins, drainage, restart consistency and approved appearance. Source
admission is separate from terrain acceptance. Boulder County is the author's
accepted mountain-front/canyon detail reference; a GPX route by itself is not
an elevation source.

## Audit evidence and outstanding work

- [Code evidence](CEAROI_PHYS_LOG_terrain-code-evidence_v1.md): operative bodies,
  selected callers and bounded run chronology; version-delta coverage is being
  completed separately.
- [Current module closure](CEAROI_PHYS_LOG_current-module-body-extension_v1.md):
  all 104 top-level modules, with full baseline/delta reading distinguished
  from exact historical execution. Nested tools and worker histories remain
  separate scopes.
- [Island/coast sources](CEAROI_PHYS_LOG_island-coast-code-evidence_v1.md),
  [historical hydrology](CEAROI_PHYS_LOG_historical-hydrology-evidence_v1.md)
  and [polar/feature preparation](CEAROI_PHYS_LOG_polar-feature-source-evidence_v1.md):
  root-reviewed operation baselines and every retained version delta in
  their named bounded families.
- [Existing terrain images](CEAROI_PHYS_LOG_existing-terrain-image-review_v1.md):
  direct inspection of retained F3 and the rejected three-family comparison,
  without new terrain or a new review layout.
- [Numbered attempts](CEAROI_PHYS_LOG_attempts-1-26-evidence_v1.md): original
  report sections and all 26 selected owner receipts, with process outcomes,
  scientific failures and bounded author acceptance kept separate.
- [Lake numeric sources](CEAROI_PHYS_LOG_lake-numeric-source-evidence_v1.md):
  source construction, sparse fields, composed water/bank readers and regional
  grading. Historical exact reproduction does not authorize rejected relief.
- [Registry sources](CEAROI_PHYS_LOG_registry-source-evidence_v1.md): current
  gate/epoch logic and eight nested historical/map-registration bodies,
  including limits on what their passed or carrier fields certify.
- [Historical derivations](CEAROI_PHYS_LOG_historical-derivation-evidence_v1.md):
  all 42 v3 derivation files read in full, with corrections, recorded failures
  and historical scope retained. Earlier model derivations remain separate.
- [Data evidence](CEAROI_PHYS_LOG_terrain-data-evidence_v1.md): inventory,
  first-order lineage and exact known preservation chains; unresolved origins
  remain explicit. The completed metadata continuation leaves 551 files
  without an exact first-order relationship. This is distinct from 50,322
  records whose currentness remains unresolved and 5,379 archived records
  whose possible current use remains unresolved. A documented origin does
  not certify current terrain.
- [Conversation evidence](CEAROI_PHYS_LOG_conversation-evidence_v1.md): 26
  selected chats, 685 unique visible user messages, all returned cursors
  exhausted. Tool execution and private reasoning are not treated as messages.
- [Computational literature](CEAROI_PHYS_REF_terrain-literature_v1.md) and
  [process reference](CEAROI_PHYS_REF_geomorphology-erosion_v1.md): annotated
  evidence, equations, demonstrated scales and access limitations.
- Documentary text extraction is retained in `au122/notes_r1/out`: 4,212
  unique terrain-bearing texts and 21,492 exact event passages. Extraction is
  not a semantic review or proof that every decision was recovered.

Additional bounded source evidence now distinguishes legacy lake source
assembly, geometric designs, numerical preparation, actual erosion callbacks,
native-return transformations, fitting and hydraulic work. Their separate
completion flags matter. A top-level diagnostic `passed` can coexist with
unequal sources, missing support or unfinished terrain. Read the individual
predicate and its scope before using a report as a gate. See the
[root numerical bodies](CEAROI_PHYS_LOG_lake-root-numeric-evidence_v1.md),
[dynamic sources](CEAROI_PHYS_LOG_carrand-dynamic-source-evidence_v1.md),
[numerical continuation](CEAROI_PHYS_LOG_numeric-next-evidence_v1.md) and
[source/proof/presentation continuation](CEAROI_PHYS_LOG_lake-next-source-evidence_v1.md).
Their source checks were not rerun as terrain jobs in this audit. An old
proposal or awaiting-review flag does not annul a later exact author ruling.

The [exact F3 helper reading](CEAROI_PHYS_LOG_f3-helper-source-evidence_v1.md)
recovers the coupled course fairing, implicit corridor union, shoreline,
floor/wall relief, accumulated-area incision, recut and depression handling.
The accepted sample is a complete reproducible hybrid construction. Its
appearance approval is preserved; its procedural design operations do not
by themselves establish a calibrated long-term physical history or approve
other districts. This is an evidence distinction, not an architecture choice.

The [documentary reconciliation](CEAROI_PHYS_LOG_documentary-boundary-evidence_v1.md)
closes all 79 exact identities in the case-insensitive derivation, VERSION_LOG
and risk selector, across 239 catalog paths. The older 233/77 extraction
snapshot remains intact. The selected 47 cumulative plan/progress, 128
state/handoff and 65 queue identities now have contextual body-review closure
in their separate exact maps. Other report bodies and the mixed-topic wiki
snapshot changes retain explicit reading debt. Source inventories and allowed-call syntax classifications do not
establish semantic review; the audit corrected that overclaim in its own
administrative-role screen. Neither zero unmatched filename hints nor the
number of passed custody checks establishes complete Phase A coverage.

The later exact source union reaches 3,535 scoped identities, including 59
separately classified literal templates. It adds full reading of the frozen
164 actual-unread lake bodies, the 258 formerly syntax-only paths (257 hashes)
and two additional physical helpers. Root read their complete evidence notes;
the union freshly rehashed all 424 paths. The shared CSV SHA is
`66485789bab604928dc8cc236d7ca73d9242b439e5c2e053336358f85de3f3bd`.
These closures replace the old syntax-role debt for that exact cohort, not
the unresolved broader source complement. See
[actual bodies](CEAROI_PHYS_LOG_actual164-source-evidence_v1.md),
[former syntax cohort](CEAROI_PHYS_LOG_syntax-body-evidence_v1.md) and
[helper extension](CEAROI_PHYS_LOG_physical-helper-extension-evidence_v1.md).

Thirty additional historical LP production handoffs have complete contextual
body review, with their exact baseline/delta and source-position maps. The
[handoff review](CEAROI_PHYS_LOG_historical-production-handoff-semantic-evidence_v1.md)
retains bounded rr14 component acceptance, the explicit generator-versus-mosaic
goal correction, source-use restrictions, resolution and feedback chronology.
It does not treat historical receipt quotations as fresh primary verification.
The other nine historical topography audit/handoff snapshots and the single
Saral integration audit have since completed their assigned body reading.
Root read both complete evidence notes, with the truncated first Saral-note
display's middle explicitly reread in bounded chunks. The full forty-identity
capture is now contextually reviewed, without promoting secondary quoted
measurements or approvals to fresh primary verification. See the
[topography history](CEAROI_PHYS_LOG_historical-topography-semantic-evidence_v1.md)
and [Saral history](CEAROI_PHYS_LOG_saral-history-evidence_v1.md).

The subsequent r24 source union adds root's twelve climate/mask controls and
48 physical-track script bodies, all sixty freshly rehashed: 3,595 scoped
identities, still with 59 limited templates separately labelled. Root checked
the count and CSV SHA
`3297659208eb1d94f15dd252e005c9c625caebb8500f5c58f307812463c066bc`
and read the complete physical-track note. Source proposals, art segmentation,
numerical audit probes, status writers and actual physical models have distinct
roles. Old source headers sometimes describe operations the executable body
has explicitly removed. Neither a metadata label nor directory placement
settles those roles. See [physical-track evidence](CEAROI_PHYS_LOG_physical-track-source-evidence_v1.md).

Saral's final historical boundary preserves a substantive distinction: complete
accepted native lake beds already existed separately, while the bespoke sparse
raw decomposition left an uncovered evolution complement and lacked whole
ordered fitting/physical handoff. Five later generic sample packs were not
the complete lake-bed dataset or a new missing-geography discovery. Their
historical tooling hold, exact currentness and later author choices remain
separate from present terrain authority.

The [plan history](CEAROI_PHYS_LOG_plan-semantic-evidence_v1.md),
[state/handoff history](CEAROI_PHYS_LOG_state-handoff-semantic-evidence_v1.md)
and [queue history](CEAROI_PHYS_LOG_queue-semantic-evidence_v1.md) preserve
specific prior successes as well as failures. Primary replies explicitly accept
the bounded F75 fitted 25 m pilot and the later r6 detail/drainage repair, with
regional integration, novelty and rollout held separately. Later rejection of
the full LP rebuild does not erase those historical bounded acceptances or
authorize adopting their heights today. The old west-dipping R35/R87 wording
is historical: R89 records Lishan west, subducting east beneath Palantine,
with western fronts. Current geographical bindings still govern actual use.

The [wiki review](CEAROI_PHYS_LOG_wiki-ruling-semantic-evidence_v1.md) keeps
full body reading separate from row-title screening and primary ratification.
Its combined scope reads all first 800 unique lines and 320 relevant late
lines, with 508 unrelated late lines explicitly screened only; the exact
custody retains all 580 source snapshots.
It recovers answered pass-direction corrections, the Pirasian's main navigable
system and non-returning Riftlands branches, and dated material/airship rules.
General river-placement flexibility never silently cancels later specific
mandatory systems. No new erodibility, weathering or sediment parameter is
derived from stronger material or biological prose without the author checkpoint.

The [eight physical helpers](CEAROI_PHYS_LOG_physical-helper-evidence_v1.md)
add actual district-loader, rough-membership, sheet-geometry, routing and
thermal-tuning body evidence. Their numerical/control operations and dated
inputs remain distinct from current adoption. A broader symbolic import
index can match the wrong module; its candidates are search leads rather
than certified runtime dependencies. Both readable-source semantic debt and
exact unavailable-source debt remain explicit.

The r25 union subsequently reaches 3,751 scoped source identities, with the
same 59 limited templates separately marked; CSV SHA-256
`aaf3f7e530193f6a79682532e848c0cd0e8f9e60b5d5a432f723058005b9fa35`.
Its 156 fresh hash matches add nine historical geography-control sources and
147 terrain patchers, including their complete embedded code. Root read the
full patcher evidence note and the geography bodies. Proposed interpretations,
confirmed fronts, fraction controls, caller changes and actual process code
remain distinct. Other 270 assigned patchers and the direct-v3 complement are
not promoted by this cutoff. See
[geography controls](CEAROI_PHYS_LOG_geography-control-source-evidence_v1.md) and
[lineage patchers](CEAROI_PHYS_LOG_s12-lineage-source-evidence_v1.md).

The later r32 source union closes4,321 scoped hashes, including4,262 complete
body/transition readings and59 separately limited templates. Root independently
checked its CSV count, state histogram and SHA-256
`bb8d6adbed55eecba40cc914a9082f8a2b2677f1892171367f0ed4ea85e32b59`.
The assigned S12 extension417, direct-v3 complement212 and all-alias S10 set93
are each exactly reconciled under complete-body states. Root read all their
complete evidence notes. Source operations and actual tests differ materially
from some names, headers and completion captions. The later completed legacy82
and three explicit linked code payloads have separate fresh hash maps and await
the next coordinated union. See the [current preservation checkpoint](CEAROI_PHYS_LOG_evidence-checkpoint_v5.md).

The subsequent r39 union has4,598 scoped hashes:4,539 complete body/transition
readings and59 separately limited templates. Root independently checked its
count, unique hashes, limited-state count and CSV SHA-256
`2244e1d4b6c087f5432dfb482980550a9a2f00b9c5a39ee5840e8f1afebb5987`.
It adds277 freshly rehashed identities: legacy82, test85 plus the authentic
recovered epoch test, root's three explicitly linked code payloads and the
completed106-body scratch batch000. Root read all complete evidence notes.
The three linked non-Python-suffix payloads are outside the frozen code-extension catalog
selector's denominator. Partial later scratch batches and completed but
unmerged maps do not silently change this cutoff.

Unionr42 adds the later237 fully read scratch identities after root reviewed
both complete evidence notes and fresh source hashes passed. Its4,835 scoped
hashes comprise4,776 full-body/transition readings and59 limited proofs.
Root independently checked count, uniqueness, limited-state count and SHA-256
`e564ad2478d272a040a82fd2d8a68f5432025e34415b9b98aa24a172dd70195f`.
These finite scratch cohorts total343 of the1,094 previously unread hashes,
leaving751 outside their body closure. The broader source remainder is much
larger and separately inventoried. See the [later checkpoint](CEAROI_PHYS_LOG_evidence-checkpoint_v6.md)
and [all-alias remainder boundary](CEAROI_PHYS_LOG_source-remainder-location-evidence_v1.md).

The literature package additionally includes the complete historical Badlands
v1.0 manual as P33. It does not replace a missing journal original or establish
current installed solver behavior. It adds no adopted material parameter,
architecture or new terrain run. Broader source and documentary reading,
lineage/currentness and original-paper access debts remain explicit.

A further all-alias report selector captures366 exact REPORT.md identities,
388paths and2,066,840bytes from the frozen note catalog, with zero hash errors.
Root completely read capture IDs000-031, with separate exact maps for the
first20, nextfive and nextseven. Report028's333lines were read in four bounded
contiguous ranges. Capture alone is not semantic closure; remaining reports
retain separate assignments and debt. Historical numerical claims, proposed
releases and previous audit conclusions are documentary evidence rather than
new execution, present permission or this audit's final pattern verdict.
See [first reports](CEAROI_PHYS_LOG_report-first20-source-evidence_v1.md),
[following five](CEAROI_PHYS_LOG_report-next5-source-evidence_v1.md) and
[following seven](CEAROI_PHYS_LOG_report-next7-source-evidence_v1.md).

The fixed REPORT capture is now completely read: root000-031 plus the three
disjoint assignments032-139,140-249 and250-365. Root read their full substantive
notes, with any truncated displays recovered in bounded sections. The exact
366-record documentary union is
[report coverage](CEAROI_PHYS_LOG_report-coverage-union_v1.json), SHA256
`492075d4bbc7de09a32a3ed0d49b32bcd239d698d1c528760dd17050155651df`.
This supersedes the partial-report reading checkpoint above, not the limits
on reported scientific claims, currentness or linked payloads. No source-code
credit follows from documentary reading.

Direct core39 complete readings are freshly hash-bound. Stable source union
r46 reaches4,874 unique hashes:4,815 full bodies/complete literal transitions
and59 separately limited typed-literal proofs. Root checked the counts,
uniqueness and CSV SHA256
`66e477780570ceeb4d24e95af544b94dbe2c80e8f59d038f77fc64fb600d45c0`.
Delta inspection order does not establish historical chronology, especially
when comparing MAIN and other-worktree alternates against the active checkout.
The next482 scratch identities and401 shell identities have frozen scopes;
their captured status does not close unread bodies. See
[checkpoint7](CEAROI_PHYS_LOG_evidence-checkpoint_v7.md) for exact boundaries.
Commit `b0f209eeb2421fefaa75a77ae41ffd03e1e030d3` preserves the preceding
45-file audit increment. No push or terrain publication occurred.

All full-LP production, attempt 27 and final sea polygons remain held. No
new architecture or final suspicion verdict belongs in this context until
the required evidence review and later phase gates are satisfied. Stale
materials will be archived only after identity, authority and retained
dependency checks; nothing is moved merely because it is old.
# Audit source checkpoint, 30 November2026

The completed REPORT cohort is366 exact documents. Source map union_r62 now contains6038 unique complete-body/baseline-plus-all-literal-transition readings, zero limited states, SHA256 bb8f7e7f602715165eb0a4a429ab1038de91c15f334a156ffc3ad67a8b21d36c. Exact1094scratch/401shell scopes overlap by10 identities, counted once. The former59 limited proofs were upgraded only after actual complete reading. Original catalog coverage6027/12496 is an accounting boundary, not scientific or production completion. New bounded153/168 source cohorts are active and not credited. See CEAROI_PHYS_LOG_evidence-checkpoint_v8.md for fresh custody, retained failures, availability corrections, substantive distinctions and remaining debt. Phase A/B author checkpoint remains pending; terrain is paused, no Phase C verdict/Phase D architecture adopted.
