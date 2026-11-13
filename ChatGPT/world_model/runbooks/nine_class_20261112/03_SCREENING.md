# Runner 3: bounded retained-data and coarse-data screening

Read the full instructions, the accepted card/longlist, `RUN_CONTROL.md`, and the integrator's immutable job/payload manifest. This is mechanical work from an approved runbook. Create or adapt a small worker only inside your assigned folder, using existing acquisition, georeferencing, source-use and Pillow code. The integrator reviews that worker before a numerical/network-payload launch. Do not alter existing producers, masks or qualified source records.

**Copy-ready assignment:**

> Screen the assigned candidates against their accepted cards, first from retained arrays and provider metadata, then only from the integrator's bounded coarse payload list. Keep measurements comparable in physical units and label DSM/water/uncertainty limits. Produce numeric summaries and exact crop specifications for the later plate; do not render a new contact sheet or qualify a source. Every numerical/fetch worker is owned and serial.

Preflight requires a signed `CONTROL.json` allocation: job ID, worker path/hash, interpreter path, bank IDs, input hashes, full wall/output caps, remaining shared screening bytes, and output/work/report paths. No placeholder command may be launched. Use the project venv for NumPy/SciPy/Numba/Pillow; use the separately recorded GIS venv only if the worker genuinely requires rasterio/pyproj. Never install to repair an import without separate authorization. The owner uses absolute paths, short cache components, one numerical thread, fresh paths and an exception receipt.

Command shape, to be instantiated and checked by the integrator:

```powershell
$projectRoot = (Resolve-Path '.').Path
$modelPython = Join-Path $projectRoot 'ChatGPT/world_model/.venv/Scripts/python.exe'
$env:PYTHONPATH = (Join-Path $projectRoot 'ChatGPT') + [IO.Path]::PathSeparator + (Join-Path $projectRoot 'v3_new_world/modeling/scripts')
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:OPENBLAS_NUM_THREADS = $env:OMP_NUM_THREADS = $env:MKL_NUM_THREADS = $env:NUMBA_NUM_THREADS = '1'
# Populate absolute paths and numeric caps from the reviewed job manifest.
# Pre-create only the required parent directories; out/work stay fresh.
& $modelPython -B -m world_model.owned_process_v3 --project $projectRoot --cwd $projectRoot --work $ownedWork --out $ownedOut --report $receiptStem --memory-bytes $memoryCap --output-bytes $outputCap --min-free-bytes 68719476736 --wall-seconds $wallCap --cpu-count 4 -- $workerPython -B $workerScript --root $projectRoot --work $ownedWork --out $ownedOut
if ($LASTEXITCODE -ne 0) { throw 'Owned screen failed; retain receipt and diagnose before another launch' }
```

The package's download cap is **300,000,000 bytes across all banks**, not per runner or provider. Reserve complete responses before fetching, count actual partial/error bodies, stream with a hard byte stop when length is unknown, and retain request/status/byte receipts without credentials. No automatic retry; any diagnosed retry consumes the same byte/time reserve. Reuse identical local payloads rather than copying them. Scientific literature/catalogue research does not authorize bulk source downloads. Coarse/overview data ranks candidates only, even when nominal spacing is 30 m and would otherwise meet the project's resolution cutoff.

Retained-window screen:

1. Verify file hash, actual grid dimensions, sample-centre registration, footprint, numeric coverage and source lineage against the inventory. The proposal's claim that all retained windows are full 25 m landscapes is a hypothesis to check; partial fragments are not complete examples.
2. Preserve approved source exclusions and uncertain role bands. Record core, context, water, canopy and human works separately. Where no qualified mask exists, use a clearly provisional screening mask and keep qualification open.
3. Use the accepted signature definitions, supported complete physical windows and consistent scales. Record missing values when coverage cannot support them. Routing across unknown/excluded heights cannot become a target. New class-specific metrics stay screening-only until independently checked.
4. Inspect scientific imagery when available and record date/limitations. A terrain thumbnail alone cannot clear vegetation or human-works concerns.
5. Update the evidence-based score, distinguishing measured from catalogue-only scores. Save per-candidate numeric summaries, coverage and crop/overlay specifications in `SCREENING.json` plus input/output identities. No standalone preview layout is produced here.

The screening allowance must not be spent manufacturing thumbnails for every longlist row. Choose 3-4 decision-relevant, actually screened examples for each later plate, showing both likely support and the most important limitation. If an essential candidate has no numeric screen, label it catalogue-only and show an unavailable panel rather than a synthetic landscape. All longlist candidates still appear in the table/world locator with their screening status.

Stop on exhausted caps, two failed fixes, unresolved registration, source mutation, new authored-feature overlap or a request for fine data. Return partial evidence and the smallest discriminating next check. Never relabel screening data as qualified to finish a roster.
