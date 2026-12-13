# Reproduce the independent research example

Work on a copy in a short writable path. Use the [authors' terms](https://gitlab.inria.fr/landscapes/analytical-terrains/-/blob/c75e38412b4682d1bae23f52698af241e38bf8ae/LICENSE.md) for noncommercial research and evaluation. The external audit package omits their code, numerical inputs and generated NPZs. The local research directory has the working copy. The comparison images are for review.

1. Obtain the [Inria analytical package](https://gitlab.inria.fr/api/v4/projects/landscapes%2Fanalytical-terrains/repository/archive.zip?sha=c75e38412b4682d1bae23f52698af241e38bf8ae&path=analytical) and the [authors’ example data](https://www-sop.inria.fr/reves/Basilic/2024/TGSC24/analytical_terrains_examples.zip). Download hashes from this investigation were 03bf36975e9239442a7816e27faedcae331fb36f71a1cf79b7df11071f019e12 and 9d3ef258eaeec18c0ce9609c865f07ed2ca91a29e1984843b5cac78f284ee020 respectively. GitLab archives can be repackaged. Check individual files in [expected/inputs.json](expected/inputs.json) before running.
2. Place the analytical Python package directly beside evaluate.py as analytical/ and the contents of data/canyon/ in case/. Retain upstream notices. The solver ran with CPython 3.13.9, NumPy 2.5.3 and Numba 0.67.0. Use a short writable NUMBA_CACHE_DIR on Windows. Our initial attempt hit the path-length limit. The figures additionally need Pillow and Arial regular and bold, and the supplied feeder-dem.npz in the directory above. Substituting fonts changes the labels.
3. From this directory run each mode in its own process. The harness makes no changes to the upstream files. It changes solver parameters for two controls and intercepts the call to compute_drain for the two forcing tests. The files in expected/ retain the initial measurements even if working outputs are overwritten.

~~~powershell
$env:NUMBA_CACHE_DIR = Join-Path (Get-Location) 'cache'
foreach ($mode in 'published','repeat','no_smoothing','single_scale','constant_area','uniform') {
    python -B evaluate.py $mode
    if ($LASTEXITCODE -ne 0) { throw 'Solver failed' }
}
python -B verify.py
python -B plate.py
python -B forcing.py
~~~

The published run uses dx 50 m, time parameter 612583, four levels, target level zero, six iterations per level, 100 cliff iterations, single_node boundary, 0.001 outlet slope and spl advection. Read the files as supplied. The authors’ GUI or default demo may select another example. This reproduces the numerical case with a new renderer. There is no claim of pixel equality to the publication.

[Verification results](verification.json) include exactly level edges and the final outlet. Verification checks byte hashes, adjacent receivers, no positive climb, a single common terminal by pointer doubling, and the two experimental source schedules. Exact hashes can differ across toolchains. Report any discrepancy before interpreting results. Compare within-run RMS in metres and counts, not a checksum alone. Timings are descriptive. The single-grid outlet readback is 213.836853 km², slightly different from the four-level runs. No production cost estimate uses these timings.

The park panel uses the archived coarse_m array from [the project’s Phantom Creek preparation](../feeder_check.py), centered on the Bright Angel Creek junction. The fine source tile and its complete original acquisition environment are outside the package. No park elevations enter the synthetic generator.
