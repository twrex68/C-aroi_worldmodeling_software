import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f70 = """**F70 — The islands remeasured and the rolled sheets checked against the 1,100 m sea-cliff limit (2026-10-01; R107-7,
R107-13).**
- *Producers:* `c1_island_areas_v2` (patcher `_s12_patchers/make_island_areas_v2.py`, sha256 4c57020a…a28c; v1 4d15539d…bfef
  never produced a generation — its one tracked attempt stopped on Polnaria's ledger rows without a longitude, the empty
  folder moved to `archive_s12_20260925/partials/island_areas_20261001_v1__failed_attempt_rc1_empty`) →
  **`rf1/island_areas_20261001_v2`** (`island_areas.json`, the author table `ISLAND_AREAS.md`); `c1_sea_cliff_check_v1` →
  **`rf1/sea_cliff_check_20261001_v1`**.
- *Islands:* **986 islands on the eleven sheets, 22,146,820 km² (8,550,935 sq mi)**; every one of the 458 gazetteer islands
  found its body one-to-one (score = distance + 30 km × |ln(area ratio)|; Polnaria's eight by latitude and pixel count), and
  the new areas sit within **−1.4 / +0.1 / +1.5%** (p10 / p50 / p90) of the gazetteer's S9 figures — none more than 10% off;
  the matched total −0.31%. The named groups: Eversummser Islands 84 islands 1,006,727 sq mi (the gazetteer's spelling; the
  author wrote "Eversummer"), Solis 18 / 958,461, Isles of Fain 16 / 328,373, Kyvan 28 / 275,771; Farhold (world-only) pending
  Stage H. The final surfaces keep the coast: no coastal land cell at or below 0 m except 10 on Ela Tarëm and 63 on LP
  (recorded).
- *The island inventory's figures were wrong on the rotated sheets* (**D35**): `c1_island_inventory_v2` took each row's cell
  area at the sheet's centre column; on six sheets a row crosses latitudes — the islands' areas were off by a median −22%
  (Kal Torith), −21% (Sironia), +18% (Maris), +12% (Kethara), −4% (Karas Guran), +0.3% (Alturasia), up to ±44% per island, and
  the mainlands by +8.1% (Sironia), +4.1% (Karas Guran), −1.4 / −1.3 / −1.1% (Maris, Kal Torith, Kethara). Three islands sat
  in the wrong size bin of the island contract (R100-3): **KARAS_GURAN-ISL-017 built as "large" (20,266 km² by the
  inventory; 12,948 km² measured — "medium", plateau class 1,200 m not 2,000 m)**, KETHARA-ISL-040 "medium" (2,176 → 1,968
  km²: "small"), KAL_TORITH-ISL-019 "islet" (91 → 109 km²: "small", above the 100 km² eligibility — left untreated). Its
  NAMES joined each body to the nearest gazetteer island, so specks carried real islands' ids (rows renamed: Kethara 76,
  Ela Tarëm 40, Kal Torith 28, Maris 14 …); the ten authored exceptions all sat on the right bodies (checked), so no
  exception was misapplied. Recorded under R104-5, not fixed (the three islands' rebuild is a Stage C + D refit of two
  sheets' island tiles — the author's word).
- *The canon land figure (§3b):* the eleven sheets' land by the native per-cell measure = mainlands 368,670,899 + islands
  22,146,820 = 390,817,719 km² = **150.90 M sq mi** (R44: 154.27 M sq mi from the 65 km stitch's area-preserving rule); with the
  Farhold islands by the art (2,457,109 km² = 0.95 M sq mi, before Stage H) **≈ 151.84 M sq mi = 28.3% of the planet** (R44:
  155.13 = 28.9%; the original canon 28.5%). A drift of −2.1% in land, toward canon's original figure: **ADQ-152**.
- *The sea-cliff limit (R107-7):* coastal land cells standing more than 1,100 m above the water beside them (a one-cell drop;
  mean slope over the cell in brackets): Ela Tarëm **5.35% of its sea coast (5,209 km; max 2,791 m; 46°)**, LP 2.78% (10,525 km;
  2,380 m; 36°) and **9.28% of its fjord sides (717 km; 2,287 m)**, Kethara 2.81% (5,759 km; 3,353 m; 40°), Arisca-Ulthwain
  1.40% (2,483 km; 2,785 m; 37°), Karas Guran 0.80% (1,085 km; 3,051 m; 45°) and **3.20% of its lake shores (661 km; 3,820 m;
  43°)**, Kal Torith 0.77% (316 km; 1,859 m; 66°), Alturasia 0.20% (204 km), Kal Ushar 0.12%, Maris 0.12% (21 km; 78°);
  Polnaria and Sironia none. Mostly ranges, plateau edges and fjord walls meeting the water at the cell scale. Recorded,
  not fixed (R104-5): **ADQ-151**.

"""
edits.append((A, "\n## 5. Successes", "\n" + f70 + "## 5. Successes"))
d35 = """- **D35 — the island inventory's areas and names (found 2026-10-01, audit F70).** `c1_island_inventory_v2` measured areas
  with each row's cell area at the sheet's centre column (wrong where a row crosses latitudes: six rotated sheets, up to
  ±44% per island) and joined bodies to the nearest gazetteer island (specks took real islands' ids). Three islands sat in the
  wrong contract size bin (KARAS_GURAN-ISL-017 built "large" instead of "medium"; KETHARA-ISL-040 "medium" instead of
  "small"; KAL_TORITH-ISL-019 left an islet at 109 km²). The authored exceptions were unaffected. **The corrected figures:
  `rf1/island_areas_20261001_v2`. The rebuild of the three islands is open (R104-5; the author's word).**

"""
edits.append((A, "\n## 7. Data and intermediates", "\n" + d35 + "## 7. Data and intermediates"))
Q = "AUTHOR_DECISION_QUEUE.md"
anchor = "### S12, batch 23 — **ANSWERED 2026-10-01"
batch = """### S12, batch 24 (2026-10-01, after R107: the 1,100 m sea-cliff limit on the rolled sheets, and the remeasured land): audit F70; tables `v3_new_world/modeling/intermediates/rf1/island_areas_20261001_v2/ISLAND_AREAS.md`, `rf1/sea_cliff_check_20261001_v1/sea_cliff_check.json`.

| ID | question | options (recommended first) | doc |
|---|---|---|---|
| ADQ-151 | **The rolled sheets exceed your 1,100 m sea-cliff limit in places.** At the model's cell (0.25–1.8 km), a coast cell stands more than 1,100 m above the water beside it on 9 of 11 sheets: Ela Tarëm 5.4% of its sea coast (5,209 km, drops to 2,791 m), LP 2.8% + 9.3% of its fjord sides, Kethara 2.8%, Arisca-Ulthwain 1.4%, Karas Guran 0.8% + 3.2% of its lake shores (to 3,820 m), Kal Torith 0.8%, Alturasia, Kal Ushar, Maris ~0.1–0.2%; Polnaria and Sironia none. Mostly mountain ranges, plateau edges and fjord walls meeting the water; mean slopes over the cell 36–48° on the coarse sheets, 66–78° on the fine ones. | (a) **apply the limit as crumbling**: a post-model coastal pass where the drop exceeds 1,100 m lowers the shore cell to ≤ 1,100 m and lays a talus slope (~35–38°, the angle of repose) back to the original ground; then integrity → plates on the nine sheets (minutes per sheet; the rolled sets stay as the record) — *recommended*; (b) the limit is for near-vertical faces only: leave steep flanks at the cell scale; (c) apply it only where the cell's mean slope exceeds an angle you name, or only to sea coasts (not fjord sides or lake shores) | F70 |
| ADQ-152 | **The remeasured land.** By the native per-cell measure the eleven sheets hold 150.90 M sq mi of land (the 986 islands 8.55 M of it); with the Farhold islands from the art ≈ 151.84 M sq mi = **28.3% of the planet** (R44's figure from the 65 km stitch: 155.13 M = 28.9%; the original canon 28.5%). Every named island is within ±1.5% of its gazetteer figure; the island inventory's figures (and three islands' contract size bins) were wrong on six rotated sheets (D35). | (a) adopt the native measure as the canon land figures (per continent, per island, and the total, updated again when Stage H measures the Farhold islands) — *recommended*; (b) keep R44's figures until the stitch v2 re-measures the world | F70 |
| ADQ-153 | **The gazetteer group is spelled "Eversummser Islands"** (84 islands, 1.0 M sq mi); you wrote "Eversummer". | (a) correct it to **Eversummer Islands** — *recommended*; (b) the spelling stands | F70 |
| ADQ-154 | **Three islands were built in the wrong size class** (D35): KARAS_GURAN-ISL-017 as "large" (2,000 m plateau class; it is 12,948 km² — "medium", 1,200 m), KETHARA-ISL-040 as "medium" (it is "small"), KAL_TORITH-ISL-019 left as an islet (109 km² — "small", eligible). | (a) leave them as rolled (recorded) — *recommended under "no more corrections"*; (b) rebuild the three islands (a Stage C + D refit of their tiles on Karas Guran, Kethara and Kal Torith, then the later stages; a few hours) | F70, D35 |

"""
edits.append((Q, anchor, batch + anchor))
GZ = "AUTHOR_GAZETTEER_TABLES.md"
gz_old = "## World frame — NAMED (R16-4/R16-5, from the author's annotated map)"
gz_new = ("## Island areas REMEASURED (2026-10-01, R107-13)\n\n"
"Every island on the eleven sheets was remeasured on the rolled surfaces (the Stage G feathered coasts, each cell's own\n"
"spherical area): **`v3_new_world/modeling/intermediates/rf1/island_areas_20261001_v2/ISLAND_AREAS.md`** (986 islands,\n"
"8,550,935 sq mi; every named island within ±1.5% of the rough figure in the tables below, which stay as they were). The\n"
"six Farhold world islands are measured on their Stage H sheets. The group \"Eversummser Islands\" below is ADQ-153.\n\n"
+ gz_old)
edits.append((GZ, gz_old, gz_new))
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = ("     **1 Oct, R107 (`AUTHOR_RULINGS_2026-10-01_R107.md`): batch 23 answered except ADQ-148 (frames: the author asked for the pros and\n")
h_new = ("     **1 Oct, later: ADQ-148 ANSWERED — the GROUP FRAME (R107-10). The islands remeasured (`rf1/island_areas_20261001_v2`, F70; D35: the\n"
"     inventory's areas were wrong on six rotated sheets) and the 1,100 m check (`rf1/sea_cliff_check_20261001_v1`: 9 of 11 sheets\n"
"     exceed it at the cell scale) → batch 24, ADQ-151…154. Agent K builds the frame-agnostic Stage H parts on the group frame.**\n" + h_old)
edits.append((Hf, h_old, h_new))
R = "AUTHOR_RULINGS_2026-10-01_R107.md"
r_old = """## R107-10 — the frames (ADQ-148): **OPEN — the author asked for the advantages and disadvantages**
> *"advantages and disadvantages?"*

The comparison was given in the session reply of 2026-10-01 (the integrator still recommends the group frame). Both
options use the same adapter and outline producer, which are built now; the sheet runs wait for the answer."""
r_new = """## R107-10 — the frames (ADQ-148): **ONE GROUP FRAME**
> *"advantages and disadvantages?"* — then, after the comparison: *"lets use a group frame"*

(b): one Farhold group frame, about 3,200 × 2,224 cells at 1.0 km/px (local equirectangular). It gives one chain, no
overlapping frames, and one continuous sea floor between the islands. Per-body ids, plates and tables are kept, and Stage D
still tiles each island separately."""
edits.append((R, r_old, r_new))
edits.append((R, "## What stays open\n- ADQ-148 (frames).\n", "## What stays open\n"))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "and the rolled sheets checked against the cliff limit (`rf1/sea_cliff_check_20261001_v1`).**"
m_new = (m_old + " **ADQ-148 answered: the group frame. F70: 986 islands, 8.55 M sq mi, every named island within ±1.5% of the gazetteer; the "
"inventory's areas were wrong on six rotated sheets (D35); land ≈ 28.3% of the planet (R44: 28.9%); 9 of 11 sheets exceed the "
"1,100 m sea-cliff limit at the cell scale — batch 24 (ADQ-151…154).**")
edits.append((M, m_old, m_new))
G = "AGENTS.md"
g_old = "     (`c1_island_areas_v1`).**"
g_new = ("     (`c1_island_areas_v2` → `rf1/island_areas_20261001_v2`, audit F70, D35).** **ADQ-148 answered: ONE GROUP FRAME. Batch 24\n"
"     (ADQ-151…154: the 1,100 m limit on the rolled sheets, the remeasured land 28.3%, the \"Eversummser\" spelling, three islands in\n"
"     the wrong contract size class) awaits the author.**")
edits.append((G, g_old, g_new))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor not unique in {f}: {old[:60]!r}"
    texts[f] = t.replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
