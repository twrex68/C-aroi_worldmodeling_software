# The level-form variant: plains_level_interior_v1 (round lf20, D-51)

Author, 20 November 2026: "Build variant" (D-51), after "Register ranges" (D-50). The task: close the
slope-p90 and Hurst margins the unchanged level-channel form leaves against the REGISTERED level-plain
referee ranges (lb19, D-49: slope p90 up to 0.01 degrees below its floor, Hurst up to 0.03 above its
ceiling), with one opt-in lever, window-tested at two settings (the stop limit), then frozen as one
named form in producer v152. No attempt, no layout, no acquisition, no range movement, no acceptance.

## The lever

`world_model/network_first.py` `construct()` gains the opt-in `texture_share` (default None, every
existing call unchanged): a bounded zero-mean height texture taken from the REGISTERED noise field,
never a new random source. The mechanism of the two margins, measured in lb19: the registered noise
only ever modulates slope multiplicatively and routing cost, never height, so the constructed surface
is piecewise-coherent (Hurst too high) while the grading and roll-over compress the slope tail (p90
too low). The texture addresses both at once: `bump = texture_share * design_relief * field * taper`,
applied after grading, clamped so nothing moves below the coarse surface in floor_mode surface (or
below the pre-texture height where that already sits at or under the surface) and nothing below the
registered lower limit in root mode; fixed cells and roots untouched; the taper closes it at fixed
support; the existing strictness and pit lift/breach machinery restores complete descent. The report
carries `texture_share`, `texture_amplitude_m` and `textured_cells`.

## Window tests at the stop limit (probe_r1)

Direct constructor calls with the follow_level settings and the lb19 aimed targets (slope p90 0.50,
Hurst 0.28, the other two at envelope midpoints), gated against the REGISTERED ranges in
`profiles/level_plain_registered_ranges_v1.json` (sha 7166563779e6c1df...), on the frozen bf14
fixture (four seeds) and the 509 by 509 analytical plane (0.06 m per km fall, the 262,144-cell guard):

- **Null path**: texture_share None on the first seed is BIT-EXACT against the unchanged v151
  producer wrapper and reproduces the retained lb19 probe_r6 referee exactly (and fails the gate on
  the same two margins, as lb19 found).
- **texture_share 0.2**: ALL FIVE cases pass ALL FOUR registered ranges. Slope p50 0.112 to 0.129,
  p90 0.300 to 0.334 (floor 0.2094), relief 1.76 to 1.95 m (ceiling 2.0023), Hurst 0.488 to 0.533
  (ceiling 0.5777). Controls exact, complete raw drainage, limits exact, mean rise 0.88 to 0.98 m.
- **texture_share 0.35**: four of five cases fail, 1 km relief above its ceiling (2.08 to 2.25 m)
  and once slope p50 above its ceiling. Rejected.

The chosen setting is 0.2. Two settings were run; the stop limit held.

## The frozen form (producer v152, probe_r2)

`_s12_patchers/make_plains_stage_v152.py` writes `l3_plains_stage_v152.py` as v151 byte for byte plus
one table entry: `plains_level_interior_v1` = plains_feathered_graded_follow_level_v1 +
texture_share 0.2. The adapter `district_carver.py` rebinds NETWORK_FORM_CODE_PATHS and the
network_form import to v152 (so profiles binding district_carver.py's hash need fresh identities);
REAL_NETWORK_FORMS is unchanged, so the new form has NO real-unit binding and no real scope.
probe_r2 ran the frozen form through the v152 wrapper on the same five cases: every referee
IDENTICAL to probe_r1's direct-constructor rows, every gate green, controls/drainage/limits exact.

## Tests

- Focused (tests_r1): 32 tests, zero skips, in the two touched modules, including the new
  constructor texture test (null exact, obligations, floor clamps, refusals of 0, 1.5, '0.2', True)
  and the new producer tests (v152 is v151 plus the one entry; the new form equals the constructor
  bit for bit and leaves the level form unchanged; the adapter binds v152 and nothing older).
- Full suite (tests_r3): **487 tests, zero skips**, through run_contract_tests_v5 in one owned
  worker (118.0 suite seconds). Not attested; the work is uncommitted and attestation follows the
  scoped commit, as in the preceding rounds.

## Retained failures (two)

1. **tests_r2**: the first full-suite run failed ONE test: the D-50 registered profile was
   unclassified in `profiles/INDEX.json` (a gap left by the registration step, found by the existing
   coverage test). The rule `level_plain_registered_ranges_v*.json -> world_policy` was added;
   tests_r3 passes. The failed run is retained and charged (121.2 s).
2. **verify_r1**: the independent verifier read a suite failure entry as a string where the report
   stores a name-and-traceback pair. Verifier fixed; verify_r2 passes all 22 checks.

## Independent verification (verify_r2, 22 checks)

By direct byte, text and arithmetic work, no probe code reused: v152 is v151 plus exactly the one
appended entry (no CR, no em dash); the adapter binds v152 only; every probe_r1 and probe_r2 gate
recomputed from the registered profile; the null-path flags; the stop-limit evidence (0.2 passes
everywhere, 0.35 fails); producer referees equal the direct rows; both suites' results; the
registered profile now classified; the manifest valid and not production ready.

## Accounting (checkpoint: evidence/lf20/checkpoint/CHECKPOINT.json)

Seven owned jobs, 288.58 owned seconds under the standing 600-second short-test authority (D-51
releases nothing beyond it), two retained failures as above, all owners stopped. Attempts 23/23;
layouts 202 against allowance 162 (the historical 40 overrun unchanged); no new attempt, layout or
acquisition. Retained bytes charged once at the close, folding in the two D-50 registration files
written after the lb19 close (the registered profile and lb19/register.py, previously uncharged)
and this record.

## What this is not

No terrain acceptance, no novelty qualification, no source admission, no registered-range movement
(the ranges gate the variant; the variant does not touch the ranges), no real-unit binding for the
new form, no real attempt. The producer-route calibration ran at the two sizes the registered
component guard allows; the 50 to 100 km plane still needs an author-released execution scope.

## Open for the author (unchanged from decision 28, minus item 2, which D-51 closes)

- The wider-plane execution scope (28 item 3) before producer integration on a real frame.
- Three more bare-earth level-plain examples toward the seven-core minimum of condition_targets
  (28 item 4).
- The C-supplement through-rivers (27 c); the high-block district module; decision 7.

Evidence: ChatGPT/world_model/evidence/lf20/ (probe_r1, probe_r2, tests_r1 to r3, verify_r1 and
r2, checkpoint). Decision record: ChatGPT/world_model/AUTHOR_DECISION_LOG_2026-11-15.md, D-50 and
D-51.
