# Session Lessons — 2026-09-13, session 2

Companion to `SESSION_LESSONS_2026-09-13.md` (session 1, which was the L4→L9 rebuild). This file covers session 2, which did geographic-mask surgery (no pipeline work).

---

## 1. Session summary in one paragraph

Started with v3fix9 as canonical g9_land. Ran connected-components labeling → 14 continent-scale blobs. User confirmed continent identifications for each. Applied L/P reference art to fix the false Lishan-Palantine strait (they were two blobs; ref showed one landmass with northern fjord network + moved-north Carrand + numbered interior lakes 1-6). Merged into one blob. Shifted Sironia NW 10.3° and Maris NE 2.1° N + 7° E to clear the expanded L/P northern fjord territory (with two additional user-directed +100 mi east and +200 mi east adjustments for Maris on top of the base shift). Relocated blob 7 (Arctic island) into the sea between shifted Sironia parts, and blob 12 (Kal Ushar-adjacent island) 30 mi east of Maris's east coast. Fixed Drake's Passage island profiles from circular/oval to proper irregular shapes using the southern reference art. Applied Ulthwain/Alturasia coastal detail from the southern reference. Surveyed topography (L3) and ocean-current (L4) canon in preparation for the elev/bathymetry update. Presented a coast confirmation map — user flagged that L/P is still colliding with Ulthwain at the isthmus and other placements/shapes are wrong. Session ended with the topography update work not started, pending correct positions and coasts.

---

## 2. The single biggest lesson — reference art projections aren't perfectly equirectangular

Every time I fit a projection (isthmus + 2 bays for L/P, isthmus alone for southern), the aspect-ratio came out 7–15% off from the image's actual aspect. But the residuals at anchor points under a linear (a + b*fx, c + d*fy) fit were <1.2°. That means: **the ref art is well-approximated by a linear map, but that map is NOT aspect-preserving equirectangular**. Likely explanation: the artist rescaled the source map non-uniformly at some point (or the composite of front/back sheets has a slight cylindrical stretch).

**Rule for future ref-art registration**: use a linear (a+b*fx, c+d*fy) fit with ≥3 anchor points, do NOT force aspect preservation, verify with cross-correlation of a known coastline (south coast worked well as verification for L/P).

---

## 3. Southern coast alignment > anchor-based fit

For L/P, the first alignment used isthmus + 2 bay anchors — aspect mismatch 15%. Adding a strait east-end anchor + user-provided strait W/E canonical coordinates helped. But the REAL fix was cross-correlating the reference-warped land mask against g9's land mask for cells at lat ≤ +5°N (the canonically-unchanged south coast). This confirmed offset (0,0) was optimal for the L/P alignment, and produced a clean fix.

**Rule**: when the user says "the south coast is canonical and unchanged," use it as a registration curve, not just an anchor point.

---

## 4. Multi-continent images vs single-continent zooms have DIFFERENT semantic weight

User's session-end clarification (recorded verbatim in NEXT_SESSION_PROMPT.md):
- Multi-continent images: ROUGH relationship only. May not include moves already done. ASK where a rough placement conflicts with current state.
- Single-continent zooms: PRECISE coastline. ACCEPTED as canon. Collisions with neighbors get REPORTED, not silently resolved.

I was not applying this rule during session 2. When I registered the southern reference and saw Ulthwain's coastline detail, I applied it broadly rather than asking. If it caused any placement drift, I should have asked instead.

---

## 5. Compute-time estimates are still solid

All scipy operations on the 2625×5250 grid ran in seconds to a minute. The one time I hit a 2-minute timeout (step14) was on 4-way pairwise great-circle distance calculations between shifted continents with thousands of boundary cells; I split it into stages and it was fine. **Rule from session 1 lessons holds: scipy on <3M-cell grids is minutes, not hours.**

---

## 6. `_pre-rerun/` backups saved me once

The v10 mask has `_pre-rerun/g9_land_v3fix9_pre-lp-and-moves.npy` as a backup, which is the pristine v3fix9. If any of the v7/v9/v10 steps need to be re-done from scratch, that backup is the baseline. **Keep this discipline.**

---

## 7. What went well — patterns to keep

- **Reference-art color segmentation via HSV**: hue ∈ [180, 240], saturation > 0.08, value > 0.4 for water. Works cleanly on the no-grid versions of the Inkarnate art.
- **Isthmus/strait anchor-driven registration + southern-coast cross-correlation validation**: gives ~73% pixel agreement across the whole window, higher over the "canonical south" region.
- **Moat around non-fix continents**: 7-cell (~100 km) moat prevented ref-art land from bridging the fix region into e.g. Ulthwain during the L/P fix. Without it, we absorbed part of Ulthwain into L/P in one attempt.
- **Iterative shift search for continent relocation**: increment step size, check overlap + distance, take the minimum shift that satisfies user-specified constraints.
- **Edge-to-edge offset for island placement** (blob 12 30 mi off Maris coast): centroid-based offset would put half the island back inside Maris. Compute the western edge offset from centroid, add the target distance, shift to that.

---

## 8. What went poorly — patterns to avoid

- **Applying Ulthwain/Alturasia detail without asking user first.** User's clarification came at the very end of the session; if I had asked earlier, I might have caught the isthmus collision before applying.
- **Treating multi-continent art as canonically precise.** The southern reference image includes L/P's southern coast + Ulthwain in one frame — that's a "multi-continent rough" image. I used it as if it were precise for both. Should have used the L/P reference for L/P coast and a per-continent Ulthwain zoom for Ulthwain coast.
- **Not verifying the strait exists between v10 L/P and v10 Ulthwain.** Simple sanity check: at lat −15°N, lon 34-42°E (canonical strait), is there open water between the L/P peninsula tip and Ulthwain's north coast? I didn't check. User caught it.
- **Interior lake detection assumed color-segmentation-clean water pockets.** Mountains ringing the Carrand may have been classified as land, breaking the interior-water hole detection. Result: interior lakes come out small.

---

## 9. Test points established as continent-alignment litmus

For any future coast/position work, verify at these specific canonical anchors:

| Point | Canon lat/lon | Purpose |
|---|---|---|
| Isthmus center | −8.5°N, 38.5°E | Confirms L/P-Ulthwain strait north edge |
| Strait W end | −15°N, 34°E | Confirms strait exists here as WATER |
| Strait E end | −18°N, 42°E | Confirms strait exists here as WATER |
| L/P west bay | ~13°N, ~16.75°E | L/P western coastline |
| L/P east bay | ~14.5°N, ~66.25°E | L/P eastern coastline |
| Sironia-parts-gap | (post-move) ~78-80°N, ~355°E | Confirms new arctic sea |
| Maris east coast | ~53.5°N, at 30-mi east of blob 12 west edge | Confirms Maris-blob 12 strait |
| Drake's Passage 38.5°E strait | −54 to −58°S, ~38.5°E | Canonical 939-mi Austral pinch point |

---

## 10. User preferences established/reinforced this session

- **Southern coast preserved during L/P update** — south is canonical, only north was updated per canon revision.
- **Move-directions constrained**: Sironia N+W only; Maris N+E only. When constraint tightens, look for the minimum shift satisfying it.
- **Islands placed with edge-to-edge (not center-to-center) offsets**: "sits 30 miles off" means the WEST edge is 30 mi from Maris's east edge.
- **User-corrected rule on canon precedence**: most recent notes are working canon. Prior layer docs (L3 rev 6, L4 rev 1) can be OUT OF DATE. Working canon lives in `canon_final/`, timestamped. User must approve any canon update.
- **Approve+update pattern for canon changes**: user approves adjustments → update the working canon documents (constants, arrays, reference docs, narrative gazetteers) → note what changed and why.
- **Rough vs precise image discipline** (see §4).

---

## 11. Open items carried forward

- **L/P–Ulthwain isthmus collision** (user-flagged): fix in next session.
- **Other incorrect placements/shapes** (user-flagged, not enumerated): next session must audit.
- **Carrand + interior lakes** actual position and size not yet confirmed.
- **Topography (g9_elev) and bathymetry update**: not started. Blocked on correct positions.
- **L4 re-run**: not started. Blocked on correct bathymetry.
- **Northern circumpolar current status**: canonically discarded per Sep 11 narrative, but re-derivation needed anyway for new geometry.
- **Continents not touched this session** (Karas Guran, Kethara, Kal Ushar, Ela Tarem, Polnaria, Kal Torith) — no evidence their positions need updating, but next session should verify against the review folder's zoom images.

---

## 12. The meta-lesson

The bottleneck this session was **not compute, not tokens, not memory**. It was **not asking the user early enough about precise-vs-rough image semantics.** If session 2 had asked "are these ref-art images all canonically precise, or are the multi-continent ones just rough placements?" before applying the southern reference to Ulthwain, we probably would have caught the isthmus collision before writing v10.

**Rule going forward**: ANY new ref-art image type gets a "how canonical is this?" question BEFORE applying it broadly.
