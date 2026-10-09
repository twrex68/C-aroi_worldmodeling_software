# 13 — The render SIGFPE: diagnosis

**Written 2026-09-17, session S4.** Closes handoff `CEAROI_L3_B2_HANDOFF.md` §5.5 and scoreboard
"Bugs found and fixed" item 5, which recorded the symptom without a cause.

## Symptom as recorded

`l3_b1_render.py` raised SIGFPE (exit 136 = 128+8, "Floating point exception") on its first invocation
after finalize on some sheets — alturasia and maris were named — and succeeded on an immediate,
byte-identical re-run. `b2_rollout_v5.sh` works around it with a single retry.

## What it is not

- **Not a bug in `l3_b1_render.py`.** No code path in the script can divide by zero.
- **Not data-dependent.** 480 hillshades over the four real arisca_ulthwain crops, in one process
  under CPU contention: clean. The fault reproduces just as readily on `default_rng` random arrays.
- **Not import-time BLAS thread detection.** 60 consecutive `import numpy, cv2` processes: 0 failures.
- **Not the `| head -8` in the driver.** The pipe correlates weakly (3 faults in 90 piped invocations
  vs 0 in 48 bare) but the fault occurs at `relief()` line 11, long before the script prints anything,
  and it reproduces with stdout redirected to a file.
- **Not OpenCV's thread pool.** `cv2.setNumThreads(0)` does not prevent it (2/2 reps faulted).

## What it is

A process that has **imported OpenCV 5.0.0** intermittently takes a hardware SIGFPE in ordinary
numpy float math. The import alone is sufficient; OpenCV need never be called.

Measured under four CPU burners on the 2-core VM, hillshade loop over a 2730x1574 float32 field:

| condition | exposure | faults |
|---|---|---|
| cv2 never imported | 3 x 40 s | **0** |
| cv2 imported, never called | 3 x 40 s | **1** |
| cv2 imported and `cv2.resize` in the loop | 5 runs, 25-50 s each | **5** |
| cv2 in the loop, `cv2.setNumThreads(0)` | 2 runs, 50 s each | **2** |

Without contention the per-invocation rate of the full renderer is ~1-3%; with contention it rose to
2/20. `faulthandler` places every fault on the same line — the hillshade expression

    v = clip(sin(42)*cos(s) + cos(42)*sin(s)*cos(315 - a), 0, 1)

which is simply the densest block of SSE float math in the pipeline, reached from the 1:1 crop loop.

`fegetexcept()` reads 0x00 on the main thread both before and after `import cv2`, so the FP
trap-enable mask is not being left persistently set. The corruption is **transient**, which together
with the contention sensitivity points at FPU/vector register state not being restored correctly
across context switches in this guest (Linux 6.18.44-fc-v33 microVM), triggered by the threads
OpenCV creates at import.

Corroborating: during the same test run a plain `while :; do :; done` **bash** loop in the session
died with `*** stack smashing detected ***: terminated`. A shell busy-loop cannot smash its own
stack. Two unrelated processes taking unrelated memory/register faults in the same window is a
property of the machine, not of either program.

## Consequences for the pipeline

**Sixteen scripts import cv2**, including `l3_continent_rf1.py`, `l3_fluvial_rf1.py`,
`l3_erosion_regions.py` and `continent_extract_rf1.py`. Every one of them is exposed, not just the
renderer. This surfaced as a render problem only because the erosion steps are resumable and a lost
chunk is silently re-run, while the renderer is a single shot.

## Mitigation

1. **Keep the retry, and extend it.** Every cv2-importing step in a driver gets one retry on a
   non-zero exit. This is a machine fault, not a logic error; a retry is the correct response.
2. **One heavy job at a time on this VM.** Contention is the rate multiplier. Handoff §5.6's
   "one driver per tree" now has a second and harder reason behind it.
3. **Atomic saves stay mandatory** (handoff §5.2). A fault mid-write is the dangerous case.
4. **Open question, for the author:** the same machine behaviour that crashes a process could in
   principle corrupt a value without crashing it. Nothing observed says it has. A cheap guard would
   be a stored checksum plus a hypsometry re-check on load for every expensive npz/npy, so a silently
   corrupted array is caught before it propagates into L4-L9 rather than after.

## Reproducibility

    for c in 1 2 3 4; do (while :; do :; done) & done   # 4 burners on 2 cores
    timeout 40 python3 -c '
    import numpy as np, cv2
    rng=np.random.default_rng(1); big=(rng.random((4722,8192))*3000).astype(np.float32)
    for k in range(2000):
        hs=cv2.resize(big,(8192//3,4722//3),interpolation=cv2.INTER_AREA)
        gy,gx=np.gradient(hs,600.0)
        s=np.arctan(np.hypot(gx,gy)*2.6); a=np.arctan2(-gx,gy)
        v=np.clip(np.sin(np.radians(42))*np.cos(s)+np.cos(np.radians(42))*np.sin(s)*np.cos(np.radians(315)-a),0,1)'
    # exit 136 within ~25 s; drop the cv2 import and it runs clean
