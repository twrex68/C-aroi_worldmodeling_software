# Cëaroi — handoff to session S6, written 2026-09-19

For whoever picks this up next. Read this first, then the documents in §1. It supersedes the
"ready for erosion" assessment given at the end of S5: **it is not ready, and an independent
audit found why.**

---

## 0. The one-paragraph version

S5 rebuilt L3 from the author's hand-drawn sheets: registration refitted, Polnaria added as an
eleventh sheet, mountain ranges partitioned from the author's own red circles, and a first height
pass run on all eleven sheets (current generation **v11**). A ChatGPT-side audit
(`ChatGPT/CEAROI_S5_AUDIT_2026-09-19.md`) then found eleven P1 defects. **Five of its most
consequential claims were independently re-measured in S5 and all reproduced exactly.** The
geometry must be repaired before erosion, because erosion bakes in whatever it is given. Three
statements S5 made to the author were wrong and are corrected in §3.

## 1. Read in this order

1. `AGENTS.md` (root) — points at the current ruling.
2. Ruling chain at project root: `AUTHOR_RULINGS_2026-09-18_R5` … `_R8`, `_R10` … `_R13`.
   (There is no R9 file; the fractal Riftlands rim and lone-peak skirt blending are recorded as
   "R9 refinements" inside derivation 18. No standalone R12 file was written either — its
   authority rests on the author's wording in the S5 session record, which the audit confirmed
   with the author. **Write R9 and R12 as proper files.**)
3. `prompts/CEAROI_MASTER_PROMPT_physical.md` — standing instructions.
4. `CEAROI_S5_SESSION_RECORD_2026-09-18.md` — what happened and why, with implications.
5. `ChatGPT/CEAROI_S5_AUDIT_2026-09-19.md` — the audit. Its evidence JSONs are under
   `ChatGPT/physical_model/outputs/s5_audit_20260919_01/`.
6. Derivations 15–18 in `v3_new_world/modeling/derivations/` — **but see §3, several are stale.**

## 2. Current artifacts

| thing | location | status |
|---|---|---|
| Extraction, ten sheets | `ChatGPT/.../inner_foothills_v4_20260918_01/` | **approved** (R5-1, R4 classes) |
| Polnaria extraction | `intermediates/rf1/polnaria_20260918_v5/` | candidate |
| Polnaria projection fit | `.../polnaria_20260918_v4/fit2/polnaria_fit.json` | candidate, supersedes the old rim |
| Registration refit, ten sheets | `intermediates/rf1/c1/refit_drymatched_20260918/` | candidate, sound |
| Range partition, eleven sheets | `intermediates/rf1/ranges_20260918_v3/` | candidate |
| Authored islands | `.../refit_drymatched_20260918/authored_islands/` | candidate |
| **Heights, eleven sheets** | `intermediates/rf1/heights_r7_20260918_v11/` | **candidate, defective — see §4** |
| LP fjord override | `intermediates/rf1/lp_fjord_override.npz` | applied (R13) |

Generations v1–v11 are all preserved. Nothing has been deleted. **Do not overwrite a generation**;
write a new one.

## 3. Corrections — statements previously made that are WRONG

Fix these in the documents before building on them, or they will propagate.

1. **"The seven wide-range sheets reach the 8,424 m ceiling because of range width."** False.
   Re-measured: **no range crest on any sheet reaches the ceiling.** Every one of the eleven
   maxima is a *lone peak*, from an unrelated relation. LP's ranges top at 6,646.9 m,
   Alturëasia's at 4,304.5, Kal Ushar's at 4,029.8. Derivation 18's "Achieved" section and the
   session record both assert the false version.
2. **"35% of Polnaria is off-grid."** Computed with the projection R10-4 had already proven
   wrong. Re-measured: **35.03% under the old rim, 29.26% under the fitted one.** The 35% figure
   appears in R6-2, the session record and derivation 17. The polar omission is still serious;
   the number is stale.
3. **"The fit and the drawn parallels agree to 0.06%."** That compared an intermediate fit
   (149.404) against 149.5. The *adopted* value is 149.0, so the agreement is **0.34%**. The fit
   is still good; the asserted precision is overstated.
4. **Derivation 17 still advocates classifying mountains on NON-WARM ink** — the method R7-1
   explicitly rejected. The production code was reverted, but its `method` metadata string still
   says "NON-WARM ink groups". **A future agent could reintroduce the rejected method from the
   prose.** Fix both.
5. **Height report metadata lists "apron grassfire" under `not_applied`** although the code
   applies it.

## 4. Defects to repair, in order

All verified. Do **not** run erosion before 4.1–4.4 are fixed; erosion bakes in its inputs.

### 4.1 Range members are clipped at the circle [P1, verified]
The height pass builds each crest as `circle_polygon & range_mnt`, so the part of a member stamp
outside its circle gets no mountain treatment — not crest, not lone, not hill.
**380,213 of 17,449,627 range pixels (2.18%)**; Ela Tarëm 8.34%, Polnaria 7.63%, LP 3.34%.

R7-2 makes a stamp ≥60% inside a *member of the range* — the whole stamp. The circle is
**membership evidence, not a physical clip.** The range script already saves `owner` for the
whole component; the height pass ignores it. Use `owner == range_id` over each component's full
bounding box.

*This is the same error as R7-1, which the author already corrected once. Do not clip authored
marks at geometric boundaries.*

### 4.2 Authored hills inside circles are lowered as gaps [P1, verified]
`gaps = (rid>0) & ~mnt & land` sweeps up authored hill ink inside range circles and lowers it,
against R7-5 ("hill stamps inside a range are still hills"). **306,060 pixels**: Kal Torith
65,003, Maris 57,399, Sironia 52,807, Alturëasia 49,338.

The same expression also treats the generous margin the author left inside each hand-drawn circle
as a gap, which R7-4 excludes.

### 4.3 Pass/valley geometry is measured then discarded [P1]
The range stage computes separations and enclosed valleys but persists **no spatial masks**. The
height stage re-derives "gaps" differently, so the two disagree: LP has 9 measured separations
and 6 valleys but the height report claims 84 pass regions; Alturëasia 14 and 34 against 118.
Persist real corridors, valley interiors and endpoints; reconcile the author's retained pass
annotations. The height operation can only *lower*, so it cannot raise a plain-floor separation
into a needed col.

### 4.4 Lake level uses the wrong surface [P1, verified]
`land_mean_m` averages the bare **plains formula**, not the built terrain. Carrand sits about
**114 m** below its actual surroundings, not the 35 m reported. Use a saved pre-lake terrain
surface. Check level, shoreline and outlet together — do not raise a lake if it would overtop
another shoreline.

### 4.5 Lake sealing does not survive the grid handoff [P1, audit-measured]
The 3-pixel native sill is narrower than the world grid can represent. Projecting v10 masks
through the existing transforms gives lake/ocean contacts: LP 68, Kethara 14, Arisca-Ulthwain 10,
Alturëasia 8, Kal Ushar 1. **64 remain on LP v11 after the R13 fjords.** Carry lake IDs,
marine/freshwater flags and intended outlets through the handoff independently of averaged
elevation.

### 4.6 R13 changes land but does not persist it [P1]
LP v11 removes the two fjords from `land` in memory; the aux file stores only `rough, lakes,
rift, _meta`. A consumer loading the original extraction mask restores **87 projected world
cells** of fjord land. Persist land/ocean/body IDs and override provenance beside every height
output, and make the override an explicit manifest input rather than a file found by convention.

### 4.7 Channels are fragments, not a drainage system [P1]
Runs are graded independently by *straight-line* distance to the falls, never joined, never tied
to source/receiving lake levels. **11 of 16 LP runs are completely flat**, including 6,235- and
4,556-pixel runs at 61.20 m. Build an explicit graph of bodies, authored links and the falls;
grade by along-channel distance. Incision depth (mean 134 m, max 476 m) is still unreviewed.

### 4.8 Physical metric is distorted [P1 for anything metric]
`km_px = 183.42 / native_px_per_deg` with isotropic raster distance. A rotated equirectangular
sheet has latitude-dependent scale; at 80° one degree east-west is ~17% of one north-south. The
polar fill's `sqrt(km_lat*km_lon)` cannot correct directional distances — against great-circle
distances its 2,625 cells shift from 157.53 to 151.54 m mean, individual differences −75 to +43 m.
Build one shared versioned metric helper.

### 4.9 Polnaria world handoff consumes superseded data [P1]
`c1_polnaria_to_world_v1.py` requires `polnaria_elev_native.npy` from the **superseded**
`l3_polnaria_elev_v1.py`. The R7 pass produces `polnaria_elev_r7.npy`. The preserved
`world_filled` output is therefore not a current handoff. Regenerate from the current generation
and the fitted projection.

### 4.10 Erosion has three defects independent of the library [P1 before erosion]
From the audit's fixtures: filled flats do not route (**9 of 25 land cells left without receivers**
on a synthetic basin); deposition writes through the protected mask (**15 protected cells changed,
max 2.886 m**); and the droplet velocity update has the **wrong downhill sign** under its own
convention. Fix these *with* the scipy port, not after.

Note: the old droplet kernel is already Numba-compiled, so "needs vectorising" was an incomplete
diagnosis on S5's part.

### 4.11 Downstream consumers will silently eat stale terrain [P1, prospective]
The L4 consumer defines `OCEAN = elev < 0`, which would make the below-sea-level **Riftlands
marine**. L6/L7 load fixed paths with no generation contract. The L3 layer doc still describes an
8,011 m ceiling and a *positive* 450 m Riftlands floor. Require hash-matched manifests.

### 4.12 Lower priority
World-only island preservation is not exhaustive (a whole component is called "fringe" if any
part lies within three cells of placed land — proximity is not identity); component geometry is
still not per-stamp sizing, so `width_in_stamps` is a proxy whose label overstates it;
`c1_world_only_land_v1.py` and `c1_placement_review_v1.py` now crash on the `authored_islands`
subdirectory because they enumerate every folder as a continent.

## 5. Open author decisions

1. **The height calibration is now an open proposal.** The author clarified that "two stamps
   versus six stamps" was *an illustrative comparison of relative range size*, not a calibration.
   The `8424 * clip(width/6, 0.12, 1)^0.55` formula has no authority. Propose one anchored to the
   approved relief bands — major collision to 8,424 m, typical collision ~6,740 m, secondary
   ~4,640 m, rough country ~1,680 m — with monotone interpolation, keeping density's
   ridge-spacing role separate from height.
2. **Visual sign-off** on the height fields. Never given; the fields are defective anyway.
3. **Channel incision depth** — unreviewed.
4. **Non-Polnaria southern land** (to −74.9°) is covered by no flattening rule (R8-1).
5. **L2 has never been asked** whether a hotspot belongs under the authored 6,500 m island peak
   at 5°S 13°E.
6. **Whether any of LP's five remaining lakes is also a fjord.** Two were (R13); the rest still
   sit near the coast.
7. **"Fertile" plains** on the authored islands cannot be certified by L3; carry as a downstream
   check against L6/L7.

## 6. Environment and hazards

- **This host:** Python 3.13, bare until S5 installed `numpy 2.5.3`, `scipy 1.18.1`,
  `pillow 12.3.0` `--user` with the author's approval. `py -0p` lists only 3.13; there is no
  Python312 install. **OpenCV is not installed and R10 rules it should stay that way** — the
  erosion physics is numpy, cv2 only accelerates utilities, and derivation 13 blames cv2 5.0.0
  for corrupting numpy float math *on import alone*. The audit notes its own Codex environment
  *does* have a 3.12 runtime; that is environment-specific, not a correction to this host.
- **Memory:** two crashes in S5 came from casting an 8192² image to int64 and from a float64
  distance transform on a full frame. Crop to bounding boxes; pass `return_distances=False` when
  only indices are needed. All eleven v10 heights are float64 totalling 5.05 GB — float32 would
  halve it.
- **Concurrency is a live hazard.** A ChatGPT session edited `AGENTS.md` and wrote a ruling file
  mid-conversation during S5, forcing a renumber. Agree file ownership before running in parallel.
- **Never use unguarded `str.replace` on a source file.** An S5 edit with a collapsed search
  string inserted a block between every character and produced a 1.8-million-line, 100 MB file.
  It was fully recovered, but prefer a reviewed patch plus a parse check, and keep code revisions
  with their run rather than mutating the same `v1.py` for every generation.
- **Batches fail silently.** Two sheets failed inside `for` loops piped through `tail -1` and
  succeeded on retry. **Count output files**; `BATCHDONE` proves nothing.
- **Measure before asserting.** Several S5 conclusions reversed under measurement: the scale
  bias, the boundary-hit flag, white "peaks" that were a hillshade artifact, and lakes that were
  never missing. Three more reversed under the audit (§3).

## 7. Suggested first moves

1. Write the missing **R9 and R12** ruling files and fix the five stale statements in §3, so
   nothing false propagates while you work.
2. Build a **current-state manifest** with explicit statuses (`candidate` / `validated` /
   `approved` / `superseded`) and input hashes. There is no reliable current-build pointer today —
   the state doc, derivation 18 and the session record each name a different generation.
3. Repair **4.1 and 4.2** together: use whole-member ownership and stop treating hills and circle
   margins as gaps. Add a coverage assertion that every mountain-evidence pixel receives its
   intended treatment — that class of hole has now appeared twice.
4. Then 4.3–4.4, then put the **calibration proposal** (§5.1) to the author before re-running
   heights.
