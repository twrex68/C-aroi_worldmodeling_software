# Standing short-test execution allowance

Author instruction, 14 November 2026:

> stop asking for small second approvals presume you have 600 seconds for a test presuming the test was meant to run in a short fashion.

Tests intended to run briefly, including focused regressions, analytical fixture
checks and the complete local suite, may run with a 600-second wall limit per
test job without a separate small time-increase request. This supersedes the
earlier 300-second test ceiling for this scope and the pending +230-second
proposal in af14. Six hundred seconds is a ceiling, not a mandatory reservation
or a prediction that a test will take that long. Record its purpose and expected
duration, retain failures/timeouts, and diagnose before retrying.

Continue using the existing owned-process supervisor and actual-use ledger.
Record the actual seconds of these jobs under the standing short-test authority.
They are no longer blocked by the legacy finite processing balance. Keep that
balance for work outside this allowance, and do not bank unused test time as a
new terrain or general-compute credit. The ledger records cumulative real test
usage separately so no execution disappears from accounting.

Memory, CPU, storage and free-disk safeguards continue. A test job must be an
actual bounded test of an identified contract, not production generation under
a new label. Terrain attempts, styled review layouts, source acquisitions and
other existing scope gates are unaffected. Production changes still require a
complete local suite and committed attestation before publication. Hosted tests
remain disabled under the author's 13 November policy.

The immediately authorized continuation is the af14 fixture morphology-gate and
consumer-contract pass. Its estimated compute remains about 240 seconds; its
last complete-suite baseline was 150.78 seconds. No new terrain or layout is
released, and no 600-second block is added to the legacy finite balance.
