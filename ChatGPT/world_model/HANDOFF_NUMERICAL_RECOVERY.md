# Implementation handoff: registration and numerical recovery

Recorded 10 October 2026. This is the current continuation handoff, superseding the work queue in `HANDOFF_PORTABLE_FIELDS.md`. The author authorized bounded continuation despite host instability. No inherited producer, model array, control, terrain adoption or climate freeze was changed.

## Delivered and checked

The reusable `registration.py` composes the continuous reduce → reflect → rotate → crop → scale → place chain into an affine map with explicit source/world dimensions. World latitude/longitude bounds and radius are supplied by the caller. `FittedSouthPolarGrid` preserves the fitted center, pixels per degree of colatitude, longitude rotation and reflection. It corrects the inherited polar metric's zero-length steps at the exact pole to their finite limiting value. This fix is in the maintained adapter; the historical library remains preserved.

The separate Cëaroi profile pins ten native transform JSONs, the fitted Polnaria JSON, the saved Kal Torith diagnostic and frozen native/metric source identities. Sixteen original files are rehashed during the fixture. Tests compare 70 actual native center/corner samples with a separate sequential formula, check inverse coordinates and Jacobians, reproduce the independent saved diagnostic, and check fitted polar scales. Maximum coordinate disagreement is 1.14e-13 world pixels; maximum Jacobian component disagreement is 9.09e-14. These are equation/metadata checks. Raster sampling parity, terrain placement acceptance, finite rotated/polar cell areas and Farhold frames remain separate work.

`payload.py` reads explicit C-order primitive NPY slices and small NPZ members without NumPy or pickle. Schemas must match exactly. NPZ slices scan the entire selected member and verify its CRC within a separate scan budget; a tiny returned slice cannot hide unlimited decompression. Values returned, declared aggregate payload and scanning all have explicit limits. Noncanonical boolean bytes, unsupported/native-endian multibyte types, Fortran order, corrupt/truncated files and incompatible schemas are refused. Root resolution and complete-file identities remain the caller/supervisor's responsibility.

`discharge.py` integrates interval-mean discharge in m³/s over explicit seasonal durations to m³. It validates unique in-range sparse indices, exact entity×phase layout, finite nonnegative rates and an explicit entity validity mask. Zero flow remains valid data. Invalid entities retain zero placeholders with `validity=false`; they are excluded from the section sum. Summing adjacent river sections double-counts water passing downstream, so that quantity is explicitly **not a basin/global water balance**.

The configurable worker persists one binary64 cumulative-volume vector per phase in the immutable checkpoint journal. On recovery it verifies the journal signature, sequence, blob identity and exact numerical prefix recomputed from the bound inputs. This operator has no random state or hidden solver state. Recovery/replay is bounded by the small configured value cap; this implementation is not intended to replay an entire production grid in memory.

## Evidence, costs and failures

The current [ordinary fixture selection](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/portable_fixtures_v8.json>) passes **82 methods**, with zero failures/errors/skips, 39 maintained Python sources and seven profiles snapshotted. The worker ended with zero active processes, sampled peak private commitment 37,777,408 bytes (36.0 MiB), and total launcher time approximately 0.99 seconds. Stress cases were excluded. V5 preserves the first failed selection: I reused an inherited synthetic crop that extended past its rotated frame. The strict validator caught it. I corrected the fixture bounds rather than weakening validation; v6/v7 preserve subsequent passing source sets.

The [numerical pilot](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/jobs/discharge_recovery_v1/report.json>) has **ten serial owned attempts**: two uninterrupted references and four intentional interruptions each followed by an explicit resumed invocation. The synthetic Cëaroi case uses its 53,568,000-second year, four unequal phases and float32 input; the other world uses a 21,000,000-second year, three unequal phases and float64 input. Inputs are synthetic section rates, not actual Cëaroi climate/river predictions.

Each normal result passes an independent 80-digit Decimal integral of struct-decoded input values. Proposed floating-point fixture bounds are `max(1e-12 m³, 2e-15 × |reference|)`; they are rounding allowances, not physical calibration. The four controlled kills occur at the second phase's blob flush, blob publication, commit flush and commit publication. Verified predecessors are respectively one, one, one and two phases. Every resumed `result.json` and `volume.bin` is byte-identical to its uninterrupted reference. All attempts end with zero active owned processes. Per-attempt sampled commitment is at most 26,390,528 bytes (25.2 MiB); observed elapsed times are 0.21–0.31 seconds. These tiny costs do not estimate terrain/climate production needs.

The normal operating policy remains one attempt. A separate signed [recovery-test policy](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/numerical_recovery_policy_v1.json>) allows exactly two attempts for this intentional interruption proof, with the same 256 MiB/one-CPU/120-second/8 MiB limits, serial lock and no automatic failure retry. App loss, a natural native fault, reboot/power-loss recovery and host stability remain unverified.

The exact tiny synthetic input arrays, output vectors and checkpoint blobs are retained as base64 in this generation's `binary_fixture_bytes.json`, with root-relative paths, byte counts and SHA-256. It covers 35 files totaling 2,002 bytes; the largest is 224 bytes. The delivery checker independently decodes and compares them with the local originals. The binary files themselves remain local under the existing storage policy; the repository guard is unchanged. Production arrays remain external managed data. Temporary/orphan writes stay on disk and remain ignored; immutable failed/attempt records are preserved.

The [numerical evidence checker](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/model_update_review_20261009/tools/verify_numerical_delivery_v1.py>) rechecks current/saved identities, pinned originals, exact job dependencies, immutable attempts and checkpoint chains, completion gates, packed fixture bytes and numerical output equality. Its current receipt is `evidence/numerical_delivery_v2.json`; v1 preserves the earlier checker before packed-byte validation. The run-control and portable-trace checkers additionally preserve the 103-reference baseline, 184-reference binding audit, original 72 audit/handoff paths and 16 reviewed inherited model sources. Their receipts are `evidence/numerical_foundation_delivery_v1.json` and `evidence/numerical_trace_delivery_v1.json`.

## Continue here

1. Complete other native/world-island/forcing read sets and upstream source/data/runtime closure. Keep the five historically unrecorded immediate pilot input hashes as explicit gaps unless an independent original authority is found.
2. Add bounded real-payload validators for receiver sentinels/cycles, sparse indices at production scale, authored versus modeled lake/land/bed masks and independent water/storage budgets. The small slice reader is not a full-grid validator. Quantify/integrate rotated/polar areas before using them for basin thresholds or runoff volumes.
3. Connect these adapters to one real bounded terrain/hydrology consumer, with final geometry and independent gates. Compare visual-constrained and physical approaches/costs before selecting new terrain behavior. Numerical recovery for discharge does not prove recovery for erosion, routing or a coupled climate solver.
4. Repair/document the participating C25/D43/seam7/glacial10 chain or tested successors. The inherited medium runner remains stale and must not be run as the repaired chain. Preserve real author visual signoff and exact control/datum carry.
5. Close stage 3 only after the Cëaroi pilot and a second world both pass imported map → semantic extraction → preview → exact approval binding → topographic build → terrain/water reader. The two-profile numerical proof closes a component requirement only.

F80/F81 remain candidate terrain; R71 remains historical adopted climate on older geography. R139 is effective. Requested 5×5 km global and 2×2 km priority map-window usefulness, with land/sailing/airship queries, remains the target. All referenced original audits/handoffs and the author's source index remain intact.

## Reproduce

From the repository root, use the verified Python 3.13.9 executable (`python` shorthand below) and fresh output names:

```powershell
python ChatGPT/model_update_review_20261009/tools/run_portable_tests_v1.py --policy ChatGPT/world_model/profiles/bounded_host_policy_v1.json --report ChatGPT/world_model/evidence/portable_fixtures_next.json
python ChatGPT/model_update_review_20261009/tools/run_discharge_recovery_v1.py --policy ChatGPT/world_model/profiles/numerical_recovery_policy_v1.json --cearoi-world ChatGPT/world_model/profiles/cearoi_v1.json --second-world ChatGPT/world_model/profiles/example_world_v1.json --root ChatGPT/world_model/evidence/jobs/discharge_recovery_next
```

The commands execute serially, preserve sources/configuration and refuse existing evidence. The second intentionally terminates only its own small workers. See the [API and source guide](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/REGISTRATION_AND_NUMERICS.md>) for scope and extension rules.
