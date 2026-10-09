import io, os, json
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
L = json.load(open("v3_new_world/modeling/intermediates/rf1/land_area_canon_20261001_v1/land_area_canon.json", encoding="utf-8"))
S, P = L["summary"], L["per_sheet"]
R44 = {"lp": 35.05, "arisca_ulthwain": 22.24, "karas_guran": 20.96, "ela_tarem": 19.14, "alturasia": 16.97, "kethara": 13.01,
       "kal_ushar": 7.31, "kal_torith": 3.44, "sironia": 1.70, "maris": 1.66, "polnaria": 4.33}
NAME = {"lp": "Lishan & Palantine", "arisca_ulthwain": "Ulthwain + Arisca", "karas_guran": "Karas Guran", "ela_tarem": "Ela Tarëm",
        "alturasia": "Alturëasia", "kethara": "Kethara", "kal_ushar": "Kal Ushar", "kal_torith": "Kal Torith", "sironia": "Sironia",
        "maris": "Maris", "polnaria": "Polnaria (S polar, ice cap)"}
rows = []
for k in R44:
    v = P[k]["continent_incl_lakes_Msqmi"]
    rows.append(f"| **{NAME[k]}** | **{v:.3f}** | {R44[k]:.2f} | {100 * (v / R44[k] - 1):+.2f}% | {P[k]['lake_Msqmi']:.3f} | {P[k]['sea_islands_incl_lakes_Msqmi']:.3f} |")
cont10 = sum(P[k]["continent_incl_lakes_Msqmi"] for k in R44 if k != "polnaria")
isl10 = sum(P[k]["sea_islands_incl_lakes_Msqmi"] for k in R44 if k != "polnaria")
pol = P["polnaria"]["land_incl_lakes_Msqmi"]
wi = S["world_islands_Msqmi"]
total = S["LAND_CANON_Msqmi"]; share = S["LAND_CANON_share_pct"]
lakes = S["sheets_lakes_Msqmi"]
print(f"check: {cont10:.3f} + {isl10:.3f} + {pol:.3f} + {wi:.3f} = {cont10 + isl10 + pol + wi:.3f} vs {total}")
tbl = ("| continent | M sq mi (incl. its lakes) | R44 | change | of which lakes | its sea islands |\n|---|---:|---:|---:|---:|---:|\n" + "\n".join(rows))
edits = []
# --- the ruling file
R108 = f"""# Author rulings R108 (2026-10-01): batch 24 — the sea-cliff limit on the rolled sheets, the remeasured land, the Eversummer spelling, the three islands

Recorded by the integrator (S12, Opus). Chain: … R106 → R107 → **R108**. Source: the author's reply in session 2026-10-01,
quoted verbatim per item, on batch 24 (`AUTHOR_DECISION_QUEUE.md`; audit F70). *(impl)* marks the integrator's
implementation of the author's words.

## R108-1 — the 1,100 m sea-cliff limit on the rolled sheets (ADQ-151): **applied as collapse**
> *"agreed with limit collapse"*

(a): where a water-facing drop exceeds 1,100 m (R107-7), the rock fails.
*(impl)* A post-model coastal pass (`l3_sea_cliff_collapse_v1`, in build) runs after Stage F. It lowers the shore cell to
no more than 1,100 m above the water and lays a talus slope at the angle of repose (35°; Earth scree runs 34–37°) back to
the original ground. It only ever lowers, and leaves water bit-exact.

It is applied to sea coasts, fjord sides AND lake shores. The author's rule names sea cliffs, but the limit is the rock's
strength, and the measure and the recommendation covered all three — flagged in the reply.

Then integrity → QA → plates → review → hill cap rerun on the nine sheets that exceed the limit. The rolled sets stay as
the record; Sironia and Polnaria are unchanged. On Karas Guran, Kethara and Kal Torith the collapse rides with R108-4's
island rebuild in one refit.

## R108-2 — the remeasured land (ADQ-152): **the native measure is canon**
> *"agreed"*

(a). **CORRECTION, recorded:** the figure shown with the question (≈ 151.84 M sq mi = 28.3%) counted DRY land only.
Canon counts inland lakes as land (R44's convention, measured on the world grid). On that convention the native per-cell
measure (`rf1/land_area_canon_20261001_v1`, `c1_land_area_canon_v1`) gives **{total:.2f} M sq mi = {share:.2f}% of the
planet**, against R44's 155.13 = 28.9% (+{100 * (total / 155.13 - 1):.2f}%).

Every continent is within ±0.35% of R44, and the lakes come to {lakes:.2f} M sq mi (canon 2.62). The Farhold world
islands are {wi:.3f} M sq mi (R44 0.86), from the Stage H feathered outlines (R107-13); they are re-measured when their
sheets are built. `canon_final/02_geology_and_tectonics_REFRESHER.md` is updated (the R108 table; R44's kept beside it).

## R108-3 — the group's name (ADQ-153): **Eversummer Islands**
> *"Eversummer is correct"*

The gazetteer group "Eversummser Islands" becomes **Eversummer Islands**: 84 islands (44 Arisca-Ulthwain, 40 LP).
- Gazetteer v4 (`rf1/island_gazetteer_authored_v4.json`) carries the change, with a group history per island.
- The author tables are corrected.
- The round-1 CSV and R41 keep the original spelling as history.

## R108-4 — the three islands in the wrong size class (ADQ-154): **rebuild them**
> *"rebuild, Islands should be cheap in time/comput"*

(b): the three islands are rebuilt.
- KARAS_GURAN-ISL-017: 12,948 km², "medium", the 1,200 m plateau class.
- KETHARA-ISL-040: 1,968 km², "small".
- KAL_TORITH-ISL-019: 109 km², "small", eligible.

*(impl)* Steps, one refit per sheet together with R108-1:
1. The inventory is corrected for these three; every other island's treatment is frozen.
2. Stage C runs on the three sheets.
3. Stage D re-runs only the islands' tiles; the rest resume from the archive.
4. Then seam grade → E → F → collapse → integrity → QA → plates.
"""
wr("AUTHOR_RULINGS_2026-10-01_R108.md", R108)
# --- canon
C = "canon_final/02_geology_and_tectonics_REFRESHER.md"
edits.append((C, "- **Land 155.13 M sq mi = 28.9%** (2.65× Earth)",
              f"- **Land {total:.2f} M sq mi = {share:.2f}%** — **R108-2 (2026-10-01): the native per-cell measure of the S12 build** "
              f"(`rf1/land_area_canon_20261001_v1`; inland lakes counted as land, as R44 did; lakes {lakes:.2f} M sq mi) — "
              f"+{100 * (total / 155.13 - 1):.2f}% on R44, which it supersedes. *R44's line follows:*\n"
              "- **Land 155.13 M sq mi = 28.9%** (2.65× Earth)"))
edits.append((C, "## Named terrestrial continents — MEASURED (R44-4, 2026-09-21)",
              "## Named terrestrial continents — MEASURED (R108-2, 2026-10-01, native per-cell)\n\n"
              "The S12 build's partitions (the Stage G feathered coasts), every cell's own spherical area; a continent includes its "
              "inland lakes (R44's convention). `v3_new_world/modeling/intermediates/rf1/land_area_canon_20261001_v1/land_area_canon.json`; "
              "per island: `rf1/island_areas_20261001_v2/ISLAND_AREAS.md`.\n\n" + tbl + "\n\n"
              f"**Continents (ten) {cont10:.3f}** + their sea islands **{isl10:.3f}** + Polnaria **{pol:.3f}** + the Farhold world islands "
              f"**{wi:.3f}** (Stage H outlines) = **{total:.2f} M sq mi = {share:.2f}%** (R44: 141.48 + 8.46 + 4.33 + 0.86 = 155.13). "
              f"Lakes {lakes:.2f} M sq mi (the canon's 2.62 below predates the S12 lake lobes and feather).\n\n"
              "## Named terrestrial continents — MEASURED (R44-4, 2026-09-21) — superseded by R108-2 (every figure within ±0.35%)"))
edits.append((C, "1.10× peak ceiling; steeper slopes, taller cliffs, standing canyon walls, sharper fjords",
              "**Sea cliffs stand at most 1,100 m before the rock crumbles (R107-7, 2026-10-01 — a world constant; higher drops "
              "collapse to the limit with a talus slope behind, R108-1).** 1.10× peak ceiling; steeper slopes, taller cliffs, standing "
              "canyon walls, sharper fjords"))
edits.append((C, "0b. **Updated 2026-09-21 by R44**",
              f"0c. **Updated 2026-10-01 by R108 / R107** (author-confirmed): land {total:.2f} M sq mi = {share:.2f}% by the native per-cell "
              "measure (R108-2); the per-continent table above; the illiriac sea-cliff limit 1,100 m (R107-7). Lakes now measure "
              f"{lakes:.2f} M sq mi against the canon's 2.62 (+{100 * (lakes / 2.62 - 1):.0f}%) — a §3b item, the lake figure to be "
              "re-derived with the relief figures at the stitch.\n"
              "0b. **Updated 2026-09-21 by R44**"))
# --- queue
Q = "AUTHOR_DECISION_QUEUE.md"
q_old = "### S12, batch 24 (2026-10-01, after R107: the 1,100 m sea-cliff limit on the rolled sheets, and the remeasured land):"
q_new = ("### S12, batch 25 (2026-10-01, Stage H v2: the group frame built, the coast completions, the reefs): plates "
"`Review/overlays and ai output/S12_world_islands_H/*_v2.png`; dossier `CEAROI_S12_STAGE_H_PROPOSAL_2026-10-01.md` (section v2; Agent K).\n\n"
"| ID | question | options (recommended first) | doc |\n|---|---|---|---|\n"
"| ADQ-155 | **Titha's \"V inlet\" is enclosed water** (3,085 km² at 3.02°S 13.53°E): in the art its mouth is crossed by the strokes of two overlapping brush blobs, and it stays closed at every threshold. | (a) a sea inlet joined to the NW bay by a narrow channel — *recommended*; (b) a freshwater lake; (c) land | Stage H v2 |\n"
"| ADQ-156 | **The reef eligibility rule** (R107-12). | (a) a coast is eligible where the coldest-season sea surface is ≥ 18 °C (the reef-building coral limit, Kleypas et al. 1999) — about 43% of the ocean, to ~20–25° latitude — and no reef within 20 km × √(Q/1000) of a river mouth carrying ≥ 1,000 m³/s — *recommended*; (b) canon's reef band, annual SST 23–29 °C (23.9% of the ocean; canon quotes 17.4% from an older climate) | `stageH_reef_*_v2.png` |\n"
"| ADQ-157 | **Reef types** (by the R107-5 age order, Darwin's sequence). | (a) Titha fringing on its authored NW bay only (782 km); W-ISL-06 fringing; W-ISL-02 and W-ISL-03/04 fringing with barrier segments; Mon Alar and the LP Farhold limb barrier reefs with lagoons; Fain fringing; Eversummer, Kyvan and Solis fringing (no age reading); no atolls on drawn land — *recommended* (eligible: Farhold 83% of its coast, Fain 99.7%, Eversummer 79%, Kyvan 47%, Solis 94%); (b) also barrier reefs on the continental-shelf chains; (c) add atolls / guyots between the drawn Farhold islands (invented features) | `stageH_reef_*_v2.png` |\n"
"| ADQ-158 | **The two completed coasts** (R107-2). Both came out bulging outward only: W-ISL-02 by 56 km (17% of its 325 km edge, +4.2% area), W-ISL-06 by 45 km (18% of 249 km, +11.9%, with a bay). | (a) accept — *recommended*; (b) reseed with inward bays as well; (c) a shape you describe | `stageH_W-ISL-0{2,6}_completion_v2.png` |\n\n"
"### S12, batch 24 — **ANSWERED 2026-10-01: `AUTHOR_RULINGS_2026-10-01_R108.md`** (151 collapse; 152 the native measure is canon — "
f"CORRECTED: lakes count as land, so {total:.2f} M sq mi = {share:.2f}%, not the 28.3% shown; 153 Eversummer; 154 rebuild the three islands). The original batch:\n"
+ q_old)
edits.append((Q, q_old, q_new))
# --- gazetteer tables
GZ = "AUTHOR_GAZETTEER_TABLES.md"
t = rd(GZ)
n_ev = t.count("| Eversummser Islands |")
t = t.replace("| Eversummser Islands |", "| Eversummer Islands |")
t = t.replace("The group \"Eversummser Islands\" below is ADQ-153.", "The group \"Eversummer Islands\" (spelled \"Eversummser\" until R108-3) is gazetteer v4.")
wr(GZ, t); print("gazetteer tables: rows renamed", n_ev, "remaining 'Eversummser':", t.count("Eversummser"))
# --- audit
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f71 = f"""**F71 — R108 (batch 24 answered) and Stage H v2 (2026-10-01).**
- *R108:* the 1,100 m limit applied as collapse (a post-model coastal pass after Stage F, talus at 35°, every water-facing
  cliff; nine sheets); the native measure adopted as canon; "Eversummer Islands" (gazetteer v4); the three mis-classed
  islands rebuilt (with the collapse, one refit each of Karas Guran, Kethara, Kal Torith).
- **A correction to F70:** the "≈ 151.84 M sq mi = 28.3%" put to the author counted dry land only. Canon counts inland
  lakes as land (R44's convention). `c1_land_area_canon_v1` → `rf1/land_area_canon_20261001_v1` measures it that way
  (continent = the largest (land | lake | channel) component): **{total:.2f} M sq mi = {share:.2f}%** (R44 155.13 = 28.9%,
  +{100 * (total / 155.13 - 1):.2f}%). Continents: every one within ±0.35% of R44 (ten 141.57 vs 141.48; Polnaria 4.318 vs 4.33).
  Sea islands of the ten sheets 8.464 (R44 8.46); lakes {lakes:.2f} M sq mi (canon 2.62); the Farhold islands {wi:.3f}
  (R44 0.86). The canon refresher carries the R108 table. Lesson: state the convention beside every area total.
- *Stage H v2 (Agent K; dossier §v2; plates `S12_world_islands_H/*_v2.png`):*
  - **Group frame `farhold_group`, 3,296 × 2,304 = 7.59 M cells** at 1.0 km/px, local equirectangular (φc −2.864°; lat
    6.09…−11.87, lon 6.02…18.60°E; E-W step 0.980–0.996 km). It grew from v1's 3,200 × 2,224 to hold the ±30% completion
    envelopes plus a 100 km margin.
  - The adapter **`cearoi_s12_sheet_geom_v2`** (`LatLonSheet` from a frame record). On the eleven sheets every method is
    byte-identical to v1; on six frames latitude is within 2e-14° and cell area within 3.8e-10 of the exact spherical cell.
  - **`l3_world_island_outline_v1`** builds the outlines from the art's landness at 1 km:
    - Titha's north lobe joined (15 seam pixels repaired); W-ISL-03 one island (the neck 112 km).
    - The Stage G feather at R86-1's 2× through the production core, seeded per island, areas held to 5 km².
    - Coasts +11–16% longer. Per-body and group frames agree to IoU 0.970–0.987 after the feather.
  - **The completions (R107-2):**
    - W-ISL-02: 56 km outward (17.3% of L = 324.8 km), +13,274 km² (+4.15%).
    - W-ISL-06: 45 km outward (18.0% of 249.4 km), +7,893 km² (+11.87%), 23,905 km² inside the LP footprint (R5-4 at
      the stitch).
  - **The world islands' areas** (feathered, 1 km):
    - Titha 1,041,271 km² (402,037 sq mi);
    - Mon Alar 869,350;
    - W-ISL-02 333,349;
    - W-ISL-03/04 119,830;
    - W-ISL-06 74,398;
    - total 2,438,198 km² (941,393 sq mi). R45's 64 km figures were 6–38% low.
  - **The reef proposal:** SST from the pass-2 coupled ocean (`l4_ocean_ebm_couple_20260922_v3_p2c`); rule A, the
    coldest-season SST ≥ 18 °C (Kleypas 1999), plus a river-mouth exclusion. Types by Darwin's sequence. Eligible coast:
    Farhold 83%, Fain 99.7%, Eversummer 79%, Kyvan 47%, Solis 94%.
  - **New finding:** Titha's "V inlet" (3,085 km²) is enclosed water.
  - **Limits:** the feather's local weight is below 0.5 on 52% of the island shore (thin-feature / topology holds at
    1 km/px; Maris 0.53, LP 0.19). The fix is an 8 km octave floor or core v4's neck-only holds; not run. The cliff arcs
    are not yet re-placed on the feathered coast.
  - Batch 25 = ADQ-155…158.

"""
edits.append((A, "\n## 5. Successes", "\n" + f71 + "## 5. Successes"))
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     **1 Oct, later: ADQ-148 ANSWERED — the GROUP FRAME (R107-10)."
h_new = ("     **1 Oct, evening: R108 (`AUTHOR_RULINGS_2026-10-01_R108.md`): the cliff COLLAPSE on nine sheets; canon land "
f"{total:.2f} M sq mi = {share:.2f}% (lakes counted, as R44 — F70's 28.3% was dry land only); Eversummer (gazetteer v4); the three islands rebuilt. "
"Stage H v2 in (F71; the group frame 3,296 × 2,304; the adapter v2; the outline producer; the completions; the reefs; the world-island "
"areas 941,393 sq mi) → batch 25 (ADQ-155…158). Agents L (the collapse producer) and M (the three-island rebuild) build; chain v5 follows.**\n"
+ h_old)
edits.append((Hf, h_old, h_new))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "1,100 m sea-cliff limit at the cell scale — batch 24 (ADQ-151…154).**"
m_new = (m_old + f" **R108: batch 24 answered — collapse; canon land {total:.2f} M sq mi = {share:.2f}% (lakes included; F70's 28.3% was dry "
"land only); Eversummer; the three islands rebuilt. Stage H v2 in (F71) — batch 25 (ADQ-155…158).**")
edits.append((M, m_old, m_new))
G = "AGENTS.md"
g_old = "     the wrong contract size class) awaits the author.**"
g_new = (g_old + f" **R108 (`AUTHOR_RULINGS_2026-10-01_R108.md`): collapse at 1,100 m on nine sheets; canon land {total:.2f} M sq mi = {share:.2f}%\n"
"     (lakes counted); Eversummer Islands (gazetteer v4); the three islands rebuilt. Stage H v2 (F71) → batch 25 (ADQ-155…158).**")
edits.append((G, g_old, g_new))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor not unique in {f}: {old[:60]!r}"
    texts[f] = t.replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
mt = rd(M); print("manifest Eversummser:", mt.count("Eversummser"))
