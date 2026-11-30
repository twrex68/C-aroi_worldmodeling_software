# Current prototype coupling evidence

Date: 30 November 2026. Direct source reading only. These observations concern
the paused, unaccepted nh119 prototype. They neither explain every visual
defect nor select an architecture or authorize a repair.

## OC-01. Sedimentary-layer phase differs between initialization and evolution

`ChatGPT/world_model/terrain_inherited.py:106` defines a wall-run primitive
with period 155 m. Within each period its lower 133 m uses denominator 0.45,
then the upper 22 m uses 1.1. The comment calls these weak and strong units.
`_canyon_height` subtracts the displacement and strata datum before evaluating
this primitive, so it uses the same declared material coordinate as evolution.

`ChatGPT/world_model/terrain_history.py:62` instead marks the **lower**
22 m of each 155 m period as the stronger repeated bed, testing
`probe-base < thickness`. The build supplies spacing 155 m from
`terrain_structure.py:127` and thickness 22 m at
`evidence/nh119/build.py:42`. `NativeLandscape.resistance`, beginning at
`terrain_history.py:314`, follows that lower-interval convention as well.
The small nextafter change handles a contact boundary, not a 133 m phase shift.

The two operations therefore do not describe the same repeated strong-bed
positions, despite the initializer's same-material-coordinate comment. The
absolute cap is an additional separate condition. No array was loaded or new
landscape run to establish this source-level mismatch. Its actual contribution
to pipe-like valleys or raking is unmeasured; it cannot be named as the sole
cause. No production source was changed during the audit.

## OC-02. Finite basin water and incision discharge remain different graphs

`terrain_history.py:345` advances finite storage with the basin solver and
stores hydraulic receivers. `route`, at line 365, independently calculates
MFD area and discharge from the dry surface and local runoff. It does not
pass stored basin overflow into that calculation. The incision call also
skips wet cells. Existing `evidence/nh119/DIAGNOSIS.md` explicitly records this
missing downstream overflow coupling.

This is **tracked debt**, counterevidence to a claim that the omission was
silently hidden. A passing finite water-volume ledger is narrower than a
coupled source-to-sink discharge/erosion result. The prototype's own records
exclude authored lakes, divergent outlets and cargo dispatch from qualification.
No failed cargo result is inferred from these manufactured domains, because
they were not cargo-waterway executions.

## Interpretation boundary

These are specific interface observations inside a larger project history.
They show why correctness of individual operators and balanced global stocks
do not establish complete landforms. Their prevalence, relationship to older
implementations and significance to the author's hypothesis belong in Phase C,
after the required evidence and literature review checkpoint.
