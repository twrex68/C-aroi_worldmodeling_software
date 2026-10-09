# Cëaroi — stage-A reconciliation dossier (S9, 2026-09-21)

**Integrator-maintained (R14-5). Status: PARTLY CLOSED by R43 (2026-09-21).**

**All nine conflicts are resolved.** A1 (old ocean closing, R43-1) · A2 (arc sets coexist, R44-1) · A3 + C2 (one hotspot; track 041.9° NE-ageing, R44-2/R45-2) · B1 (89.3% artifact, R43-5) · B2 + B3 (canon updated, R43-2/3) · C1 (**deferred** to the sea/climate runs, R43-4) · C3 (the world islands are real and Farhold's, R45-3) · D1–D3 (stale-doc housekeeping). Follow-ons ADQ-27/28/29/30 all closed by R44/R45.

**Carried forward, not blocking stage B:** ADQ-31 (is W-ISL-03/04 one island or two), ADQ-32 (does ARC-02 take the new name Sana Ger), **ADQ-33 (the §2c arid-drift flag, decided at the L6/L7 gate)**, ADQ-26 (PASS-NORTH, deferred), and gazetteer rounds 3+.

This is the R30-annex **stage-A** package: the marine/tectonic registry cannot
be completed, and bathymetry production cannot start, until the questions
below are answered. The S9 handoff names the blocker plainly — *"the old
tectonic docs disagree — reconcile with the author, never silently"* — so
nothing here is resolved by inference. Every conflict is shown with its
source, every measurement with the script that produced it.

**Authority note (master prompt §4).** The precedence chain is: the author's
explicit statements → the planetary block and layer reference docs → the
drawn maps → derived model output, and *the newest author statement is
working canon*. Several conflicts below are therefore already decided in
principle; they are still listed, because each one carries a **consequence**
the precedence rule does not settle by itself. Those consequences are the
actual questions.

Companion files: the batched questions are **ADQ-20 … ADQ-26** in
`AUTHOR_DECISION_QUEUE.md`; the anchors are `rf1/l2_marine_registry_v1.json`;
the measurements are `rf1/stage_a_measurements_20260921_v3.json` and
`rf1/farhold_track_20260921_v3.json`. The review plate for the batch is
**`Review/overlays and ai output/stage_a_locator_plate_v4.png`** — the whole
batch on the stitched world, with a ×6 Farhold inset for the ADQ-22 / ADQ-24
ground.

---

## 0. The conflict map

| # | Subject | Older document | Newer / measured | Decided by precedence? |
|---|---|---|---|---|
| A1 | Lishan–Palantine boundary | `canon_final/02`: **B1 collision suture, explicitly non-volcanic** | **R35-4**: Lishan subducting **west under** Palantine | ✅ **CLOSED R43-1 — (a)+(c): an old ocean closing. Suture stands, non-volcanic stands, underthrusting is the R35-4 mechanism, and the margin carries a RELICT trench scar + dead arc — not one of the three deeps** |
| A2 | Volcanic arc set | `guidelines/L2`: **5 arcs** (Kethara ×2, LP west, Alturëasia, Kal Torith) | **R42-2**: **3 arcs** (Deep Channel, Anasura, Isles of Fain) | Yes — but the old arcs' *trenches* are load-bearing in `canon_final/02`'s B-list |
| A3 | Hotspots | `guidelines/L2`: **3** (Meridian Isles, Kethara swell, S-Ocean seamounts) | **R42-2**: **1** (Farhold / Titha) | Yes — the other two vanish; confirm |
| B1 | Land fraction | `canon_final/02`: **28.5%, 152.66 M sq mi** | stitch **31.53%**; **area-preserving 28.79% / 154.27** | ✅ **ANSWERED R43-5 — 89.3% coastline-dilation ARTIFACT; real residual +1.1%; islands not the source. Canon land fraction UNCHANGED. New: ADQ-27/28/29** |
| B2 | Ocean mean depth | ~~`canon_final/02`: −11,649 ft~~ **superseded** | **3,834 m, band 3,760–3,870** | ✅ **CLOSED R43-2 — build brief correct; canon_final/02 updated in place** |
| B3 | Deepest trench | ~~`canon_final/02`: −31,190 ft~~ **superseded** | **−12,000 m**; targets −12,000 / −11,800 / −11,500 | ✅ **CLOSED R43-3 — canon_final/02 updated in place. WHERE they go still depends on ADQ-21** |
| C1 | Northern Sill / Sea Wall | `l2_marine_registry_v1.json`: *"NOT yet authored"* | `canon_final/03` **carries dimensions** | ⏸ **DEFERRED R43-4 — re-created/measured with the sea and climate runs, where the 32 Sv overflow can pin the crest datum** |
| D1 | Peak ceiling | `guidelines/L2`: **8,011 m** | `canon_final/02`: **27,641 ft = 8,425 m**; build realized **8,171 m** | Yes — guidelines stale, no author time needed |
| D2 | Fjords | `guidelines/L2`: *"No fjords in canon"* | **R13**, **R31** opened LP fjords + full northern fjordland | Yes — guidelines stale, no author time needed |

---

## PART A — tectonic identity

### A1. CB-01: is the Lishan–Palantine boundary a suture or a subduction zone?

**What the documents say.** `canon_final/02` (v12 canon, locked 2026-09-11)
lists **B1 Lishan–Palantine Suture — cont. collision — NW interior spine;
non-volcanic; Carrand Sea in trapped basin**, and states the standing rule
**"volcanoes on subduction chains (B3/B5/B7/B10), NOT sutures (B1/B2/B6)."**
R35-4 (2026-09-20) reads, verbatim: *"a interior mountain range created by
the lishan continent subducting west under palantine."*

**These are less opposed than they look.** Continental *underthrusting* inside
a collision suture is ordinary geology — India underthrusts Eurasia beneath
the Himalaya, which is why the integrator implemented R35-4 as **D02 collision
front (continental subduction, Himalaya-analog)**, not as an oceanic arc. Under
that reading B1's "non-volcanic" survives intact, because continental crust
descending has no wet oceanic slab to melt above.

**But the bathymetry needs one thing this does not settle: is there a trench,
and is it one of the three deep ones?**

| | Reading | What it means offshore | Rebuild cost |
|---|---|---|---|
| **(a)** | **Collision suture with continental underthrusting** (the Himalaya analogue; current implementation) | **No oceanic trench.** The convergence is absorbed in crustal thickening; the marine expression is a foreland/trapped basin, not a deep. Non-volcanic stands. | **None** — districts v8 and contracts v4 already encode this |
| **(b)** | **True oceanic subduction on this margin** | A **trench** parallel to the LP margin, and a **volcanic arc** above it — which would collide with B1's non-volcanic rule, and would want one of ARC-02/ARC-03 assigned to it | Moderate: a trench enters the bed model; the volcanism rule needs an exception |
| **(c)** | **Both, in sequence** — an old ocean closed here (trench + arc, now dead), then continents collided | Explains a **relict** trench scar and dead arc, non-volcanic *today*, with the Carrand Sea as the trapped basin `canon_final/02` already describes | Low: relict features are bed morphology, no active arc needed |

**Recommendation: (a)**, with **(c)** available if you want a dead trench scar
on the LP margin for flavour. (a) is what R35-4 already produced, it keeps
`canon_final/02`'s volcanism rule whole, and it leaves all three canonical
deep trenches free for genuine ocean–continent margins. → **ADQ-20**

### A2. Which arcs exist — and what happens to the old arcs' trenches?

**The two old documents disagree with each other, before either meets R42-2.**

- `guidelines/L2`: *"collision-dominant: 30 belts + 5 volcanic subduction arcs
  + 3 hotspots"*, the arcs being **Kethara ×2, LP west, Alturëasia, Kal Torith**.
- `canon_final/02`'s ten-boundary list has **no Alturëasia and no Kal Torith
  arc at all**; its subduction boundaries are **B3 Ostral** (Kethara east),
  **B10 Kethara** (Kethara west), **B5 Austral** (S continent south coast) and
  **B7 Boreal** (northern coastal uplift + volcanics).
- **R42-2 (2026-09-21)**: *"arcs are isles of fain, deep channel, anasura"* —
  which are **Isles of Fain (LP)**, **Deep Channel (Karas Guran)** and
  **Anasura (LP)**. None of the three appears in either old list.

R42-2 is the newest author statement and takes precedence. The open question
is what becomes of the **trenches** the old B-list hangs on B3/B5/B7/B10,
because those trenches are where the three canonical deeps were going to sit
(A/B3 below).

| | Reading | Consequence |
|---|---|---|
| **(a)** | R42-2 **replaces** the old arc set entirely; B3/B5/B7/B10 are retired with it | The three deep trenches need **new homes** — the only authored candidates are the R42-2 arcs |
| **(b)** | R42-2 names the arcs **that have islands**; the old margin trenches (B3/B5/B7/B10) survive as **arcs without island chains** (continental cordilleras — Andean, no offshore islands to name) | Both sets stand, nothing is lost, and the deep trenches keep their canon positions on the Kethara / southern / northern margins |
| **(c)** | Something else — you name the surviving set | — |

**Recommendation: (b).** It is the only reading under which nothing already
built has to be discarded: R41 asked you to classify *islands*, so an arc with
no islands could not have appeared in your answer. `canon_final/02`'s Andean
cordillera on Kethara's east coast is exactly such an arc. → **ADQ-21**

**Measured, for whichever way this goes** (`stage_a_measurements_20260921_v3.json`):

| Arc | Members | Chain length | End-to-end bearing | Straightness | Offshore distance |
|---|---:|---:|---:|---:|---|
| **ARC-03 Isles of Fain** (LP) | 3 | 3,511 km | **210.1°** | **0.989** | 91–127 km |
| **ARC-01 Deep Channel** (KG) | 4 | 3,642 km | 099.0° | **0.748** | 107–383 km |
| **ARC-02 Anasura** (LP) | 1 | — | — | — | 157 km |

- **Fain is a textbook arc**: straightness 0.989 means the three islands lie
  on a line to within 1%, running 3,473 km NNE–SSW at a near-constant ~100 km
  offshore. A paired trench sits outboard, parallel. Nothing to decide but
  which side.
- **Deep Channel is not a line** (0.748), and its members' nearest coasts lie
  on bearings **033°, 085°, 150°, 358°** — coast on *every* side. These
  islands sit inside an embayment or channel, not along a margin. A trench
  cannot be paired here without your call on which margin it belongs to.
- **Anasura is a single island** — no trend exists to measure.

### A3. Hotspots: one, or three?

`guidelines/L2` records **three** (Meridian Isles oceanic, Kethara interior
swell, Southern Ocean seamounts). R42-2 names **one**: *"hotspot is titha and
the other 3 surrounding it"* — the Farhold track. Precedence says one.
**Confirm that the Kethara interior swell and the Southern Ocean seamounts are
gone**, rather than merely unnamed because R41's table only asked about
islands (the Kethara swell is *continental* — it could never have appeared).
→ **ADQ-22**, together with the track geometry in Part C.

---

## PART B — the depth and area budget

> **R43 (2026-09-21) closed this part.** B2 and B3 are ruled and `canon_final/02` is updated; B1 is answered by measurement. The sections below are kept as the record of what was asked and on what evidence — see **§B1-ANSWER** immediately after B1 for the attribution.

This part is arithmetic, not interpretation, and it is the part that most
directly gates bathymetry: annex **gate 2** requires a cell-area-weighted
marine mean over the complete ocean, and **gate 2 cannot be written until the
target exists.**

### B1. The built world carries ~10.7% more land than canon records

Measured on `world_stitch_20260921_v1` with exact spherical cell areas
(frame + both polar caps reproduces 4πR² to 2 parts in 10⁶; the land-cell
count reproduces the stitch report's 159,547 exactly):

| | km² | fraction | M sq mi |
|---|---:|---:|---:|
| Land in the 481×1024 frame | 434,258,802 | — | — |
| + Polnaria off-grid polar third | 3,308,689 | — | — |
| **= global land, as built** | **437,567,491** | **31.53%** | **168.95** |
| `canon_final/02` v3 relief set | 395,387,568 | 28.50% | 152.66 |
| **excess** | **+42,179,923** | **+3.03 pts** | **+10.7%** |

The gap is **not** a lake-accounting artifact. Partition `land_final`
does include lake surfaces (verified: every lake pixel on the LP sheet lies
inside `land_final`), but subtracting *all* of canon's own lake area
(2.62 M sq mi) still leaves **166.33 M sq mi = 31.04%, +9.0%**.

**Consequence:** the ocean is **4.25% smaller** than canon assumed
(950,250,931 km² vs 992,430,854 km²). Every ocean-budget number downstream —
mean depth, water volume, overturning areas, the L4 solver's basin
geometry — was set against the larger figure.

The coastlines themselves are frozen and author-approved (R5, and R40 signed
off the stitch), so the built geography is not in question. What is in
question is **which number canon should now carry**. → **ADQ-23**

#### §B1-ANSWER (R43-5) — it is mostly artifact

Re-sampling the stitch's own windows three ways per sheet
(`c1_land_attribution_v1.py` → `rf1/land_attribution_20260921_v1.json`):

| | M sq mi | land % | vs canon |
|---|---:|---:|---:|
| Stitch as built (ANY rule) | 168.95 | 31.53% | +10.7% |
| **Area-preserving (fractional)** | **154.27** | **28.79%** | **+1.1%** |
| canon_final/02 | 152.66 | 28.49% | — |

**Coastline dilation accounts for 13.48 of the 16.29 M sq mi gap — 89.3%.**
`c1_world_stitch_v1.py` sets a world cell to land when **any** native pixel
in its window is land (`if not lm.any(): continue`), so every coastal cell is
promoted to a full ~64 km cell. That is right for the elevation value (a
land-only mean) and wrong for area.

Against the author's four candidate causes:

| candidate | verdict |
|---|---|
| **artifact** | **YES — the dominant term (89.3%)** |
| new islands | **NO** — islands measure 8.46 M sq mi against canon's ~9.0 balance |
| islands bigger than estimated | **NO** — same measurement; islands are slightly *under* canon |
| a continent bigger than assumed | **YES, but as a REDISTRIBUTION, not growth** — see below |

**The distribution has moved much further than the total.** Area-preserving,
per sheet, against the `canon_final/02` per-continent figures:

| bigger than canon | | smaller than canon | |
|---|---:|---|---:|
| Kal Torith | **+56%** | **Polnaria** | **−68%** |
| Ela Tarëm | **+46%** | Kethara | **−26%** |
| Lishan & Palantine | **+40%** | Maris | −24% |
| Arisca Ulthwain | +32% | Sironia | −23% |
| Alturasia | +30% | Karas Guran | −15% |
| | | Kal Ushar | −0.5% |

The ten mapped continents total **+16.0%** (149.94 vs 129.3) while
**Polnaria is −68%** (4.67 vs 14.4 M sq mi, confirmed two ways: the v3 polar
handoff's own figure and the stitch's `owner==10` area plus the off-grid
third). The two nearly cancel, which is why the global total looked almost
right. → **ADQ-27** (per-continent figures) and **ADQ-28** (Polnaria).

**And it settles B2's denominator:** with the artifact removed the ocean area
is only **−0.42%** off canon's (988.3 vs 992.4 M km²), so the 3,834 m mean
needs no re-centring. The −4.25% shortfall quoted above was the artifact.

### B2 + B3. Two "v3" documents give different ocean depths

| Quantity | `canon_final/02` (locked 2026-09-11) | `guidelines/L3` + `CEAROI_V3_MAP_BUILD_INSTRUCTIONS` | Actually realized (derivation 09) |
|---|---:|---:|---:|
| Ocean mean depth | **−11,649 ft = −3,550.6 m** | **3,834 m** (target band 3,760–3,870) | 3,836.5 m |
| Deepest trench | **−31,190 ft = −9,506.7 m** | **−12,000 m**, three at −12,000 / −11,800 / −11,500 | −11,800 m |

Both sets are labelled v3. They are not unit-conversion variants of each
other: 3,836.5 m is 12,587 ft, not 11,649 ft; −12,000 m is −39,370 ft, not
−31,190 ft. The **built** v3 L3 followed the second set. `canon_final/02`'s
figures are 8% shallower in the mean and **24% shallower at the deep**, which
would put Cëaroi's deepest trench *shallower than Earth's* (−10,935 m) —
against the build brief's stated intent of 5–10% deeper.

**And B1 moves both numbers again.** Holding the water *volume* fixed (the
physically meaningful invariant) while the ocean area shrinks 4.25%:

| Adopted mean | Water volume on canon ocean area | Implied mean on the **built** ocean area |
|---|---:|---:|
| −3,550.6 m (`canon_final/02`) | 3.524 × 10⁹ km³ | **−3,708 m** (+158 m) |
| 3,836.5 m (build brief / realized) | 3.807 × 10⁹ km³ | **−4,007 m** (+170 m) |

**Recommendation:** adopt the **build-brief set** (mean band re-centred to
~4,000 m on the built ocean area; trenches −12,000 / −11,800 / −11,500 m), and
record `canon_final/02`'s −11,649 ft / −31,190 ft as **superseded**. It is the
set the geography was actually built to, it keeps the "5–10% deeper than
Earth" intent, and it is internally consistent with derivation 09. The
alternative — holding canon_final's numbers — would require re-cutting the
bed to a deepest trench shallower than Earth's and would contradict the
realized build. → **ADQ-23**

Note that **no trench can be placed until A1/A2 resolve**, because the annex's
own instruction is explicit: *"Trench targets need approved tectonic
locations; do not place three decorative grooves merely to meet the numbers."*

---

## PART C — measurements that answer open registry items

### C1. PASS-NORTH is not unauthored — canon already carries it

`l2_marine_registry_v1.json` lists the Northern Sill / Sea Wall dimensions as
*"NOT yet authored - stage-A open item."* That is the registry being behind
the canon. `canon_final/03` (v12, locked 2026-09-11) gives:

> **The Northern Sea Walls** — ring ridges at **56°N and 75°N**, crest
> **~2,000 ft**, plus meridional ridges between them, partitioning the polar
> ocean into the **Marisian / Torithic / Sironian** seas, each an annulus of
> **~5.5–6 M sq mi**, entered over a **~1,400 ft mouth**. **Nothing breaks the
> surface.** Per sea: overflow **~10.7 Sv** (**32 Sv** total, **1.3 PW**).

That is very nearly a complete passage contract. **One ambiguity blocks
turning it into bed geometry:** is "crest ~2,000 ft" a **depth below the
surface** (crest at −610 m) or a **height above the surrounding seabed**? The
same question applies to the "~1,400 ft mouth". "Nothing breaks the surface"
implies the depth reading, but on a ridge whose height is what matters for
blocking flow, the other reading is defensible. The two differ by kilometres
of bed elevation and they change the overflow the L4 solver sees. → **ADQ-26**

`canon_final/03` also carries its own open item — *"tectonic origin of the
meridional walls"* — which is a stage-A question landing back in this dossier.
A ridge system that gates 32 Sv of overturning needs a cause: spreading
centre, dead arc, or hotspot/plateau ridge. Included in **ADQ-26**.

### C2. The Farhold track already has a direction — in your own grouping

R42-2 gave the classification but left *"track direction and age order"* open.
R41, though, assigned the **Farhold Islands** group 20 members — *"LP + the
world ocean… all four world-only islands belong to it"* — and that grouping
turns out to describe a line.

Fitting a great circle through Titha and rejecting members on cross-track
distance (`farhold_track_20260921_v3.json`):

- **Principal limb: 14 members**, mean bearing **041.9°** from Titha
  (spread 032.4–059.5°), running **1,152 → 5,004 km** out, with
  **max cross-track 604 km**. A ~5,000 km NE-trending line with **Titha at the
  SW end**.
- Titha is the **largest** member of the whole group at 380,000 sq mi (the
  next is W-ISL-02 at 120,000 on the counter-limb; the largest body on the
  principal limb is 85,000), and the only one carrying an **active canon
  peak** (6,500 m, R15-5).
- One member, **W-ISL-02**, sits 1,079 km on the *opposite* side of Titha
  along the same line.
- Four members reject as off-track: **LP-ISL-039** (1,153 km cross-track),
  **W-ISL-03** (798 km) and **W-ISL-04** (768 km) — the last two only just
  outside tolerance, reading as near-satellites of Titha's own edifice — plus
  **LP-ISL-097**, flagged below.

**The honest caveat:** island **size does not grade cleanly with distance**
(correlation −0.364). A textbook age-progressive track thins outward as older
edifices subside and erode; this one bounces — 85,000 sq mi at 4,325 km
along-track sits beyond 3,400 sq mi at 3,282 km. So the **line** is strong
evidence and the
**age progression** is not. That is exactly the kind of thing the author
should rule on rather than have the integrator assume.

If it is a track, the geometry says: plate motion **≈041.9°**, Titha the young
active end, islands **older to the NE**. → **ADQ-22**

**Data flag, needing a confirm and not a silent fix:** **LP-ISL-097** is
listed in the Farhold group but sits at **(17.4°N, 114.4°E) — 18,739 km from
Titha**, in the middle of the **Isles of Fain** cluster (LP-ISL-003 is at
13.2°N, 115.1°E). This reads as a group-column slip in the round-1 CSV. The
author's CSV wins (R41), so it is reported, not moved. → **ADQ-22**

### C3. Two islands exist in the stitched world that the gazetteer never saw

This one matters because it may change the answer R42-2 already gave.

The stitch carries **six** world-only components; the island ledger — and
therefore R41's naming round and R42-2's hotspot classification — carries
**four**.

| cells | lat | lon | peak | gap to nearest sheet land | ledger | 2026-09-18 inventory |
|---:|---:|---:|---:|---:|---|---|
| 237 | −5.44 | 13.33 | 6,500 m | 321.7 km | **W-ISL-01 Titha** | standalone |
| **192** | **2.63** | **12.96** | 219 m | **232.0 km** | **— absent —** | **fringe** |
| 73 | −9.27 | 8.72 | 195 m | 270.8 km | W-ISL-02 | standalone |
| **13** | **−3.37** | **16.89** | 150 m | **128.8 km** | **— absent —** | **fringe** |
| 11 | −1.18 | 8.65 | 150 m | 1,617.1 km | W-ISL-03 | standalone |
| 11 | −3.03 | 8.29 | 150 m | 1,484.6 km | W-ISL-04 | standalone |

The 2026-09-18 refit diagnostic (`world_only_inventory.json`, *"diagnostic
only; nothing adopted"*) classified both extras as **fringe** under a 3-cell
tolerance; the stitch promoted them to standalone islands. At ~64.5 km per
world cell their gaps are ~3.6 and ~2.0 cells — right on that tolerance.
Titha's own gap is 321.7 km, so the 192-cell body's 232 km is the same order:
open water, not a contested coastline.

**This is an R5-4 call** — *detail sheets win on the shape of contested coast;
world-only islands on blank ocean survive*:

| | Reading | Consequence |
|---|---|---|
| **(a)** | Both are **real islands** on blank ocean | They need names, and the **192-cell body — the second-largest standalone island in the world — needs a hotspot/arc classification**. It lies 1,482 km from Titha on bearing 357.4° |
| **(b)** | Both are **coastline mismatch** against the LP sheet | 205 cells (~0.8 M km²) leave the world as ocean; the stitch is regenerated without them |
| **(c)** | Split — the 192-cell body is real, the 13-cell one (128.8 km ≈ 2 cells) is mismatch | — |

**Recommendation: (a) for the 192-cell body, (c) overall** — 232 km of open
water is not a registration error, whereas the 13-cell body at 2 cells out is
genuinely marginal.

**Why this touches R42-2.** Your answer — *"hotspot is titha and the other 3
surrounding it"* — maps exactly onto the ledger's W-ISL-01…04, which is the
table you were shown. **The 192-cell island was not on that table.** If it is
real, "the other 3" may need to become "the other 4", or the intended three
may not be the three the registry currently records. → **ADQ-24**

---

## PART D — stale documents (integrator housekeeping, no author time needed)

Recorded here per master prompt §4 (contradictions are flagged, not quietly
resolved), but these need no decision — precedence settles them:

- **D1. Peak ceiling.** `guidelines/L2` §2a cites **8,011 m**. `canon_final/02`
  settles the chain at **gravity-only 25,128 ft → illiriac ×1.10 → 27,641 ft
  = 8,425 m**. The built world's maximum is **8,171.3 m** (Kethara, 31.57°N
  249.79°E) — above the guidelines figure, below the canon ceiling. The build
  followed canon; `guidelines/L2` is stale and will be corrected.
- **D2. Fjords.** `guidelines/L2` states *"No fjords in canon — don't read
  glacial-looking coastal notches as fjords."* Superseded by **R13** (two LP
  fjords opened) and **R31** (LP's full northern-coast fjordland), both
  realized in the partition. `guidelines/L2` will be corrected.
- **D3. Radius.** `cearoi_metric_v1.py` carries `RADIUS_KM = 10509.0`;
  `canon_final/01` states **10,512 km**. A 3 km / 0.03% difference with no
  physical consequence at any grid in use. Recorded, not acted on.

---

## Evidence index

| Artifact | What it holds |
|---|---|
| `rf1/stage_a_measurements_20260921_v3.json` | arc geometry, world-only reconciliation, area budget, realized ceiling. Producer `c1_stage_a_measurements_v3.py`. v1/v2 preserved (v2 joined ledger entries on a rounded lat/lon key, which mis-matched W-ISL-02/03; v3 joins by great-circle proximity — 4/4 matched, 0 unmatched) |
| `rf1/farhold_track_20260921_v3.json` | Farhold limb fit, member table, off-track rejections, the LP-ISL-097 flag. Producer `c1_farhold_track_v3.py`. v1/v2 preserved (v1 mis-joined the W-ISL ids and selected the limb by a distance-blind bearing window; v2 fixed both but labelled the 1-member side as the trailing limb; v3 names the principal limb by member count) |
| `rf1/l2_marine_registry_v1.json` | the authored stage-A anchors this dossier works from |
| `rf1/world_stitch_20260921_v1/` | the measured build (481×1024, 159,547 land cells) |
| `rf1/c1/refit_drymatched_20260918/world_only_inventory.json` | the 2026-09-18 standalone/fringe diagnostic behind C3 |
| `Review/overlays and ai output/stage_a_locator_plate_v4.png` | **the review plate for this batch** — authored arcs (Fain's trend line drawn, Deep Channel deliberately unlined), the Farhold track and its off-track rejections, the LP-ISL-097 flag, all six world-only bodies with the two unledgered ones ringed, and a **×6 Farhold inset** with numbered callouts. Producer `c1_stage_a_plate_v4.py`; v1–v3 preserved as the layout record (v1 clipped labels off the canvas and knotted the Farhold cluster; v2 added the inset but ran its title over the map and its key off the bottom; v3 under-reserved the key height) |

**Build integrity, verified at the top of S9:** freeze v7 re-hashed **200/200
files clean** across all twelve groups, and the districts loader passes **8/8
fixtures** with all four refusal paths still firing.

---

## What unblocks what

| Answer | Unblocks |
|---|---|
| **ADQ-20** (CB-01 character) + **ADQ-21** (arc set) | trench siting → annex stage B structural bed |
| **ADQ-23** (depth + area budget) | annex **gate 2**, which cannot be written without a target |
| **ADQ-26** (PASS-NORTH datum) | the northern face contracts the L4 coarse solver consumes |
| **ADQ-22** (Farhold) + **ADQ-24** (the two islands) | island roots and the hotspot swell in stage B; gazetteer round 2 |
| **ADQ-25** (Titha layout, R15-5) | Titha's own bed and flanks |

**L4+ climate does not wait on any of these.** Per handoff §2.3 a first pass
is independent of bathymetry detail: it consumes the stitched elevation and
the passage **face contracts**, of which PASS-MINITH is already authored and
proven (`p1_minith_v2`). That track can run in parallel.
