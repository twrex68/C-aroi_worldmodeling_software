# Frozen topology-conflict diagnosis

Serves S1: explain why v146's single requested-path proposal fails on the bf14
fixture before another real terrain attempt or producer change. The author
authorized continuation. Keep all bf14 inputs, seed, controls, height limits,
four morphology ranges and code identities unchanged.

Reuse check: searched drainage_contracts.py and the pg14/fp13/bf14 evidence for
interval tracing and conflict sources. The existing interval flood and closure
perform the construction; bf14 retains the failed fields and ranges. Reuse both.
The only new numerical diagnostic tags the source endpoint of each propagated
bound and saves explicit contradictory paths. It is not a second generator.

Budget: three serial owned short tests, expected 40 seconds for reconstruction,
45 for independent verification and 15 for source identities. Each has the
standing 600-second ceiling, four CPUs, one numerical thread, 4 GiB, 64 GiB free
disk floor and 40 MB total from existing storage. One reasoning reviewer uses no
tools or compute. No terrain attempt, layout, acquisition or guard change.

1. Reconstruct the actual v146 initial proposal from the frozen requested field.
   Reconstruct the minimax open box using its saved exact error bracket. Verify
   the existing baseline witness and closed intervals match the saved arrays.
2. Close the rejected proposal against both the actual physical box and minimax
   box. Trace each lower bound to its downstream source and each upper bound to
   its upstream source. Classify original sources as fixed pilot, fixed collar,
   physical adjustment or request-error constraint.
3. Save every conflicting node and its complete path from upper source to lower
   source. Independently compose exact inward-rounded drops along that path;
   also test the continuous sum to distinguish precision from physical conflict.
   Quantify affected controls, path lengths, margins and bound provenance.
4. One predetermined counterfactual: retain fixed ceilings during proposal flood
   rather than temporarily relaxing them to float32 maximum. Keep all free
   ceilings relaxed for proposal only, and all actual boxes unchanged. Report
   incomplete reachability or subsequent closure conflicts honestly. No new
   terrain heights, selector changes or morphological success are inferred.
5. Independently verify all saved arrays, ordering, physical drop lengths and
   all conflict chains. Carry the 435-test pass only under all 10,953 exact
   source identities and the complete input set. Preserve any failures.

The existing all-path physical certificate already proves that the 127 conflicts
do not establish global drainage infeasibility. It does not prove that terrain
with varied drainage and the required morphology exists under those bounds.
