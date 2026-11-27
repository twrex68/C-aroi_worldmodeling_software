# Registry of authored obligations by place

The single record of what the author has ruled about the geography of Cëaroi, bound to places, with a lookup and a gate. Installed 24 November 2026 on the author's word ("Yes, do them first", then "Claude, on a branch").

Why it exists: for three and a half months rulings were written as prose in dated files and then lost, because nothing connected a ruling to the ground it governs. The diagnosis is in [records/WHY_RULINGS_ARE_NOT_FOLLOWED.md](records/WHY_RULINGS_ARE_NOT_FOLLOWED.md).

## Use

The four named lake lookups use their approved individual bed footprints. Basin lookups include the ruled source and receiving ground. The October routing arrows establish direction and immediate receivers. The 15 physical corridors remain unresolved, so a lookup between the ends cannot clear the intervening ground. The November 26 index adds the cold LP lake-district denominator and the native outlines of the Eversummer, Farhold and Fain members. D-110 records the five reviewed plain transitions and gives precedence to the detailed fjord and rift outlines. Lookups return the affected blocks or outline search area. The terrain binding uses the exact native cells within that area. [Routing evidence](../../terrain_registry_review_20261125/ROUTING_SOURCES.md) · [Current LP carry-over](../evidence/pc27/CARRY_OVER_LP.json) · [D-110 readback](../evidence/pc27/REPORT.md)

Run from the repository root.

```powershell
ChatGPT/world_model/.venv/Scripts/python.exe ChatGPT/world_model/obligations/lookup_place.py . "LP-E008"
```

A place is a district instance (LP-E008), a range (LP-R05), a region (LP-7), a basin (P4), a lake or island name, or coordinates ("61.15N 72.34E", or native pixels "4022,3546"). The answer lists every current ruling that touches the place, the author's words where recorded, and whether the control data carries it.

| File | What it is |
|---|---|
| `REGISTRY.json`, `REGISTRY.csv` | Authored decisions and their source references. Edit the JSON and regenerate the CSV projection. Current counts are in the JSON metadata. |
| `CROSSWALK.json` | 488 names for places on the Lishan and Palantine sheet, each resolved to one locator. Rebuilt by `build_crosswalk.py` |
| `lookup_place.py` | "What has the author ruled about this place?" Always exits 0 |
| `check_region.py` | The same check for a box or instance, as a pass or fail |
| `obligations_gate.py` | The launcher gate. Refuses a job whose declared region overlaps a ruling the inputs do not carry |
| `run_job_template.ps1` | The launcher for new evidence rounds, with the gate in front of the supervisor |
| `ROUNDS_BEFORE_GATE.json` | The rounds that existed before the gate. They are closed history and are not touched |
| `registry_lib.py` | One implementation behind the lookup, the check and the gate |
| `declared.py` | For workers: stop when the window worked is outside the declared region |
| `check_on_lp_rasters.py` | 13 checks on the real rasters. Run by hand with `CEAROI_ROOT` set; takes about 100 seconds |
| `BASE_FACTS.json` | Cell-by-cell verification of the rulings expected in the 1 October base |
| `records/` | The author's answers and corrections of 23 and 24 November, the full-history audit, the lake system definitions |
| `history/` | How version 1 was built. Kept for provenance; not needed to use the registry |

## A row

One decision that fixes geography: a level, a position, an extent, a class of ground, a drainage relationship or a dimension. It carries the place, the values, the author's words where the source quotes them, the source file and line, its standing, a locator, and how it is carried today.

| Carrier | Meaning | Gate |
|---|---|---|
| VERIFIED_IN_BASE | Checked cell by cell in the 1 October geography base | passes |
| VERIFIED_PARTLY | In the base in part; the evidence field says which part | passes, reported |
| BASE_UNVERIFIED | Expected in the base, not yet checked | passes, reported |
| CURRENT_TRACK | Carried by the November work | passes |
| STANDING_RULE | A rule for the whole sheet | reported |
| STAGED_CONTROL | A mask or control file exists; no current code loads it | refuses |
| DESIGN_PAYLOAD | A design file exists; not in any surface | refuses |
| RULING_ONLY | Only the ruling text exists | refuses |
| NOT_CARRIED | Known to be absent | refuses |
| HYDROLOGY_LAYER | Belongs to the hydrology layer, which is not rebuilt yet | refuses |

## Writing a row

When the author rules, write the row in the same turn and read it back. State what it replaces. A specific ruling survives a later general rule unless the author says otherwise (24 November): surface the specific rows for confirmation, never mark them superseded on your own reading.

## The gate

Each evidence round carries one `OBLIGATIONS.json` beside its `run_job.ps1`:

```json
{"no_world_region": true, "kind": "analytical_plane", "reason": "analytical plane, no world cells"}
```

or

```json
{"regions": [{"sheet": "lp", "instance": "LP-E024"}, {"sheet": "lp", "bbox": [4048, 3734, 4113, 3764]}],
 "accept": [{"obligation_id": "OBL-R89-1", "reason": "hinterland form bound on this face", "authority": "author decision of 23 November"}]}
```

- No declaration, or an empty one: refused.
- "No world region" needs a kind (`analytical_plane`, `manufactured_fixture`, `earth_reference_data`, `software_test`, `documentation`) and a reason, and is recorded for the audit. If the worker script names world data, the record carries a warning.
- A region names its sheet and is a box inside the sheet or an instance. An empty, reversed or off-sheet box is refused; a box is rounded outward.
- A region overlapping an uncarried ruling: refused, naming the ruling. The job does not run.
- An exception names one current row that a declared region overlaps, with a reason of at least three different words and an authority that names a ruling, a decision or the author with a date. An exception for an unknown row, or one that no region needs, is refused. It is written to `<job>_owner.obligations.json`, with the hash of the registry that judged it.
- The job runs with `CEAROI_OBLIGATIONS_RECORD` set. A worker on real cells calls `declared.require_inside(sheet, box)` so that a window outside the declared region stops the job.
- A sheet without locators is refused unless accepted by name as `SHEET-NOT-COVERED:<sheet>`.

For a new evidence round, the v4 owner checks its own affirmative gate receipt before it creates the job lock or starts a worker. The gate passes the matching receipt path to the worker. The suite checks each new launcher and the source identified by each new CONTROL.json job. A worker that names world data must declare a region and call declared.require_inside. The static check covers recognizable paths and calls. A worker that calculates paths at runtime still needs independent review of its actual window.

## Limits

- Locators exist for the Lishan and Palantine sheet only. The outstanding obligations on other sheets are expected in the base and not yet verified.
- 11 current obligations on that sheet have no locator and are not tested by the gate. The lookup reports the count.
- The three Carrand lobes resolve to the whole lake body: their separate outlines are stored in a local frame whose origin is not recorded beside them.
- A false "no world region" is recorded, not prevented. The audit checks those statements.
- **The registry is incomplete.** An independent check on 24 November read six ruling files and the decision log from D-35: of 84 geography decisions, 16 had no row and 7 were recorded in part, mostly sheet-wide rules and individual basin routes. Fourteen rows were added. Files not yet checked should be assumed to have the same gaps. A 40-row sample against sources found no wrong row and nine with small citation or quotation faults.
- The gate tests overlap of place. It does not test that the output honours the ruling; that needs ruling tests, which are not written.
- The v4 owner checks new evidence jobs. The closed launcher list preserves the historical v1 to v3 calls.
- Rulings about drainage routes are located by their basins, not by the route between a basin and its receiving water. Several rows about one fjord sub-district are located by the whole fjord district mask and over-refuse.
- Answered by the author on 25 November (records/AUTHOR_ANSWERS_2026-11-23.md): LP-ISL-097 is one of the Isles of Fain; P1 and P4 follow the 4 October routing; LP-8 is on the collision-front side. The six large LP ranges are named from the author's labelled picture (LP-R03 Kav Oritha, LP-R04 Kav Alar, LP-R05 Num Ista). The [27 November author map](records/lp_geology_20261127/RULING.md) settles the northern extent and defines the slight overlap with fjord country near Wuran and Osul.
