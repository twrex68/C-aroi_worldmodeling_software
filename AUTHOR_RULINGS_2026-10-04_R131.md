# Author ruling R131 (2026-10-04): L2-a1 confirmed as the rough guide — fix the drawing artifacts, add organic bends and subordinate branches

Recorded by the integrator (S13, session ce718594). Chain: … R129 → R130 → **R131**. Source: the author's reply to the
L2-a1 confirmation plate (`Review/overlays and ai output/S13_compositions/PLATE_L2-a1_confirmation.png`).

## The author, verbatim

> *"for 1 and 2 those were artifacts of drawing imprecisely in paint. their are likely additional smaller valleys that
> will appear with erosion/glaciation, those are just the main trunks and tributaries of the water filled fjords.
> their are potentially smaller branches off the main trunks or tertiaries off the secondaries. add those organic
> corrections and bends in the drawn reference. again the reference being a rough drawn guide."*

## R131-1 — the reading

1. **The three flagged items are drawing imprecision**, to be corrected, not preserved: the orphan branch connects
   properly to its fjord system; the two inland-ending red trunks reach the coast (their mouths extended organically
   to the sea along the terrain).
2. **The drawn network = the MAIN trunks and tributaries of the water-filled fjords**, as a rough guide.
3. **The system adds**: organic corrections and bends along the drawn lines (not just smoothing), and subordinate
   structure — smaller branches off the main trunks, tertiaries off the secondaries — where it makes sense; further
   small valleys arise naturally from the erosion/glaciation regime itself.

*(impl)* Control version **L2-a2** = L2-a1 with: the three artifact fixes; terrain-guided sinuosity added within a
bounded corridor around each authored line [PROPOSED ±4 km, deflecting toward lower pre-carve ground]; generated
secondary branches off authored trunks and sparser tertiaries off secondaries [PROPOSED spacing/length bands guided by
the measured Norway branching], deterministic seeds, all marked generated-vs-authored in the control json. Carve
preview and a second confirmation plate; then L2-a2 is the pilot's composition input on the author's yes.

## Delivered (2026-10-04 evening, builder W2; integrator-checked and staged)

- **L2-a2 built and carved: 443 features, 443/443 carved through the installed glacial v7 `--control`, 0 failures.**
  Tiers: authored_stroke 36 trunks + 121 tributaries; artifact_fix 2 trunks + 1 tributary; generated_L2_original
  (L2-a1's retained west-lobe systems, unchanged) 33 trunks + 75 tributaries; generated_secondary 123;
  generated_tertiary 52. L2-a1 and its carve are untouched — L2-a2 is a separate control version.
- **Organic-bend deviation from the smoothed stroke centreline:** median 0.913 km, p90 2.819 km, max 4.0 km
  (corridor-bound), n=35,616 samples — deliberately above L2-a1's 0.362 km median, per this ruling.
- **The three artifact fixes:** trunk_11's mouth extended 124.08 km and trunk_36's 142.34 km to the true coast by
  smoothed-elevation least-cost paths; the orphan branch (component 565) connected to trunk_34 by a **293.61 km**
  least-cost path. **The 565 connection is FLAGGED on the plate and here, not silently fixed:** the mark is a
  3,897-px paint blob (~44-px bounding diagonal), its own centreline self-looping (straightened to a chord before
  connecting), and 293 km is far beyond drawing imprecision — the author should look at this one mark specifically.
- **Builder notes:** a mid-build misclassification (a substring check caught the words "author stroke" in a retention
  note, marking all 33 retained L2 trunks authored) was found and fixed by id-prefix keying before delivery; the carve
  batch was killed once at 322/443 by the 30-minute background cap and resumed losslessly from the per-run reports.
- **Staged** in `Review/overlays and ai output/S13_compositions/`: `PLATE_L2-a2_confirmation.png` (sha256
  622ae00a…ba16ae), `control_L2-a2_full.json` (1d2c598e…fa37), `L2-a2_carve_summary.json` (b6c4a576…fd64b88). The
  carved array stays in the builder workspace (`builder_W2/carves_l2a2/L2-a2_carved.npy`, 78249728…5b566f).
- **Awaiting the author:** the plate's question — *"L2-a2 — carve this in the pilot? Sketch further corrections if
  not."* — plus the component-565 check above.
- **R132 answered the 565 flag** (the mark is authored: two secondaries off the primary, each with an inward-pointing
  sub-branch, not touching): the L2-a2 chord+connection treatment is discarded and the group rebuilt as **L2-a3** —
  see `AUTHOR_RULINGS_2026-10-04_R132.md`. The pilot question now applies to L2-a3.
