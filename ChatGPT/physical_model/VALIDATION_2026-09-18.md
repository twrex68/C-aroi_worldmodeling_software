# Registration code update — validation

Saved implementation: `scripts/c1_registration_review_v1.py`.
Method and limitations: `derivations/01_registration_review.md`.

## Completed

- All eight synthetic unit tests passed after the final code change (0.104 s).
- Kethara real-data baseline diagnostic completed (shell elapsed 1.97 s).
- Native Kethara land/lake masks passed recorded SHA-256, size and boolean-stat
  checks. No native elevation arrays were loaded or modified.
- Inspected `outputs/20260918T111142_455306_kethara/baseline_seams.png` visually.
- Saved full-land baseline IoU 0.6539024 reproduces the state log's rounded 0.654.
  Freshwater-excluded IoU at the same transform is 0.6585613.
- Transform, input hashes, script hash, geometry and both directional coastline
  distance distributions are persisted beside the overlay in `report.json`.

These distances include detached island disagreements, which can dominate upper
percentiles. They are not the old distance-to-overlapping-land statistic. They
have not been accepted as a revised coastline or registration.

## Runtime incident and mitigation

The first real-data process exited without a traceback. A diagnostic retry with
Python faulthandler reported a Windows native access violation at a NumPy scalar
access in the component-labeling loop. Root cause was not established; this is
not evidence that the earlier Claude VM fault has the same cause. Replaced the
inner loop's NumPy scalar accesses with Python bytes/array buffers. All eight
tests and the real-data run then passed. No package was installed.

## Scope still pending

This update fixes measurement and separation of registration from lake masking.
It does not perform the requested future registration search, adopt a transform,
stitch terrain or rebuild bathymetry. Non-quadrant rotation parity against the old
SciPy runtime remains untested, although Kethara's reconstructed overlap matches
the recorded baseline to its published precision. Candidate fits require visual
review before use. Any long/wide compute follows the master prompt's pre-flight
gate.
