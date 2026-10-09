# Author rulings R88 (2026-09-24, S12): batch 8 — the corrected Stage D sweep; the mountain-type mix to be rechecked

Recorded by the integrator (S12, Opus). Chain: … R86 → R87 → **R88**.

The author, on `CEAROI_S12_STAGES_G_A_B_DOSSIER_2026-09-24.md` §8–9:

> *"ADQ-89 go, ADQ-90 not all ranges should be himalayan there should be a mix, that sounds high, recheck. show me
> the ranges numbered like we did with islands, and your best reasoning on the mountain type and where the front
> range sits."*

## R88-1 — ADQ-89: the corrected Stage D sweep, GO

- **Criterion:** the Earth-identical relief-core instrument, relief-relative.
  - Each band RMS divided by the median 30-km relief, within ±25% of Earth's ratio.
  - The 30-km hull deficit divided by the relief, within ±30%.
- *(impl, stated to the author)* **D = 20 m²/yr is omitted.** It measured 36 s per step on a 1024² window (1–3 h per
  run). The run therefore covers D ∈ {0.2, 2} × acc_crit ∈ {0, 10, 40} on the three remaining windows, plus D 2 on LP
  himalayan: 21 runs, about 2–2.5 h. D = 20 is added only if D = 2 shows diffusion still short of the valley scale.
- Scorer: `plates_lem_sweep_v3`. Chain: `c1_s12_chain_g4_v1.sh`.

## R88-2 — ADQ-90: not all ranges are himalayan; recheck the type mix

- The author: the himalayan count (26 instances across the sheets) "sounds high". The ranges should be a MIX of
  types.
- The integrator re-examines the district classes. Most D02 assignments are `derived_candidate_v7`, not
  author-resolved; LP-E008 is the exception.
- The integrator delivers a **numbered range atlas** per sheet, like the island gazetteer plates. For each range it
  gives the best-reasoned mountain type (collision/himalayan, alpine, cordillera/arc, fold-and-thrust/trellis,
  dissected upland, basin-and-range, rift shoulder, plateau/escarpment, volcanic) and, where the type has one, the
  side the front sits on. Each item carries its reasoning and its evidence (L2 registry, district notes, geometry,
  the old tectonic docs).
- The author rules on the atlas. Until then, Stage C keeps the current district classes, which bind only the sweep
  windows. The sweep calibrates the families, not the per-range assignment.
