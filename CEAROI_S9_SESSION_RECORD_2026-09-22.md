# Cëaroi — S9 session record (2026-09-21 → 22)

Written by the integrator. Covers the session that opened at "stage-A
completion" and closed with a re-pointed ocean solver held at the gate.
Rulings **R43 → R47**. Read with `CEAROI_CURRENT_STATE_MANIFEST.md`, which
is the only current-build pointer.

---

## 1. What was done

### 1.1 Stage A closed — the reconciliation the handoff called for

The S9 handoff named the blocker plainly: *"the old tectonic docs disagree —
reconcile with the author, never silently."* Worked at source, nine
conflicts mapped with evidence, delivered as
`CEAROI_STAGE_A_RECONCILIATION_2026-09-21.md` + ADQ-20…26 + a locator plate.
**All nine resolved** across R43/R44/R45:

- **CB-01** = an old ocean closing: collision suture **with** continental
  underthrusting, non-volcanic preserved, a **relict** trench scar only.
- **Arc sets coexist** — R42-2 named the arcs *with islands*; B3/B5/B7/B10
  survive as island-less continental cordilleras.
- **One hotspot**, track at **041.9° ageing NE**, Titha the young end.
- **Ocean mean 3,834 m** and **deepest −12,000 m** confirmed → written into
  canon.
- **PASS-NORTH deferred** to the sea/climate runs.
- **The two unledgered world islands are real** — Mon Alar (W-ISL-05,
  ~307,000 sq mi, the world's second-largest standalone) and W-ISL-06.

### 1.2 The land-fraction question, answered

The stitched world read **+10.7% land** against canon. Measured attribution:
**89.3% is coastline-dilation artifact** — the stitch marks a world cell
land if *any* native pixel under it is land. Real residual **+1.1%**.
Islands were **not** the source (8.46 vs canon's ~9.0 balance). But the
**distribution** moved hard: ten continents **+16%**, **Polnaria −68%**
(4.33 vs 14.4 M sq mi), nearly cancelling.

### 1.3 Canon updated where directed

Per-continent areas **replaced** with measured values (LP is now the largest
continent, not Karas Guran); Polnaria set to 4.33; world land **155.13 M sq
mi = 28.9%**; ocean mean and deepest trench corrected; **R_CHAN → 0**. Ice
cap and percent-of-land shares **flagged for re-derivation, not rescaled**.

### 1.4 Gazetteer round 2

28 identification plates covering **416 unnamed / 60 groupless / 451 without
geology**, native-resolution crops grown to reach the mainland. Author's CSV
rescanned: **71 newly named, 9 renamed, 19 regrouped**; ARC-02 renamed
**Anasura → Sana Ger**; the Farhold→Fain transposition fixed (ARC-03 re-fits
as a four-member arc, 4,299 km, bearing 022.1°).

### 1.5 Bathymetry — annex stage B, bed v5

Marine mean **3,834.0 m exactly on target**; shelf **8.05%** (Earth ~8);
deepest 12,000 m; trenches exact at their sited margins; ocean 99.7% one
body; Minith carried as a **face contract, not carved**. All nine numerical
gates green; **gate 10 (appearance) awaiting the author**.

**Declared scope exclusion:** the ridge/transform system is not built.

### 1.6 Winds and currents

L5 derived from **Ω·a**: Hadley terminus **20.8°** vs canon 21.3 —
confirmed from constants. Westerly max 42.5° — confirmed. Calm belt
**24.6°**, superseding canon's provisional ~31°. L4 barotropic Stommel with
the **Godfrey island rule**; geography checked before any brake (southern
corridor wraps; north closed above +55°, confirming canon).

### 1.7 Two new standing rules, both applied immediately

- **§3a (R46)** — search for prior work before building *and before
  answering*; analyse, report what/when/use/conflict, **then wait**.
- **§3b (R47)** — the new map invalidates map-derived numbers; audit canon
  and ask for acceptance at every completion.

Applying §3a found `modeling/cearoi_model/` — **165 scripts, 75 arrays,
60+ reports, v13–v26** — a complete L3→L7 cascade. Applying §3b produced
`CEAROI_CANON_VALIDITY_AUDIT_2026-09-22.md`, whose headline is that
**Cëaroi currently has no valid climate description.**

---

## 2. Where things stand

| layer | state |
|---|---|
| L1/L2 geography | stitched, frozen, stage A closed |
| L3 topography | heights v14/v15, approved |
| L3 bathymetry | **bed v5, nine gates green, gate 10 pending** |
| L5 winds | v1 built; **2-D construction not ported (debt)** |
| L4 currents | quick-look only; **v20 solver re-pointed, NOT RUN** |
| L6/L7 climate | **none valid** — canon's is pre-redraw |
| Canon | `01` valid · `02` mixed · `03` almost entirely invalid |

---

## 3. Intended next steps

**Immediate**
1. **Run the re-pointed L4** (`--run`) and report transports against the
   prior benchmark, expecting the southern result to move.
2. **Test the ADQ-34 ridge** against that solve; move it if it deflects
   warmth away from Sironia/Maris, per the author's standing caveat.
3. **Port the 2-D winds** from `l5_winds_v20` — the largest known debt.
4. **Port the rest of the chain**: thermocline → advect-relax → SST
   overturning → sea temperature → q_ocean → EBM.

**Then**
5. Re-derive `canon_final/02` hypsometry from the stitched world (cheap,
   closes §3b for topography).
6. L6/L7 on the new map — which decides the **arid-drift flag (ADQ-33)**.
7. Build the ridge geometry once its siting survives the current test.

**Awaiting the author:** ADQ-38 (accept the validity audit's proposals),
gate 10 (bathymetry appearance), ADQ-31 (W-ISL-03/04 one island or two),
ADQ-32 (does ARC-02 take the name Sana Ger), ADQ-33 (arid drift, at the
L6/L7 gate), ADQ-26 (PASS-NORTH, deferred), gazetteer rounds 3+.

---

## 4. Lessons learned

1. **Search before building.** The session's largest waste was rebuilding
   L4 and L5 while a mature cascade sat in the repository. Now §3a.
2. **A canon number's authority depends on its provenance.** The redraw
   invalidated a whole cascade while leaving the planetary block intact.
   Sorting by *"could this have come out differently if the coastlines
   moved?"* is the cheap, reliable test. Now §3b.
3. **Let the artifact's own output check the claim about it.** Three errors
   were caught by reading a plate or a printout that contradicted the
   sentence just written — the calm belt, the flat abyssal plain, the
   collapsed shelf.
4. **Gates catch what review misses, and plates catch what gates miss.**
   Bed v1–v4 each passed some checks and failed on sight: painted
   rectangles, global-parallel walls, black donuts. Numerical green is not
   appearance green — which is exactly why gate 10 exists.
5. **Measure the author's own data before asking them about it.** The
   Farhold track direction, the arc straightness, and the reality of Mon
   Alar were all answerable from material the author had already supplied.
   The best questions came with the measurement attached.
6. **When a model can't match two targets at once, that is a finding.**
   The friction sweep was worth running even though the conclusion was
   wrong about *why* — it converted "the number is off" into a structural
   statement that could then be corrected.
7. **Don't fit a constant to canon quietly.** The empirical-sweep clause
   turned a temptation into a decision the author owns.

---

## 5. Mistakes made

Recorded because the project's convention is that errors and refusals are
preserved, not tidied away.

| # | mistake | how it surfaced | consequence / fix |
|---|---|---|---|
| 1 | **Rebuilt L4 and L5 from scratch** without searching for prior work | the author asked whether prior scripts existed | wasted effort; **§3a/R46** written; the v20 solver re-pointed instead |
| 2 | **Asserted canon's ocean came from "Sverdrup+Munk with a form-drag brake, R_CHAN = 1.47e-6"** — wrong on both counts | reading `l4_ocean_v20_islands.py` and `VERSION_LOG` | it is Stommel + island rule with **R_CHAN = 0**; corrected in the L4 report and manifest |
| 3 | **Recommended a Munk upgrade** on that false basis | same | **recommendation withdrawn**; the real gap was depth-dependent friction and grid resolution |
| 4 | **Dropped an open item** (spreading axes / transforms / crust map) when rewriting the L2 registry v2 | noticed while starting bathymetry | reinstated as the first open item, with an errata note; nothing had been built on the omission |
| 5 | **Claimed the L5 calm belt sat "near 30°"** when the run printed 24.6° | the script's own output | claim corrected in script and report; canon's ~31° superseded rather than matched |
| 6 | **Quoted world land as 154.27 M sq mi**, silently omitting the world-only islands | preparing the canon area table | corrected to **155.13**; the omission is recorded in R44-4 |
| 7 | **Bathymetry v1–v4**: wet cells above sea level; the Minith carve fighting its own contract; painted-rectangle seas and global-parallel sea walls; enclosure deepening shelves (shelf fell to 0.55%) | each caught by the next run's gates or plate | four superseded generations, each preserved with the defect that retired it |
| 8 | **Joined ledger entries on a rounded lat/lon key** — banker's rounding mis-matched W-ISL-02/03 | the join reported unmatched entries | v3 joins by great-circle proximity, 4/4 matched |
| 9 | **Farhold fit v1**: mis-joined the W-ISL ids (W-ISL-01 *is* Titha) and selected the limb by a distance-blind bearing window that admitted an 18,739 km outlier; **v2** then labelled the one-member side as the trailing limb | reading the run output | v3 rejects on cross-track and names the limb by member count |
| 10 | **Plate layout v1–v3**: labels clipped off-canvas, a congested cluster, title over the map, key running off the bottom | rendering and looking at them | v4 published; earlier versions preserved as the layout record |
| 11 | **Asserted a trench could be placed "to wet another continent"** was left implicit in ADQ-35's framing | the author asked the question directly | a trench can only **dry** a coast; the answer sharpened the ruling into a latitude-restricted placement |

**Pattern worth naming:** most of these are *claims running ahead of
evidence* — asserting what a thing does before reading what it did. The
ones that cost real time (#1, #2, #3) were all cases where something
already in the repository would have settled it. That is why §3a is a rule
and not a note.

---

## 6. Artifacts produced

**Docs:** stage-A reconciliation, prior-work survey, canon validity audit,
rulings R43–R47, this record.
**Data:** bed v1–v5, L5 winds, L4 currents, gazetteer v2/v3, L2 registry v2,
stage-A measurements v1–v3, Farhold track v1–v3, land attribution, island ID
plates v1/v2.
**Plates:** stage-A locator v4, world-island confirmation, 28 island ID
plates, bathymetry v2/v4/v5, L4/L5 currents.
**Canon edits (directed only):** `02` continent table, land total, Polnaria,
ocean mean, deepest trench; `03` R_CHAN → 0 + map-derived warning.
