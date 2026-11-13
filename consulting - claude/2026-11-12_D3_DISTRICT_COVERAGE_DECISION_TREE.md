# D3: how districts without a qualified Earth bank are generated on the first LP test plate

**Decision dossier, 12 November 2026.** Prepared by Claude (advisory) at the author's request: "D3 needs to be addressed in a decision tree with representative plates and facts presented for decision making." Nothing here is decided until the author answers section 5. No terrain was generated; no project record, manifest or ledger was edited.

## 1. The question in one line

Lishan/Palantine has 105 district instances in 12 classes. **One** (LP-E024) is bound to a qualified Earth bank. How should the first 50 m plate generate the other 104?

## 2. Facts

Sources: LP districts v9 (`v3_new_world/modeling/intermediates/rf1/districts_20260920_v9`), the accepted LP parent surface (F80 candidate `drainage_integrity_20261001_c2_lp`, 7,572 x 8,192 native cells of about 2.25 x 0.75-2.1 km), manifest v6, the district collection snapshot (`district_snapshot_r4_20261110`), and `LP_COVERAGE_BINDING_2026-11-08.md` for authored strokes. Facts and crops: `d3_20261112/runs/facts_r4_out/FACTS.json`. Plates and Earth hashes: `d3_20261112/runs/plates_r5_out/PLATES.json`.

| Class | Name | Inst. | Area M km2 | Share | Earth bank | Authored strokes | Parent slope p50 / p90 (deg, native) | Earth slope p50 / p90 (deg, 25 m) |
|---|---|---:|---:|---:|---|---:|---|---|
| D09 | quiet veined plain | 44 | 55.21 | 55.5% | A1 **qualified** (bound to LP-E024 only); A2-A5 raw | 18,440 | 0.30 / 1.67 | Nebraska loess (A1) 2.57 / 4.38 |
| D02 | collision front and hinterland | 4 | 10.10 | 10.2% | none (collision family proposed) | 0 | 4.89 / 13.62 | none |
| D08 | plateau/escarpment country | 7 | 6.38 | 6.4% | none (C proposed) | 171 | 0.43 / 1.70 | none |
| D13 | lake-rich lowland | 4 | 6.36 | 6.4% | none (H proposed) | 1,513 | 0.00 / 0.50 (Carrand lake surface) | none |
| D01 | alpine/branching massif | 11 | 6.34 | 6.4% | alpine GM/MV/UP raw (7-9 each) | 599 | 4.20 / 12.77 | North Cascades (raw) 31.34 / 45.85 |
| D17 | river-mouth/lake-margin lowland | 10 | 5.09 | 5.1% | none (G proposed) | 1,598 | 0.17 / 2.87 | none |
| D15 | fjord coast | 15 | 4.58 | 4.6% | E1-E3 raw (7-10 each) | 21,552 | 4.10 / 18.69 | Clyde Inlet (raw, land above 8 m) 7.51 / 21.48 |
| D07 | rift corridor | 1 | 2.24 | 2.3% | none (I proposed) | 0 | 0.23 / 3.84 | none |
| D06 | fault-block basin and range | 2 | 2.05 | 2.1% | none (placement unresolved) | 0 | 0.31 / 2.01 | none |
| D11 | mountain-front piedmont | 3 | 0.50 | 0.5% | none (D proposed) | 39 | 1.13 / 6.74 | none |
| D05 | rounded dissected uplands | 2 | 0.49 | 0.5% | none (Appalachian/eroded proposed) | 0 | 1.08 / 6.15 | none |
| D16 | rocky coastal mosaic | 2 | 0.17 | 0.2% | none (F proposed) | 1,019 | 0.67 / 2.63 | none |

**What the facts say:**

1. **Bank coverage is thin.** Only LP-E024 (7.21 M km2, 7.2% of district area) is bound to a qualified bank. Raw banks exist for classes covering 66.4% of the area (D09, D01, D15), but none of those banks is qualified, and 43 of 44 D09 instances have no category binding (A1 to A5) yet. No bank at all covers 33.5% (nine classes, 35 instances).
2. **The parent surface is about 8 times too smooth for 50 m.** In the plains, parent slope p50 is 0.30 deg against 2.57 deg on Earth; on the alpine massif it is 4.2 deg against 31.3 deg. Each parent cell becomes about 680 to 1,900 cells at 50 m. Whatever generates the 50 m detail, Earth-informed or fill, has to create almost all the visible relief. Leaving any class at parent detail (bilinear from 2 km) would read as smooth.
3. **Some classes already carry accepted structure in the parent.** D01, D02, D15 and D07 have the S12/S13 carved ranges, fjord troughs (Norway-calibrated) and rift form. For them, fill means keeping that structure and adding sub-2 km texture, not inventing landforms. D08's escarpments barely appear at 2 km (p50 0.43 deg), so fill there would have to create the escarpment character.
4. **Authored load sits mostly in D15 and D09.** 21,552 strokes fall on the fjord coast and 18,440 on plains whose boxes reach the fjordland. Every branch keeps authored features fixed. Branches differ only in what fills between them.
5. **No fill code exists yet.** It is the dispatcher piece S4 in the path plan. Its quality is unproven until a proof block is generated and reviewed.
6. **Reruns are cheap now.** With D4 (F: drive, all stages retained), a class generated as fill can be re-carved Earth-informed later from retained inputs and seeds, without regenerating its neighbours.
7. **Qualifying a bank costs author time, not just compute.** A1 took about two days of qualification rounds and several author confirm plates (10 to 12 November), and it already had confirmed masks. Nine raw banks at that pace would take weeks. The no-bank classes would also need roster approval and new acquisition first.

## 3. Plates

All plates are 1800 x 1120 PNG. Each has a locator, the parent context with the instance outlined and a 1,000 or 500 km scale, the parent at its native cells over 52 x 52 km, and the matching 52 x 52 km Earth window (or a "no bank" panel), followed by facts and the question. The colour band at the top shows status: green qualified, amber raw, red none.

| # | Plate | Class |
|---|---|---|
| 00 | ![overview](d3_20261112/runs/plates_r5_out/D3_00_overview.png) | Overview: every class by bank status |
| 01 | [D3_01_D09.png](d3_20261112/runs/plates_r5_out/D3_01_D09.png) | D09 quiet veined plain (qualified A1 example) |
| 02 | [D3_02_D02.png](d3_20261112/runs/plates_r5_out/D3_02_D02.png) | D02 collision front |
| 03 | [D3_03_D08.png](d3_20261112/runs/plates_r5_out/D3_03_D08.png) | D08 plateau/escarpment |
| 04 | [D3_04_D13.png](d3_20261112/runs/plates_r5_out/D3_04_D13.png) | D13 lake-rich lowland (Carrand lakes) |
| 05 | [D3_05_D01.png](d3_20261112/runs/plates_r5_out/D3_05_D01.png) | D01 alpine massif (raw alpine example) |
| 06 | [D3_06_D17.png](d3_20261112/runs/plates_r5_out/D3_06_D17.png) | D17 river-mouth/lake-margin |
| 07 | [D3_07_D15.png](d3_20261112/runs/plates_r5_out/D3_07_D15.png) | D15 fjord coast (raw E1 example) |
| 08 to 12 | [D07](d3_20261112/runs/plates_r5_out/D3_08_D07.png), [D06](d3_20261112/runs/plates_r5_out/D3_09_D06.png), [D11](d3_20261112/runs/plates_r5_out/D3_10_D11.png), [D05](d3_20261112/runs/plates_r5_out/D3_11_D05.png), [D16](d3_20261112/runs/plates_r5_out/D3_12_D16.png) | Smaller no-bank classes |

**Plate caveats:**
- Earth windows are tinted relative to their own range; parent windows are tinted to theirs.
- Clyde Inlet is an ArcticDEM surface whose fjord water sits at about 3 to 5 m (datum not converted). Its 8 m water threshold is a display convention stated on the plate, not a qualified mask.
- Raw-bank windows are unqualified. They show the kind of detail the bank holds, not an accepted target.

## 4. The decision tree

```mermaid
flowchart TD
    S["Any 50 m cell on the LP plate"] --> G0{"Authored or identified feature,<br/>or prescribed hydrology?"}
    G0 -->|yes| FX["FIXED: preserved exactly under every branch"]
    G0 -->|no| N1{"Instance bound to a QUALIFIED bank?<br/>(today: LP-E024 / A1 only)"}
    N1 -->|yes| B1["Branch 1: Earth-informed carve<br/>against the bank envelope"]
    N1 -->|no| N2{"Class has a RAW bank of 7+ windows?<br/>(D09 via A2-A5, D01, D15)"}
    N2 -->|yes| Q2{"Decision Q2"}
    Q2 --> B2a["2a: qualify the bank first,<br/>then carve (weeks of plates)"]
    Q2 --> B2b["2b: labelled fill now,<br/>re-carve when qualified (rerun from F:)"]
    Q2 --> B2c["2c: borrow a qualified envelope<br/>(only A1 exists; plains only)"]
    N2 -->|no| Q3{"Decision Q3<br/>(D02 D08 D13 D17 D07 D06 D11 D05 D16)"}
    Q3 --> B3a["3a: labelled fill from parent,<br/>neighbour envelopes, authored direction"]
    Q3 --> B3b["3b: approve rosters, collect, qualify,<br/>then carve (longest)"]
    Q3 --> B3c["3c: parent detail only<br/>(about 8x too smooth)"]
    B2b --> F{"Parent already carries accepted<br/>carving? (D01 D02 D15 D07)"}
    B3a --> F
    F -->|yes| FK["Fill keeps the parent structure,<br/>adds only sub-2 km texture"]
    F -->|no| FN["Fill creates district character<br/>from neighbours and direction"]
```

**Q1 (D09 binding):** the 43 unbound D09 instances need an A1 to A5 category before any Earth-informed carving.
- **1a.** Bind them now from review plates, grouped by sheet region. This is author time, but it unlocks A2 to A5 as soon as those banks qualify.
- **1b.** Generate them through Q2's chosen branch until bound.

**Q2 (raw-bank classes, 66.4% of area including unbound D09):**

| Option | Gives | Costs | Risk |
|---|---|---|---|
| 2a qualify first | Earth-informed detail on the first plate | Weeks of qualification rounds and author plates; the plate waits | Repeats the audit's finding that collection outran the generator |
| 2b labelled fill now, re-carve later | Plate as soon as the software is ready; the re-carve path is exercised | One later rerun per class (cheap with D4 retention) | Fill quality is unproven until its proof block is reviewed |
| 2c borrow the A1 envelope | Earth-informed numbers on plains | None beyond the run | Wrong morphology: A1 is rolling dendritic, but A3 dry highland and A4 wet coastal differ; not usable for D01 or D15 |

**Q3 (no-bank classes, 33.5% of area):**

| Option | Gives | Costs | Risk |
|---|---|---|---|
| 3a labelled fill | Complete, continuous plate | Fill code (S4) and its proof | Fill quality unproven until reviewed; plateau escarpments (D08) are the hardest case |
| 3b approve, collect, qualify | Earth-informed detail eventually | Roster approvals, new acquisition and qualification; months for nine classes | Blocks the plate on the longest path |
| 3c parent detail only | Nothing new | None | Reads about 8 times smoother than Earth; fails "the level of detail necessary" |

## 5. Recommendation and the answers needed

**Recommended combination: 1a + 2b + 3a, with a fill proof gate.**
- LP-E024 carves Earth-informed (branch 1).
- Every other instance uses labelled fill. Fill keeps accepted parent carving in D01, D02, D15 and D07.
- Qualify banks in order of unbound area and authored load (D09 A2 to A5 after binding, then E1 to E3, then alpine), re-carving each class from retained inputs as it qualifies.
- **Fill proof gate:** before the full plate, generate one block that contains a no-bank class with weak parent structure (D08 escarpment) and one with strong structure (D15 fjord coast). Review those plates against this dossier's Earth windows. Fill does not proceed to the plate until the author accepts them.

**Answers needed:**
1. Q1: bind the 43 D09 instances now (1a), or carry them as fill until bound (1b)?
2. Q2: 2a, 2b or 2c for the raw-bank classes?
3. Q3: 3a, 3b or 3c for the no-bank classes?
4. Do you accept the fill proof gate (one D08 block and one D15 block reviewed before the full plate)?

## 6. Execution record

All runs used `world_model.owned_process_v3` (1 CPU, 4 GiB, 64 GiB free-disk floor), read only, outputs in `consulting - claude/d3_20261112/runs/`, receipts in `d3_20261112/receipts/`.

| Run | State | Seconds | Note |
|---|---|---:|---|
| facts_r1 | pre-owner refusal | 1 (convention) | report stem inside the output parent; no receipt |
| facts_r2 | worker failure, retained | 1.73 | stderr not kept; diagnosed by adding an exception receipt |
| facts_r3 | worker failure, retained | 1.63 | recovered district instances have no `v6_instance`; raster ID equals JSON order (verified by block count) |
| facts_r4 | exited 0 | 4.56 | block latitude check max error 0.006 deg; 0 instance mismatches |
| plates_r1 | exited 0, superseded | 8.30 | Clyde Inlet water drawn as land; text overflow |
| plates_r2 | exited 0, superseded | 5.77 | ArcticDEM water at 3 to 5 m still drawn as land |
| plates_r3 | worker failure, retained | 1.03 | variable used before assignment in my patch |
| plates_r4 | exited 0, superseded | 6.57 | D13 note mislabelled until checked |
| plates_r5 | exited 0, **current** | 5.86 | final |
| **Total** | | **36.45** | about 29 MB written |

These seconds are not yet in the shared ledger. The integrating session should add them as advisory receipts. No terrain attempt was used. The 13 plates were made at the author's explicit request; whether they count against the exhausted layout allowance is for the integrator to record.
