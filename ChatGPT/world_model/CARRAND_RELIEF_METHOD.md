# Individual lake relief and outlet support

**Current Saral integration:** The author reduced broad reaches to **10-15 m average depth and 35-40 m deepest points**, retaining the **1.6-6 km widths**, then said "Looks good continue". [Direction v3](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/saral_width_depth_direction_v3.json>) and [continuation with amendment](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/saral_width_amendment_approval_v1.json>) preserve the exact messages and approval scope. [Contract v43](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v43.json>) binds the corrected design: 52 section checks, 16 broad-area checks, 18 renewed lake-mouth checks and 32 composed-bank/lake/island checks pass. Eleven terminal tributary depth tapers are retied; approved upstream geometry and all 66 lower-order branches remain exact. The new paired confluence study passes 93 checks, with 16 further checks confirming broad means of 12.3-13.7 m after joining beds. [The junction-bed plate](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/saral_confluence_review_v2.work/SARAL_CONFLUENCE_REVIEW_v2.png>) now awaits visual review under the standing pause instruction. The broader [depth amendment plate](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/saral_width_revision_review_v3.work/SARAL_WIDTH_DEPTH_REVIEW_v3.png>) records the requested correction. Full-network banks/source fitting, production terrain, estuary and hydraulics remain unfinished; five local reference-water reversals are recorded, not certified. [The audit](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md>) records the averaging-induced bed-shoulder fix, crop diagnostic, evidence and remaining work.

**Current elevation selection:** the author selected the middle family and directed “now proceed”. [Selection v1](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_middle_elevation_approval_v1.json>) binds Carrand ≈645 m, Wuran ≈605 m, Osul 550 m and Saral ≈1,045 m. These are individual design targets; joint surrounding-land fitting is in progress. Older unselected/null-level statements below describe their historical stage, not the current selection. Exact currents, physical pool boundaries, local receiving levels and terrain adoption remain separate.

The author approved the exact Saral–Carrand v3 planform on 10 October 2026. `profiles/saral_connection_approval_v1.json` binds the original plate and vector control without rewriting either proposal artifact. This method continues the accepted four-lake inventory.

## Read-only surroundings survey

`survey_carrand_relief_v1.py` measures the pinned F80 surface around each accepted mask separately. It reuses the twelve-cell, eight-neighbour ring from `l3_heights_v13_v1.py`, whose R12 implementation used surrounding land mean minus 35 m but additionally capped lakes at minimum shore minus 2 m. The later interior producer preserves a ring-mean *delta*, and excludes very large lakes in several paths. Neither producer can be used unchanged to resolve the newly separated giant lakes.

The survey excludes all mapped water and the channel class from the land ring. It reports the complete ring, its class composition, class-12 plain alone, and the one-cell shoreline. The arithmetic mean matches the inherited R12 diagnostic; percentiles show how strongly nearby mountains affect it. The native twelve-cell distance varies with direction and latitude; this is a reproducible inherited diagnostic, not a newly claimed physical buffer size.

A second diagnostic evaluates `max(z,500 m)` on ring land inside the accepted R138 raise mask. Its putative lake level is `max(500 m, mean(ring)-35 m)`. This tests a minimum-floor interpretation only. It does not create a terrain field, select a lake level, preserve relief through a rebuild, repair low shores, or certify a hydraulic grade. Low shoreline deficits are reported explicitly; they cannot be hidden by the legacy minimum-shore clamp.

The falls survey samples the actual registered R138 course and box against native classes, lake identities and F80 elevations. It measures distance to the northern connector using the pinned spherical registration. The old north–south box-centre line is a recorded proposal, not proof of an outlet from freshwater to sea. A new actual outlet course must respect the accepted site and five-step arrangement while connecting correct terminals.

Saral's approved main course is sampled at 65 evenly spaced vertex indices with measured spherical chainages. These are diagnostic samples of inherited terrain, not a reconstructed bed. No depth prior, physical width, discharge or new source of water is introduced.

## Execution and limits

The existing serial owned Windows job enforces one CPU, 256 MiB private commitment, 120 seconds, 8 MiB output and no automatic retry. Terrain rows are read into the bounded pilot crop; no full-sheet resident array is made. Input hashes are checked before and after. The unchanged northern source-view crop is saved with a metadata string for the next review plate. Source/configuration snapshots and failed attempts remain preserved.

Reproduce with the pinned Python 3.13.9 and a fresh report path:

```powershell
python -B ChatGPT/model_update_review_20261009/tools/survey_carrand_relief_v1.py --report ChatGPT/world_model/evidence/carrand_relief_survey_next.json
```

Historical surfaces are not bathymetry. R11's historical 700 m mean / 1,500 m maximum Carrand depth and 500 m northern-lake means are prior-world records, not current topographic estimates. The approved illustrative-bed method still requires its own measured support and uncertainty scenarios. This survey cannot determine navigability, seasonal flows or habitability changes.

## Measured result and the next geographic decision

The [survey](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_relief_survey_v1.json>) completed in 1.90 s, with 151.8 MiB sampled private commitment. No source mask or terrain changed. These numbers describe the pinned F80 candidate, not adopted new levels:

| Lake | Land-ring mean, m | Mean after floor-only diagnostic, m | Diagnostic lake level, m | Adjacent land cells below diagnostic level |
|---|---:|---:|---:|---:|
| Carrand | 382.5 | 546.5 | 511.5 | 15,162 |
| Wuran | 350.9 | 543.5 | 508.5 | 3,636 |
| Osul | 331.9 | 565.0 | 530.0 | 3,018 |
| Saral | 315.8 | 500.0 | 500.0 | 0 |

The floor-only operation flattens every sampled Saral ring cell to 500 m and places its lake below Carrand, contrary to the approved Saral→Carrand direction. It is **not a usable terrain recipe or selected level set**. Preserve and regrade the surrounding land jointly with lake/outlet levels; do not silently reverse the connection, force a shared surface, or use the old shoreline-minimum cap to hide the inconsistency.

The accepted R138 **site remains authoritative**. Its inherited north–south course is a placeholder: the nominal head samples class-12 land at 1,206.4 m, its midpoint is sea, and its nominal sea foot is class-12 land at 293.4 m. None is on the freshwater connector, whose nearest edge is about 45–49 km away. The 117.794 km placeholder cannot serve as a physical lake outlet.

The [outlet proposal reviewed by the author](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_outlet_design_v2.work/CARRAND_OUTLET_PROPOSAL_v2.png>) extends from actual freshwater eastward, with every fall inside the same accepted box. Its [vector control](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_outlet_design_v2.work/CARRAND_OUTLET_PROPOSAL_v2.json>) has SHA256 `890c6d343b1a49442612d5631610ada69e95df3934ae08ce9a9aa2555709f5a0`; the plate has SHA256 `b4785bf7a7b4e2b42ccd035a43a0d2cc80a03c3cc274d40859efb1732035839f`. **The author subsequently accepted this concept with the explicit correction documented below: remove the entire retaining barrier and carry downstream brackish flow northward to the sea.** Saral v3 remains approved.

The outlet is a shape-preserving PCHIP curve through explicit design anchors, single-valued in native x. It is a proposed layout, not a terrain-derived channel. The falls reach measures **41.107389 km**. Set each of head→1, 1→2 and 2→3 to `(length − 2×1.25 km)/3 = 12.869130 km`; the last two gaps are 1.25 km. All meet the previously proposed R139 spacing bands without distorting the site. Nominal drops remain 150/120/60/40/30 m, totalling 400 m; the horizontal platforms are only a schematic. Flowing gradients, pools and absolute elevations require the physical solve. Sub-native cascade detail needs a finer representation.

**62.8 km of the approach-plus-falls centreline crosses cells labelled sea in the inherited source.** The author's correction resolves the geographic reading: this is an open through-channel, with the freshwater/falls/estuarine transition to be represented independently of the old sea label. Preserve natural banks and remove the entire retaining strip; do not recreate a barrier or infer a narrow cut from the schematic centreline. The corrected topology below is an explicit terrain input, but has no physical bank heights, bed or flow grades. R15-1's approximately 20-mile falls width (32.2 km) also conflicts with the later control's explicitly proposed 4 km; physical width remains unresolved rather than inheriting the latter silently.

## Receiving identities repaired in a separate pilot product

`bind_carrand_receivers_v1.py` streams all 118,580 features from the pinned R145 LP control. The accepted mask identifies **28 primary mouths at Osul and six in the northern canyon/lake corridor**, covering **3,074 and 867 features respectively**, or all **3,941** lake-rooted features. Every primary mouth is already inside its receiving native cell; no nearest-neighbour fallback or mouth movement was used. All parent chains are resolved and acyclic.

The [binding payload](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_receiving_bindings_v1.work/CARRAND_RECEIVING_BINDINGS_v1.json>) preserves exact primary mouth coordinates, child parents/junction stations, relative depths and historical absolute values as explicitly labelled baseline fields. Resolved absolute levels remain null. Primary beds will reference their own receiver; children will reference the parent's bed at their own junction. **The six corridor roots must use individual local reach levels**, including any lower outlet, rather than a common ≥500 m lake marker. For example, `LP_trunk_771` actually joins the connector at native `(1594.003,4397.882)`; it is not a Carrand-shore mouth. No inherited control file changed. These are authored glacial-valley receiving relationships, not a hydrological catchment graph or discharge inventory.

The binding run took 4.60 s. The [independent continuation check](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_continuation_verified_v2.json>) passes **18 checks** in 3.94 s: exact approval/artifact hashes, source feature membership and mouth/junction carry, receiver continuity, acyclic exported parents, no stale absolute levels or common corridor floor, falls-site membership, independent spherical length, five-step station arrangement and nominal vertical closure. It imports neither design producer nor binding producer. The independently measured length is 41.1073890189079 km. This does not prove bank reconstruction, actual grade, hydraulic closure, catchments or terrain acceptance.

The first checker failed while serializing NumPy Boolean values to JSON. Its failed record and source are retained. Version 2 converts only the check-result scalar types to native Booleans before writing; no numerical threshold or geometry changed. Outlet renderer v2 only moved two profile labels out of the plotted line; its vector control is byte-identical to v1. Both plates remain preserved.

## Author correction: open channel and northward estuary

The [marked author image](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/Cearoi reference images/CARRAND_OUTLET_PROPOSAL_v2 correction.png>) has SHA256 `053e98a8db95205187b9e597051a2456d2a44b858464a770849a0356a012243a`. All pixels outside the annotation search region match the original proposal exactly. Its black rectangle registers to native bounds `(y0,y1,x0,x1) = (1540.25,1595.5,4556.25,4569.5)`, using the saved panel origin and four display pixels per native cell. The image is retained unchanged.

`correct_carrand_outlet_v3.py` removes every dry cell between the existing connector water and eastern water within that mark. The separate [native topology patch](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_outlet_corrected_v3.work/CARRAND_OUTLET_TOPOLOGY_PATCH_v1.npz>) changes **143 class-12 cells across 44 consecutive rows**, area **335.161036 km²**. Its half-open bounding box is rows 1545–1589, columns 4560–4568. The crop is 980×1280 at native origin `(1180,3400)`; `remove_artificial_barrier` and `wet_after` are Boolean arrays. Patch SHA256 is `91fb04f6e9141d12ee44780de6ad4849493ce2fec50bf62a0c37551ba1b17275`. The operation retains all existing water and all unmarked natural banks; it opens the full strip rather than one small incision. Wet connectivity does not assign one elevation or ocean identity to the four lakes.

The [corrected control](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_outlet_corrected_v3.work/CARRAND_OUTLET_CORRECTED_v1.json>) has SHA256 `ff498f68d90c55bbbdf2e2ff47237a36d78df1ef8a93ccade4cfb3b43d5cd6c9`. It preserves the falls curve, stations and red box exactly. From the falls foot `(1569,4621)`, a verified path through existing water proceeds north to `(1450,4650)`. This guide illustrates the directed downstream connection; it is not a fixed current centreline or mixing boundary. The brackish-to-marine colours in the [confirmation plate](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_outlet_corrected_v3.work/CARRAND_OUTLET_CORRECTED_v1.png>) are qualitative. Plate SHA256 is `19dab297f2ec42b982d2317f1663cd83125dd4a2dac5f0982b38238c154f8eb6`. Salinity values, mixing extent, tides and local estuary levels remain null. Mean sea level remains 0 m; it does not automatically fix the falls tailwater at 0 m.

The [bounded correction](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_outlet_corrected_v3.json>) completed in 1.14 s under the unchanged operating caps. The [independent verifier](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_outlet_correction_verified_v1.json>) passes **17 checks** in 0.53 s. It independently reconstructs the full removal by row patterns, compares before/after four-neighbour connectivity, checks the northward existing-water path, recomputes the spherical area (relative difference `2.12e-13`), verifies exact artifact/source hashes, and confirms unchanged falls geometry and all 34 receiving mouths. Both jobs ended with zero active children. These tests certify the semantic patch and its provenance, not physical flow or a finished terrain build.

The first two attempts are retained with their failed receipts. The source crop stores `land_final` as binary `uint8`; bitwise inversion therefore produced 254/255, not logical dry/wet values. The guard rejected the empty strip extraction before creating a patch. Version 2 added diagnostics; version 3 validates the 0/1 domain and converts it to Boolean before inversion. No threshold or author mark was relaxed. The verifier uses an independent explicit `land == 0` expression and imports no correction producer.

Current machine pointer: [system contract v11](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v11.json>). The outlet interpretation is resolved by the author's direction; no repeat approval is required for this correction. Next resolve physical grades, channel/bed dimensions, individual internal pools/reaches and coherent four-lake/land profiles; propagate receiving levels parent first; supply current catchments, compatible forcing and independent ledgers. Apply the patch through repaired terrain/partition producers, without recreating the retaining strip. Original F80 terrain, partition and controls remain unchanged. The stale medium runner remains prohibited until its integration and completion/recovery contract is repaired.

## Approved geography and northern reach inventory

The author subsequently said **“looks good make sure this is marked as the geography for the carrand falls and proceed”**. [Falls geography approval v1](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_falls_geography_approval_v1.json>) binds the exact corrected plate, control and patch. The open channel, five-falls geography and northward estuary are now author approved. The original generated assets retain their historical labels; the approval record supplies their current authority. R138/R139's approximate 400 m descent to sea level remains the vertical requirement. No new geography question is pending.

Continuation produced an explicit northern bookkeeping network from the accepted water footprint. [Control](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_reaches_v3.work/CARRAND_NORTHERN_REACHES_v1.json>) SHA256 `f113ca6dc41399565394d1590b7fffb53bec9d60f1eb6abaef229cbdda03d2ab`; [ownership payload](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_reaches_v3.work/CARRAND_NORTHERN_REACHES_v1.npz>) SHA256 `cf907ca9707b52244dc180b691e6da385f2861fc89ac6b18fcb8314cd7869579`. The [readable reach plate](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_reaches_plate_v2.work/CARRAND_NORTHERN_REACHES_v2.png>) shows the five reaches and two junctions; it adds no water, dam or physical shoreline.

| Reach | From → to | Raster guide length, km | Existing water assigned, km² |
|---|---|---:|---:|
| R1 | Carrand port → junction 1 | 1,075.3 | 58,020.6 |
| R2 | Junction 1 → falls head | 311.8 | 32,152.3 |
| R3 | Junction 2 → junction 1 | 13.9 | 292.0 |
| R4 | Osul port → junction 2 | 250.7 | 17,289.2 |
| R5 | Wuran port → junction 2 | 546.2 | 44,819.9 |

The upstream analysis contains **61,114 wet cells**: all **60,049** original code-5 cells plus **1,065** wet approach cells, including the approved 143-cell barrier removal. It stops at the falls head; the already approved falls and estuary remain separate downstream features. Each route starts on the accepted P1–P3 mouth section at an actual lake contact. Positive spherical edge lengths and a clearance preference select a deterministic eight-neighbour guide; diagonal steps are forbidden where they would cross a dry corner. The three routes merge into an acyclic tree. An independent cardinal flood also connects every selected lake mouth to the falls. Water cells receive the nearest guide's reach by in-water distance; shared junction cells belong to the downstream reach. This is a numerical partition for local profiles and ledgers, not approval of new channel-centreline geometry or a fifth level pool.

The first attempt rejected six cells disconnected from the corridor. The second retained fragments explicitly but then selected one of those cells as Carrand's representative mouth. A [read-only diagnosis](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_connections_inspected_v1.json>) established that the six cells are on the lake side of the P1 bookkeeping cut, connected through Carrand itself. There are no diagonal-only contacts in this domain. The corrected selector chooses among the **36 through-channel Carrand contact cells**; all **42** original contact cells remain water. The six lake-side pixels cover **16.993 km²**, retain original feature code 5, and receive separate ownership code 201 linked to Carrand's individual surface. Wuran has 69 through-channel contact cells and Osul 57. No water cell was discarded, bridged, moved or raised. Both failed attempts remain preserved.

Five corridor-root valleys (`LP_trunk_761`, `_762`, `_766`, `_769`, `_771`) bind to R2; `LP_trunk_775` binds to R4. Their exact mouths remain fixed. All **867** family features are accounted for by root identity. The corresponding shortest water distances from mouths to guide stations are **51–148 km**, so these are local side-water relationships: a future producer must resolve the side-reach/pool surface, not blindly sample the spine or apply a ≥500 m lake marker. The 28 Osul-rooted families remain bound to Osul. Primary depth below the local receiver and parent-first child-bed propagation remain separate required operations.

The direct native guides from lake mouths to the falls head total **1,387.1 km from Carrand**, **871.9 km from Wuran**, and **576.4 km from Osul**. These are raster-support measurements, not survey-grade river lengths. R12 requires progressive descent in connecting channels while lake surfaces remain tied to their own plains. Each lake is ≥500 m; the nominal falls head is about 400 m, leaving at least about 100 m of total descent along each upstream route at the minimum lake level. This is an available-drop constraint, not an imposed linear gradient, common lake level or selected drop distribution. Saral must remain above Carrand along its separately approved route; the failed floor-only recipe still cannot be adopted.

The saved reach records include separate historical class-12 plain-ring statistics. These range from about 220 to 338 m in the unraised source and are support observations only. The earlier per-lake **all-land** ring diagnostic is not identical to R12's **plain-only** mean; the separately measured class-12 means are Carrand 381.3 m, Wuran 345.5 m, Osul 323.4 m and Saral 315.8 m. Future lake/land fitting must use the declared support, retain relief and reconcile low shores; neither statistic is a current lake level or a bed-depth estimate.

[Build v3](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_reaches_v3.json>) took **1.45 s / 128.5 MiB** sampled private commitment. The [independent check](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_reaches_verified_v1.json>) passes **20 checks** in **0.94 s / 61.4 MiB**, with zero active children after both jobs. It imports no reach builder, independently floods cardinal connectivity, integrates areas and sums spherical segment lengths, and checks source/approval hashes, exact ownership, lake-side pocket semantics, acyclicity, no dry-corner crossings, unchanged mouths and all descendants. The second plate only separates labels and adds lake names using these saved data; its bounded render took 0.64 s. The first render command had a syntax typo caught before a job launched; this was corrected before the successful render. None of these checks certifies physical water levels, internal pool boundaries, beds, catchments, discharge or integrated terrain.

The R1–R5 inventory above is preserved as measured bookkeeping evidence. Its physical continuation is superseded by the author's subsequent broad flow guidance below; do not use its junction coordinates, lengths or nearest-spine stations as fixed design constraints.

## Author-directed broad confluence placement

The author supplied [the flow-direction image](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/Cearoi reference images/CARRAND_NORTHERN_REACHES_v2 flow direction.png>), SHA256 `7678ed7562c651bec4540cd409dfaa710989e1bdc5d63b681569cd900350c813`, and clarified: **“these are broad, not precise currents, but they show more accurately where flows combine then the first.”** The drawing sets the following order and approximate placement:

1. Wuran flows east and Osul south to combine in the western marked area.
2. Their combined flow moves east-northeast to meet the northbound Carrand flow in the second area.
3. All three flows then turn northeast toward the approved falls; beyond the falls, the approved brackish-to-sea passage continues north.

[Flow control v1](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_flow_guidance_v3.work/CARRAND_BROAD_FLOW_v1.json>) has SHA256 `8e82564363f50effcb609b51d4bda1a3bbd1b84d68712bfac2d2fba291040929`. The source image is exactly the known 1770×1250 plate outside its map panel; 18,046 map pixels carry the annotation. The source renderer's panel transform registers the two symbols near native `(1686,4245)` and `(1662,4348)`. These are **locators only**. Exact physical points, confluence boundaries and quantified positional uncertainty are explicitly null. Neither symbol sizes nor arrow widths define a physical extent; their centroids must not become rigid solver nodes. The author did not supply exact currents, velocities, numerical grades or new channel outlines.

The [confirmation plate](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_flow_guidance_v3.work/CARRAND_BROAD_FLOW_v1.png>) replaces the old partition colours and computed spines with broad arrows and locator symbols. Its SHA256 is `593509714d9a333cc07cd0ed9705a39f5ab58fe3ef59d143faa0c0a3fa605ec2`. It is a rendering of the recorded direction, not a new geography approval request. The earlier precise bookkeeping junctions, native reach-ownership raster, guide lengths and mouth-to-spine stations are retained as historical evidence but retired from current physical input selection. The old five-edge topology had the same combination order; the author's placement is more accurate, particularly the western Wuran–Osul meeting area and the following combined reach.

All six corridor-root mouths and all 867 family features are preserved. Their current local reach IDs, stations and receiving surfaces are null pending refined water geometry; they must not inherit the superseded nearest-spine assignments. The separate named-lake masks, 28 Osul-rooted primary mouths, six Carrand-side bookkeeping pixels, approved Saral route, approved falls layout, removed retaining barrier and northward estuary remain unchanged. Downstream elevation inequalities follow the directed graph, with no numerical gradient or shared lake level imposed.

The [bounded application](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_flow_guidance_v3.json>) took 0.53 s. The [independent check](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_flow_guidance_verified_v1.json>) passes **16 checks** in 0.43 s, including original plate registration, separately measured symbol colours, exact author clarification, directed acyclic combination order, unchanged source/approval hashes, preserved mouths/families and absence of precise-current or physical-adoption claims. Both jobs ended with zero active children. Two prior symbol-classifier attempts are retained: they assumed brighter red than the first marker actually uses. A bounded diagnostic measured the two marker colours as RGB `(181,0,9)` and `(255,4,0)`; the third profile explicitly covers them. This fixes image-symbol identification only and does not relax a physical geometry condition.

Continue from [contract v11](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v11.json>): shape natural reaches, broad internal pools and side-water connections following the approximate confluence areas; jointly fit each lake and its surrounding plains above the ruled floor; then grade and bind local receivers toward the accepted falls. Preserve mouth depths and propagate parent beds only after those local datums exist. Compatible forcing, incremental catchments, bed uncertainty, recovery and per-feature/system ledgers remain required before a physical solve or terrain rollout.

## Accepted broad flow; internal expansions and elevation study

The author’s “accepted, proceed” is bound by `profiles/carrand_broad_flow_approval_v1.json` to the exact displayed broad-flow map and control. It retains the explicit broad-direction qualification. There is no repeat review of the accepted combination order pending.

The new [study plate](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_pool_profile_study_v1.work/CARRAND_POOL_PROFILE_STUDY_v1.png>) and [control](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_pool_profile_study_v1.work/CARRAND_POOL_PROFILE_STUDY_v1.json>) are **unselected design hypotheses**. They preserve all source water footprints and exact approved falls/Saral geography. The northern analysis domain has 61,108 directly connected cells; the six Carrand-side cut pixels retain their separate lake-level binding.

### Morphology and broad routing

A distance-to-bank survey uses the complete wet geography, including lake water across the bookkeeping cuts. A local anisotropic metric at native row 1700, column 4250 gives about 2.246 km north–south and 1.101 km east–west per cell. This approximation guides morphology only. Course lengths and geodesic zone expansion use the registered spherical metric, with eight-neighbour routes prohibited from crossing dry corners.

The 25 km clearance cores with at least 30 cells identify a continuous northern core and **five local expansions along Carrand’s northbound arm**, labelled C1–C5 from south to north. Each core expands at most 25 km through existing water into an analysis zone. These are neither shore edits nor inferred impoundment boundaries. The 20/25/30 km sensitivity survey shows that some expansions merge at the lower threshold and most smaller cores disappear at the higher one. C4 is especially threshold-sensitive. Five is a useful study decomposition, not a claim of five proven hydraulic lakes. Both confluence areas remain within the broad continuous northern water body; no divider is introduced between them and no common level is imposed across it.

A separate guide tree measures possible longitudinal profiles. Designer-selected 50 km search neighborhoods around the two broad locators allow water-following routes to combine in the proper order. The resulting study junctions are native `(1669,4268)` and `(1662,4333)`, deliberately not the marked centroids. These coordinates and search radii are **not author approvals, physical area boundaries or uncertainty bounds**. The tree has five reaches, follows wet cells throughout, has no crossing interiors or cycles, and retains the required Wuran+Osul → Carrand → falls order. Its raster guide lengths are study quantities, not final river survey distances.

### Illustrative vertical alternatives

The approximately 400 m falls-head anchor and 500 m minimum named-lake level follow the standing vertical direction. The profile construction itself is an explicit design hypothesis: use one base gradient that puts the lowest independently calculated northern lake at 500 m; compare 1×, 1.5× and 2× that gradient. Within C1–C5, use one fifth of the connecting-reach gradient, so more descent occurs between expansions. The broad northern water retains a positive downstream gradient. Saral uses the same comparison gradient along its approved 1,717.7 km course. This assumption does **not** establish that Saral must have any particular height.

| Lake | Lower family | Middle family | Higher family |
|---|---:|---:|---:|
| Carrand | 565 m | 645 m | 725 m |
| Wuran | 535 m | 605 m | 675 m |
| Osul | 500 m | 550 m | 600 m |
| Saral | 830 m | 1,045 m | 1,260 m |

Values are rounded to 5 m for review; saved calculation values retain reproducibility. These are **design alternatives, not statistical confidence limits, calibrated hydraulic predictions or author-selected surfaces**. None is placed in production lake-level fields. Gradients remain positive, junction heights agree between branches, all named lakes meet the floor, and Saral lies above Carrand. Falls drop allocation and local estuarine tailwater remain unresolved.

R12 requires each lake’s own surrounding plain mean about 35 m above its surface. In the middle family, the required means are approximately 680 m Carrand, 640 m Wuran, 585 m Osul and 1,080 m Saral. These are support requirements, not constructed terrain. A uniform vertical shift satisfying those means leaves maximum measured low-shore deficits of about 262, 225, 204 and 83 m respectively. That relative deficit is invariant under a uniform shift. The next step must fit the regional shores and inland plains together, preserve intended relief and open water passages, and respect the ≥500 m plain floor; neither a hard `max(z,500)` nor a retaining wall resolves the design.

The six exact corridor receiving mouths now have separate provisional local-bay IDs. Their depths relative to local receiving water and all 867 family features remain unchanged. Actual local surfaces and absolute mouths remain null. Do not assign these side bays distant guide elevations merely because they occupy the same broad northern morphology region.

### Evidence and continuation

The bounded morphology survey took 0.78 s; the study build took 1.29 s; the [independent saved-output check](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_pool_profiles_verified_v1.json>) took 0.99 s and passed **23 checks**, including original hashes/approval scope, exact connected domain, wet paths/no dry-corner crossings, spherical lengths, accepted combination order, monotone profiles, individual lake floors/Saral descent, plain-mean support deficits and exact mouth/depth/family preservation. All jobs ended with zero active children under the existing one-CPU/256 MiB/120 s limits. This is not a hydraulic solve, physical bank-fitting proof or production recovery test.

Continue from contract v11. Fit joint lake/shore/plain alternatives and independently supported Saral grade; resolve each side bay’s local datum; then carry relative mouth depths/parent beds, illustrative bed uncertainty, incremental catchments, compatible forcing and ledgers through the repaired runner. Existing approvals remain authoritative; study geometry and numbers remain unselected until the applicable physical review. The old shared lake ID and removed retaining strip must not return.

## Historical middle support with equal twelve-cell bands (superseded below)

The author selected **“the middle family on elevation”** and directed **“now proceed”**. The exact plate/control binding is `profiles/carrand_middle_elevation_approval_v1.json`. Keep its underlying lake values for reproducibility and its approximately 645/605/550/1,045 m display values for review. No additional elevation selection is pending.

### Why a new plain base is required

A bounded feasibility survey found class-12 ring heights up to 1,826 m near Carrand and 1,858 m near Osul. Even putting the entire plain ring just 2 m above its selected lake, while only raising existing values, gives minimum means of about 681.15 m and 604.55 m respectively, above their required 679.60 m and 585.00 m. This comparison adds an **all-ring-above-water condition**, stronger than the historical one-cell shore rule; it does not prove that every conceivable shoreline-only fit is impossible. It does prove that blindly lifting the whole inherited ring while retaining all of its absolute high values cannot produce the chosen near-water plain design. The scaffold therefore specifies a **new source-stage plain datum**, leaving separate feature relief to the rebuilt producers. It is not an instruction to lower existing mountain summits or post-process the candidate terrain arrays.

### Saved control contract

[Scaffold v2](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_land_scaffold_v2.work/CARRAND_MIDDLE_LAND_SCAFFOLD_v2.json>) and its NPZ contain:

- **245,799 native class-12 plain-ring targets** over about **727,757 km²**, exclusive to one of the four lakes, inside the registered raise extent, outside all water and the removed retaining strip.
- **23,525 one-cell dry-shore minimum-height constraints**, of which **92 are nonplain Carrand shore cells**. Those 92 receive only a minimum requirement; the scaffold never substitutes heights for their terrain features.
- A small regional plain-datum lattice sampled every eight native cells, with interpolation-support validity. That validity is **not** a write mask; the native predicate still requires R138 coverage, dry land, class 12, water code 0 and exclusion of the removed barrier.
- Exact native indices, per-lake membership, native shoreline shells, full source identities, selected-level authority and a plain-only consumer rule.

The near-shore construction follows the inherited twelve-cell, eight-neighbour R12 ring. It combines a 2–3 m immediate plain-shore margin, a progressive inland rise and bounded variation derived from the inherited alongshore plain pattern. The rise amplitude is solved separately for each lake so its arithmetic plain-ring mean equals its selected surface +35 m. The texture fraction 0.25, minimum shore margin 2 m, coarse spacing and smoothing are explicit **implementation hypotheses**, not new author-selected physical values. Native shell distance is not a constant-kilometre buffer or a prescribed physical slope.

| Lake | Selected water surface, rounded | Fitted plain-datum mean, rounded | Immediate plain-shore clearance, minimum |
|---|---:|---:|---:|
| Carrand | 645 m | 680 m | 2.03 m |
| Wuran | 605 m | 640 m | 2.13 m |
| Osul | 550 m | 585 m | 2.37 m |
| Saral | 1,045 m | 1,080 m | 2.01 m |

The saved float32 target means differ from the selected full-precision requirements by less than 0.000001 m; this establishes deterministic control fitting, not physical accuracy at that precision. All supplied plain controls exceed 500 m. The rebuilt plain-base targets are lower than F80 at 9,990 Carrand, 3,109 Wuran and 3,795 Osul ring cells; the largest base replacement is about 1,222 m. **Those are source-datum changes, not authorized final terrain lowering.** A consumer must preserve authored relief and produce a new reviewed terrain candidate. Saral’s targets are all above the inherited plain values.

The broad regional lattice is smoothly interpolated between the lake-associated outer plain datums. The exact native ring targets are supplied separately. Their joins to that lattice, nonplain features and the full R138 boundary are **not yet constructed or proven seamless**. The lake-support crop does not cover every cell of the full registered raise extent. These limitations prevent the scaffold from being mistaken for a production-ready terrain field or a completed hydrologic surface.

### Checks and continuation

The [independent verification](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_land_scaffold_verified_v1.json>) passes **20 checks**: exact author selection and source hashes, native registration, exclusive plain and shore membership, 500 m control floor, each lake’s separate +35 m plain mean, shore minima, an independent reconstruction of the saved formula, reported rebase differences and unchanged source arrays. All jobs were bounded by the existing one-CPU/256 MiB/120 s policy and finished with zero active children. Build v2 took 4.34 s; independent verification took 4.45 s.

V1 is retained as an earlier generation. Visual review caught misplaced map labels and display of the old code-6 locator; v2 corrects the labels, draws the approved Saral v3 vectors, and makes the native application predicate explicit. **Its numerical payload is byte-identical to v1**, SHA256 `f77994d56a2dea7f9c4426f9c6ffa8aaf5862e3d671e43752be39b6dff2fd5f1`. Current plate SHA256: `1f77e3b3cd67cc9f8f09db883a1f52d3b67ba6202c462d05aac90e5dc2815ab7`. No original terrain, semantic mask, approved geography or glacial receiving control changed.

Reproduce in a fresh evidence path using the pinned interpreter:

```powershell
& 'C:/Users/Zakalwe/AppData/Local/Programs/Python/Python313/python.exe' -B ChatGPT/model_update_review_20261009/tools/build_carrand_land_scaffold_v2.py --report ChatGPT/world_model/evidence/carrand_land_scaffold_next.json
```

Continue from contract v11. Add a compatible source-stage consumer with explicit dependencies, carry the new plain bases through feature generation rather than pasting over F80, and prove exact final lake levels, dry shores, plain means, terrain seams and relief on bounded windows before wider execution. Then resolve channel/local-bay datums and relative bed propagation. The stale full chain remains unsuitable; bed/forcing/catchment/ledger and recovery requirements remain. The selected elevation family and accepted broad routing do not need another approval round.


## Current middle treatment: variable physical inland grades

[grade direction v1](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_shore_grade_direction_v1.json>) binds the author’s correction and clarification. “Grade” means the land rise inward from the shoreline. Both the average by lake and local sectors within a lake must differ, following terrain. The selected water elevations remain unchanged.

The v3 producer replaces the equal-width twelve-cell construction with separate physical inland aprons. Each first dry shoreline cell is a control anchor. A spherical nearest-anchor lookup gives inland distance in kilometres, at native raster shoreline precision. The nominal widths are 48 km Carrand, 34 km Wuran, 18 km Osul and 25 km Saral. These assignments are implementation choices. Width varies smoothly in the sampled terrain-context field: `width = nominal_width * exp(-0.55 * terrain_score)`.

Terrain score comes from local **land-only** F80 height variation, using a four-native-cell sample and a three-coarse-cell Gaussian standard deviation. Water values are excluded from both moments so obsolete water levels cannot manufacture a bank. Logarithmic relief is bilinearly sampled at each shoreline anchor and robustly scaled within each lake. More local relief produces a narrower, steeper approach; less relief produces a wider, gentler one. This supplies geography-dependent variation without arbitrary angular sectors or random noise. Historical terrain supplies a relative context cue, not approved final heights.

For normalized inland distance `u = distance / local_width`, the curve is `lake + margin + amplitude * [u + curvature*u*(u-1)]`, where margin is 2–3 m and curvature is 0.3 times terrain score. Its inward derivative remains positive for every local context. Amplitude is fitted separately so each lake’s **own variable-apron plain mean** is its selected water elevation +35 m. R12 prescribes the own surrounding-plain relationship; the twelve-native-cell width was inherited implementation support, not a fixed physical distance. Its count/intersection diagnostic is retained in each v3 lake record and is no longer the mean-fitting support.

| Lake | Mean inland approach | Local 10th–90th percentile | Median apron width |
|---|---:|---:|---:|
| Carrand | 1.6 m/km | 1.3–2.2 m/km | 48 km |
| Wuran | 2.4 m/km | 1.9–3.1 m/km | 34 km |
| Osul | 4.4 m/km | 3.4–5.6 m/km | 18 km |
| Saral | 3.0 m/km | 2.3–3.8 m/km | 25 km |

These statistics equally weight native shore anchors and measure full-apron inland rise divided by local width. They are neither shoreline-length-weighted statistics nor hydraulic gradients. The preview uses the same kilometre/metre axes for every lake and plots actual gentler, median and steeper anchor profiles. Map colours show local approach grade, not finished terrain elevation.

The payload contains **362,021 exclusive native plain controls**, over **1,089,896 km²**, plus the same **23,525 dry-shore minimum constraints** as v2. No apron control touches the crop boundary. Every supplied plain target exceeds 500 m, and each own plain mean matches its selected lake +35 m to within 0.01 m control tolerance. Nonplain shore cells retain lower-bound constraints only; existing terrain features are not replaced. Sources, separate water masks, the removed barrier and approved river/falls geometry are preserved. Earlier v1/v2 artifacts remain intact.

[independent verification v2](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_land_scaffold_verified_v2.json>) passes **26 checks**, including exact author scope, selected elevations, unchanged shore membership/minima, full new apron membership, spherical distances, local terrain dependence, substantial within-lake slope variation, distinct lake-average grades, monotone individual profiles and saved metrics. Build v3 took 12.58 s; verification v2 took 9.80 s. Both ran under the unchanged one-CPU/256 MiB/120 s limits and ended with zero active children.

Reproduce with fresh evidence paths, serially:

```powershell
& 'C:/Users/Zakalwe/AppData/Local/Programs/Python/Python313/python.exe' -B 'ChatGPT/model_update_review_20261009/tools/build_carrand_land_scaffold_v3.py' --report '<fresh build receipt path>'
& 'C:/Users/Zakalwe/AppData/Local/Programs/Python/Python313/python.exe' -B 'ChatGPT/model_update_review_20261009/tools/verify_carrand_land_scaffold_v2.py' --report '<fresh verification receipt path>'
```

The verifier binds the saved v3 generation, so rebuilding into another directory requires an explicitly versioned verification binding. Nearest-shore context remains discrete: positive sector profiles do not prove smooth cross-sector joins, an actual drainage path or a completed terrain gradient. The production consumer must blend those joins, preserve authored mountain/rough-country relief, carry the full R138 region and verify resulting shore profiles. Current machine entry is contract v12; the old unmodified production chain must not be launched. Terrain adoption, local receiving datums, beds, forcing, catchments and physical ledgers remain separate.


## Source-boundary integration: native windows and explicit datum carry

[contract v13](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v13.json>) binds the current source candidate manifest under `ChatGPT/model_update_review_20261009/terrain_candidates_v2/`. The four successors are `l3_uplift_field_v26_carrand.py`, `l3_mountain_lem_v44_carrand.py`, `l3_seam_grade_v8_carrand.py` and `l3_plains_stage_v10_carrand.py`. They import `tools/carrand_source_support_v2.py`. These are opt-in local candidates; the installed historical producers and medium chain remain unchanged.

The native input inspection reads the real `uplift_field_20260927_v2_lp` field, produced by **v20**, and the actual v17d reference. It finds **60,920** of the 362,021 class-12 apron controls in generated upland/feature domains: Carrand 43,710; Wuran 10,927; Osul 6,283; Saral zero. Class 12 alone is not a safe permission to flatten those cells. The source hook separates genuine plains from `upl_type > 0`, `lem_extra` and drawn feature classes. Protection flags are retained, but protected *plain* shore ground receives the authored new datum instead of preserving obsolete low shore heights.

The remaining **301,101 genuine plain controls** are fitted to their own lake +35 m. This requires rise multipliers of approximately 1.02535 Carrand, 1.06476 Wuran, 1.05038 Osul and 1.00000 Saral relative to the previous all-class-12 scaffold. The middle design’s different lake approaches and terrain-dependent local variation remain. These are source-ownership calibrations using the historical field, not newly author-selected heights. Recompute against fresh C26 ownership before production.

C26 carries a regional datum increment into feature starts, ceilings, upland means/peaks, lone targets and active canyon-base references together. It leaves relative canyon height, uplift/erosion parameters, feature IDs, protection and outlet flags intact. The 8,424 m planetary cap limits the *same applied increment* to base and summit; an incompatible dry-shore minimum raises an error instead of silently crushing relief. Genuine plain cells take the new base; the four accepted lake masks take their individual selected surface heights in the source fields. This does not carve an outlet bed or migrate the legacy lake-ID raster.

D44 and seam8 read the carried reference instead of reloading obsolete absolute heights. The island pre-raise previously multiplied an absolute peak by 0.85, attenuating a raised datum. The candidate applies that fraction to the pre-rise height and adds the entire new datum increment. F10 uses the carried plain base when its historical v13 reset is eligible, preserves the original feather-band classification, and inherits the corrected reference. These changes address source-input loss; they do not prove the erosion, fitting or later interior stages preserve all required physical constraints.

### Bounded native evidence

Five 128×128 windows cover each lake’s shore plus a Carrand feature shore. The worker evaluates the **actual candidate C/D/F assignments** on saved native arrays, not a full invocation of those producers. Independent checking also evaluates the actual seam-reference assignment. [source-window preview](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_source_carry_v3.work/CARRAND_SOURCE_CARRY_v3.png>) shows before/after *initial source fields*, not final terrain.

The first source-boundary proof passed its limited numerical checks but its preview exposed an abrupt Osul step at the R138 edge. It is retained with a visual-finding record and is not accepted terrain. The correction adds a smoothstep transition over **32 native cells outside the raise**, with full weight inside and zero at the outside edge; lake water and the removed barrier remain excluded from land support. A full-grid distance transform in attempt v2 exceeded the 256 MiB memory budget and stopped with zero active children. V3 computes that same finite-support transition on 256-cell blocks with 33-cell halos, without changing resource limits. The failed attempt remains preserved.

V3 passes **11 source-boundary checks** in **3.58 s**. The [independent source verification](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_source_carry_verified_v1.json>) passes **22 checks** in **1.19 s**. The measured maximum step attributable to the raise across the sampled Osul boundary falls from **451.69 m to 7.46 m** between adjacent native cells. This is a local source-field comparison, not a global seamless-terrain certificate or a slope measured in metres per kilometre. Each saved dry-shore constraint holds in the sampled source starts and references; selected water levels are preserved.

Every window has an immutable signed checkpoint. A separate process reopens all five, validates the chain and source binding, recomputes each stateless carry operation and obtains identical arrays. This proves replay of these source operations. It is **not** an intentional kill/restart test of a terrain solver or proof of reboot recovery. All runs obey the existing one-CPU/256 MiB/120 s policy, with zero active children at completion. Numerical NPZ/PNG/checkpoint blobs remain local managed assets; small metadata and source snapshots are in Git.

### Next implementation boundary

1. Build a bounded **fresh C26 field** with exact dependency selection and re-evaluate real feature ownership and the genuine-plain mean calibration. The five window packs are registered pilot inputs, not whole-sheet packs.
2. Exercise complete D/seam/E/F stages on compatible source windows, preserving native geometry, feature relief and the selected lake/shore constraints. Verify cross-sector and raise-boundary joins over the full R138 extent. Current evidence stops at input/restore boundaries.
3. Migrate production lake IDs, later interiors/integrity references, the open-channel topology and actual outlet/receiver beds. Glacial admission/floor handoff defects, local northern receiver levels, forcing and catchments remain unresolved.
4. Prove strict dependency completion and interruption/recovery on the actual evolving terrain state before a wider build. No full-stage or whole-chain acceptance has been granted by this source proof.

Reproduction uses the pinned Python interpreter, serial jobs and fresh report paths with `tools/inspect_carrand_source_support_v1.py`, `tools/prove_carrand_source_carry_v3.py` and `tools/verify_carrand_source_carry_v1.py`. The verifier explicitly binds the saved v3 generation. Source candidate preparation is deterministic, refuses existing destinations, and never runs the candidates or replaces originals.


## Actual erosion and dry-shore integration, 10 October

Contract v14 adds evolving terrain to the previous source-boundary proof. Five native 128-by-128 windows use the saved v20 source ownership with the v3 datum carry, native LP geometry and held outer edges. Six steps use inherited driver parameters: dt=100,000 years, K=0.00125 times the source field, D=0.3 times the source field and uplift=0.0006 m/year times the source shape. This is an integration test, not a calibrated chronology or convergence claim. Active feature cells number 2,321 Carrand, 3,226 Wuran, 2,906 Osul, zero Saral and 3,364 at the Carrand feature shore. Saral is a passive control; its plain erosion was not simulated.

The first run preserves water and held plains but fails an independent dry-shore check: the Carrand feature shore falls 1.7877 m below its minimum. That minimum includes a dry-shore margin; this is not 1.7877 m below lake water. The failed v1 verification and all original states remain retained.

The opt-in `terrain_candidates_v3/cearoi_erosion_v8_carrand.py` is generated from the complete v6 D8 loop behind v7. With no floor, or an all-negative-infinity floor, it delegates to v7 unchanged and matches the installed engine on all five windows. With a floor, `tools/carrand_erosion_floor_v1.py` restricts incision before eroded volume and sediment routing are calculated. Upstream donors see the constrained downstream height. Diffusion gives all outgoing faces a shared donor factor based on available material above the minimum, with equal and opposite transferred volumes at each face. It does not add final-raster fill, pin an entire bank or modify water. An independent four-face test with unequal cell areas proves both the donor bound and volume conservation.

These floor kernels are explicit Python/NumPy pilot code; the existing flood, receiver, accumulation and sediment kernels stay compiled and checked. Active floors currently support only D8, drain mode, no longitude wrap and zero terminal denudation. Unsupported routing and conflicting initial beds/ceilings are refused. D-infinity, isotropic resampling and later fits need their own floor contract before full-driver use.

### Exact evolving-state recovery

The old driver checkpoints float32 delivery heights although the engine evolves float64 internally. Rounding at step three changes 498 delivered cells in the old engine and 496 in the constrained candidate by at most 0.0001221 m in this exact fixture. This is a reproducibility defect, not visually significant terrain damage.

`tools/carrand_evolution_v2.py` captures float64 end-of-step terrain through the existing engine callback before delivery rounding. Its immutable checkpoint retains the original pit baseline, completed step count and deterministic step records. Fixed-step drain mode has no random state or cross-step sediment reservoir; routing is recomputed each step. The worker deliberately exits with code 86 after committing step three. That attempt remains interrupted, not passed. After validating its exit, unchanged inputs and zero active children, a separately launched worker resumes. Final float64 terrain and every non-timing step record match the uninterrupted reference exactly.

This proves one committed-step process-exit boundary. OS reboot, interrupted publication, whole-driver stopping history, tile resampling and post-fit recovery remain unproven. Runtime versions are recorded and compared in verification; production must bind runtime before admitting resume after an environment change. Existing producers and the stale medium chain remain unchanged.

### Results and limits

The corrected reference takes 1.96 seconds, the interrupted segment 1.34 seconds, resume 1.29 seconds and verification 2.15 seconds. The unchanged one-CPU/256 MiB/120-second policy applies, with zero active children after every job. All 32 independent checks pass. Selected water and held plains stay identical; every sampled dry-shore minimum holds. Native sediment residuals are zero at the inherited 0.001 m km2 reporting precision, not proof of a complete landscape/water budget. Diffusion volume residuals pass 0.00001 m km2; the unequal-area fixture closes within 1e-12 m km2.

The six-step windows still have 10, 12, 23, 0 and 13 newly detected final pits respectively. These remain diagnostic findings, not drainage acceptance. Held-boundary effects are visible on the plate. No erosion equilibrium, complete Stage D fit, seam pass, glacial carving, plain stage or final terrain is certified. The original verification plate had overlapping footer text and an encoding defect; clean v3 reads the same verified states without numerical changes.

Fresh C26 was inspected, not executed. Whole-component normalization, region memberships, global seeded-field normalization and support halos cannot be replaced by a pretend cropped sheet. Fresh ownership and genuine-plain recalibration remain required. The pilot currently reads minimum heights explicitly from registered support packs; production must carry them in source fields, resampling and all later fits. Continue with bounded global-context source generation, full stages, lake identities, R138 joins and physical channel/receiver beds. All existing geography and middle-grade approvals remain authoritative.

Reproduce with separate fresh receipts using `prove_carrand_evolution_v2.py`, `interrupt_carrand_evolution_v2.py`, `resume_carrand_evolution_v2.py` and `verify_carrand_evolution_v2.py`. Resume/verification profiles bind existing receipts explicitly; a new generation needs newly bound profiles. Code 86 is a planned interruption, never an automatic retry of an unexpected fault. NPZ/checkpoint blobs and PNGs remain managed local assets; source, metadata and failed evidence are in Git.


## Fresh native source context and initial stamp starts, 10 October

Contract v15 preserves every v14 author-control, source-carry and erosion/recovery field. It adds a bounded reconstruction from the raw v17d partition, v13 heights and v17d reference, without consuming the historical v20 uplift field. These are early Stage C terms; complete fresh source fields remain unfinished.

`carrand_source_context_v1.py` scans all 62,029,824 native cells in 64-row strips. Eight-neighbour seam unions retain global component IDs in first-cell order, complete bounding boxes, integer counts/centroids, v13 minima/maxima and reference peaks. It finds 21 range stamps, 252 lone stamps, 2,223 hill stamps, 265 inventory land bodies and 264 legacy land bodies. The inventory predicate excludes class-3 channels; the legacy island predicate includes them. Keep these historical predicates distinct during migration to the accepted water geography. The source context rectangle selects stored records; it does not prove complete support for every later operator.

All ordinary shore banks belong to global mainland body 8 (24,755,053 inventory-land cells). The Carrand feature window also contains two one-cell island bodies. Cropping cannot relabel the mainland as a new island. Seven actual stamp components intersect the windows. Wuran lone 121 occupies 4,989 cells, only 1,027 in the window; its full reference peak is 4,098.28 m, about 289 m above the cropped peak. Osul lone 69 occupies 4,032 cells, 954 in the window; its full reference peak is 3,555.85 m, about 659 m above the cropped peak. These are upstream source heights, not newly adopted terrain elevations.

The scan took 53.39 seconds with 72.9 MiB sampled private memory. Context verification took 45.97 seconds / 85.2 MiB and passed 32 checks: adversarial small masks against independent SciPy labels/statistics, a full-native repeat with 113-row strips, saved payloads, and all seven complete stamp crops independently labelled and measured. Alternate strips test partition invariance, not an independent whole-sheet algorithm. The repeat also binds the primitive ZIP reader source omitted from the first launcher’s extra-source list; the first receipt and its limitation remain preserved.

`build_carrand_initial_stamps_v2.py` evaluates the actual C26 lone/hill uplift and deterministic low-start assignments with these global reductions. Its first attempt selected the wrong AST assignment and stopped with a NameError before creating numerical artifacts; that failed v1 is retained. The corrected v2 passes 34 producer checks. Saved terms use explicit names such as `u_before_fabric` and `ceiling_before_uplands`; they are marked `runnable_uplift_field=false` and must not be supplied to Stage D.

`carrand_source_noise_v1.py` preserves the legacy full-sheet Gaussian lattices, seed keys, cubic interpolation and global normalization. It fills the spline’s twelve-sample edge padding in place, evaluates eight-row strips, and keeps only requested windows and float64 moments. This removes the whole-grid allocation without inventing a new cropped seed. The two-octave 3-pixel start-noise calculation traverses the full native sheet; it takes 9.15 seconds inside a 10.00-second bounded job, peaking at 225.0 MiB sampled private memory. Coefficients use 182,053,256 bytes; the adapter refuses coefficient sets beyond its declared pilot scope.

Four small complete fields match the original `cearoi_noise_v1.value_noise` exactly after float32 delivery. Interpolation and summation order differ, so the general contract is numerical agreement within 2e-6 noise units, not a claim of full-native byte identity with the original whole-array call. The independent saved-start check changes native strip boundaries to seven rows, reverses request order, adds an overlapping window, and reconstructs starts directly from raw heights and global minima. All 31 checks pass in 9.39 seconds / 224.8 MiB; this fixture’s noise and start differences are zero, against a declared 0.001 m start tolerance. Protected and nonstamp reference values remain unchanged in these upstream terms. They have not yet received the accepted individual water/land carry.

Every job uses the unchanged one-CPU, 256 MiB, 120-second, 8 MiB, single-attempt policy and finishes with zero active children. NPZ assets remain local managed files; JSON receipts, exact source snapshots and failed evidence are retained in Git. No installed producer, canonical geometry, terrain candidate or author choice changed.

### Continuation queue at v15 (superseded below)

1. Use the verified component context and global-noise adapter to finish source family/nearest-range fields and fabric, enclosed-hole classification, province/region membership and finite-support envelopes. Full region normalization and component identity must survive windowing. Do not run the whole-sheet legacy main under the bounded policy.
2. Evaluate fjord, lone-cluster, island, region, family-blend and stamp-base-rise passes with their complete contexts. The inherited LP stage arguments are recorded in `s12_medium_stage_args_v1.json`; that file supplies input provenance, not authorization to launch its stale chain.
3. Recalculate fresh generated-feature versus genuine-plain ownership, apply the accepted per-lake source carry, and persist dry-shore floors in the resulting fields. The earlier calibration still belongs to historical v20 ownership.
4. Then integrate complete D/seam/E/F stages, stop/resampling/fits and recovery, full R138 joins, production water identities and physical channel/receiver beds. The old historical-field erosion proof remains valid in its stated scope and is not evidence that these fresh source stages have run.

Reproduce serially with fresh receipt paths using `build_carrand_source_context_v1.py`, `verify_carrand_source_context_v1.py`, `build_carrand_initial_stamps_v2.py`, `build_carrand_seeded_starts_v1.py` and `verify_carrand_seeded_starts_v1.py`. Profiles bind saved products explicitly; a new generation needs new dependent bindings. The new machine entry is `profiles/carrand_system_contract_v15.json`.

## Fresh regional support and unblended source targets, 10 October

Contract v16 adds regional source preparation while preserving every v15 author-control, source-carry, erosion/recovery and earlier source-preparation field. The reconstruction reads the raw native partition and reference heights; it does not consume the historical v20 uplift field. These products remain non-runnable partial Stage C inputs.

The province adapter reconstructs all 610 global province labels with the original Q=2 pooling, 50 km joining and 20 km fringe. All 524 ledger comparisons pass; the largest relative area difference is 0.000279 against the inherited 0.005 gate. This uses the ledger's float32 row-area convention, not a new area model. Two fringe-only provinces have no source core: the first adapter stopped on this case, and explicit v2 retains both labels with null core extents so later IDs do not shift.

The four complete regions whose bounds can affect the windows and their source halos are LP-3, LP-5, LP-7 and LP-8. Global region order, geodesic water barriers, lake taper, regional noise normalization and the original greater-than/first-winner merge are retained. LP-7 v1 exceeded the existing memory limit while interpolating a temporary array. Its explicit v2 uses strips and releases spent temporaries; both LP-7 and LP-8 then complete under the same limit. LP-8 v1 was prepared but never run. All failed records remain preserved.

Regional verification passes 42 checks. The complete synthetic reference includes two province kinds, a narrow water barrier, lake taper and tilt. The unmodified original routine also runs on the full native LP-3 region. Membership, core, mean/peak fractions, tilt and distance all match exactly in these comparisons. This establishes the tested regional paths, not every possible region or complete Stage C.

The regional seed fields retain the full 7,572-by-8,192 lattice, original seed keys and three octaves. The 60 km lobe, 18 km erosion and 60 km sector fields use whole-sheet normalization. The original second float32 normalization is approximated by streamed float64 moments rounded to float32. Three small complete references differ by at most 1.49e-8 noise units; the declared tolerance remains 2e-6, without a claim of full-native byte equivalence.

Source target evaluation rescans complete lone/hill components to obtain global peaks in expanded contexts. The 60 km maximum-filter envelope, 20 km smoothing and 60 km regional averaging need a 170-cell native halo. Evaluation uses 186 cells; the saved 128-by-128 interiors are unchanged when that extra margin is removed. The actual C26 unblended regional assignments generate mean/peak targets, uplift shape and erodibility. This is before lone-cluster blending and fjord/island/canyon precedence.

| Native window | Region support cells | Potentially eligible cells |
|---|---:|---:|
| Carrand ordinary shore | 0 | 0 |
| Wuran shore | 0 | 0 |
| Osul shore | 0 | 0 |
| Saral shore | 0 | 0 |
| Carrand feature shore | 3,788 | 3,368 |

The feature window's potentially eligible cells all belong to LP-7. Their unblended mean rise has 10th/50th/90th percentiles of 2.39/18.51/41.59 m. These are upstream source terms, not the selected lake elevation, a new shore grade, final ownership or finished terrain. In particular, zero regional membership does not classify the other shore windows as genuine plains: later source families still apply.

The target producer passes 40 checks. Independent saved-output verification passes 41, including original whole-source envelope execution, a finite-halo comparison against that whole field, native registration, source reference and regional payload agreement, water/protection eligibility and float64 formula-input checks. The envelope differences are zero. The largest serialized height discrepancy is 0.0000238 m against the 0.001 m check tolerance; neither value is a physical precision claim.

| Serial job | Seconds | Sampled peak private MiB |
|---|---:|---:|
| Complete province reconstruction v2 | 4.94 | 187.8 |
| Complete LP-7 v2 | 2.40 | 194.1 |
| Complete LP-8 v2 | 2.05 | 167.9 |
| Regional verification | 1.55 | 210.6 |
| Full-native regional noise | 62.68 | 184.1 |
| Regional targets | 22.21 | 100.8 |
| Saved-target verification | 1.40 | 82.5 |

Every job retains the one-CPU, 256 MiB, 120-second, 8 MiB, single-attempt policy and finishes with zero active children. Sampled memory and the kernel's reported peak remain distinct measurements. Numerical assets are managed locally; source/configuration snapshots, JSON products, receipts and failures are tracked. Installed producers and adopted geography are unchanged.

### Continuation queue at v16 (superseded below)

1. Complete fresh source family/nearest-range fields, fabric and family warp/blend, and enclosed-hole classification using full required contexts. The province/region membership and unblended target work above can now be reused.
2. Evaluate fjord, lone-cluster, island and canyon precedence, regional blending and stamp-base rise. Preserve original component identities, complete region normalization and inherited source arguments. Do not run the stale whole-sheet chain.
3. Derive final fresh generated-feature ownership, recalibrate genuine plains to each lake plus 35 m, apply the accepted individual source datum carry and persist dry-shore minimum fields. Historical v20 ownership remains insufficient for this calibration.
4. Continue complete D/seam/E/F integration, resampling/fits/recovery, full R138 joins, production lake identities and physical channel/receiver beds. These source checks do not satisfy final terrain or visual acceptance.

Reproduce in serial with fresh receipt paths: `build_carrand_provinces_v2.py`; `build_carrand_region_lp3_v1.py`, `build_carrand_region_lp5_v1.py`, `build_carrand_region_lp7_v2.py`, `build_carrand_region_lp8_v2.py`; `verify_carrand_regions_v1.py`; `build_carrand_regional_noise_v1.py`; `build_carrand_regional_targets_v1.py`; `verify_carrand_regional_targets_v1.py`. All live under `ChatGPT/model_update_review_20261009/tools/` and take `--report` with a new path under `ChatGPT/world_model/evidence/`. Profiles bind exact predecessor products, so new output generations require new dependent bindings. The machine entry is `profiles/carrand_system_contract_v16.json`.

## Fresh family, enclosed-gap and fabric prefix, 10 October

Contract v17 preserves every v16 author-control and substantive source/erosion proof. It adds the actual source-family, district displacement, enclosed-gap and stamp-fabric calculations for the same five native windows. Fields are explicitly named `*_before_margins`; they are not runnable Stage C fields. Individual lake/land datum carry remains downstream.

The family lookup reads LP's ruled range ownership and the original district loader with `purpose="terrain"`. The selected district generation is v9. Its NPZ and report also match the frozen hashes after normalizing path separators; no review-mode fallback or replacement district defaults were used. The nearby-range branch is evaluated with complete support out to the source's 400 km threshold. Every omitted source cell lies beyond that threshold. Distances and range IDs beyond it are deliberately unreported, not global nearest-range results. The gap/margin pass needs a separate unrestricted nearest-range calculation.

The district displacement uses the source's 25 km amplitude, 120 km wavelength, SHA-derived seed, original padded random sample order, Gaussian filtering order and full-native normalization. The X stream skips every padded Y random sample before generating its own values. Streaming Gaussian halos retain global padded-edge reflection. Two complete small references on both axes are identical after float32 delivery; an independent native repeat with 97-row strips instead of 256 reproduces all five saved pixel lookups exactly. This does not assert general full-native byte equivalence with the original whole-array allocation. The block lookup matches the source's edge padding. Drawn mountains/hills retain their unwarped assignments.

| Native window | Drawn stamp cells | Changed background family cells | Pending enclosed-gap cells |
|---|---:|---:|---:|
| Carrand ordinary shore | 0 | 9 | 0 |
| Wuran shore | 1,027 | 1,732 | 0 |
| Osul shore | 954 | 0 | 0 |
| Saral shore | 0 | 1,350 | 0 |
| Carrand feature shore | 766 | 270 | 7 |

These are source lookup changes, not changed lake masks or surface levels. There are no drawn range or class-11 margin cells inside the five windows. Saral has 11,432 cells within 400 km of a ruled range, but none is a drawn stamp; its background still follows the district lookup. The sampled drawn lones/hills take the source's alpine fallback, and later upland overrides remain pending.

The gap pass scans all 62,029,824 native cells, preserving global eight-neighbour component identities and bad-neighbour contact across strip boundaries. It finds 609 candidate components; 257, covering 11,756 cells, satisfy the inherited enclosed-gap rule. Both area thresholds are 1,000 km2, so the class-11 fraction does not affect this configuration. The independent check executes the actual original classification on a complete fixture, including diagonal links, water contact and an oversized closed basin; 1-, 7-, 13- and 64-row scans match its labels and decisions. A full-native 113-row repeat reproduces every component record and accepted label.

The pilot touches a 20,597,533-cell open component and a 21,397-cell closed basin; neither becomes a small enclosed gap merely because the pilot crops it. The only accepted gaps inside these windows are Carrand feature-shore components 394 and 395, of six and one cells. Their mask is carried into the prefix as pending work. Their uplift, ceiling and nearest-range inheritance have not yet been evaluated, so they must not be classified as ordinary plain during final calibration.

The fabric field retains the full-native 12 km seed lattice and three octaves. It uses 199,587,720 bytes of float64 coefficients with bounded interpolation and normalization. Noise adapter v3 raises only its internal coefficient preflight to 205 MB; the enforced job ceiling stays 256 MiB. This run peaked at 244.2 MiB sampled private memory. Two complete small references differ by at most 9.32e-10 noise units against a 2e-6 numerical tolerance. The saved noise is clipped to the source's effective ±2 fabric range. The actual C26 fabric/protection assignments and ruled carving parameters are applied to fresh stamp shapes, preserving seeded starts and pre-upland ceilings.

The active fabric cells are Wuran 1,027, Osul 954 and Carrand feature shore 530. The latter contains 236 protected stamp cells, retained by the original source predicate. Fabric multipliers span approximately 0.837–1.163, 0.797–1.203 and 0.846–1.146 respectively. These are dimensionless source uplift multipliers, not physical shore grades. The accepted individual-water controls have not yet been applied to these raw-source prefixes.

All 53 independent delivery checks pass. They cover original-source family/gap/block references, nearest-range ties and bounded support, native alternate-strip replay, saved registration, raw-component reconstruction of fabric uplift, carving parameters, protection, and preserved starts/ceilings. The largest raw-reconstruction uplift discrepancy is 1.78e-7 against a 1e-6 dimensionless tolerance. These tests do not certify later uplands, seam joins, lake-ID migration or final terrain.

| Serial job | Seconds | Sampled peak private MiB |
|---|---:|---:|
| Native Y district displacement | 10.11 | 135.4 |
| Native X district displacement | 10.41 | 137.5 |
| Family lookup | 1.04 | 70.0 |
| Global enclosed-gap classification | 7.07 | 79.5 |
| Native fabric and saved source prefix | 20.48 | 244.2 |
| Independent prefix verification | 32.09 | 108.9 |

Every job completes with zero active children under the unchanged serial one-CPU/256 MiB/120-second/8 MiB/single-attempt policy. No numerical attempt failed in this milestone. JSON products and exact source/configuration snapshots are retained in Git; numerical NPZ files remain managed local assets. Original producers and adopted geography are unchanged.

### Continuation queue at v17 (superseded below)

1. Evaluate the seven enclosed feature-shore gaps using complete unrestricted nearest-range shape, carving, ceiling and smoothing context. Reuse their verified global IDs; do not treat the 400 km family-distance output as an uncapped nearest-range map. The original gap pass also adjusts neighbouring range uplift where applicable.
2. Evaluate fjord and lone-cluster support with complete component membership and global normalization, island/canyon precedence, regional blending and final source-family overrides. Reuse the verified regional targets and source prefixes; preserve full context when expanding windows.
3. Apply final family blending and stamp-base rise. Derive fresh generated-feature ownership, recalibrate genuine plains to each lake plus 35 m, apply the accepted per-lake source carry and persist dry-shore floors.
4. Complete D/seam/E/F integration, resampling/fits/recovery, full R138 joins, production lake identities and physical channel/receiver beds, followed by numerical and visual terrain acceptance.

Reproduce with fresh serial receipts using `build_carrand_family_warp_y_v1.py`, `build_carrand_family_warp_x_v1.py`, `build_carrand_families_v1.py`, `build_carrand_enclosed_holes_v1.py`, `build_carrand_fabric_v1.py` and `verify_carrand_source_prefix_v1.py` in `ChatGPT/model_update_review_20261009/tools/`. Each takes `--report` with a new evidence path. Rebind dependent profiles when generating new predecessor products. The machine entry for that milestone is `profiles/carrand_system_contract_v17.json`.


## Completed margin/gap source and Osul fjord dependency, 10 October

Contract v18 preserves all author-control bindings and prior substantive proofs. Its new `fresh_margin_gap_source` section supersedes the pending seven-gap status recorded in v17. The five saved products now use `*_before_uplands` names and include `lem_extra_before_uplands`. They remain non-runnable partial Stage C fields; no source datum carry, fresh plain calibration or terrain adoption has occurred.

A full-native range-cell scan certifies that all seven feature-shore gaps have the same unrestricted nearest range cell, native `(3250, 3040)`, owned by LP-R03. Distances are 632.42–669.34 km, beyond the earlier 400 km family cutoff. A finite EDT rectangle is accepted only after proving every omitted cell is farther away. An independent 97-row full-native scan confirms each nearest cell is unique and reproduces all seven distances. No cropped-range identity or capped family distance is substituted.

The source range contains 392,239 cells across its complete owner extent `[2575,4178,2169,3041]` (y0,y1,x0,x1). This is an owner range, not one connected brush component. The original closed-height normalization, enclosed-hole-filled edge distances, eastward front and complete-range anisotropic noise are evaluated over the full required support. Fresh native fabric is sampled from regenerated global octave lattices and the already-verified whole-native moments; replay on the earlier feature-shore window is exact. The source point is unprotected. Its uplift multiplier after fabric is 0.0782526, erosion multiplier 1.1197112, initiation area 10 km2 and diffusion multiplier 1.0.

No range cell lies within 40 native pixels of any pilot gap. That covers both original Gaussian supports (sigma 4 and sigma 10, each with four-sigma truncation). The gap pass therefore uses the nearest source directly; the funnel fallback cannot raise these cells. Gap uplift becomes 0.85 times source uplift, and carving/family/ceiling follow that source. The inherited 6,943.2002 m ceiling is a pre-upland cap, **not a proposed gap height or surface elevation**. Starts use the original reference plus the original 5 m seed and fresh 6 km, two-octave globally normalized start roughness. Preliminary margin uplift noise is omitted only because the enclosed-gap assignment overwrites it completely in this certified case.

All 52 independent checks pass. They include the complete original margin block on both class-11 and class-12 fixtures, an alternate full-native nearest-source scan, independently arranged full-range anisotropic noise, native start-noise replay, saved seven-field values, exact registration/protection, and exact preservation of every non-gap cell in all five windows. The pass covers these windows; it does not claim all-sheet margin or neighbouring-range outputs.

### Osul must retain its authored fjord treatment

The attempted all-window fjord exclusion was false and is retained as `carrand_fjord_exclusion_v1.json`, its worker report, code and snapshots. Osul's entire raw district crop is marked, and its complete lone stamp 69 lies inside the district. The successful v2 support inventory scans the full native partition and authored `fjord_districts_20261002_v1/fjord_districts.npz`, following the exact v5 land predicate and sorted district-label order. It does not convert that failed check into a passing null branch.

The inherited LP arguments are authored districts, taper 150 km, snapped axis, geometric centre, no extension. There is one complete LP region: label/region 1, 4,565,277 land cells, bounds `[62,1724,88,7463]`. In the Osul window, 8,112 cells have region support, including 954 lone cells; **6,222 dry, unprotected eligible cells need fjord uplift**. The other four pilot windows have no region support. Osul lone 69 is complete at 4,032 cells and 3,555.854 m recorded summit. Wuran lone 121 is complete at 4,989 cells, outside the district, and 4,098.277 m. The original fjord peak profile is bounded by 2,500 m and its taper by one, so that branch cannot raise either existing lone summit. The support report's pending local-profile flag records unresolved local values, while this bound resolves their effect on those summit targets.

Osul's axis/profile must use the complete district, not its crop. Its taper needs non-region land support, its coastal ramp the source nearest-water metric, and its texture/stamp-density normalization the whole native sheet. The fresh support inventory is not the fjord uplift solve. It prevents Osul's authored fjord ground being silently reclassified as plain during later +35 m calibration.

| Serial job | Seconds | Sampled peak private MiB |
|---|---:|---:|
| Unrestricted nearest-range context | 1.54 | 60.4 |
| Full-native gap start noise | 14.66 | 226.7 |
| Complete LP-R03 source evaluation | 8.79 | 191.5 |
| Saved pre-upland fields | 0.73 | 53.5 |
| Independent gap verification | 2.00 | 187.6 |
| Fjord exclusion v1 — failed applicability check | 0.83 | 51.4 |
| Full-native fjord support v2 | 1.64 | 65.0 |

Every job terminates with zero active children under the unchanged serial one-CPU, 256 MiB, 120-second, 8 MiB, single-attempt policy. The failed exclusion is retained; no automatic retry or resource increase occurred. JSON, source/configuration snapshots and failure evidence are tracked. NPZ payloads remain managed local assets. Adopted geography and original producers remain unchanged.

### Continuation queue at v18 (superseded below)

1. Evaluate the fjord source for Osul's 6,222 eligible cells. Use complete LP district geometry/global normalization and certified taper/coastal-distance support. Keep the other four windows unchanged through this branch; preserve both complete lone summit targets by the 2,500 m upper-bound proof.
2. Evaluate lone-cluster support using full connected memberships, source component identities and global maximum normalization. Its candidate mask uses a 45 km Gaussian over lones plus range cells within 80 km of lones; acceptance depends on complete lone membership and range proximity. A window-local component count or normalization is insufficient. Complete island/canyon precedence, regional blending and final family overrides.
3. Apply final family blending and stamp-base rise. Derive fresh feature ownership, recalibrate genuine plains to each lake +35 m, apply the accepted per-lake source carry and persist shore floors.
4. Complete D/seam/E/F, resampling/fits/recovery, full R138 joins, production lake identities and physical channel/receiver beds, then numerical and visual terrain acceptance.

Reproduce the gap pass serially with new receipt paths using `build_carrand_gap_context_v1.py`, `build_carrand_gap_noise_v1.py`, `build_carrand_gap_range_v1.py`, `build_carrand_gap_fields_v1.py`, and `verify_carrand_gap_fields_v1.py`; then `build_carrand_fjord_support_v2.py`. The exclusion v1 is retained failure evidence, not a required successful producer. Tools live under `ChatGPT/model_update_review_20261009/tools/` and accept `--report`; new predecessor paths require dependent profile rebinding. The current machine entry is `profiles/carrand_system_contract_v18.json`.


## Completed fjord and lone-cluster source, 10 October

The author directed continuous work until the terrain system is finished, stopping for decision/approval plates or substantive questions and retaining progress and decisions for audit. Technical checkpoints do not require another proceed. Contract v19 retains all earlier substantive bindings and proofs.

Osul's 6,222 eligible fjord cells now use the full 4,565,277-cell LP district geometry, the original snapped axis/profile, complete taper/coastal support, full-native stamp-density normalization and globally normalized 25/20 km noise. Both complete lone summit targets are unchanged, by the existing 2,500 m profile bound. The other four windows are unchanged. The independent verifier passes 51 checks, including alternate full-native strip geometry/density and independently arranged source equations. Saved means of approximately 1,793–1,893 m are preliminary source targets, not changed lake elevations or a final surface.

The lone-cluster producer scans the complete 7,572 by 8,192 sheet with finite Gaussian support. It finds 152 candidate clusters and all 252 lone components; 66 clusters meet the original complete-membership/range-proximity rule. Eligible membership is normalized by the full-native maximum 0.9481112957000732. Wuran receives 2,330 eligible cells from native cluster 67 (group 10067); Osul's candidate cluster 41 yields no additional cells because its eligible ground is already fjord upland. Complete nearest-lone context supplies reference summit envelopes and original families. Independent alternate strip widths reproduce every global component and the normalization exactly, with float64 equation comparisons within 0.001 m and 0.000002 dimensionless. All 47 verification checks pass.

The current artifact is `evidence/carrand_lone_fields_v1.work/CARRAND_BEFORE_ISLANDS_REGIONS_v1.json`; its payloads retain all prior fields and their native registration. This is not a runnable complete Stage C field or a terrain adoption.

The first fjord-field receipt path was reserved before its profile existed, following a failed mixed-line-ending metadata edit. No worker started. The preflight failure and empty work directory are retained; an explicit corrected preparation used receipt v2, without retrying a numerical job or increasing limits. Every numerical job completed under the unchanged serial one-CPU, 256 MiB, 120-second, 8 MiB, single-attempt policy with zero active children.

### Continuation queue at v19 (superseded below)

1. Prove island/canyon exclusion or precedence against complete global land identities and the actual inherited LP arguments. Integrate the previously verified regional targets, including unrestricted nearest-lone family context and complete lone/region contact rules.
2. Finish final source-family blending and stamp-base rise with certified finite support. Recalibrate genuine plain controls against fresh generated-feature ownership, then apply individual source datum carry and saved dry-shore floors.
3. Finish D/seam/E/F, fits/resampling/recovery and full R138 joins, production lake identities, physical channel and receiving beds, then numerical and visual terrain acceptance.

Reproduce serially with new receipt paths using `build_carrand_fjord_geometry_v1.py`, `build_carrand_fjord_noise_v1.py`, `build_carrand_fjord_fields_v1.py`, `verify_carrand_fjord_v1.py`, `build_carrand_lone_membership_v1.py`, `build_carrand_lone_context_v1.py`, `build_carrand_lone_noise_v1.py`, `build_carrand_lone_fields_v1.py` and `verify_carrand_lone_fields_v1.py`. Dependent profiles must bind new predecessor identities. JSON/source/configuration evidence is tracked; NPZ payloads are managed local assets.


## Regional integration and certified final source cores, 10 October

Contract v20 preserves previous substantive bindings and all author decisions. Complete land-body evidence excludes the legacy island treatment in these windows: mainland component 8 contains more than half of all native land cells, and the only other bodies are one-cell islets. For the island contract, no inventory row can satisfy even the 5% fallback size match for the mainland, and fewer than three cells excludes the islets. The actual LP source arguments enable island treatments but contain no R99 random canyon input; this does not alter the approved Saral or northern channels. There are no class-7 pass cells in the five windows. Both complete pilot lones are separated by more than the three-cell contact distance from every bound region.

Carrand's feature-shore window receives 3,368 regional cells, group 40007 (LP-7). All use unrestricted nearest lone 199, with maximum source distance 193.54586 native pixels and an omitted-cell lower bound of 321 pixels. A separate full-native spatial-tree search verifies nearest-lone distances and the nearest ruled-range family at those donors. The seven enclosed gaps do not overlap active regional support and retain their gap fields. A progress message briefly misstated a three-cell overlap; it was immediately corrected from the saved result, and no data or author ruling used that claim. The independent region verifier passes 124 checks. Its v1 implementation failed before completing the checks because NumPy refused adding 40000 to an int16 region ID; v2 explicitly widens to int32, matching the source. The original failure, source and snapshots are retained.

Final family smoothing needs 23 surrounding native cells. An initial 24-cell guard sufficed for that convolution but failed the nearest-upland context proof used by stamp-base rise: the distance margin was -2.30387 km. This was a real support failure and the v1 receipt/partial output remain. A 32-cell guard produced valid 64-by-64 cores but excluded all range/lone stamp cells; v2 therefore does not prove a stamp-base repair.

Expanded 256-by-256 upland-ceiling support was then built around Wuran and Osul, using complete native lone-cluster membership, full-component summit envelopes and the original authored-district fjord profile/taper. It replays prior ownership and ceiling fields exactly. Island-contract cells in the expanded Wuran area are explicitly unknown, and the final nearest-source proof uses both the outer boundary and these unknown cells as possible omitted sources. Every query needed by the stamp smoothing is closer to a known source; no island surface is inferred.

V3 restores five 80-by-80 cores within the original 128-by-128 inputs. It includes one actual lone-stamp cell in Wuran and one in Osul, raised by 1,631.5355 m and 2,136.2172 m respectively before individual lake datum carry. Base and ceiling rise by the same delta; lone target tracks ceiling. The 8,424 m planetary cap is the only cap, and it does not bind in these cores. These tiny sampled stamp counts are not a complete-lone surface or full-component habitability assessment. The verifier uses independent finite Gaussian kernels, native spatial-tree distances, explicit source preservation and equal base/summit delta checks; all 111 checks pass.

The artifact is `evidence/carrand_source_cores_v3.work/CARRAND_PRE_CARRY_SOURCE_CORES_v3.json`. It uses source output names, includes native registration, and remains explicitly pre-carry and non-runnable as a complete production field. Historical lake identities in this diagnostic output must be replaced through the accepted individual source carry. Full regional ownership and +35 m plain recalibration cannot be inferred from five cores.

| Serial job | Seconds | Sampled private MiB | Result |
|---|---:|---:|---|
| carrand_regional_context_v1 | 10.56 | 87.0 | Passed |
| carrand_regional_fields_v1 | 0.83 | 58.1 | Passed |
| carrand_regional_verified_v1 | 2.25 | 145.1 | Retained failure |
| carrand_regional_verified_v2 | 2.25 | 144.1 | Passed |
| carrand_source_cores_v1 | 0.73 | 51.6 | Retained failure |
| carrand_source_cores_v2 | 0.73 | 57.3 | Passed |
| carrand_stamp_support_v1 | 55.41 | 201.2 | Passed |
| carrand_source_cores_v3 | 0.78 | 55.5 | Passed |
| carrand_source_cores_verified_v1 | 0.83 | 60.2 | Passed |

All jobs use the unchanged serial one-CPU, 256 MiB, 120-second, 8 MiB, single-attempt policy and exit with zero active children. Corrected versions follow explicit diagnosis, never an automatic retry or raised resource ceiling. Local JSON/source/configuration evidence is tracked; NPZ outputs are managed local assets.

### Continuation queue at v20 (superseded below)

1. Build fresh generated-feature ownership across the full Carrand/R138 area, including island/canyon/pass precedence; recalibrate genuine plain supports to each individual lake +35 m.
2. Apply individual source carry and shore floors to the certified fresh cores; expand complete numerical source fields and all required supports beyond the pilot cores.
3. Finish D/seam/E/F, fits/resampling/recovery and full R138 joins, production lake identity migration, physical channel and receiving beds, then numerical and visual terrain acceptance. Continue across ordinary checkpoints; stop for a substantive author decision or review plate.


## Full-area plain ownership and Osul review pause, 10 October

Contract v21 preserves all author decisions and previous substantive proofs. Fresh classification now covers native bounds `[1120,3424,2100,4860]` (2,304 by 2,760 cells), replacing the use of historical v20 ownership for plain calibration. This is full-area class-12 feature eligibility, not a completed numerical terrain field. Class-7 pass-col release remains outside this product, but cannot change the class-12 selection.

LP-1 was the additional complete region needed outside the five pilot windows. The original global lone-cluster scan was reused with only its unused returned float raster allocation removed; full component records and global normalization replay exactly, as do the original windows. The complete native land and enclosed-gap identities also replay. Smaller row strips and omission of the unused float return keep the whole-area classification within the same memory limit.

Every relevant island larger than two cells is fully contained in this work area. Eleven eligible inventory bodies are exact matches; each has a 100% lake-water ring, so none enters the seeded plain-kept legacy pool. Their complete contract eligibility preserves existing fjord and bound-region cells. The four-cell body 126 and smaller islets remain outside the plateau treatment. These facts resolve island precedence without substituting an invented generic island surface. Across the area, 1,161,151 class-12 cells have generated-feature ownership; 2,702,901 remain plain candidates before accepted wet masks and dry-land/outlet filtering.

Two ownership-wrapper failures remain: v1 read region bounds at the wrong JSON level; v2 produced its numerical payload but failed to serialize a NumPy boolean in the audit record. V3 corrects the metadata schema/conversion, retains both earlier failures and the v2 payload, and passes 29 checks. No numerical rule or resource limit was weakened.

The accepted individual lake masks, native dry-land predicate and complete outlet-barrier removal are applied before fitting the existing apron controls. Independent verification reconstructs every control’s eligibility from raw component/source masks, verifies complete island free-cell counts, and independently recomputes all four calibrations. All 35 checks pass. A redundant index-identity check in the calibration producer is not counted as independent evidence; the verifier compares delivered indices and lake codes directly to the original scaffold.

| Lake | Genuine plain controls | Proposed rise multiplier | Required / achieved plain mean, m |
|---|---:|---:|---:|
| Carrand | 222,562 | 1.019759 | 679.599615 |
| Wuran | 34,343 | 1.104765 | 640.940766 |
| Osul | 9,132 | 1.832512 | 585.000000 |
| Saral | 17,464 | 1.000000 | 1079.185631 |

The multiplier applies to rise above the existing shore margin, retaining the existing variable approach widths and curvature. It is not a water-surface grade. Osul’s fit is materially different: its retained fjord ground leaves only 9,132 plain controls, so the existing 18 km typical sector changes from 4.0663 to 7.4517 m/km. The three terrain-conditioned sectors remain different. Carrand, Wuran and Saral change much less. Exact width/slope assignments were implementation choices, not separate author rulings; this comparison asks whether the new Osul result still expresses the intended middle family before source carry and terrain fitting.

The rendered and visually inspected decision artifact is `evidence/carrand_fresh_shore_review_v1.work/CARRAND_FRESH_SHORE_REVIEW_v1.png`; its JSON binds source maps, actual profile equations, calibrated values and the exact image hash. The map retains individual levels, the approved Saral curve and the open outlet patch. It shows feature ownership and plain controls, not an eroded elevation surface.

### Pending author decision / resume point

**Pause for the author**, following the explicit continuous-work directive. Does the steeper Osul plain approach still fit the intended middle shore-grade family, or should the apron be revised to retain gentler approaches? No new lake levels, flow directions, masks, Saral planform or Falls geography are up for review. Do not treat a numerical pass or this pending plate as approval.

On the answer, bind its exact scope and the reviewed plate. If accepted, carry the fresh calibrated controls and dry-shore floors into the verified fresh source cores, then expand complete source fields and continue D/seam/E/F, fits/resampling/recovery, full R138 joins, lake-identity migration and physical channel/receiver beds. If revision is requested, revise the shore-support design while preserving the author’s own-lake +35 m means and generated-feature relief, then return the changed plate. Continue across subsequent ordinary checkpoints; ask only for substantive decisions or visual approval.

| Serial job | Seconds | Sampled private MiB | Result |
|---|---:|---:|---|
| carrand_region_lp1_v1 | 1.89 | 124.5 | Passed |
| carrand_area_membership_v1 | 52.98 | 185.9 | Passed |
| carrand_area_components_v1 | 8.03 | 159.6 | Passed |
| carrand_area_holes_v1 | 8.04 | 109.3 | Passed |
| carrand_area_ownership_v1 | 0.89 | 151.6 | Retained failure |
| carrand_area_ownership_v2 | 1.13 | 199.1 | Retained failure |
| carrand_area_ownership_v3 | 1.14 | 208.7 | Passed |
| carrand_fresh_plains_v1 | 0.98 | 81.8 | Passed |
| carrand_fresh_plains_verified_v1 | 0.99 | 156.3 | Passed |
| carrand_fresh_shore_review_v1 | 1.09 | 152.6 | Passed |

All jobs finish with zero active children under the unchanged serial one-CPU, 256 MiB, 120-second, 8 MiB, single-attempt policy. JSON and exact source/configuration snapshots are tracked; NPZ and PNG outputs remain managed local assets. No installations, deletions, remote publication or terrain adoption occurred.


## Osul decision and resumed integration, 10 October

The author answered **“keep steeper approach for osul”**. Contract v22 and `profiles/carrand_osul_shore_approval_v1.json` bind the exact review plate and calibrated profile. The preceding pending-decision section is historical and is now resolved. Retain existing variable widths/curvature, the reviewed rise multiplier and individual lake/mean levels.

Resume: build native support packs from fresh full-area eligibility and accepted calibration, update coarse outer datum targets consistently with each calibrated apron, and carry them into certified fresh source cores. Preserve dry-shore floors as explicit downstream fields. Continue downstream terrain, recovery and physical water-system integration without another proceed request; pause for a substantive new decision or visual acceptance.


## Fresh source carry, evolution and intermediate basins, 10 October

Contract v23 retains all earlier rulings and proofs. The approved fresh calibration now supplies the five 80-by-80 C26 source cores. Coarse regional outer heights are recalculated using each lake’s fresh rise multiplier. The original coarse support replays bit-for-bit before that update. Exact native apron controls are retained; their residual from the coarse support extends to neighbouring terrain through a 32-native-cell smoothstep taper. This fixes the obsolete outer-height target without claiming a fully seamless regional terrain surface. The R138 external raise taper remains separately 32 native cells.

Actual C26 carry assignment moves absolute feature targets together and retains relative relief/process fields. Native individual water IDs and dry-shore minima are explicitly serialized in the adapter’s source output. Production C/D serialization, resampling and later consumers still need the corresponding complete-chain integration; the inherited production chain was not launched. Independent verification uses global spatial-tree nearest controls, explicit bilinear interpolation, analytic transition distances, own-level/plain/floor checks, actual D/F source assignments and exact saved checkpoint bytes. All 80 checks pass. The source producer’s own 35 checks are separate.

Six steps of the actual floor-aware D8/drain engine then ran on these fresh cores, consuming the serialized shore-floor field. Wuran/Osul/Carrand-feature active terrain evolves; ordinary Carrand and Saral plain cores stay held. Maximum terrain changes are 458.00, 468.01 and 599.54 m on the active cores respectively. The floor limits 44 incision operations in the Carrand feature sample. Every selected water cell and held plain remains exact; every sampled shore stays above its floor. Maximum diffusion volume residual is 1.863e-9 m km2; reported sediment residuals are zero. These are finite kernel steps, not a complete D controller/pre-raise/resampling/post-fit, equilibrium or complete terrain adoption. Earlier exact kernel interruption/recovery evidence is retained without claiming a new complete-stage recovery.

The next physical-design dependency was the intermediate northern-arm basins. The author reviewed `evidence/carrand_intermediate_basins_v2.work/CARRAND_INTERMEDIATE_BASINS_v2.png` and answered **“that works”**. `profiles/carrand_intermediate_basins_approval_v1.json` binds the reply. C1/C2/C3/C5 become the lake-basin design; C4 remains a wider flowing reach. C4 has the smallest and weakest width-defined core, disappearing at a 30 km clearance threshold. This supports the design choice but is not proof of a hydraulic lake boundary. The four flat guide segments retain the selected Carrand and downstream middle-guide endpoint levels, with descent distributed across the intervening reaches. Exact target basin levels are 627.328993, 599.390235, 567.356414 and 537.029358 m. C4 descends 6.921998 m over 71.230959 guide kilometres. Connecting grade is about 0.277648 m/km, with 10 km cosine slope transitions at proposed basin edges. No new bank, divider, sill, dam or exact current was inserted. Physical boundaries and beds remain to be resolved.

The first design attempt completed its draft PNG but failed strict audit JSON serialization because two check values were NumPy booleans. That failed receipt and draft remain. V2 explicitly converts checks to builtin booleans and labels the elevation axis; it changes no design equation or resource limit. The final v2 plate was visually inspected and the six design checks pass.

| Serial job | Seconds | Sampled private MiB | Result |
|---|---:|---:|---|
| fresh carry v1 | 1.60 | 96.1 | Passed |
| fresh carry verified v1 | 1.65 | 132.8 | 80 checks passed |
| fresh evolution v1 | 1.96 | 122.7 | 20 checks passed |
| intermediate basins v1 | 1.09 | 127.4 | Retained serialization failure |
| intermediate basins v2 | 0.98 | 124.4 | Passed; author accepted |

All jobs finish with zero active children under the unchanged serial one-CPU, 256 MiB, 120-second, 8 MiB, single-attempt policy.

### Resume queue at v23

1. Resolve actual connected basin extents and beds for approved C1/C2/C3/C5 and the flowing C4; preserve existing banks and broad confluence order. Complete individual water-identity and local receiving-feature bindings, then illustrative bed/width and Falls/Saral profiles. Present genuine new geometry decisions for review.
2. Expand complete numerical C source beyond the five cores. Carry explicit floors and water identities through actual production source serialization, D pre-raise/controller/resampling/fits, seam/E/F, interiors/integrity and complete R138 joins. Preserve source equations and complete-context support.
3. Complete numerical terrain gates and regional review plates, compatible forcing/catchments and separate lake/whole-system budgets. Continue through routine checkpoints; pause only for substantive decisions or approval plates. No current author decision remains pending.


## Bank-reaching northern basins and illustrative beds, 10 October

The author explicitly confirmed **"Accept four basins and flowing C4"**. The supplemental confirmation preserves the existing approval scope; it does not select the new physical extents or beds. Contract v24 binds the following candidate work and pending review.

The basin partition assigns the existing 61,108 northern water cells to 13 connected lake/reach features using spherical travel through water, refusing diagonal crossings over dry corners. Flat C1/C2/C3/C5 now extend to the actual mapped banks; candidate areas are approximately 4,700 / 8,900 / 6,300 / 6,000 km2. Internal feature boundaries remain open water. The fixed named-lake masks and whole removed outlet strip remain unchanged. These cross-section conventions are design candidates, not newly approved geographic boundaries.

`build_carrand_channel_levels_v2.py` extends the accepted basin elevations and guide direction over connected water with a weighted graph harmonic interpolation. It is a design surface, not a hydraulic flow solution. Full lake openings are held at their own Carrand/Wuran/Osul levels, and the full Falls-head opening at nominal 400 m. All four basins remain flat; C4 descends; only true dry banks receive the local water +2 m minimum integration control. The land minimum is not yet built surrounding terrain.

The first level job correctly refused guide samples that had already descended while still running along a full lake mouth. The measured discrepancies reached 4.551 m at Carrand, 7.838 m at Wuran and 3.707 m at Osul. Version 2 starts the approach descent beyond the last mouth sample, retains the next accepted basin or junction target and monotonically reparameterizes only that interval. No threshold was weakened. Its 24 producer checks pass. Independent verification v2 passes **47 checks** and measures a maximum free-cell equation residual of 1.81e-7. Verifier v1 confused the number of outside opening cells with the inside count; v2 reconstructs the actual opening from the approved Falls tail, preserving the failed checker record.

Six authored corridor mouths now reference their own native bay design surfaces: about 417.70, 417.63, 411.50, 430.33, 455.94 and 503.80 m for LP_trunk_761/762/766/769/771/775. Exact mouth coordinates and relative depths remain unchanged; no remote centreline datum was copied. These are provisional design references pending the physical build, not adopted glacial beds. Parent-first propagation through the 867 associated family features remains required.

`design_carrand_channel_beds_v1.py` supplies three **illustrative design families**, not measured depths or confidence intervals. The middle uses a flowing-depth scale of 45 m over a 2 m cell-edge depth, with a 12 km width scale; basin depressions use measured maximum bank clearance times a declared 5 m/km depth prior. Depression shapes vary with measured basin length and an explicitly illustrative inherited-land-relief curvature proxy. Water-only travel distances keep the depressions from jumping across land. A 12 km compact water-only blend preserves all six authored receiving-mouth depths exactly. Shallower/deeper cases scale non-edge depth by 0.6/1.6; exact authored mouth controls remain fixed in every case. The inherited terrain context supports morphology only; it does not infer erosion history or bathymetry.

| Basin | Candidate area, km2 | Shallower max depth, m | Middle max depth, m | Deeper max depth, m |
|---|---:|---:|---:|---:|
| C1 | 4,700 | 115 | 190 | 305 |
| C2 | 8,900 | 115 | 190 | 300 |
| C3 | 6,300 | 120 | 200 | 315 |
| C5 | 6,000 | 135 | 220 | 355 |

The C4 middle guide depths range 40.92-48.20 m. Individual middle area-weighted mean basin depths are about 94.9 / 93.4 / 99.3 / 109.1 m. Total candidate connector storage varies approximately 4,512 / 7,290 / 11,458 km3 across the three families; these are geometric scenario volumes, not validated usable storage or a water balance. The independent bed verifier passes **43 checks**, including exact spherical strip area/volume integration, nested positive depths, submerged beds, water-only support and exact receiving-mouth constraints.

The review plate `carrand_channel_bed_review_v1.work/CARRAND_CHANNEL_BEDS_REVIEW_v1.png` was visually inspected. It shows candidate flat-water extents against the existing banks, a whole-system locator including Saral, a depth comparison table and four actual interior cross-sections. The detail map uses a local distance aspect; the section vertical scales are explicitly exaggerated. **Pending decision:** accept these basin limits and the middle depth family, or adjust depths/limits. No scenario is selected automatically.

All jobs used the unchanged serial one-CPU / 256 MiB / 120-second / 8 MiB / single-attempt policy and exited with zero active processes. The largest reported commitment was about 178 MiB for the review renderer. Failed attempts, source/config snapshots, completion receipts, numerical payloads and the plate remain preserved. Original production data were not edited.

After the author answers: record the exact plate/bed-family approval scope, select or revise the candidate, carry local receiver and parent beds plus dry-bank controls into the repaired source/glacial stages, complete northern land approaches and physical joins, and continue full fresh source, production D/resampling/fits/recovery, seam/E/F/interiors/integrity integration. Separate named-lake beds, Saral sections, Falls width/drop/tailwater treatment, full R138 joins, compatible forcing, catchments and individual/system water ledgers remain required. Resume without another general proceed request.


## Middle selection, receiving-profile repair and Falls width, 10 October

The author first chose the deeper northern beds, then corrected to **"actually take the middle"** before any deeper selection or integration was applied. `profiles/carrand_channel_bed_selection_v1.json` and contract v25 preserve both replies with middle authoritative; contract v26 carries that selection forward. The selected middle depth payload remains unchanged. The bed-limit review is resolved; the new pause is only the physical Falls-width conflict below.

### Parent-first valley profiles

The bounded inspection read all 3,941 lake/corridor-rooted source features (34 primaries and 3,907 tributaries). The historical R136 propagation code adds `arc * rate` to a parent's mouth depth and treats every parent's first point as its outlet. In contrast, its own documented rule and installed v9 fixtures subtract inland distance; tributaries are stored head-first/junction-last. This creates discontinuous generated branch depths. The source code and governing R136 text are hash-bound in the new profile record; this is an implementation defect, not a new author preference.

`build_carrand_receiving_profiles_v1.py` preserves all source polylines, primary mouths, primary depth values, original width-station positions, parent IDs and saved legacy junction stations. The 28 Osul roots use 550 m; six northern roots use their own local connected-water design levels. Their 34 primary mouth depths remain bit-exact. Source station positions are mapped from the inherited mean-pixel arc to their positions on the same polyline; the ruled m/km rate then uses measured spherical distance. Trunks run mouth-to-head, tributaries head-to-junction. Generated child depths equal the parent's actual depth at that junction, with the inherited 10 m residual floor. Original generated depths remain baseline metadata. Additional stations include source vertices, original width stations, all child attachment fractions and the residual-floor transition so the downstream interpolator can reproduce the piecewise profile.

The result corrects 3,905 generated child values (two already agreed); depth changes range from -139.833 to 0 m. No authored primary depth changed. The independent verifier streams the original full control and checks every feature: exact source geometry and original width stations, primary depths/local receivers, parent order, spherical lengths, inland grade, exact saved mouths and parent-profile continuity. Its 15 aggregate gates pass; maximum parent-profile discrepancy is 1.42e-14 m. This is a vertical-control proof, not a raster-carve proof.

The geometry inspection also found **148 inherited child endpoints beyond their combined child/parent half-width overlap**, with a maximum gap of **8.848 km**. Those gaps are explicitly retained as unresolved physical joins. No source endpoint was silently snapped, no primary was moved and no terrain acceptance is claimed. Corrective link geometry must preserve primary controls and follow R136's secondary/tertiary shape freedom; its land/water, locality and protected-terrain support must be checked through the final carve. The profile manifest and payload are `carrand_receiving_profiles_v1.work/CARRAND_RECEIVING_PROFILES_v1.json/.npz`.

### Falls-width conflict and concrete alternative

R15-1 explicitly identifies the Falls as a known map exaggeration: **about 20 miles actual width** (32.18688 km), with wider artwork. R138's 4 km value was only a proposed implementation setting; it never superseded that author width. The later accepted full-channel opening and native banks imply a wider physical cross-section. The current terrain work cannot silently choose between those authorities.

A read-only native-width diagnostic finds straight north-south wet spans of 58.40 / 65.14 / 141.51 / 141.51 / 141.51 km at the five accepted stations. Straight cuts for the last three would allow northward water to bypass them inside the approved box; those last three enormous straight widths include the turning estuarine opening and are not proposed physical fall widths.

`design_carrand_falls_fronts_v1.py` instead lays out five curved fronts through the unchanged accepted centre stations. A harmonic layout coordinate on the existing wet footprint, held at west/upstream and north/east/downstream openings, supplies continuous crossing fronts inside the author box. Its scalar is a geometry aid, not water elevation or velocity. The layout uses eight subcells per native cell to resolve the 1.25 km triad spacing; it creates no new coastline detail and changes no native wet/dry cell. Each front spans the water routes, with ends at the mapped banks to the subcell representation tolerance.

| Fall | Curved wet-front length, km | Straight end-to-end span, km |
|---|---:|---:|
| 1 | 54.54 | 54.42 |
| 2 | 50.72 | 50.48 |
| 3 | 63.61 | 61.73 |
| 4 | 65.22 | 62.94 |
| 5 | 67.66 | 65.32 |

The independent front verifier checks the unchanged native wet footprint, open ports, exact accepted centre stations/nominal drop metadata, ordered single two-ended curves, spherical lengths, whole-curve wet support, bank endpoints and author-box containment. The review plate was visually inspected. Curves are falling-water faces, not land dividers; the removed retaining strip remains open. This validates a geometry candidate, not physical width, hydraulics or bed adoption.

**Pending clarification:** use the mapped open banks and roughly 50-70 km curved fronts, updating the older width; or retain the earlier actual ~20-mile width and refine the local banks around the Falls. Neither choice restores the old retaining barrier. `carrand_falls_width_review_v1.work/CARRAND_FALLS_WIDTH_REVIEW_v1.json/.png` binds the exact question and displayed comparison. Only this width/associated local-bank treatment is at issue; middle northern beds, five-drop arrangement, ~400 m total descent, accepted site and northward estuary remain in force.

After the answer, bind the width decision and finish the physical Falls surfaces/beds/plunge pools and estuarine tailwater; repair the inherited branch attachment gaps; integrate selected northern beds and valley profiles with the source/land controls and repaired glacial consumer. Full fresh-source expansion, real D/resampling/fits/recovery, seam/E/F/interiors/integrity, named-lake/Saral beds, complete R138 joins, compatible forcing, catchments and water ledgers remain. Continue serial bounded work without another generic proceed request. Every job in this continuation ended with zero active processes under the unchanged operating limits; all original arrays/controls and failed historical attempts remain preserved.


## Falls fronts approval and bed candidate, 10 October continuation

The author replied **"keep those fronts and widths"**. Approval v1 and contract v27 bind the exact preceding plate, curves and physical lengths; R15’s old 20-mile width is superseded for these Falls. Mapped banks, five centres and the whole open channel remain fixed.

Bounded interface inspection found the new fine-grid west edge overlaps northern water at 400.243-401.653 m; the existing full head one native column farther east is 400 m. The candidate preserves the selected northern values on every one of the 2,680 fine-grid overlap cells instead of overwriting the join with a flat 400 m patch. No original producer, source terrain or approved geometry was edited.

The bed producer writes separate float64 water, depth and submerged-bed fields, with dry-shore minima confined to true land. It retains the exact approved front segments and wet footprint. The proposed split reserves 8 m of the nominal 400 m descent for flowing reaches, leaving drops of 147 / 117.6 / 58.8 / 39.2 / 29.4 m. Base lips use a 5 m wide-channel depth parameter and recover into pools; proposed pool footprints along the layout coordinate are 3.6 / 3.0 / 0.7 / 0.65 / 1.0 km. These are labelled design assumptions, not previously approved physical numbers. Fronts remain analytic discontinuities; the display grid is about 0.28 x 0.13 km.

Base maximum raster pool depths: 81.963 / 72.459 / 52.824 / 45.940 / 42.779 m (read the manifest for exact reproducible values). The sensitivity control varies new depth excess above a 2 m bank minimum by 0.7 / 1.0 / 1.3, smoothly disabled at the northern overlap. This is an exploratory range, not a calibrated probability; the northern selected middle beds remain exact in all three families. The plate shows an actual spherical-distance guide section and a lower-cascade inset, plus a whole-system locator. The tail approaches mean sea level 0 m; tides, discharge, mixing and the complete estuary bed remain unresolved.

Independent verification reconstructs overlap ownership from the original northern payloads, checks all saved layout arrays, open-water connectivity and each front crossing, separate positive depths, actual and analytic water-profile descent, the 400 m budget, bank constraints, ordered depth families, and absence of false terrain adoption. All 46 checks pass. All jobs stayed within the unchanged one-CPU / 256 MiB / 120 s policy, completed with no active process, and were run once.

Current decision: review the new Falls vertical profile and choose its base, shallower or deeper bed family. This does not reopen the approved fronts/widths or northern middle selection. After the answer, bind the exact choice, integrate the bed/water representation with surrounding land and estuarine continuation, repair the 148 receiving-valley geometry gaps, and continue the actual full terrain producers and system ledgers. No full-stage terrain adoption is claimed.

Evidence: `carrand_falls_interface_v1`, `carrand_falls_beds_v1`, `carrand_falls_sensitivity_v1`, `carrand_falls_beds_verified_v1`, `carrand_falls_bed_review_v1`; their `.work` manifests, immutable source/config snapshots and payload identities are bound by contract v28. Review plate SHA256 `55677ee215c23ee0aeedb1d5ce368583f5075f7c847754fe3b0d7cbc77bccaaa`.


## Named-lake bed proposal, 11 October 2026

Contract v33 stages four independent native-mask beds at the selected individual water levels. It proposes carrying the historical Carrand 700/1,500 m and northern 500 m means into the separated geometry; Wuran max 1,100 m, Osul max 1,300 m and Saral 300/800 m are new proposals. This does not reclassify old reference depths as measurements. The author must review the displayed shapes and targets.

The producer measures spherical nearest-bank clearance, excludes connector boundaries from land shores, adds broad relief-context/seeded variation, and fits an exponent to the stated mean while normalizing the unconstrained maximum. Northern interface depths and 28 Osul primary-mouth depths are fixed, blended through a 25 km compact water-only path-distance support; no anchor collisions occur. Exact primary point controls remain separate from their native support cells. Coastline depth is analytically zero; sparse native cell-centre depths and constant water level are separate fields. The shown east-west sections use actual candidate depth cells through each deepest point. Independent area/mean/max/volume and fixed-join checks pass (61); these are illustrative design/accounting checks, not scientific bathymetry or hydraulic validation. Shore-inland grades and approved northern/Falls beds are unaffected. Saral physical canyon sections and whole-terrain joins remain unresolved.


## Accepted lake-bed consumer and Saral physical review, 11 October continuation

The author's "accepted continue" binds the four named-lake v3 beds in `carrand_named_lake_beds_approval_v1.json`. The combined native/fine reader preserves all accepted depth, bed, water-level and island fields (35 independent checks); it does not complete production terrain integration.

Contract v35 stages `SARAL_SECTIONS_v1` for physical design review. Its descending water profile uses the fixed individual lake levels and actual 1,717.725 km route; the exact accepted endpoint depths are held. Variable widths (1.640-3.316 km), centre depths (10.380-108.904 m), terraces and asymmetric rims are explicit design assumptions. They are not discharge-derived widths, erosion-derived depths or validated capacity. The 27-check verifier proves specified numerical consistency, while full continuous bank geometry and protected/final-land joins remain pending. A regional diagnostic finds up to 32.255 m of water above current coarse support at 431 stations; this must be resolved by land/profile fitting after the visual decision. The displayed rim relief is also proposed above-water character, not completed regional terrain. Old Saral physical-null statements describe historical stages; the v35 proposal remains unapproved until the next author answer.
