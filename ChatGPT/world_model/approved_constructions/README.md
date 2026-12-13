# Approved terrain constructions

This catalog preserves the complete executable construction and exact inputs
of terrain the author approved. A picture alone is not a recoverable producer.
Source hashes prevent silent changes; input identities preserve the context
that made the forms work. Existing source-use restrictions remain in force.

`lp_f3_v5.json` binds the approved F3 sample to the v4 construction in commit
`56e90e056` and v5 refinement in `ec5fff7b6`, including native geographic
geometry, the connected valley and rock model, wall refinement and original
review sources. The files remain at their original tracked locations. They
have not been rewritten or replaced by a parallel implementation.

The numerical terrain and retained source/restart data are on `F:/LP-terrain`.
Previously ignored geography inputs are also copied byte for byte under
`restart/approved-construction/LP-F3-v5/data-root`. The unchanged native relief
image is retained beside them under `reference`. Git stores code and the
catalog, rather than another copy of the large binary inputs.

A fresh, current-registry-gated reconstruction is recorded at
`F:/LP-terrain/ChatGPT/world_model/evidence/rp118/replay_r1/out/REPLAY.json`.
All terrain and water-stage values, and the whole GeoTIFF identity, match the
approved file exactly. The original round remains closed. No publication or
new geometry acceptance is implied. The same replay worker is
`evidence/rc117/replay.py`; it must run through a fresh owned round carrying
the full declared input scope and current rulings.

`world_model.approved_construction.verify` checks the source closure, retained
inputs and exact approval. It cannot approve another output by inheritance.
New approved constructions require their own author decision, source/input
catalog, replay evidence and scoped commit. This preserves working forms while
allowing the general terrain engine to evolve.

The historical recipe is a frozen quality reference. It includes statistical
rock fabric and a documented local hollow repair. Those are not evidence of a
complete simulated geological history, or permission to apply dry flood filling
to a new district. The shared engine and its class recipes are described in
`../TERRAIN_HISTORY_ARCHITECTURE_2026-11-29.md`.
