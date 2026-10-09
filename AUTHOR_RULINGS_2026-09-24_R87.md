# Author rulings R87 (2026-09-24, S12): batch 7 — lake lobe amplitude; the Stage D calibration sweep

Recorded by the integrator (S12, Opus). Chain: … R85 → R86 → **R87**.

The author, on `CEAROI_S12_STAGES_G_A_B_DOSSIER_2026-09-24.md` §6–7 and the plate
`Review/overlays and ai output/S12_lake_lobe/DECISION_lp_lake_lobe_v1.png`:

> *"ADQ 86- 8%"*
> *"ADQ-87 go"*

## R87-1 — ADQ-86: the lake lobe pass runs at 8% on every lake sheet

- The amplitude is A_rms = 0.08 × each lake's mean width. The wavelengths are clip(0.3 × the equivalent diameter,
  40–150 km), plus /2 and /4.
- The producer is `l3_lake_lobe_v1.py` (core `cearoi_shore_feather_v4`), run on partition v17b. The sea coasts are
  untouched, and each lake keeps its area, its drawn islands and its seal exactly.
- *(impl)* The output is **partition v17c** = v17b + the lobe pass, as generations
  `partition_20260924_v17c_<slug>`, run as sequential tracked runs.
  - LP is re-run under that name, and the run must reproduce the pilot candidate `lake_lobe_20260924_lp_f08` bit
    for bit.
  - Polnaria and Sironia have no lakes, so their v17c is their v17b.
- Partition v17c is the partition Stages C–F consume.

## R87-2 — ADQ-87: the Stage D calibration sweep, as pre-flighted

- **Grid:** D ∈ {2e-3, 2e-2, 2e-1} m²/yr × acc_crit ∈ {0, 10, 40} km². K_alp = 1.25e-3, U0 = 6e-4 m/yr and
  dt = 1e5 yr are fixed.
- **Windows:** four 1024² windows (LP himalayan, LP alpine, LP fjordland, Ela Tarëm alpine), 36 tracked runs in all.
- **Criterion:**
  - each family's 2–6 / 6–15 / 15–40 km band RMS within ±25% of its Stage A anchor at the sheet's scale;
  - the 30-km hull deficit within ±30% of the anchor.
- The passing settings go to the author as plates beside the Earth windows. The full-sheet LP + Ela Tarëm pilot
  follows the author's pick.

## ADQ-88 — resolved below (R87-3)

## R87-3 — ADQ-88: the himalayan front faces the downgoing plate

The author, mid-session: *"ADQ 88 that reading is correct"*. For LP-E008 (R35: "the Lishan continent subducting
west under Palantine"), the front-loaded uplift sits on the **Lishan (downgoing-plate) side** and the hinterland
shelf on the **Palantine side**. *(impl)* Stage C makes the himalayan uplift one-sided along the plate-motion axis
wherever the polarity is recorded. A himalayan instance with no recorded polarity stays symmetric and is listed for
the author.

## Implementation note (integrator, same day): partition v17c superseded by v17d

The v17c rollout (`l3_lake_lobe_v1`) failed `ring_sealed` on two sheets:
- **Kal Ushar**, lake 1;
- **Karas Guran**, lakes 2 and 3.

These are perched lakes, the same finding as Stage G's (feather producer v4). The failed folders, plus Kethara's
empty folder (its run was stopped mid-write), are set aside as `partition_20260924_v17c_{kal_ushar,karas_guran,
kethara}_FAILED_a1`.

`l3_lake_lobe_v2` adds the same perched-lake hold and keeps v1's seed keys, so the noise field matches the approved
8% plate and only the holds differ. The nine lake sheets are re-run as **partition v17d** =
`partition_20260924_v17d_<slug>`, which is the partition Stages C–F consume.

The five green v17c sheets (lp, ela_tarem, alturasia, arisca_ulthwain, kal_torith) are kept as the superseded
record. Polnaria and Sironia (no lakes) use v17b.
