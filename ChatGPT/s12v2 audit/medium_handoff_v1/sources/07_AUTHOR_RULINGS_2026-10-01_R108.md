# Author rulings R108 (2026-10-01): batch 24 — the sea-cliff limit on the rolled sheets, the remeasured land, the Eversummer spelling, the three islands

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
measure (`rf1/land_area_canon_20261001_v1`, `c1_land_area_canon_v1`) gives **155.29 M sq mi = 28.96% of the
planet**, against R44's 155.13 = 28.9% (+0.10%).

Every continent is within ±0.35% of R44, and the lakes come to 3.42 M sq mi (canon 2.62). The Farhold world
islands are 0.941 M sq mi (R44 0.86), from the Stage H feathered outlines (R107-13); they are re-measured when their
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
