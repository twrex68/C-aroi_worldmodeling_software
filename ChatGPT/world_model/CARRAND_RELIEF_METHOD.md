# Individual lake relief and outlet support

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

The [new outlet proposal](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_outlet_design_v2.work/CARRAND_OUTLET_PROPOSAL_v2.png>) instead extends from actual freshwater eastward to the sea, with every fall inside the same accepted box. Its [vector control](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_outlet_design_v2.work/CARRAND_OUTLET_PROPOSAL_v2.json>) has SHA256 `890c6d343b1a49442612d5631610ada69e95df3934ae08ce9a9aa2555709f5a0`; the final plate has SHA256 `b4785bf7a7b4e2b42ccd035a43a0d2cc80a03c3cc274d40859efb1732035839f`. **This proposal awaits review; Saral v3 remains approved.**

The outlet is a shape-preserving PCHIP curve through explicit design anchors, single-valued in native x. It is a proposed layout, not a terrain-derived channel. The falls reach measures **41.107389 km**. Set each of head→1, 1→2 and 2→3 to `(length − 2×1.25 km)/3 = 12.869130 km`; the last two gaps are 1.25 km. All meet the previously proposed R139 spacing bands without distorting the site. Nominal drops remain 150/120/60/40/30 m, totalling 400 m; the horizontal platforms are only a schematic. Flowing gradients, pools and absolute elevations require the physical solve. Sub-native cascade detail needs a finer representation.

**62.8 km of the approach-plus-falls centreline crosses cells currently labelled sea.** The proposal therefore requires reconstructing the freshwater approach, canyon banks and local freshwater/sea boundary, together with removal of the retaining-strip artifact. A line drawn across sea is not completed physical connectivity. No footprint, artificial causeway, dam, bank height or new land mask has been inserted. The current question asks the author to approve or revise that geographic reading before it becomes a terrain input. R15-1's approximately 20-mile falls width (32.2 km) also conflicts with the later control's explicitly proposed 4 km; physical width remains unresolved rather than inheriting the latter silently.

## Receiving identities repaired in a separate pilot product

`bind_carrand_receivers_v1.py` streams all 118,580 features from the pinned R145 LP control. The accepted mask identifies **28 primary mouths at Osul and six in the northern canyon/lake corridor**, covering **3,074 and 867 features respectively**, or all **3,941** lake-rooted features. Every primary mouth is already inside its receiving native cell; no nearest-neighbour fallback or mouth movement was used. All parent chains are resolved and acyclic.

The [binding payload](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_receiving_bindings_v1.work/CARRAND_RECEIVING_BINDINGS_v1.json>) preserves exact primary mouth coordinates, child parents/junction stations, relative depths and historical absolute values as explicitly labelled baseline fields. Resolved absolute levels remain null. Primary beds will reference their own receiver; children will reference the parent's bed at their own junction. **The six corridor roots must use individual local reach levels**, including any lower outlet, rather than a common ≥500 m lake marker. For example, `LP_trunk_771` actually joins the connector at native `(1594.003,4397.882)`; it is not a Carrand-shore mouth. No inherited control file changed. These are authored glacial-valley receiving relationships, not a hydrological catchment graph or discharge inventory.

The binding run took 4.60 s. The [independent continuation check](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_continuation_verified_v2.json>) passes **18 checks** in 3.94 s: exact approval/artifact hashes, source feature membership and mouth/junction carry, receiver continuity, acyclic exported parents, no stale absolute levels or common corridor floor, falls-site membership, independent spherical length, five-step station arrangement and nominal vertical closure. It imports neither design producer nor binding producer. The independently measured length is 41.1073890189079 km. This does not prove bank reconstruction, actual grade, hydraulic closure, catchments or terrain acceptance.

The first checker failed while serializing NumPy Boolean values to JSON. Its failed record and source are retained. Version 2 converts only the check-result scalar types to native Booleans before writing; no numerical threshold or geometry changed. Outlet renderer v2 only moved two profile labels out of the plotted line; its vector control is byte-identical to v1. Both plates remain preserved.

Current machine pointer: [system contract v3](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v3.json>). Continue after the outlet reading is resolved: actual canyon/bank footprint and falls width; individual internal pools/reaches and coherent four-lake/land profiles; parent-first receiving-level propagation; beds, current catchments, compatible forcing and independent water ledgers. The stale medium runner remains prohibited until its integration and completion/recovery contract is repaired.
