# Independent readback of the 26 November LP repairs

I read the following primary decisions and their named amendments before the new registry rows were available. The starting revision was `0d07ad466`. The comparison covers the decisions named in the author's request and the preceding list of omissions.

| Source | Independently checked meaning |
|---|---|
| [R19-1](../../AUTHOR_RULINGS_2026-09-19_R19.md) | Hills vary by ±100 m, rough country by ±150 m and badlands by ±200 m around their local base elevation. The 1,500 m example illustrates how those amplitudes travel with the base. |
| [R23-1 and R23-2](../../AUTHOR_RULINGS_2026-09-19_R23.md) | Rounded authored magnitudes carry ±3% by default. An explicit tighter constraint governs its feature. Selected continental interiors have pre-erosion base plains between 800 and 1,500 m. The author left their coverage to implementation and render review. |
| [R23-3](../../AUTHOR_RULINGS_2026-09-19_R23.md), [R96](../../AUTHOR_RULINGS_2026-09-25_R95_R97.md), [R107-7](../../AUTHOR_RULINGS_2026-10-01_R107.md) | Ordinary continental cliff shores occupy 3–5% per continent, with drops of 100–300 m. R23 excludes fjord-adjacent coast, channel mouths and lake seals. R96 sets the share to 20% on islands, 10% on Karas Guran and Kethara and 15% on Kal Ushar. R107 specifies the windward world-island headlands, Titha's 450–650 m south-tip drop and the 1,100 m ceiling. |
| [R33-1](../../AUTHOR_RULINGS_2026-09-20_R33.md) | LP-E038 always counts first. Selected connected chunks of LP-E037 above 55° absolute latitude bring the area-weighted share of cold lake-district land closest to half. The referenced historical overlay's JSON identifies four of nine E037 chunks, E038 as author-designated, 1,803,975 km² of cold lake districts and a share of 0.5067. The achieved share describes this overlay. The source JSON SHA-256 is `bdb72ec0005258e614b9ca4edde71e3a6b2fccaa02e2f44e006abb7adf5c152d`. |
| [R108-3](../../AUTHOR_RULINGS_2026-10-01_R108.md) | The corrected name is Eversummer Islands. Deduplicating member IDs from the island rows of the [author gazetteer](../../AUTHOR_GAZETTEER_TABLES.md) yields exactly 44 Arisca-Ulthwain and 40 LP members. The individual records of gazetteer v4 give the same counts. |
| [R12-2](../../AUTHOR_RULINGS_2026-09-18_R12.md), [R123-2](../../AUTHOR_RULINGS_2026-10-02_R123.md) | A lake surface is the surrounding ring's plain mean minus 35 m. Maris lakes 1, 4 and 6 rise with their raised interior land. R123 expressly includes other authored lakes within a raised interior. An individually fixed lake level needs its specific ruling applied when the two coincide. The four named middle-family design levels remain discrete controls. |
| [R123-3](../../AUTHOR_RULINGS_2026-10-02_R123.md), [R44-2](../../AUTHOR_RULINGS_2026-09-21_R44.md), [R45-3](../../AUTHOR_RULINGS_2026-09-21_R45.md) | The entire Farhold group is exempt from the mountain-interior floor. The published individual island records yield 16 historical LP labels and six world-ocean records. R44-2 and the [November correction](../world_model/obligations/records/AUTHOR_ANSWERS_2026-11-23.md) assign LP-ISL-097 to Fain, leaving 15 Farhold LP members plus W-ISL-01 through W-ISL-06. The historical v4 group summary omits W-ISL-05 and W-ISL-06. |

## Archived front reader

The archived frame corners transform to native edges [4048, 3734, 4113, 3764] after rounding coordinate-transform error below 0.000000001 native pixel. The terrain shape is 2,925 by 1,170. Its old parent chart includes a one-sample halo. The bounded parent comparison hashes the archive for custody, then parses only the interior mountain-side row segments as elevations. The reader also checks the parent shape, element type, array order and declared member length. The synthetic test instruments numeric decoding and compares every decoded byte to the expected interior columns. It also exercises a wrong shape and a truncated payload. All 11 ruling-test fixtures passed. [Reader](../world_model/tools/check_attempt26_rulings.py) · [Focused fixtures](../world_model/tests/test_ruling_tests.py)

## Repaired registry

Compared with `0d07ad466`, the 372-row registry adds eight obligations, amends six and removes none. The additions cover R12-2, R19-1, R23-1/2/3, R96, R33-1 and R108-3. The amended records cover R41-3, R44-2, R121-2b, R123-2, R123-3 and the 25 November island-group correction. All 372 CSV records agree with their JSON counterparts on every exported field. The ten source clauses above, including the two amended R123 rows, resolve at the stated headings. Each quoted passage matches its source. The six sheet-wide standing rules alert a user to conditional obligations throughout LP. Their coverage does not establish that every cell is a lake, a cliff or another eligible feature.

The carry-over inventory matches the complete set of current LP records in the five uncarried categories. It retains the previous 110 records and adds four, R33-1, R108-3, R123-2 and R123-3. The current registry SHA-256 is `270235328340137b1febe4b3f0cb5c318de2f2868195174975bb6d533b24e640`. The current crosswalk SHA-256 is `8e92d05f7e8d372bc855cf27521ea87c8f0a93fba6d799e583122b55eca30b2d`. [Registry](../world_model/obligations/REGISTRY.json) · [Carry-over inventory](CARRY_OVER_LP.json)

The first native read exposed a one-pixel error in translating the inventory's exclusive upper bounds. After the bounds correction, I queried the seven places below against the actual native geography. In every query, 11 current LP rows lack locators and 15 route corridors have unknown geometry. The count of uncarried hits in the table covers located intersections only.

| LP place | Native cells | Current hits | Uncarried hits | Specific result |
|---|---:|---:|---:|---|
| LP-E008 | 451,584 | 37 | 12 | The prior registry returned 32 hits and 12 uncarried. |
| LP-E037 | 1,806,336 | 65 | 38 | The R33-1 eligibility locator covers 37.76% of this district. |
| LP-E038 | 101,376 | 29 | 6 | The R33-1 eligibility locator covers 45.45% of this district. |
| Farhold Islands | 205,991 | 24 | 2 | R123-3 covers all 15 inventoried LP footprints. Its six world identifiers include both lobe IDs of the combined W-ISL-03/04 body. |
| Eversummer Islands | 247,590 | 25 | 3 | R108-3 covers all 40 LP footprints. The full membership field also carries the 44 Arisca-Ulthwain IDs. |
| LP-ISL-097 | 1,972 | 22 | 1 | R44-2 assigns the full native footprint to Fain. The Farhold exemption has zero overlap. |
| Carrand | 991,658 | 48 | 23 | The R123-2 screening locator covers 100% of the named bed. Its application depends on the raised interior and specific stage. |

## Scoped attempt 26 result

The archived receipt binds the reviewed registry SHA-256 above. R89-1 explicitly gives LP-R05 a west-facing front. The selected placement check returned east (90°) against west (270°), with toe column 389 and 804,756 changed front samples. The registered physical-asymmetry test needs sections crossing the crest and both toes. Of 51 reported obligations, one fails and 50 are untested. The latter comprise 24 without supported tests, 11 without locators and 15 with unmapped route corridors. This readback establishes a front-placement failure on the archived pilot. The reported measurements establish neither range-wide slope asymmetry nor full terrain readiness. The receipt SHA-256 is `b6026fc14ccfd2cc440d3ac47ba1b48a963e49a0d0ff01ad898ae78164bd5ba5`. [R89-1](../../AUTHOR_RULINGS_2026-09-24_R89.md) · [Archived result](../world_model/evidence/av26/read_r1/out/RULINGS.json)
