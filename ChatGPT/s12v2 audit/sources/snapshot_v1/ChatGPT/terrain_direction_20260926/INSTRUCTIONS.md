# Cëaroi: terrain, erosion and river fidelity instructions

Suggested integrator instructions, 2026-09-26. The author's decisions below come from the current conversation; the implementation and regional feature selections are proposals. This document does not claim a terrain rebuild or candidate sign-off. It belongs to the ChatGPT review workspace; the integrator records adopted rulings and updates the shared queue/manifest.

**Objective:** produce continuous, varied landscapes whose ridges, uplands, hills, valleys and rivers belong to the same geography. Retain Cëaroi's authored features, heights and illiriac sharp relief, applying the new decisions below where they supersede older defaults. At continent scale the major provinces must read clearly; at regional scale their drainage and transitions must connect; at native scale the terrain must reveal branching, irregular detail. Every area does not need equal roughness. Quiet plains and plateau remnants give dramatic terrain its scale.

This expands the existing 14-point fidelity specification rather than replacing the S12 architecture. The review covered **65 topography/bathymetry images and all 9 hydrology images**, plus the current ET/LP overview, detailed review, fjord and river-profile plates. See [review evidence](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/terrain_direction_20260926/EVIDENCE.md>) and the [complete image index](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/terrain_direction_20260926/REFERENCE_INDEX.md>).

## 1. Carry the correct state and authority

Start with the [2026-09-26 handoff](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_S12_HANDOFF_2026-09-26.md>), the CURRENT terrain row of the [manifest](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_CURRENT_STATE_MANIFEST.md>), and the [build audit](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md>). The reviewed candidates are **ET v4, chain P2**, and **LP v5, chain Q3**. Their final physical surfaces are:

- [ET final integrity surface](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/drainage_integrity_20260926_v4_ela_tarem/ela_tarem_elev_integrity.npy>).
- [LP final integrity surface](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/drainage_integrity_20260926_v5_lp/lp_elev_integrity.npy>).

Do not substitute their pre-integrity Stage F outputs, superseded candidates, or the other nine sheets' older heights. Reconcile any newer integrator work before running. The project directory is not a Git checkout; “current branch” here means this documented S12 workstream.

The author has answered **ADQ-106 and ADQ-110–113** in this conversation. Record their substance without asking the same questions again. This does **not** silently accept the candidates, the remaining batch-14 questions, or older proposed polish budgets. ADQ-102–105 and 107–109 retain their separately recorded status. Sironia's fjord extent and any additional Maris fjord extent still need their locator review.

## 2. ADQ-110: continuous lone-cluster uplands

**Author decision.** Lone-cluster uplands fade gradually into the surrounding plains. Where they meet another cluster or a nearby range, join them into connected, variable uplands and hill country. Lone-mountain and rough-hill districts may contain buttes, mesas, canyons and related features. Each described rough area should receive **1–3 interesting features, scaled to its size**.

**Suggested implementation.** Establish the whole rough-country province first, using the authored hills, lone clusters, range margins and the regional schedule below. A fixed 45 km membership radius is an implementation parameter, not the definition of the author's geography. Rough country without two qualifying lone stamps must still be covered. Use a continuous membership/height field with irregular, broad transitions; allow connected lobes, intervening saddles, local basins and differently dissected sectors. Let the lowest drainage corridors pass through the uplands.

Join nearby uplands by their shared regional terrain, without adding their heights repeatedly in overlap zones. Blend elevation, slope, erodibility and drainage across the joins. Retain the authored open plains, lake approaches and passes. Do not turn every nearby cluster into a solid wall, connect across water, or let transitive cluster membership raise an entire continent. At the outer edge, both the uplift and its additional relief should fade naturally into the receiving plain, except where a deliberate escarpment is part of the feature design.

Count the **1–3 features as regional feature systems**, not as three isolated objects and not as permission to blanket a district with spectacular terrain. A branching canyon complex, a mesa-and-butte remnant field, or a cuesta belt each counts as one system, with its subsidiary detail. Proposed allocation: a small patch gets one main system; a medium patch two complementary systems; a large patch three, with quieter spaces between them. Size classes and exact footprints are to be measured on the locator plates, not guessed from names.

Feature choice should vary between provinces. Do not give every rough patch the same canyon–mesa–butte trio. The local structure may instead favour resistant hills, escarpment benches, trellis valleys, incised meanders, rocky spurs or a dissected piedmont. A feature must have an intelligible relationship to its neighbours and receiving drainage.

## 3. Regional schedule: retain every location

The locations and broad character below are the author's directions; the proposed feature mixes are suggestions. “UA” is treated here as **Ulthwain–Arisca**, the existing Arisca/Ulthwain sheet; “altruëasia” as **Alturëasia**. These are aliases, not renamings. The IDs in this table are proposal IDs, not existing feature or district IDs.

Before implementation, overlay these regions on the registered hill-art sheets and current partitions, bind them to stable source IDs, and show core/transition masks. Keep the author's east/west and north/south wording. If a description and a registered plate disagree, display the possible matching patches rather than silently flipping the direction. The table does not assert that those mask matches have already been made.

| Proposal region | Author's location and intended ground | Suggested feature systems and transition |
|---|---|---|
| ALT-1 | Alturëasia: rough area west of the range | Dissected foothill belt with a resistant scarp or cuesta system; optional incised valley where the patch is large enough. Fade outward into the western plain. |
| ALT-2 | Large central uplifted plateau, rough country and scattered lone peaks | Three complementary systems: a branching canyon complex, mesa/butte remnants of the same plateau, and a stepped escarpment or tilted bench belt. Keep broad rolling interfluves and lone peaks above the plateau. |
| ALT-3 | Small rough patch northwest of the southwest mountains | One compact gorge-and-spur system, connected to the mountain foot and tapering rapidly enough to preserve the surrounding plain. |
| ALT-4 | Small rough patch south of the northern mountains | One dissected bench or low cuesta system, with tributaries joining the existing lowland drainage. |
| UA-1 | Large rough, dissected riftlands between the Y of the central ranges | Three systems fitting the authored hinterland: dissected shoulder scarps, an axial valley/canyon network, and remnant benches or mesas. Preserve the Y-shaped mountain front and existing outlets. This is a landform direction, not an automatic reclassification of the tectonic boundary. |
| UA-2 | Rough country extending south and east from the eastern-shore mountains | A stepped piedmont and incised river gorges; add a remnant field only where the region's measured size supports a third system. Taper toward coastal lowlands. |
| UA-3 | Rough belt running northwest along the western mountains | Longitudinal upland spurs with trellis/cuesta structure where compatible with the ruled family; selected transverse water gaps. Vary the belt's width. |
| UA-4 | Small lone/rough cluster beside the interior lake in the northwest peninsula | One low dissected tableland or resistant-hill complex. Keep the lake's inlet/outlet controls and usable shore approaches. |
| ET-1 | Ela Tarëm: rough country along the eastern side of the western ranges | Connected dissected foothill country, with an incised trunk and remnant benches or mesas where the lithology supports them. Resolve the directional locator against the source art before assigning a range ID. |
| ET-2 | Rough patch extending from the south at the continent's bottom | A tapering plateau tongue with a canyon or escarpment-remnant system; add complementary features only as its area warrants. This is separate from the accepted two northern R99 canyon systems. |
| KT-1 | Kal Torith: rough country and minor features between range and shore | Modest dissected terraces, low scarps and short gorges. Keep their scale subordinate to the main range; preserve coastal drainage and any separately ruled fjord sectors. |
| KU-1 | Kal Ushar: central heart with scattered lone clusters and rough country | A connected mosaic containing three main systems: canyon country, mesa/butte remnants, and broad uneven plateau blocks. Retain low corridors and plains pockets; avoid one continuous tabletop. |
| KG-1 | Karas Guran: northern rough country and peaks between two ranges | Intermontane uplands with an axial canyon/valley and resistant remnant hills; a third system if the area warrants it. Protect through-drainage before fitting the surrounding ranges. |
| KG-2 | Rough country along the western mountains | A variable foothill/scarp belt with incised exits and outlying hills. Keep neighbouring catchments distinct while joining the regional upland. |
| KG-3 | Central eastern rough country between two ranges | A separate plateau-and-valley province with mesa/cuesta remnants. Give it a different balance of forms from KG-1; connect its drainage into the correct major basin. |
| KE-1 | Kethara: west-coast lone peaks rising out of flat plains | Preserve the flat-plain setting. Use local rocky aprons, outlying resistant hills or a short gorge around clusters; do not raise the entire west-coast plain into a plateau. |
| KE-2 | Rough country and lone peaks behind the mountains, stretching north to the fjordlands | Connected dissected uplands with gorge and remnant-bench systems, transitioning into the separately governed glacial/fjord landscape in the north. |
| LP-1 | North of the mountains ringing the Riftlands: high plateau country with canyons/mesas | Three systems: branching canyon country, mesa/butte remnants and stepped plateau scarps. Fade northeast into the specified plain and west into the fjordlands toward the Carrand drainage. Do not breach or erase the exceptional Riftlands enclosure. |
| LP-2 | East side of the central eastern range, along its upper two thirds | A continuous but varying belt of dissected benches, upland spurs and transverse gorges; fade toward the eastern plains and along the southern end. |
| LP-3 | Between the two central ranges on either side of Carrand | Rough margins with lone peaks, canyons and plateau remnants, **fading to a plain in the centre**. Keep a broad central lowland rather than joining the ranges into a high barrier. Preserve Carrand controls. |
| LP-4 | Isthmus near its ranges and lone clusters | Rough plateaus, elevated plains and canyon systems. Keep traversable low corridors and continuous drainage; preserve the isthmus and protected strait/coast geometry. |
| LP-5 | West side of the western range, northern sector | Rough high country with an escarpment-and-gorge or dissected-plateau system, connected to the range and grading outward. |
| LP-6 | West side of the western range, southern sector | A distinct rough-high-country province; favour remnant benches and an incised valley to vary it from LP-5. Preserve the intervening lower ground where drawn. |
| MA-1 | Maris: large elevated hinterland plateau inside the northern mountains | Three systems: a trunk/side-canyon complex, mesa/butte remnants and a stepped plateau margin. Preserve broad elevated interiors between cuts and a viable basin outlet. |
| MA-2 | Southern mountains, shoreward side | Dissected rough country with coastal-facing gorges, short spurs and stepped benches. Apply glacial forms only within confirmed glacial/fjord scope. |
| SI-1 | Sironia: raised rough band west and north of the central range | An interconnected dissected scarp/cuesta belt with incised river systems and scattered remnants, graded toward surrounding lowlands. |
| SI-2 | Interior of Sironia's first massive island | Multiple optional plateau blocks, canyon systems and remnant hills under ADQ-111. Explicitly include the island regardless of the old generic recipe's area cutoff. |
| SI-3 | Interior of Sironia's second massive island | The same author requirement, with a different block arrangement, erosion emphasis and coastal approach from SI-2. Measure and report it independently. |

Apply the general fidelity rules on every sheet, including Polnaria. This regional list does not authorize unrequested tectonic provinces on unlisted ground. Ordinary variation and subordinate features may be elaborated where the source art already indicates compatible terrain.

## 4. ADQ-111: varied island plateau landscapes

**Author decision.** Scale each island's highest plateau point with island size. **3,000 m is the maximum interior plateau height**, with the **majority of large islands having a 2,000 m maximum plateau**. Add a few seeded high hills/promontories above the plateau; these are not new true mountains. Plateau interiors collectively cover **30–60%** of the island. They may be separated: two blocks covering 15% each satisfy the 30% lower bound. Include cliffs, canyons, buttes, mesas and related forms. The island mix is **10% busy, 40% medium, 50% low in additional features**. Prefer larger islands for busy character, while mixing sizes between categories.

**Suggested implementation contract:**

- Separate three quantities in the data: the plateau surface/envelope, the limited hill relief above it, and any already authored mountain summits. The 3,000 m limit applies to the plateau, not automatically to an authored volcano. Do not use a few high cells to claim an island has a plateau, or flatten its entire highland to achieve a maximum.
- Use a documented, monotone size-to-height envelope with bounded seeded variation. Define “large” from the inventoried island sizes and display the proposed classification before calibration. Size influences height without forcing all equally sized islands to be identical. For the majority of large islands use the 2,000 m plateau class; actual surfaces can be lower and undulating. Reserve higher plateau classes, up to 3,000 m, for a minority. The upper bound must not be exceeded by rounding/jitter.
- Distribute one or several plateau blocks around the island's shape, existing structure, peaks and drainage. Vary their lengths, relative heights, separation and rim development. Their union, not the sum of overlapping masks, determines area. Use physical cell areas and the island's dry-land area as the denominator.
- **Proposed measurement convention:** record both the designed plateau province and the surviving plateau/remnant area after erosion. Require the final landscape to retain the intended 30–60% plateau character; a pre-carve mask alone cannot pass a nearly destroyed plateau. State how incised valleys are counted, show both masks and freeze the rule before judging results. Two 15% blocks must really be separate, non-overlapping areas.
- Treat busy/medium/low as **feature abundance**, independent of plateau height. A low-feature island still has the required plateau arrangement, natural drainage, rolling relief and coastal detail. A busy island does not need to be the highest or uniformly rugged.
- Allocate 10/40/50 by island **count** as a proposed convention, using deterministic stratification and explicit integer rounding across the complete eligible inventory. Keep assignments stable across sheet reruns. Bias busy assignments toward larger islands without assigning every large island to that category. Also report area shares and size-bin shares so tiny islands cannot hide the distribution of large ones.
- Vary busy character through the extent and diversity of coherent landform systems, not white noise, huge extra relief, or identical closely packed mesas. Use plateau breakup, rim complexity and connected canyon branches; retain quiet patches even on busy islands.
- Keep the few added prominences recognizably hills: limited local relief, adequate footprint, connected shoulders, no needle peaks and no new mountain chains. Record their absolute height and relief above the local plateau separately. Their exact prominence distribution is a pilot design choice, not an unstated new height ruling.
- Carry stable gazetteer IDs. Retire the old 150,000 km² exclusion as a blanket omission rule; it must not exclude Sironia's named massive islands. Every island gets an entry: processed, specifically authored exception, or under-resolved with a named delivery plan. Do not inflate small islets to an implausible height or silently skip them.
- Specific authored geology/layouts, especially Titha and the authored volcanic islands, retain their controls unless the author explicitly revises them. List these separately and show how they affect the percentages. An exclusion must be tied to a real identity/protection match, not a loose proximity guess.

## 5. ADQ-112 and ADQ-113: passes and peaks

**ADQ-112 — author decision:** passes must have terrain detail while remaining large and passable. Shape them as broad saddles and connected approaches, with shallow gullies, benches, spurs and local undulation. The crossing rises to its col and descends toward both sides; the transverse profile rises into the flanking mountains. Preserve the authored route width, crest/control elevation and applicable R15-8 passability limits. Prove that at least one continuous usable route survives the detail. Do not enforce one constant height on the whole polygon, place a cliff across the route, or reduce a broad pass to a decorative notch. Apply the same continuity checks where ADQ-102 upland cols meet range passes, while retaining that question's recorded status.

**ADQ-113 — author decision:** a lone peak must stand on and above its surrounding land. A summit below the plateau, or flattened into it, fails. Check every lone, not just LP lone 148.

Suggested default: carry the lone's relief above its new local base, maintaining one meaningful summit, adequate prominence and a natural footprint. Keep its identity and tier. Report old/new absolute summit, local base and prominence so any needed height change is visible. If an explicit absolute summit or tier cap prevents this, fit the neighbouring upland lower over a broad, natural transition where feasible. Do not dig a moat, make a circular crater around the lone, sharpen a single-cell spike, or waive the gate. A remaining genuine conflict with an explicit height ruling needs a concrete feature-level resolution; the new author requirement cannot be satisfied by relabelling the failure.

## 6. ADQ-106: keep the accepted canyon systems integrated

**Author decision:** accept the existing R99 canyon systems, with the additional requirement that their outer edges blend into the surrounding terrain even when the system is a dramatic regional change.

Retain the accepted northern ET sites and their regional aprons. Distinguish a coherent outer transition from the intentional steep walls inside a canyon or at a caprock scarp. Continue regional slopes, low ridges, benches and outliers into neighbouring ground; vary the perimeter and transition width. Tributaries enter from real contributing catchments, converge into a graded trunk, and continue through a viable outlet. Inspect inflow, outlet and lateral boundaries as well as the spectacular centre. A low apron wrapped uniformly around a circular pedestal is not enough.

Use this edge rule for additional canyon/plateau systems throughout the regional schedule. Mesas and buttes should normally share the parent plateau's structure and erosion history; use different scales of remnants and incomplete scarps rather than unrelated decorative objects. The NPS describes the erosional relationship between [plateaus, mesas and buttes](https://www.nps.gov/scbl/learn/nature/geologic-landforms.htm); this supports a related landform system, not a requirement that every province use that particular geology.

## 7. Build geology and drainage before fine texture

For each province record the existing terrain family, structural direction, broad uplift shape, receiving basin, protection set and chosen feature systems. Where geology is not authored, a plausible local erodibility/caprock treatment may support the approved forms; record it as a procedural assumption rather than inventing new tectonic canon.

Use the references by landform:

- **Layered plateaus:** Utah, the existing Colorado Plateau DEM anchor and the plateau illustrations support branching trunk/side canyons, uneven tablelands, benches and remnant groups. A tilted cap can support a cuesta form, as illustrated by [Mesa Verde's geology](https://www.nps.gov/meve/learn/nature/geology.htm).
- **Folded and dissected country:** Pennsylvania shows elongated ridges beside branching dissected uplands. Preserve their different drainage organizations; structural alignment is allowed, unexplained raster alignment is not.
- **High ranges:** Alps/Switzerland, India/Himalaya and the Andes/South America references show connected crests, unequal tributaries, longitudinal valleys, transverse exits and contrasting adjoining lowlands. Keep each ruled mountain family's distinct geometry.
- **Fjord uplands:** all three Scandinavia references require a regional highland dissected by branching troughs, varied valley heads and irregular remnants. Retain R94's elevation profile and the frozen shoreline. Do not flatten the remaining plateau or turn land troughs into new sea inlets. Resolve D25 separately from the under-resolved fine ice-scour texture of D17.
- **Plains:** Kansas, Georgia, Texas, Minnesota and Wisconsin show gentle regional surfaces that still contain organized valleys and different local fabrics. Preserve broad low-relief areas; a low-feature plain is not a blank plane and does not need mountain-scale incision.
- **Islands and coasts:** Madagascar, Indonesia, Hawaii and the coastal references show different interior mass arrangements, unequal flanks, variable coastal lowlands and offshore continuity. None supplies a universal island recipe.

Keep the C → D → E → F architecture. Seed coherent variation in starting relief, erodibility, caprock and structural domains, then let connected erosion work through them. The existing R07 experiments found that random uplift modulation could break the valley hierarchy into radial patches; keep that negative result. Do not cure combing with stronger diffusion, broad blur, a larger channel-initiation threshold alone, hard clipping, or extra random roughness. Recheck the final surface after every height fit, ceiling, protection restoration and downstream carve.

## 8. Rivers must agree with the terrain

Construct and review complete catchments: small tributaries, larger tributaries, a main stem, lake/terminal controls and the receiving outlet. Retain uneven branch sizes, varied spacing and basin shapes. Avoid constant-length branches, repeated waves, identical forks, radial hubs in enclosed valleys and branches clipped at terrain-class boundaries.

The South America, Oregon, Washington, Europe, Canada and USA hydrology images demonstrate network organization and cartographic hierarchy. Their printed line density does not set a uniform physical stream density. Separate potential flow-accumulation lines from perennial, intermittent and ephemeral channels using the current L8 water supply. DEM-derived drainage lines need not be actual streams, as [USGS explains](https://www.usgs.gov/streamstats/what-are-blue-pixelated-lines-are-they-real-streams-why-are-there-so-manyfew-them).

Shape channel pattern to its setting: confined gorges, entrenched plateau bends, broad floodplain meanders, structurally guided reaches or glacial troughs. Vary bend scale and valley width with discharge, slope and confinement. Anchor tributary junctions and both ends of every adjusted reach; reroute to show that flow uses the new bed rather than a shortcut. Oxbow scars must relate to plausible abandoned bends. Do not count them as newly approved lakes. Fans join their supplying valleys; deltas join trunk and receiving water. Active anabranches/distributaries require a flow split and mass accounting rather than duplicating the upstream discharge.

After all terrain operations, recompute routing and compare the displayed physical surface with the conditioned routing surface. Save the difference field, basin destinations, edit depths/areas and long profiles. Show legitimate falls, lake surfaces and sanctioned terminal basins distinctly. Unintentional dams introduced by envelope fitting require a source fix; repeated deep rescue trenches are not proof of natural river structure. Keep the approved Riftlands aquifer/closed-basin exceptions and other endorheic systems. Do not apply LP's exceptional hydrology automatically to UA's described rift-like country.

Retain R97's minimum super-river systems: ET ≥1, Karas Guran ≥2, LP ≥1. Demonstrate their catchments, tributaries, full profiles, lower courses and mouths; report provisional discharge lineage and skipped candidates. A wide trench or heavy blue line does not establish a super river. Recompute affected L8 products and retain the scheduled pass-3 confirmation.

## 9. Physical scale and coastal continuity

Measure distances, widths, gradients and areas in physical units. Review with the native cell dimensions and with correct ground proportions; square display pixels can exaggerate one axis of high-latitude terrain. Report whether each feature is actually resolved in both axes. Upsampling does not establish new physical information. Sub-grid visual detail may help the render, but must not be presented as resolved channel geometry, queried relief or validated passability.

Verify drainage across tiles and class boundaries after uplands merge. Old independent tile groups may cease to be independent. Recheck Stages E and F on rotated and high-latitude windows; Stage D's isotropic solve alone does not validate later native-grid routing.

Keep lake surface, lake bed, solid land, ice surface/thickness and seabed distinct. The Greenland images explicitly demonstrate why those fields cannot be interchanged. At deltas, fjords, islands and canyon outlets, show land-to-seabed sections and flag any mismatch for the marine workstream. Use the bathymetry references for coherent shelves, slopes, ridges, island edifices and submarine canyon hierarchy; do not run land erosion across the seabed or redesign the accepted marine generation under this instruction set. Preserve ruled cliff shares measured by coastline length: islands 20%; Karas Guran/Kethara 10%; Kal Ushar 15%; other mainlands under R23-3. Interior plateau cliffs are a different feature from this coastal quota.

## 10. Repair the known causes, then prove the expanded design

Follow the handoff's order, incorporating these answers:

1. **Record this decision package and retain open questions explicitly.** Preserve ET v4/LP v5 as review baselines. Prepare the 28-region locator/coverage ledger and full island inventory.
2. **Fix D27 first as an isolated source repair.** Lift plateau-hill ceilings consistently with their raised base and local relief; retain the null path. Reuse archived tiles only where the solver inputs really match. Copy checkpoints to a fresh work folder; never write into the archive. The handoff's proposed driver v16 and approximate 45 minutes per sheet describe that refit only, not this larger feature revision. Reserve a free new version if v16 now exists.
3. **Implement ADQ-110–113 and the canyon-edge requirement in bounded proofs.** Show a cluster-to-cluster/range join, an isolated lone on a plain, the low-lone conflict, a detailed pass, a plateau-to-plain canyon margin, split island plateaus, all three island feature categories and a massive-island case. Include current D23/D24/D26 regression sites. Plates precede dependent broad runs.
4. **Resolve interacting drainage defects at source.** D22 needs a longitudinal valley and outlet through its enclosed margin, not another uplift-noise patch. D16 needs outlet-preserving fitting, with ADQ-109's policy status carried. D25 needs textured plateau remnants and connected valley-head development, with ADQ-104 still separate. Verify the uncalibrated plateau, trellis, volcanic and rift/dissected families rather than borrowing the three mountain-window passes.
5. **Rebuild ET and LP as complete new candidates**, including final integrity/routing and the expanded regional/island checks. New Stage C fields or changed erosion domains generally invalidate old tile reuse; a matching old signature alone is insufficient if it omits a changed dependency. Report cost for the actual new work. Do not extrapolate the cheap D27 refit estimate.
6. **After the required ET/LP review, roll out sequentially to the other nine sheets**, proving new families first and completing every regional ledger entry. Then H world-island sheets → I assembly and L8 rerouting → deferred wind decisions/climate pass 3 → preservation → L9 → maps → globe, under the latest integrator state.

## 11. Acceptance must demonstrate the landscape

Keep the established invariant gates, but judge the final physical surface as well as intermediate stages. Use the same sites before and after changes, plus seeded samples and the worst failures. Show neutral hillshade, production tint, routed network, profiles and difference masks. Use two lighting directions where a ridge/valley interpretation is uncertain. Reference DEM comparisons need equal ground scale, sampling, mask, tint and light; illustrative posters remain qualitative. Pale/white colour on these plates is not automatically snow.

| Requirement | Evidence required before calling it complete |
|---|---|
| Regional coverage | All 28 proposal entries mapped to source art/IDs; actual area, feature systems, transition, drainage destination, status and plate listed. No unmapped omissions or duplicated feature counts. |
| Connected uplands | Cross-sections through joins and outer fades; no repeated circular skirts, overlap inflation, accidental walls or lost plain corridors. |
| Geomorphic variety | Recognizable province-specific forms and quiet areas at overview and regional scales; suitable family references beside them. Fine noise cannot substitute for these forms. |
| Islands | Per-island area, size class, plateau heights, union coverage before/after carving, high-hill prominence, feature category, stable seed and exception/resolution status. Show global 10/40/50 allocation and majority-large 2,000 m-class compliance. |
| Passes | Along-route and cross-route profiles, surviving width and applicable passability/control checks; no flat polygons or blocked crossings. |
| Lone peaks | Every identity has a real summit above its local base; no submerged lones, twin tops, moats or needles. Report height-rule conflicts explicitly. |
| Canyons | Parent plateau, tributary hierarchy, viable trunk inflow/outlet, inner relief and integrated outer approaches. Sharp geology remains sharp. |
| Rivers | Actual channel/valley agreement, connected tributaries, valid destinations, physical/conditioned differences and resolved flow accounting. Assess complete basins, not isolated attractive reaches. |
| Texture and resolution | Family relief bands, spacing, coherence and alignment on comparable grids; rotated/high-latitude checks; stated unresolved scales. A sheet-wide average cannot hide a failed province. |
| Preservation and downstream use | Exact source/code/seed lineage, immutable generations, replay/null evidence, protection checks and named downstream products needing refresh. |

Freeze any new numerical tolerances from pilot/reference evidence before judging the rollout. Use the existing measured coherence and drainage-density bands only with their stated family, scale and threshold; they are not universal naturalness scores. Report residual defects by location and severity. A changed metric that stays suspiciously constant must be traced back to its cells.

Once the regional plan and implementation envelope are adopted, perform routine feature placement and qualifying fixes within that scope, presenting evidence in batches. Ask only when a concrete conflict changes an authored control, protected geography, unruled major feature or approved scope. Do not repeatedly reopen these five ADQ answers. Keep the author's visual sign-off and wide-compute preflight at the existing gates.

Run producers through the current tracked wrapper, one tracked chain at a time. Preserve all generations, failed attempts, masks, tile checkpoints, proposals and comparisons; version producer changes and record symptom → cause → change → evidence → remaining limitation. Refresh the registry. Describe how new uplands, canyon barriers, passes and drainage affect travel, usable plains and downstream water, and identify any climate/habitability consequences for pass 3 without claiming that they have already been simulated.
