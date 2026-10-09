# Cëaroi — Handoff (2026-09-13, session 2 end)

**Supersedes** `modeling/HANDOFF.md` (2026-09-13 pt 1). Fresh session should read this first, then `modeling/derivations/SESSION_LESSONS_2026-09-13_v2.md`, then `modeling/NEXT_SESSION_PROMPT.md`, then follow that prompt.

---

## 1. Where things stand at end of session 2

This session did NOT touch the physical pipeline (L4–L9 are unchanged from v12 canon per session 1's handoff). The entire session was spent on **geographic-mask surgery** — updating `g9_land` to match new reference-art canon, moving polar continents to accommodate the new coastlines, and beginning (but NOT finishing) the topography/ocean-floor update task.

### 1.1 Current canonical mask files

The current working mask is `g9_land_v10.npy`. Prior versions are backed up.

| File | State | Content |
|---|---|---|
| `reference/data-archive/v12/g9_land_v3fix9.npy` | prior canon (v12 pipeline built on this) | Original extraction, unmodified this session |
| `reference/data-archive/v12/g9_elev_v3fix9.npy` | prior canon | Elevation in feet, NOT yet updated for v10 mask |
| `reference/data-archive/v12/g9_land_v7.npy` | superseded interim | Had L/P fix + S/M shift + blob 7/12 relocation |
| `reference/data-archive/v12/g9_land_v9.npy` | superseded interim | v7 + Maris additional 200 mi east + Drake's Passage island profiles |
| `reference/data-archive/v12/g9_land_v10.npy` | **CURRENT** | v9 + Ulthwain/Alturasia coastal detail from southern ref art |
| `reference/data-archive/v12/labels_v10.npz` | **CURRENT** | Connected-components labeling of v10 (compressed int16) |
| `reference/data-archive/v12/_pre-rerun/g9_land_v3fix9_pre-lp-and-moves.npy` | backup | Copy of v3fix9 before any session-2 work |

**Total land cells trajectory**: 4,029,246 (v3fix9) → 4,325,879 (v7) → 4,339,747 (v9) → 4,368,900 (v10). Net +8.4%. Concentrated in L/P northern fjords, Ulthwain coastal detail expansion, and Drake's Passage island profile detail.

### 1.2 Continent inventory in v10 (front-half positions)

| Continent | v10 blob ID | Cells | Lat range | Lon range | Notes |
|---|---|---|---|---|---|
| L/P (Lishan+Palantine merged) | 11 | 759,957 | −17.7 to +67.2°N | 2.0 to 86.9°E | One landmass. Fjord network to lat 67°N. Isthmus at −8.5°N/38.5°E preserved. |
| Karas Guran | 140 | 443,455 | −42.5 to +34.6°N | (far-side ~lon 250–320°E) | Untouched this session. |
| Kethara | 111 | 339,964 | −13.7 to +42.7°N | (far-side ~lon 170–225°E) | Untouched this session. |
| Kal Ushar | 89 | 124,271 | +18.6 to +47.2°N | 108 to 153°E | Untouched this session. |
| Ela Tarem | 197 | 218,885 | −36.2 to +24.9°N | (~lon 320–360°E) | Untouched this session. |
| Alturasia | 227 | 181,870 | −42.5 to +7.5°N | 100 to 153°E | Coastal detail updated from southern ref art in v10. |
| Ulthwain | 344 | 400,364 | −53.5 to −8.6°N | 1.4 to 86.3°E | Coastal detail expanded significantly in v10 (was 331K → 400K). Northernmost peninsula tip still at lat −8.6°N. |
| Polnaria | 454 | 1,397,935 | −89.9 to −62.8°N | all lon | Untouched this session. |
| Kal Torith | 4 | 79,845 | +46.8 to +72.4°N | (far-side ~lon 195–225°E) | Untouched this session. |
| Sironia (id 4 shifted) | 1 | 31,873 | +75.8 to +87.2°N | (wraps ~lon 330–20°E) | Shifted NW by (−150, −150) cells ≈ 10.3° each direction. |
| Sironia (id 1 shifted) | (separate part) | (part of Sironia) | (arctic) | (wraps) | Same shift as id 4. |
| Maris | 5 | 84,015 | +49.3 to +71.6°N | 82 to 124°E | Shifted NE by (−30, +102) cells ≈ 2.1° N + 7.0° E. |
| Blob 7 relocated | (small) | 2,892 | ~+79 to +84°N | ~340 to 350°E | Arctic island moved into the sea between shifted Sironia parts. Shift (−196, −91). |
| Blob 12 relocated | (small) | 508 | ~+53°N | ~119°E | Moved 30 mi east of Maris's east coast. Shift (0, +111). |

---

## 2. Known issues at end of session 2 (must fix in next session)

**These are the USER's flagged issues** as of session end. Do NOT proceed to topography/ocean update until these are resolved:

1. **L/P is still colliding with Ulthwain/Arisca at the isthmus.** Per user: "positioning is still incorrect, lishan/palantine, is still colliding with ulthwain/arisca where the isthmus extends." The strait between them should exist at lat −15 to −18°N (per user's earlier canon coordinates for the strait W/E ends), but our current v10 has Ulthwain's northernmost peninsula tip at lat −8.6°N, which meets or overlaps the isthmus (L/P's southern peninsula at ~lat −8.5°N).

2. **Other incorrect placements and shapes.** Per user: "there are other incorrect placements and shapes." User did not enumerate; next session must scan all review-folder images carefully.

3. **Coasts + continent positions not yet confirmed by user.** Session 2 produced `v10_front_confirmation.png` showing the labeled front-half but did not receive confirmation because of issues 1 and 2.

4. **Carrand Sea + interior lakes not yet confirmed.** Session 2 auto-detected 15 interior water bodies inside the L/P envelope; the top 6 are labeled on the confirmation map. Total interior water is ~150,000 sq mi vs the old canon Carrand alone at 1.52 M sq mi. Likely the mountain-stamp rings around Carrand were misclassified as land by color segmentation. Need canon confirmation of Carrand's new position + size, or need finer-tuned extraction.

---

## 3. Reference images in the Review folder (user's directive)

The user listed the following images that describe canon coasts and continent relationships. Full path prefix: `C:\Users\Zakalwe\Pictures\Cëaroi\Claude output\Review\` (must be requested via `device_request_folder_access` — session 2 already had access granted).

### 3.1 Multi-continent "rough relationship" images (front half)

- **`Cëaroi front half Geo map -general continent position.png`** — L/P, Ulthwain/Arisca, Alturasia, Kal Ushar rough relationships. Does NOT show back half, Polnaria, or polar continents.
- **`Southern front continents with island chain -texture and passes grid straight circled grid.png`** — same continents, southern focus. Has the strait/isthmus circled in white.

### 3.2 Back-half images

- **`Cëaroi back side texture and passes no grid.png`** — back half no grid.
- **`Cëaroi back side- texture and passes grid.png`** — back half with grid.

### 3.3 North polar images (moved most)

- **`Cëaroi north pole geo No Grid`** (partial name; check for `.png` extension when listing).
- **`Cëaroi north pole geo`** (similar).
- Note: these are where the north polar continents (Sironia, Maris, Kal Torith) were moved most, per user, to avoid collisions and create/break currents.

### 3.4 Individual continent zoom images (precise coastlines)

Various zoom images per continent exist in the Review folder — session 2 already saw and used:
- `Lishan and Palantine expanded - multiple lakes no grid, markings.png` (L/P with lakes 1-6 red-circled, isthmus white-circled)
- `Southern front continents with island chain - texture and passes no grid.png` (southern region no grid)
- `Southern front continents with island chain -texture and passes grid.png` (southern region grid)
- Additional per-continent zooms exist for Alturëasia, Ela Tarëm, Kal Ushar. See full listing with `device_list_dir` on the Review folder.

### 3.5 THE INTERPRETATION RULE (verbatim from user)

> "images of multiple continents show rough relationship, that may not include moves based on updates we have done, ask where needed. the zoom images of a continent show its more precise coastline and geography, in some cases having significantly changed it from the larger multi-continent images shape. those changes are to be accepted and if it causes collisions with other islands, land masses, continents, etc. identify to me so we can adjust."

**Meaning:** Use multi-continent images ONLY for rough placement. Use single-continent zoom images for actual coastline shape (accepted as canon). Ask user before making placement decisions from rough images. Report collisions instead of silently resolving them.

---

## 4. Session-2 work log (what was actually done)

### 4.1 Connected-components labeling of g9_land
- Script: `/home/claude/basins/step1_label.py`
- Result: 445 components originally, 14 continent-scale (>1 M km²).
- User confirmed continent identifications: 2=Kal Torith, 6=Maris, 4+1=Sironia, 49=Kethara, 74=Karas Guran, 128=Ela Tarem, 31=Kal Ushar, 158=Alturasia, 433=Polnaria. My own guesses for 255 (Ulthwain), 30/16 (Lishan/Palantine) were also correct.

### 4.2 L/P mask fix from reference art
- Anchored via isthmus (−8.5°N, 38.5°E), west bay (~13°N, 16.75°E), east bay (~14.5°N, 66.25°E), and strait ends (W: −15°N/34°E, E: −18°N/42°E).
- Ref art projection: lat [−22.2, +68.9]°N, lon [−7.5, +107.7]°E. Note aspect-mismatch 15% suggested the ref art is NOT pure equirectangular. Linear (fx,fy)→(lat,lon) fit had <1.2° residuals at all anchors.
- Merged blob 30 (Lishan) + blob 16 (Palantine) into one blob (v10 id 11).
- Fjord network extended north to lat 67°N.
- Reference: `step8_warp_v2.py`, `step14b_split.py`.

### 4.3 Sironia and Maris relocations
- Sironia (id 4 + id 1): shifted (−150, −150) → NW 10.3° each direction.
- Maris (id 6): shifted (−30, +102) → NE 2.1° N + 7.0° E. This includes the user's requested +100 mi east (step 18) + additional +200 mi east (step 22).
- Blob 7 (Arctic island, 2,892 cells) relocated with shift (−196, −91) into the sea between shifted Sironia parts. Centroid at (78.0°N, 345.0°E).
- Blob 12 (Kal Ushar-adjacent island, 508 cells) relocated with shift (0, +111) to sit 30 mi east of Maris's east coast at ~53.5°N.
- Reference: `step17_place_islands.py`, `step18_task1_and_survey.py`.

### 4.4 Drake's Passage island profiles
- Confirmed g9 v8 had circular/oval island shapes (circularity 0.17–0.30 for small islands).
- Replaced with proper irregular profiles from the southern reference art within lat [−45, −66]°N, lon [15, 75]°E.
- Preserved Ulthwain (id 255) and Polnaria (id 433) via 5-cell moat.
- Reference: `step21_v9_final.py`.

### 4.5 Ulthwain/Alturasia coastal detail
- Applied southern reference art within lat ≤ −12°N, minus moat around L/P + Polnaria + Kal_Ushar + Kethara.
- Ulthwain grew from ~331K to 400K cells (+21%).
- Alturasia coastal detail updated.
- Reference: `step22_ulthwain_detail.py`.

### 4.6 Topography/ocean-floor update: SURVEYED ONLY, NOT DONE
- Read `layers/CEAROI_L3_TOPOGRAPHY.md` (rev 6), `layers/CEAROI_L4_OCEAN_CURRENTS.md` (rev 1), `modeling/notes/L4_ATTEMPTS.md`, `l4_validation.txt`, `canon_final/03_oceans_winds_currents_NARRATIVE.md`.
- Found that current working canon (`canon_final/03_oceans_winds_currents_NARRATIVE.md`, Sep 11 2026) DISCARDS the northern circumpolar current: "One circumpolar current, not two. ... the northern circumpolar current a bare Arctic would have produced is gone." Replaced by closed subpolar gyres ~190 Sv + small polar gyre above 78°N under permanent pack ice.
- Presented drift analysis to user and got directives 1–6 (see session lessons doc).
- Coast confirmation map produced (`v10_front_confirmation.png`), NOT confirmed by user.

---

## 5. Working canon divergences from prior L3/L4 layer docs

The `layers/CEAROI_L3_TOPOGRAPHY.md` (rev 6) and `layers/CEAROI_L4_OCEAN_CURRENTS.md` (rev 1) are prior canon. `canon_final/03_oceans_winds_currents_NARRATIVE.md` (Sep 11) is CURRENT working canon and diverges from L4 rev 1 as follows:

| Item | Prior L4 canon (rev 1) | Current working canon (Sep 11 narrative) |
|---|---|---|
| Circumpolar currents | Two (Austral + Boreal) | ONE (Austral only) |
| Austral transport | ~213 Sv streamfunction | ~232 Sv streamfunction / ~200 Sv net section flux |
| Drake Passage width | not specified | 939 miles, pinched at longitude 38.5°E |
| NH subpolar gyres | ~129 Sv boreal circumpolar | ~190 Sv closed subpolar gyres + small polar gyre above 78°N |
| NH ice line | 39.9–46.3°N (drawn) | Same drawn ice line, but PERMANENT pack ice above 78°N |

The v10 mask changes further diverge from these — next session must re-derive.

---

## 6. Physical constants (unchanged, one-page reference)

- Radius 6530 mi = 10,509 km (some docs use 10,512 km — 3 km discrepancy)
- Gravity 1.215 g = 11.918 m/s²
- Day length 28 hours → Ω = 6.23×10⁻⁵ rad/s = 0.855× Earth (some docs use 5.818e-5 — old value pre-dating the day-length canon; l4_validation.txt still shows the old number)
- β equatorial = 1.19×10⁻¹¹ m⁻¹s⁻¹ = 0.518× Earth
- Insolation S₀ = 1.02× Earth (brightening applied)
- Bond albedo 0.30 (some docs use 0.308)
- OLR intercept A = 232.44 W/m²K
- OLR slope B = 2.09 W/m²K
- Air density ρ_a = 1.42 kg/m³
- Reduced gravity g' = 0.0357 m/s²
- Target global mean surface T: 14.20–14.30°C
- Land area (canon): 152.03 M sq mi ≈ 394 M km²; v10 mask: land fraction 0.315 → 168.6 M sq mi (+11% vs canon — reflect the ref-art expansions)
- Global land-mean annual precipitation: 980.6 mm/yr (canon)
- **Grid**: 2625 rows × 5250 cols (~12.6 km/cell at equator) for annual fields, 656 × 1312 (~50 km/cell) for monthly fields.

---

## 7. What NOT to do in the fresh session

- Don't touch L4–L9 pipeline scripts (they're stable, from session 1 handoff).
- Don't overwrite `_pre-rerun/` backups.
- Don't accept my session-2 coast confirmation as valid — user has flagged the L/P–Ulthwain collision.
- Don't use the multi-continent images to determine precise coastlines. Use ONLY for rough position + ask user.
- Don't re-run empirical constant sweeps without asking.
- Don't estimate compute in hours by default for scipy on <3M-cell grids.

---

## 8. Suggested first-action sequence for the fresh session

Follow `modeling/NEXT_SESSION_PROMPT.md` exactly. It contains the user's verbatim instruction as the first action.

Broadly:

1. Orient via this HANDOFF + SESSION_LESSONS_2026-09-13_v2.md.
2. List the Review folder (`mcp__remote-devices__device_list_dir` on `C:\Users\Zakalwe\Pictures\Cëaroi\Claude output\Review\`).
3. Stage the images the user named. Prioritize: multi-continent front (rough), multi-continent southern with strait circled, back-half, north-polar. Plus per-continent zooms as needed.
4. Scan each image carefully for coastline and placement. Log observations.
5. Compare against v10's continent positions (from HANDOFF §1.2).
6. Identify the L/P–Ulthwain collision precisely and any other drift.
7. Report to user with specific findings (per continent) BEFORE modifying anything.
8. Then adjust with user's approval on each.
9. Only after coasts+positions are confirmed, proceed to topography/ocean-floor update.

The user has ~15M tokens left going into the next session (was ~15M at handoff-write time).

---

## 9. Files delivered to the user's device in session 2 (canonical location: `reference/data-archive/v12/`)

- `g9_land_v7.npy` (superseded)
- `labels_v7.npz` (superseded)
- `g9_land_v9.npy` (superseded)
- `labels_v9.npz` (superseded)
- `g9_land_v10.npy` — CURRENT canonical mask
- `labels_v10.npz` — CURRENT canonical labels
- `_pre-rerun/g9_land_v3fix9_pre-lp-and-moves.npy` — backup of v3fix9

Also to be delivered as part of this handoff:
- `modeling/HANDOFF_2026-09-13_session2.md` (this file — supersedes prior HANDOFF)
- `modeling/derivations/SESSION_LESSONS_2026-09-13_v2.md` — session 2 lessons
- `modeling/NEXT_SESSION_PROMPT.md` — verbatim user prompt for first action next session
