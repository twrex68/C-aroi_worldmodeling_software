# Accepted profile guidance in the existing gradient fit

F126 extends F125's `join_earth_gradients`, using the existing soft-height residual principle from `fit_earth_receiving_profile`. It does not introduce a second solver or alter the accepted profile itself.

The objective is

\[
\sum_{(p,q)} c_{pq}[(z_q-z_p)-g_{pq}]^2+
\sum_i w_i(z_i-h_i)^2,
\]

where `g` is the measured source-gradient guidance, `h` is explicitly supplied accepted profile guidance, and nonnegative `w` is explicit. Authored held heights remain exact. No universal weight, river grade, cross-section or strict bed order is introduced. Production weights have not been selected or qualified.

With the existing correction unknown `u=z-base`, add `w` to the free-node diagonal and `w*(h-base)` to the right-hand side. Fixed-node profile residuals are constant objective terms and cannot alter fixed heights. The same matrix enters the existing optional constrained solver. Unknown observations have zero weight and may have NaN values; positive weights outside valid support or on unknown values refuse.

The default and all-zero-weight calls retain the previous arithmetic and reports exactly. Active profile evidence refuses the special rectangular and bounded assembly paths until those paths receive their own qualification. No large-frame capacity claim follows from this small equation test.

The saved `soft_profile_join_qualification_20261107/READBACK.json` verifies an independently assembled dense least-squares optimum (maximum difference 5.27e-11 m), compatible existing Clarabel objective (3.21e-10 m), held-height preservation against a conflicting observation, genuinely soft residuals, exact compatible-field recovery, invalid-input refusal, unchanged default output and unchanged other function ASTs. These are manufactured solver fixtures, not terrain references or a Cëaroi attempt.

All terrain subclasses still require 6–12 varied qualified GIS and scientific-image references before and after shaping. Mathematical success does not certify connected banks, water routing, detail, source novelty or production acceptance. Actual water routing requires one consistent fitted bed, its receiving boundary dependencies and appropriate forcing; a soft centreline paired with unadjusted old lateral sections is not that bed.
